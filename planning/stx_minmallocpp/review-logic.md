# stx_minmallocpp: logic and concurrency review

Repository `stx_minmallocpp/stxlib`, branch `claude/stx-minmallocpp`, commit
`f8cf9c6`. Read only. Nothing was compiled or run (no compiler on this
machine), so every statement below is by reading the code against
`dev/DESIGN.md`.

Status words: **proved** = a complete argument from the code as written;
**suspected** = rests on a host behaviour I recall but could not check here,
or on a step I could not close.

Paths are relative to `src/state/stx_minmallocpp/` unless they start with
`src/` or `tests/`.

## Summary

No memory-safety defect, no lost release, no double ownership and no TLSF or
commit-accounting error was found. The two defects are both memory that is
never given back, with no client error involved. The rest are risks (one per
host for thread teardown, the others cost) and nits.

| ID | Severity | What | Status |
|---|---|---|---|
| L-01 | defect | Pages claimed by a thread without a heap go to the orphan heap and are never collected, freed or adoptable | proved |
| L-02 | defect | A page in a heap queue that is not current is never collected unless its owner reaches it; fully released pages pile up | proved |
| L-03 | risk | `claim_into` queues a full page; `refill_owned`'s loop is then not bounded by a constant | proved (rare interleaving) |
| L-04 | risk | macOS: the `thread_local` block is freed before and after the exit hook, so "ended" is not sticky and a second heap can replace an armed one | suspected |
| L-05 | risk | Windows: a thread killed by process exit while holding a spin lock leaves it held for ever | suspected |
| L-06 | risk | Formal data race on `PageMeta::list_class` (stale lister vs `make_page`) | proved (same value read; UB by the letter) |
| L-07 | risk (cost) | Every remote release writes `state`, on the cache line the owner writes at every allocation | proved |
| L-08 | risk (cost) | An emptied current page of 8 or 64 slices is freed at once: one-block allocate/release pairs take the structure lock twice each | proved |
| L-09 | risk (cost) | Up to 99 host calls under the structure spin lock for one 32 MiB page; every other slow path spins meanwhile | proved |
| L-10 | nit | TLSF rounding: a hole of exactly 9, 11, 13 ... slices is never reused for a request of that length | proved |
| L-11 | nit | `allocate_huge` maps and commits before it knows a record is free; unmaps under the lock | proved |
| L-12 | nit | A refused release that follows a `collect` which emptied the page leaves the page unfreed | proved (client error only) |
| L-13 | nit | Small items: `thread_ending` trusts its context; permanent orphan on a transient failure; trim cost; test include and comment | proved |
| L-14 | nit (cost) | Fast-path details: third cache line for `live`, two calls, `collect` inlined | by reading |

## Defects

### L-01 (defect, proved): the orphan heap swallows pages

Where: `heap.cpp:496-500` (`release_remote`, heapless branch), `heap.cpp:400-419`
(`claim_into`), `allocator.cpp:80-85` (no thread ever takes the owner path
for owner 2), `allocator.cpp:102` (`trim` returns for a heapless thread).

Scenario. Thread P allocates blocks of one class and hands them to thread C,
which has never allocated from this allocator (`current_heap ==
&unbound_heap`). The same holds for a thread whose exit hook has run and for
the 1,025th live thread.

1. P fills a page; `refill_owned` abandons it (`heap.cpp:321`).
2. C releases its first block of that page: `release_remote` sees
   "abandoned", takes `orphan_lock`, `claim_into(orphan_heap, page)`: claim,
   collect, `live != 0`, `link_last(orphan_heap.queues[c], page)`.
3. C releases the page's other blocks: state is owner 2, C's identity is
   `owner_unbound`, so each is a remote bit plus `pending`.
4. Nothing ever collects the page. The collect sites are: `allocator.cpp:89`
   (owner path, unreachable for owner 2), `heap.cpp:312` (only for the orphan
   heap's current page of that class, and only when a heapless thread
   allocates that class), `heap.cpp:525` (trim, skipped), `heap.cpp:208`
   (retire, never run for the orphan heap), `heap.cpp:260/402` (page is not
   abandoned).
5. P finds `abandoned_count[c] == 0` and takes a fresh page for every
   `capacity` allocations. Every page P ever fills is lost: 100% leak, to
   exhaustion.

`tests/stx_minmallocpp_direct_tests.cpp:227-246` already does this: `other`
is unbound, 19 full pages of the 64-byte class go to the orphan heap and
stay there. The test passes because it does not look; its comment ("its
pages come back through the remote words", line 229) is true only of the
20th page.

Second half of the same defect: pages the orphan heap gets by allocating
(fresh or adopted) are never freed when they empty, because their releases
are always remote and nothing trims the orphan heap. That part is bounded by
the orphan heap's own peak.

Fix. A heapless releaser should not keep the page: claim, collect, then
`abandon(page, owner)` (which frees it if empty and lists it if it has
space). That touches no orphan queue, so it needs no `orphan_lock`; two
heapless threads claiming different pages under the shared identity are
exclusive by their CAS (or give this use its own identity). For the second
half, let a heapless `trim()` and `refill_unbound` run `trim_heap`-style
collection on `orphan_heap` under `orphan_lock`, or free an orphan page in
`refill_owned` when a collect leaves it with `live == 0` and it is not
needed.

### L-02 (defect, proved): queued pages are never collected

Where: `heap.cpp:418` (`claim_into` keeps every claimed class page),
`heap.cpp:329` (a queued page is visited only when the current page is
full), `allocator.cpp:80-97`.

Scenario. P allocates class c and hands blocks to C1 and C2. Both have heaps
(they allocate other sizes) but do not allocate class c, or do so slowly.

1. Page X fills and is abandoned. C1's first release into X claims it and
   links it last in `C1.queues[c]`.
2. C1's later releases into X take the owner path (and collect when
   `pending` is set); C2's set remote bits and `pending`.
3. If the last release into X is C2's, X ends with every block released,
   state `C1 | pending`, and `live > 0` in C1's count. Collect sites:
   `allocator.cpp:89` needs another C1 release into X (there is none);
   `heap.cpp:312` needs X to be C1's current page (C1 does not allocate
   class c, or is still on an earlier page); trim; thread exit.
4. X stays until C1 exits or calls `trim()`. With two consumers about half
   of P's pages end this way. Growth is unbounded for a long-lived pool.

A consumer that does allocate class c only drains its queue at one page per
`capacity` allocations, so the queue grows whenever it claims faster than
that. mimalloc v3 bounds the same situation with a reclaim cap per size
class and a periodic heap collect on the generic path; neither was carried
over.

Fix (constant cost, either or both): (a) in `claim_into`, keep the page only
if the heap is allocating that class (`entries[c].page != &empty_page`) and
the queue is under a small cap; otherwise `abandon` it, which lists it for
adoption by P; (b) a bounded heartbeat: each `claim_into` or `refill_owned`
collects one queued page (`queue.last` or a cursor) and frees it if empty.

## Risks

### L-03 (risk, proved): a full page can be queued; refill's bound

Where: `heap.cpp:407-418`, `heap.cpp:305-335`.

Interleaving. R1 sets its remote bit in abandoned page X and is preempted
before `state.fetch_or`. R2 releases another block, claims X, collects (R1's
bit too), allocates X full, abandons it (`heap.cpp:321`). R1's `fetch_or`
returns "abandoned"; R1 claims; collect finds nothing; `live == capacity`;
`link_last`. The same follows from the late `fetch_or` described under
"Examined" (1e). Each such page costs one iteration of `refill_owned`'s
outer loop (visit, find full, abandon), so the loop is bounded by the number
of such pages, not by a constant.

Fix: in `claim_into`, after the collect, `if (page.live == page.capacity)
{ abandon(page, heap.owner); return; }`. With that, every queued page has a
free block and `refill_owned` returns on the first queued page it visits.

### L-04 (risk, suspected): macOS frees the thread_local block around the hook

Where: `heap.cpp:40`, `allocator.cpp:110-113`, `heap.cpp:381-391`,
`src/hosted/posix/minmallocpp_os_posix.cpp:54,112-116`.

Host behaviour as I recall it (dyld, libpthread; to be confirmed on the M4):
an image's `thread_local` storage is a block that dyld allocates per thread
on first access and registers under a pthread key whose destructor frees it;
the key is made when the image is loaded. libpthread runs key destructors in
ascending key order, for up to 4 rounds. `exit_key` is made at the first
heap, so it comes later in each round.

1. Round 1: dyld's destructor frees the block. `exit_destructor(H)` then
   writes `current_heap = &ended_heap`, which re-creates the block from its
   template and writes into it. H is retired.
2. Round 2: the block is freed again. From now on `current_heap` reads
   `&unbound_heap`: the thread is "unbound", not "ended".
3. An allocation after that (a destructor in round 2 or later) acquires a
   new heap and arms the key again. If that happens after `exit_key`'s turn
   in round 4, the heap is never retired: the slot and its pages are lost.
4. Variant in round 1: a destructor of a key between dyld's and `exit_key`
   allocates. `current_heap` is the template value, so the thread gets a
   second heap H2 and `pthread_setspecific` replaces H. H is never retired.

No two-owner state arises (a lost heap's identity is never reused). This is
the audit's A4/C2 in a narrower form. Fix: make the key's value the truth
and `current_heap` a cache. In `refill_unbound`, read
`pthread_getspecific(exit_key)` first: a heap pointer rebinds
`current_heap`; a non-null "ended" sentinel, left there by `thread_ending`,
means ended. Cost is on the slow path only. A test: make a key before the
first allocation whose destructor allocates and releases.

Also on macOS the first `current_heap` access of a thread calls the host's
`malloc` inside dyld; DESIGN.md's "the whole host surface is five calls"
should say so.

### L-05 (risk, suspected): Windows process exit with a lock held

Where: `page.hpp:80-95` (the lock has no owner), `heap.cpp:393,497`.

`ExitProcess` ends every other thread wherever it is. If one of them held
`structure.lock` or `orphan_lock`, the lock stays held. Any release or slow
allocation made afterwards by the exiting thread (static destructors,
`DLL_PROCESS_DETACH` code of STXlib's clients) spins in `LockScope` for
ever and the process does not end. Whether STXlib releases blocks during
process detach decides if this is reachable. Fix: note process detach in the
TLS callback (`reason == DLL_PROCESS_DETACH`) and from then on make release
a no-op that reports `released` and serve allocation without the structure
(or state that nothing may be called then).

The work under the loader lock at `DLL_THREAD_DETACH` (table edits,
`VirtualFree`, `SwitchToThread`) waits on nothing that waits on the loader
lock; I found no deadlock there.

### L-06 (risk, proved): data race on list_class

Where: `heap.cpp:164-166` (`make_page`, no lock) against `heap.cpp:111`
(`list_abandoned`, under the lock).

O abandons X (`heap.cpp:216`) and is preempted before `list_abandoned`. R
claims X, X empties, R frees it. T takes the run and runs `make_page` on the
same `PageMeta`, writing `list_class`, `next`, `previous`. O resumes, takes
the lock and reads `list_class` while T writes it. Both values are
`not_listed`, so behaviour is right on every real machine, but it is a data
race in the language's terms and a thread sanitizer will report it. O's own
writes to the links cannot overlap T's: O writes only after reading
"abandoned", which T stores after its last link write.

Fix: encode "not listed" as 0 (`list_class` = class + 1 when listed). Zero
metadata is then right, `free_page`'s `unlist` leaves it right, and
`make_page` need not write `list_class`, `next` or `previous` at all.

Related, client error only: a release of a dangling address can read
`divide_magic`, `block_bytes` and `capacity` (`allocator.cpp:70-73`) while
`make_page` rewrites them. The index is still tested against a capacity of
at most 4,096, so the access stays inside that head's own 64 words; the
outcome is a wrong refusal or a wrong block released, as with any double
release of reused memory.

### L-07 (risk, cost; proved): state is written on every remote release

Where: `heap.cpp:494`; `page.hpp:124-148`.

`state` shares its 64-byte line with `live` and `summary`. The owner writes
`live` at every allocation (`heap.hpp:91`); every remote release does
`state.fetch_or(pending_bit)` even when `pending` is already set. So under a
producer/consumer load the line moves between cores once per release and
once per allocation.

Fix: test before setting. After the remote `fetch_or`, load `state`; if
`pending` is set and the owner is not "abandoned", return. Sound because the
load is after the bit was set: `pending` can only be cleared by the owner's
collect, whose `fetch_and` then comes after the load and whose word reads
come after that, so they see the bit; the owner cannot abandon while
`pending` is set, nor free while the block counts in `live`. Keep the
`fetch_or` (and the claim) when the state read is "abandoned" or `pending`
is clear.

The remote releaser's read of the free word (`heap.cpp:491`) also pulls the
owner's bitmap line to shared; that is the price of refusing a second
release exactly, and I would keep it.

### L-08 (risk, cost; proved): emptied multi-slice current pages are freed

Where: `heap.cpp:505-516`.

A thread that allocates and releases one block of a class above 8 KiB in a
loop makes and frees a page each time: `take_run` under the lock, 8 or 64
`slice_head` stores twice, `give_run` under the lock, and commit/decommit
once idle units pass the limit. The one-slice exception exists for exactly
this reason. Fix: keep the empty current page for every class, with a small
countdown (free it at the next refill of another class, or after N empties)
so a thread does not hold 4 MiB per large class for ever.

### L-09 (risk, cost; proved): host calls under the spin lock

Where: `region.cpp:150-162` (three commits per unit), `183-201`, `266-277`.

A 512-slice page not aligned to units touches 33 units: up to 99 `mprotect`
calls in `take_run` and up to 25 `mmap` calls in `give_run`, all with
`structure.lock` held while every other thread's refill, adopt, claim and
free spins on `sched_yield`. Bounded by the request, as the design says, but
the constant is large and the waiters burn processor time. Fix: commit
contiguous uncommitted units with one call per range (free words, remote
words, data: three calls per run instead of three per unit), and the same
for decommit.

## Nits

- **L-10** `region.cpp:87-110`. A request for `need` slices that is not a
  list's smallest length (9, 11, 13, 15, 17-19 ...) skips its own list, so a
  hole of exactly that length between two live pages is never reused for
  that length; a new region can be added while such holes exist. One extra
  constant-time probe fixes most of it: look at the head of `need`'s own
  list first and take it if `lengths[head] >= need`.
- **L-11** `region.cpp:298-320`. `allocate_huge` reserves and commits, then
  finds the 4,096 records in use, and unmaps under the lock. Take the record
  first (under the lock), map outside it, give the record back on failure.
- **L-12** `allocator.cpp:89-92`. If the collect empties the page and the
  release is then refused (a block another thread already released), the
  function returns with `live == 0` and the page still queued; it is freed
  only by reuse, trim or exit. Call `release_emptied` on that path too. A
  cheap `if (page.live == 0) integrity_stop(Integrity::live_count)` before
  line 95 would make the decrement checked like the one in `collect`.
- **L-13** small items.
  - `allocator.cpp:110`: on POSIX `thread_ending` retires whatever its
    context names. Correct by the key's rules (called once, value cleared
    first); a `current_heap`-independent check costs nothing after L-04's
    fix.
  - `heap.cpp:382-391`: one refused commit of a heap slot, or one failed
    `pthread_setspecific`, puts the thread on the orphan heap for life.
  - `region.cpp:281-294`: trim scans 1,006 units of every region that has an
    idle unit, under the lock. Admitted in the header as "proportional to
    the number of regions"; the factor is worth stating.
  - `tests/stx_minmallocpp_direct_tests.cpp:234,252,280`: `std::ref` and
    `std::cref` need `<functional>`; it arrives through `<thread>` on the
    libraries I know, not by guarantee.
  - `src/hosted/posix/minmallocpp_os_posix.cpp:83,97`: on a FreeBSD with
    `vm.imply_prot_max=1`, `mprotect` to read-write on a `PROT_NONE` mapping
    is refused, so every commit fails (null from every allocation). Pass
    `PROT_MAX(PROT_READ | PROT_WRITE)` there.
- **L-14** fast paths, to measure.
  - `heap.hpp:90-91`: `take_block` touches the `PageMeta` line only for
    `live`: a third line per allocation, and the one L-07 bounces. An entry
    that takes the whole word (`entry.bits`, with `live` charged by
    popcount at refill and refunded when the entry leaves the word) would
    keep the fast path on the heap's own line; release then needs one more
    test against the entry's word. A design change, not a patch.
  - `state_calls.cpp:21-31`: the client's call is an indirect call to
    `allocate_block`, then a direct call into another translation unit.
    Without link-time optimisation that is two calls on each fast path.
  - `allocator.cpp:89`: `collect` is inlined into `release`; it is the slow
    side and would be better out of line.
  - `region.hpp:153-158`: `structure.lock` shares a line with `started` and
    `os_page`, which `ensure_started` reads on every singleton and huge
    allocation.

## Examined and believed to hold

By the task's attack list. One or two lines of argument each.

**1. Ownership protocol.**

a. No remote release is lost. The bit is set before `pending`. If the
   `fetch_or` on `state` shows an owner, that owner can neither abandon (both
   abandon CASes expect exactly "mine, not pending": `heap.cpp:216,321`) nor
   free (`live` still counts the block) without a collect whose `fetch_and`
   follows the `fetch_or`. If it shows "abandoned", the page was abandoned at
   that instant, so the next successful claim is later than the bit, and
   every claim is followed by an unconditional collect (`heap.cpp:260,402`).
   Walked through with a claimer that re-abandons before the releaser's
   `fetch_or`, and with a collect in flight across it.
b. Never two owners. Ownership changes only by CAS from "abandoned"
   (`claim`), CAS from "mine" (abandon), or a store by the thread that holds
   the run alone (`make_page`, `free_page`). A reused heap slot cannot read
   its earlier life's identity from a relaxed load: the old thread's abandon
   CASes precede `free_heap_slot` under the lock, the new thread's
   `acquire_heap` follows under the same lock, so its loads are ordered
   after those CASes.
c. Owner-only fields. After a successful abandon CAS neither `abandon` nor
   `refill_owned` touches the page again except through `list_abandoned`
   (state, `list_class`, links under the lock). Orphan-owned pages are
   touched only under `orphan_lock`: no thread's identity is 2, so
   `allocator.cpp:81` always sends their releases down the remote path.
d. Every path that frees or abandons a heap's current page resets the entry:
   `refill_owned` (319), `release_emptied` (512), `trim_heap` (527),
   `retire_heap` (538). `adopt` and `claim_into` free or abandon only pages
   that are in no queue and no entry. `entry.word` is always `&empty_word`
   or a word of `entry.page`. A heap's owned class pages are all in its
   queue, so `unlink` in `release_emptied` is always of a linked page. The
   current page is always `queue.first` (only `fresh_page`, `adopt` with an
   empty queue, and the failed-abandon relink use `link_first`).
e. The late `state.fetch_or(pending_bit)`. Reachable without client error:
   R sets its bit; another releaser claims the abandoned page, collects both
   bits, finds it empty and frees it; R's `fetch_or` then lands on a freed
   or re-made `PageMeta`. Outcomes: freed page: state becomes 1 (owner 0 |
   pending), which nothing treats as claimable or listable, and `make_page`
   overwrites it; re-made owned page: a spurious `pending`, one extra
   collect; re-made abandoned page (a singleton, or a full class page): R
   claims a page it released nothing into, which is a legal claim, and
   gives it up again (`heap.cpp:414-416`) or queues it (L-03). The singleton
   case was walked through against its own releaser in every order. Nothing
   is unmapped (PageMeta and the word tables stay committed), so no access
   faults. This belongs in the model of DESIGN.md 7.3: page reuse is part
   of the protocol.
f. `make_page`'s remote-word check cannot fire without a client error. A
   remote bit is set only for a live block; that block counts in `live`
   until a collect takes the bit with an exchange that zeroes the word; a
   page is freed only at `live == 0`. So every remote word of a freed page
   is zero unless some thread set a bit for a block that was not live.
g. `release` after `collect`: `known` is loaded after the collect
   (`allocator.cpp:91`), so the test and the store are consistent. A legal
   release cannot follow a collect that reached `live == 0` (the block
   would have to be free already): see L-12 for the refused case.
h. The singleton class index (56) never reaches `heap.entries[]` or
   `queues[]`: `claim_into` tests it (414), `adopt` compares classes (265),
   `abandon` guards the listing (218), and the owner path of `release`
   cannot see a singleton as "mine" outside `claim_into` itself.

**2. Abandoned lists.** `list_class` and listed links are written under the
lock only (apart from L-06). Listing requires "abandoned and not listed"
under the lock. `claim_into` unlists under the lock before it links;
`adopt` unlists and claims inside one lock scope; `free_page` unlists under
the lock that frees the run. So a listed page is never free, never in a heap
queue, and listed once. `abandoned_count` moves only with a real list edit
under the lock: no underflow. A stale lister on a `PageMeta` that is now
free or interior reads owner 0 and returns; on one re-made and abandoned it
lists the new page under the old class, and `adopt` handles that (wrong
class or full: abandon, relisted under its own class if it has space; a
singleton is not relisted). `refill_owned`'s failed-abandon path makes no
claim and lists nothing.

**3. TLSF.** Boundary tags: `take_run` zeroes the taken run's first and last
tag and `insert_run` rewrites both tags of each remainder, so the old run's
end tags are each overwritten in every case (first == start, taken_end ==
end, both, neither, and a 1-slice run). Stale non-zero tags are only ever
interior. `coalesce_and_insert` reads only the last tag of the run before
and the first tag of the run after, guarded at slice 288 and at 16,384.
Aligned take: `length >= count + a - 1` and `first <= start + a - 1` give
`first + count <= start + length`. `fitting_list`: lists of first level 0
and 1 are exact; others are bumped when the floor is below `need`; the
found list's floor is at least `need`; the two bitmaps are set and cleared
with the head. Run names are never 0 (slice >= 288). `need` is at most
512 + 511 = 1,023, and a fresh region's run (16,096, list (13,3)) serves
it. `u16` holds 16,096.

**4. Commit units.** Invariant: `idle_units` = committed units with
`unit_used == 0`. Holds through `commit_run`'s first loop (each newly
committed unit is unused), its early return on a refusal, the retry (already
committed units are skipped), the second loop, `give_run` (idle or
decommitted) and `decommit_idle_units`. `unit_used` is at most 16. Only a
unit with `used == 0` is decommitted. Word ranges: unit u's words start at
table + u * 8,192, which is `head * 512` for its 16 heads; rounding outward
to 4, 16 or 64 KiB pages stays inside the table, and re-committing a shared
page keeps its contents on both hosts. Words are indexed by the head slice
only, and the head's unit is always in the run that `commit_run` committed;
word ranges are never decommitted. Everything read before any unit commit
(`slice_head`, `PageMeta`, run tables, header) is in slices 0-20.

**5. Addresses.** Every `(size, alignment)` branch returns an aligned block
of at least the size: classes by DESIGN.md 5.2 (rechecked at 64 KiB:
65,536; 131,072; 196,608; 327,680); singletons start on a slice, or on a
multiple of `alignment_slices` within a 1 GiB-aligned region; mappings on
1 GiB. No rounding wraps below `largest_request`. `release` decoding: a
singleton's magic 0 gives index 0 and refuses every offset but 0; a class
page refuses interior addresses by the multiply-back and the tail by
`index >= capacity`. Huge records: `reserved_bytes` is written before the
`block` store and read after the winning CAS; cells are cleared before the
unmap, so a later mapping at the same address cannot have its cells
cleared; a record is pushed free only after that.

**6. Start-up and threads.** `ensure_started` is double-checked under the
lock; a failed table reservation leaves it pending for a retry. Lock order
is orphan then structure everywhere; no function called with
`structure.lock` held takes either lock (`free_page`, `list_abandoned`,
`acquire_heap`, `free_heap_slot`, `trim_heap`'s tail and `allocate_huge`
each take it once, and `adopt` leaves its scope before `collect`,
`free_page` and `abandon`). `orphan_lock` is never taken twice: nothing
inside `allocate_in` or `claim_into` calls `release`. The POSIX key state
machine is right. `thread_ending` twice or on a heapless thread returns at
the owner test (Windows) or cannot happen (POSIX); see L-04 for macOS.

**7. Tests.** Hand-checked and consistent with the code: 100 bytes is class
112, `block + 8` and `block + 16` are refused by the multiply-back; the
tail address 585 * 112 = 65,520 is index 585 = capacity, refused; 600,000
bytes is a 10-slice singleton and `alone + 65,536` has offset 65,536
against index 0, refused; 40,000,000 is a mapping; the alignment loop runs
1, 4, ..., 1,048,576 and every case is a class, a singleton or a mapping
that meets it; 2,000 + 1,000 = 3,000; the strides are coprime to the
counts; the ring has no wait, no double release (each slot has one writer
and one taker through `exchange`) and counts only allocator failures; no
data race in the tests. `stx_minmallocpp_tests.cpp`: the case count is
13 * 524,288 = 6,815,744; the loops cover their domains. I found no test
that would hang or fail for a reason other than an allocator defect.

**8. Bounds.** Constant or request-bounded everywhere except: `refill_owned`
(L-03); the compare-exchange and spin waits the design admits; trim and
thread exit; `decommit_idle_units` (L-13).

**9. Layout.** A page's remote words are 512 bytes from the next page's, in
a separate table from the free words: no sharing with neighbours or with
the owner's bitmap. `Heap` is line-aligned. The directory is one load.

## Defects I am confident of, most serious first

1. **L-01** Pages claimed by a heapless releaser are lost to the orphan heap
   (`heap.cpp:496-500`, `400-419`).
2. **L-02** Fully released pages are kept in heap queues without bound
   (`heap.cpp:418`, `329`).

Proved but lesser: L-03 (unbounded refill loop under a rare interleaving),
L-06 (formal data race), L-07 to L-09 (cost). L-04 and L-05 need a run on
their hosts.
