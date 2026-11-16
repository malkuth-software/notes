# stx_minmallocpp: design

Seat workspace `stx_minmallocpp/`, branch `claude/stx-minmallocpp` on stxlib
main `a02ad8d`. 2026-11-15. Written on Neo; nothing here has been built or
run.

The owner's order: convert mimalloc to native house-style C++, with the same
performance, less to be uncertain about, condensed where that makes sense,
fewer copies and steps, "faster, more secure, nearly formally verified".

This note states what is kept from mimalloc v3, what is reformulated and why,
the structure, every invariant the code relies on, and what must be proved
or measured before any claim is made. Status words as in the audit:
**argued** (reasoned here, not run), **proved**, **measured**. Today
everything is argued.

## 1. What it is

A general allocator for STXlib's own blocks, inside `stxlib_state`, behind
the existing three calls (`src/state/state.hpp`, `AllocatorCalls`):
allocate(size, alignment), release(address), and the ownership decision that
release makes. It is not a drop-in `malloc`: no realloc, no heaps API, no
override, no statistics printing, no options, no environment, no output.
That is where most of mimalloc's 27,000 lines go; what remains is the
allocation design itself.

## 2. Kept from mimalloc v3

- **Thread heaps.** Each thread allocates from pages it owns, with no lock
  and no atomic read-modify-write on the fast path.
- **Size-class pages.** A page holds blocks of one size. Pages are 64 KiB
  (blocks to 8 KiB), 512 KiB (to 64 KiB) or 4 MiB (to 512 KiB), so a page
  holds at least 8 blocks; larger blocks get a page each.
- **Free-list sharding**, mimalloc's central idea: what the owner allocates
  from, what the owner frees, and what other threads free are kept apart, so
  the owner never contends with remote frees.
- **v3's ownership rule.** A page is owned only while its owner's heap will
  visit it. A full page is abandoned; whoever next frees into an abandoned
  page claims it. Thread exit is "abandon every page". There is no
  delayed-free protocol and no per-heap list of full pages.
- **Arenas.** Address space is reserved in 1 GiB regions, cut into 64 KiB
  slices, committed on demand.
- **An address map** that answers "is this ours, and which page" without
  touching the address.

## 3. Reformulated (house style section 8: break the paradigm, restore exactness)

| mimalloc v3 | stx_minmallocpp | Why |
|---|---|---|
| Free blocks form linked lists threaded through the blocks themselves; three lists per page | Free blocks are bits in three bitmaps kept outside the pages (`free`, `remote`, plus a one-word `summary`) | Freed memory is never read or written by the allocator, so a use-after-free or overflow in a client cannot corrupt allocator state. "Is this block live" is one bit, which makes double release and release of a non-block exact and free, in every build |
| Page header, free lists and arena bitmaps interleaved with client data (unless `MI_SECURE`) | All metadata at the start of its region, behind a guard slice | The same; and an address inside metadata is never a block |
| Aligned allocation over-allocates and returns an interior pointer; free "unaligns" | Aligned allocation is ordinary allocation of the size rounded up to the alignment (section 5.2, with the proof) | No interior pointers exist. Release requires an exact block start |
| Two-level page map, entered per page, with the registration faults the audit found (S1, A2, A3) | A flat directory of 1 GiB cells (one load), then arithmetic into the region's own tables | Every address of every page resolves, by construction; nothing to register per page beyond one word per slice |
| New pages thread a free list through their memory (touching it), extended in steps | A new page writes its bitmap words; the page memory is not touched until the client writes it | Less work, no "extend" logic, lazy commit by the host |
| Options read from the environment; output; statistics; clocks for purge delays | None. Policies are constants; purging is count-based | Deterministic; no foreign input; nothing to audit there |
| `sleep(0)`, `open`/`read` of /proc and /sys, `prctl`, `getrandom` | `mmap`, `mprotect`, `munmap`, `sched_yield` (VirtualAlloc, VirtualFree, SwitchToThread on Windows) | No cancellation point on any path; the whole host surface is five calls |
| C++ new-handler path, `throw` | Absent | "Allocators must not unwind" holds because nothing can |
| Process init by constructor priority and TLS callbacks; process-done destructor | Constant-initialised state, first-use initialisation under a lock; nothing at process exit | "Termination frees nothing" |
| Huge blocks registered in the page map up to 4 MiB | Blocks over 32 MiB get their own mapping with a directory entry per GiB | Every address resolves; the memory returns to the host at release |

## 4. Structure

```
src/state/stx_minmallocpp/
  layout.hpp        constants, size classes, the checked arithmetic
  os.hpp            the host interface (5 calls + page size + thread-exit hook)
  page.hpp          PageMeta, the three bitmaps, owner-side and remote-side operations
  region.hpp/.cpp   directory, regions, slice runs, commit units, huge mappings
  heap.hpp/.cpp     thread heaps, the slow paths (refill, abandon, claim, adopt)
  allocator.hpp/.cpp  allocate, release, trim, thread_exit; the fast paths
  state_calls.cpp   stxlib_state's AllocatorCalls for this backend
src/hosted/posix/minmallocpp_os_posix.cpp
src/hosted/windows/minmallocpp_os_windows.cpp
```

### 4.1 Address space

- **Directory:** `2^18` cells, one per GiB of a 48-bit address space, static,
  zero-initialised. A cell is 0 (not ours), 1 (a standard region occupying
  exactly this GiB) or `2 + k` (huge mapping record `k`). An address at or
  above `2^48` is not ours. Every region and every huge mapping is aligned to
  1 GiB and reserves whole GiBs, so no cell is shared.
- **Standard region** (1 GiB = 16,384 slices of 64 KiB):

  | Slices | Content |
  |---|---|
  | 0 | region header: slice bitmap, per-unit use counts, commit bitmap |
  | 1 | `slice_head[16384]`: for each slice, 1 + how far back its page's head is; 0 = not a page |
  | 2-4 | free-run tables: length, next, previous (section 4.6) |
  | 5-20 | `PageMeta[16384]`, 64 bytes each |
  | 21-148 | `free` bitmaps, 64 words per slice |
  | 149-276 | `remote` bitmaps, 64 words per slice |
  | 277-287 | never committed (guard between metadata and data) |
  | 288-16383 | data: 16,096 slices, 1,006 MiB |

  Metadata is 1.76% of the region's address space. Slices 0-20 are committed
  when the region is made (1.3 MiB); the bitmap ranges are committed with
  the data unit they describe. Fresh pages from the host are zero, and zero
  means "not a page", "no owner" and "no run" in every table, so a new
  region needs no initialising pass.
- **Commit units** of 1 MiB (16 slices): a unit is committed when its first
  slice is allocated and decommitted when its last is freed and more than 8
  units of the region are already idle. Decommit replaces the pages with a
  fresh inaccessible mapping (POSIX: `mmap` with `MAP_FIXED`; Windows:
  `MEM_DECOMMIT`), which releases memory and commit charge on every host and
  guarantees zeros on recommit. 1 MiB bounds the mapping count at 1,024 per
  GiB.
- **Huge mappings** (blocks over 32 MiB): their own reservation, whole GiBs,
  one block at its start, a record in a static table, unmapped at release.

### 4.2 Pages

`PageMeta` (64 bytes): `state` (atomic: owner identity and a count, section
4.3), slices, block size, the divide constant, capacity, `live`, `summary`,
class, list links.

Three bitmaps per page, at most 64 words each (4,096 blocks of 16 bytes in
64 KiB):
- `free[w]`: bit set = block free, known to the owner. Written only by the
  owner (relaxed atomics, so a remote reader is not a data race).
- `remote[w]`: bit set = block released by a non-owner, not yet merged.
  Set with an atomic OR by anyone; taken with an atomic exchange by the
  owner.
- `summary`: bit `w` clear implies `free[w] == 0`. Owner only.

**Block states.** live: both bits clear. free: `free` bit set. In transit:
`remote` bit set. `free & remote != 0` never holds; finding it is an
integrity failure (a block released twice across threads).

### 4.3 Ownership protocol

One atomic word per page: `state = owner | (count << 48)`.

- **owner:** 0 "no page" (what zeroed metadata holds, never claimable),
  1 "abandoned", 2 the orphan heap, 3 a thread freeing a fully released
  page, 4 and up thread heaps. Identities are issued once and never reused.
- **count**, a hint:
  - on an owned page, a base value minus the releases other threads have
    announced since the owner last collected, so "mine, nothing pending" is
    one value and one comparison;
  - on an abandoned page, the blocks not yet released: its live count when
    abandoned, minus the releases announced since.

The steps:

- **Owner releases a block:** if the state is not exactly "mine, nothing
  pending", collect first; then set the `free` bit (refuse if set), the
  `summary` bit, `live - 1`.
- **Non-owner releases a block:** refuse if the `free` bit is set; atomic
  OR into `remote` (refuse if the bit was set); then announce: if an owner
  already has releases pending, nothing more; otherwise subtract one from
  the count. If the page was abandoned:
  - the count reached 0: claim it as "freeing", collect, free it;
  - else, if the releasing thread's heap is allocating that class and holds
    less than 4 MiB of pages of it: claim the page and keep it, so the
    thread's later releases into it are fast;
  - else, if the page was full before this release: put it on its class's
    abandoned list (section 4.6).
- **Collect** (owner only): store "mine, nothing pending", then exchange
  each non-zero `remote` word with 0 and merge it into `free`.
- **Abandon** (owner only): collect if anything is pending; if `live == 0`,
  free the page instead; otherwise compare-exchange `state` from exactly
  "mine, nothing pending" to "abandoned, `live` blocks". If that fails,
  something became pending: repeat. After success, if the page has free
  blocks, list it.
- **Claim:** compare-exchange `state` from "abandoned" (any count) to
  "mine, nothing pending", then collect unconditionally.

**The count is never trusted.** It can be off: a release can announce
after its bit was already merged, or announce to a page that was freed and
made again in between. Whoever acts on the count first claims the page and
collects, and decides from the bits. A page claimed as "freeing" that turns
out to have a live block is abandoned again with the true count.

**Why no remote release is lost** (argued; to be checked over every
interleaving, section 7). A remote release sets its bit, then announces.
Either the page has an owner, who cannot abandon while anything is pending
and so collects first, and a collect sets "nothing pending" before it reads
the words, so it reads the bit; or the page is abandoned, the bit waits in
`remote`, and whoever next claims the page (an adopter, a keeper, or the
thread whose release brings the count to 0) collects it. A release that
skips the announce because an owner already has releases pending is covered
by that owner's next collect, which comes before any abandon.

**What a heap can hold without visiting it** is bounded: at most 4 MiB of
claimed pages per class, and each new claim first checks the heap's oldest page of
that class and frees it if it has been fully released. A thread that only
releases owns nothing and takes no lock, except once per page to list it
and once to free it. (These rules answer the first review's two defects:
pages parked with the orphan heap, and fully released pages piling up in
queues.)

### 4.4 Heaps

A heap is a fixed record: per size class, the current page's word pointer
(the fast path's whole state) and a queue of owned pages. Heaps live in
their own table and are never unmapped; a slot is used again by a later
thread, with a new owner identity. One trivially destructible
`thread_local` pointer names the calling thread's heap. On POSIX hosts the
exit hook's key value is the truth and that pointer a cache of it, because
a host may free a thread's `thread_local` storage before the hook runs
(suspected of macOS; to be confirmed on the M4).

Threads without a heap (the table is full, or the thread's exit hook has
run) allocate from one **orphan heap** under a lock. Nothing is
re-initialised and nothing leaks (the audit's A4/C2). Their releases never
touch the orphan heap.

### 4.5 Paths

- **Allocate, fast:** class from size (arithmetic); load the class's current
  word; if zero go slow; store the word without its lowest bit; `live + 1`;
  return `word_base + bit * block_size`. One branch, no call, no lock, no
  atomic read-modify-write.
- **Release, fast (owner):** directory cell; `slice_head`; index by the
  class's divide constant with an exactness check; test and set the `free`
  bit; `summary`; `live - 1`.
- **Refill (slow):** next non-zero word by `summary`; else collect; else
  abandon the full page and take the next owned page; else adopt an
  abandoned page of the class; else a fresh page; else a new region; else
  null.
- **Thread exit:** abandon every page of the heap, return the heap slot.

### 4.6 Bounded slow paths (TLSF)

The owner's requirement: no slow path may have an unpredictable cost. Every
path below has a stated bound that does not depend on the heap's history,
only on constants or on the size of the request itself. The method for
slice runs is TLSF (two-level segregated fit; Masmano, Ripoll, Crespo and
Real, ECRTS 2004): free runs are filed by length under a two-level bitmap,
so finding a fit and coalescing on free are a fixed number of steps.

| Path | Mechanism | Bound |
|---|---|---|
| Next free block in the current page | `summary` word, then one `free` word | 64 steps at most, typically 1 |
| Collect remote releases | every `remote` word of the page | 64 words |
| A full page leaves the heap | unlink, one compare-exchange (retried only when another thread released into the page in between) | constant per retry |
| A release into an abandoned page | two atomic operations; once per page a list insert under the lock; at the last block a claim, a collect and a page free | constant, plus the page free |
| Next owned page of the class | head of the class queue | constant |
| Adopt an abandoned page | pop from the class's abandoned list, under the structure lock; at most 4 pops per attempt | constant |
| A fresh page | TLSF: one run of slices from a process-wide two-level index of free runs (14 first-level classes by `log2` of the length, 4 second-level each); split in constant time | constant, plus one host commit per 1 MiB unit touched |
| Free a page | TLSF: coalesce with the free runs before and after through boundary tags in the region's run tables | constant, plus at most one host decommit |
| Aligned page (alignment above 64 KiB) | TLSF fit for `count + alignment - 1` slices, the head and tail returned | constant |
| A new region | one host reservation, one host commit of 1.3 MiB; no initialising pass | two host calls |
| Blocks over 32 MiB | one host reservation and commit; one directory cell per GiB | proportional to the request |
| Thread exit | abandon each owned page | proportional to the pages the thread owns, 64 words each |
| Any lock | a spin lock held only across the constant-time edits above and at most one host call | the holder's bound |

TLSF's fit rule rounds the wanted length up to the next second-level
boundary, so any run in the list found is long enough and no list is
searched. The price is its known internal bound on fragmentation; pages are
1, 8 or 64 slices, which are exact list boundaries, so class pages lose
nothing to the rounding.

The abandoned lists replace mimalloc's per-arena bitmaps (a scan). An
abandoned page is in no heap queue, so its queue links carry the list. A
`listed` flag, written only under the structure lock, keeps membership
exact: a page is listed at most once, and freeing a page unlists it under
the same lock that frees its slices.

What is not bounded by a constant, and is said so: the host's own calls;
the wait for a spin lock under contention (bounded by the holder); and the
compare-exchange retries, each of which happens only because another thread
completed a step on the same page in between (lock-free, not wait-free).
"Bounded" above therefore means: bounded when no other thread is working on
the same page or holding the lock.

Open, from the first review, for measurement or a later wave:
- TLSF's fit rule never reuses a hole of exactly 9, 11, 13 ... slices for a
  request of that length (its known rounding); pages are 1, 8 and 64, so
  only pages of one block see it.
- An allocate/release pair of one block over 64 KiB makes and frees a
  4 MiB page each time (two lock rounds).
- Windows: a thread stopped by process exit while holding a lock would
  block a later release during process detach.
- The allocate path writes the page's `live` count, a third cache line; a
  per-class count flushed at each word change would remove it.

## 5. Arithmetic, with the obligations

### 5.1 Size classes

56 classes: `16 * (i + 1)` for `i < 8` (16 to 128), then for `k` from 7 to
18 the four sizes `2^(k-2) * {5, 6, 7, 8}` (160 to 524,288). Worst internal
waste is 25% just above a power of two, as in mimalloc.

Obligations (exhaustive over 1 to 524,288, 56 classes; a test, and
`static_assert`s for the table):
- `class_bytes(class_of(n)) >= n`, and no smaller class holds `n`;
- `class_bytes` is strictly increasing and a multiple of 16.

### 5.2 Alignment needs no second mechanism

Claim: for a power of two `A` with `16 <= A <= 65,536` and any `n >= 1`
with `r = round_up(n, A) <= 524,288`, `class_bytes(class_of(r))` is a
multiple of `A`.

Proof. If `r <= 128`, classes are the multiples of 16 and `r` is one, so the
class size is `r`. Otherwise let `2^k < r <= 2^(k+1)` and `s = 2^(k-2)`;
the class size is `r` rounded up to a multiple of `s`. If `A <= s`, `A`
divides `s` and so the class size. If `A > s`, then `A` is `2s`, `4s` or
`8s` (it cannot exceed `2^(k+1) >= r >= A`), and `r`, a multiple of `A`
above `4s` and at most `8s`, is `6s` or `8s`: a class size itself. ∎

A page's first block is at its first slice's start (metadata is elsewhere),
which is a multiple of 65,536, and block `i` is at `i * class_bytes`. So
every block of that class is `A`-aligned. Alignments above 64 KiB (to
1 GiB) get a page of their own whose first slice is chosen aligned.

Obligation: an exhaustive test over every `(n, A)` in range, beside the
proof.

### 5.3 Block index without division

`index = (offset * magic) >> 42` with `magic = ceil(2^42 / block_bytes)`,
for `offset < 2^22` and `16 <= block_bytes <= 2^19`. Exact because the
error `offset * (magic - 2^42/block_bytes) < 2^22 <= 2^42 / block_bytes`.
The product is below `2^61`. Release then requires
`index * block_bytes == offset`, which refuses every address that is not a
block start. Obligation: exhaustive test per class over every offset in its
page, beside the bound.

## 6. What the performance notes ask for, applied

The principles applied here come from GUI.Forms' private performance focus
studies; the table that maps each principle to this design is kept in the
private projects repository (reference/stx_minmallocpp-design-performance-principles.md).

"same performance" is a target to measure against mimalloc v3.6.1 on the
M4, per path, and the negative results are kept.

### 6.1 First measurements (M4, macOS arm64, 2026-11-15)

`tests/memory_bench.cpp`, through `stxlib::memory`, nanoseconds per call
(an allocate or a release), best of 7, runs back to back on a loaded
machine (load 3.5 to 4.5). "mimalloc" is `main`'s build (v3.6.1, no
checking of releases); "secure" is the same with `MI_SECURE=4`, its own
checking, which is the like-for-like reference because stx_minmallocpp
checks every release.

| Workload | host malloc | mimalloc | mimalloc secure | stx_minmallocpp |
|---|---|---|---|---|
| pair, 16 to 256 bytes | 4.6 to 6.1 | 3.0 to 3.3 | 4.1 | 4.2 to 4.3 |
| pair, 1 KiB | 10.0 | 3.7 | 7.9 | 4.3 |
| pair, 8 KiB | 9.6 | 6.4 | 8.4 | 4.3 |
| pair, 64 KiB | 33.5 | 7.1 | 9.4 | 4.3 |
| pair, 1 MiB | 35 | 165 | 175 | 16 |
| pair, 100 bytes aligned to 64 | 7.1 | 4.5 | 5.8 | 4.3 |
| batch, 10,000 x 16 | 5.7 | 2.9 | 5.3 | 4.2 |
| batch, 10,000 x 64 | 6.4 | 3.4 | 10.6 | 4.3 |
| batch, 10,000 x 256 | 6.8 | 4.0 | 9.1 | 4.4 |
| batch, 2,000 x 4 KiB | 12.1 | 17.5 | 22.4 | 5.3 |
| churn, 4,096 live blocks | 18.7 | 5.3 | 6.4 | 4.8 |
| churn, 100,000 live blocks | 45 | 12.5 | 16.9 | 15.0 |
| hand-off between two threads | 6.9 | 3.7 to 4.8 | 6.0 | 3.3 |

Read plainly:
- It is flat: about 4.3 ns from 16 bytes to 64 KiB.
- It is never slower than the host's allocator (0.13 to 0.95 of its time),
  so it is well inside the "no more than twice the platform" ceiling.
- Against unchecked mimalloc it loses about 1.3 ns per call on small
  blocks and 20% on the large churn, and wins from 8 KiB up, on the 4 KiB
  batch, at 1 MiB and across threads.
- Against mimalloc with checking on, it is level on the smallest pairs and
  ahead everywhere else.

One negative result, kept: the first run had the keep rule at 8 pages per
class. The 100,000-block churn then cost 18.2 ns (most pages stayed
abandoned, so almost every allocation claimed and abandoned a page). At
4 MiB per class it is 15.0.

Where the small-block gap is, from the compiled code: `allocate` and
`release` each make one call to the host's thread-local access routine
(mimalloc reads a reserved thread slot inline on macOS), and `release`
does the validation mimalloc's default build skips (directory cell,
`slice_head`, two multiplies, the bit test). Candidates for the next wave,
each to be measured: the thread-local access per host (section 8, item 1);
keeping the page's live count out of the allocate path; a wider look at
the churn case's cache lines.

## 7. Verification plan

Nothing below is done. In the order of value:

1. **Exhaustive arithmetic tests** (5.1 to 5.3): complete over their
   domains, so they are proofs by enumeration once run.
2. **A sequential reference model.** A page as a set of live indices; every
   operation on the bitmaps checked against it, exhaustively for small
   capacities (ESBMC harness `proofs/esbmc/stx_minmallocpp.cpp`).
3. **The ownership protocol**, model-checked: 2 to 3 threads, one page,
   every interleaving of release, collect, abandon and claim; properties:
   no released bit is lost, never two owners, `free & remote == 0` unless a
   client released twice.
4. **Tests on every host**: round trips, alignment grid, refusals (foreign
   address, interior address, double release, metadata address), cross-thread
   release, thread exit and adoption, exhaustion as null.
5. **Measurement** against the mimalloc backend: single-thread allocate and
   release pairs per class, batch patterns, cross-thread producer/consumer,
   page churn, peak and steady memory.

## 8. Open items and choices

1. **Thread-local access.** One `thread_local` pointer is read per call. In
   a shared library the default access is a function call. `initial-exec`
   is fastest but blocks `dlopen` on musl; TLS descriptors
   (`-mtls-dialect=gnu2`) are the candidate. A build setting, to be measured
   by the integrator.
2. **The thread-exit hook** is the allocator's own for now (a pthread key
   destructor; a TLS callback on Windows). It should become one call from
   stxlib_state's hook once sb3's thread records land.
3. **Memory return** inside a partly used 1 MiB unit is not done (the unit
   stays committed). A discard per slice can be added if measurement asks.
4. **Hosts with addresses above 2^48** (5-level paging when a program asks
   for it): such a reservation is refused and reported as exhaustion.
5. **`fork`** in a multithreaded process is not supported (a lock may be
   held in the child). STXlib starts children with `posix_spawn`.
6. **No randomisation** of placement: the state module draws no entropy.
7. **Tags.** With this backend every build refuses a release that is not a
   live block start, without the 16-byte header; `tags_checked()` is true.

## 9. The audit's findings, carried into the design

Every finding of `smi/dev/mimalloc-audit.md` (sections 2 and 7), and what
this allocator does about it. "By construction" means the mechanism the
defect lived in does not exist here; each such row is still an obligation
for the tests of section 7.

| Finding | In stx_minmallocpp |
|---|---|
| S1, A2: page map misses parts of a page | By construction: every slice of every page has its `slice_head`; huge mappings have a cell per GiB |
| A1: zero-size tagged block one past the end | By construction: no header; size 0 is a block of the smallest class; release takes exact block starts only |
| A3/B5: page-map commit count race | By construction: the directory is static; `slice_head` is committed with the region |
| A4/C2, F-0004-2: allocation after thread exit re-initialises and leaks | The orphan heap (4.4): no re-initialisation on any host |
| F-0004-1 (upstream 6a7e04143): blocks freed by done threads held back | By construction: a release needs no heap; a freed page goes back to the region at once |
| F-0004-3: writable "unavailable" heap | By construction: the empty sentinel is never written (the fast path stores only after a non-zero word) |
| A5, D4: failure side effects (errno, output, forced collection, Windows retry wait) | None: a failed allocation returns null and touches nothing else |
| A6: `PTRDIFF_MAX - alignment` wraps | Checked additions in `layout.hpp`; the limit is tested before any arithmetic |
| A7 (upstream d2e37470d): plain page-map entries read during writes | `slice_head` and directory cells are atomics, written with release, read with acquire |
| A8: load order of map pointer and count | By construction: no pointer and no count |
| A9: intended wrap-around | None intended; the integer-check build applies to this code as to the rest of STXlib |
| A11: null-derived pointer arithmetic | By construction: addresses are integers until the last step |
| B1: lost purges | By construction: decommit is decided under the lock at the moment a unit goes idle; no schedule to lose |
| B2, B6: unusable arenas and tails | TLSF returns every remainder to the index; blocks over 32 MiB never enter a region |
| B3: non-random placement hint | No hints; placement is the host's |
| B4: FreeBSD overcommit read inverted | Not read: commit is explicit on every host, so strict accounting is honoured without asking |
| B7: transparent huge pages by default | Not requested, not disabled; no `prctl` |
| B8: exhaustion not reported at the call | Reported at the call wherever the host refuses a commit (Windows, strict Linux and FreeBSD); elsewhere the host decides, as for any program |
| B9, C4, D1, D3, D5, D13: the environment | Not read |
| B10, B11: `prctl` per mapping; /proc and /sys reads | Absent |
| B13: unneeded Windows libraries | Needs kernel32 only |
| B14: host failures dropped | Each host call's failure is the caller's named null |
| C1: initial-exec TLS blocks `dlopen` | One pointer; the access model is a build choice (section 8, item 1) |
| C3: exit crash with statistics | No exit work |
| C5: re-initialisation after process done | No process-done; the allocator works until the process ends |
| C6: `dlclose` leaks address space | Still true (regions are never unmapped): `stxlib_state` is never unloaded |
| C7: `fork` | Unsupported, stated (section 8, item 5) |
| C8: wrapping counters, reused identities | Heap identities are slot numbers that own nothing between lives; no counter issues identities |
| C9: page-map failure made fatal upstream | No such path; every failure is null |
| C10: Windows TLS slot fallback | One `thread_local`; no slots |
| D6: detected corruption continues silently | A detected double release ends the process: immediately as `refused`, or at merge through the integrity stop |
| D7: host entropy drawn at load | None drawn |
| D8, D9-D12: loader search, formatting, statistics | Absent |
| E0: unwinding | Nothing throws; nothing calls back |
| E1, E3, E4: cancellation points | None called: `mmap`, `mprotect`, `munmap`, `sched_yield` are in neither POSIX list |
| E2, E5: state broken across a foreign call | Each host call is made with the structure lock held and the tables whole; the call cannot unwind or be cancelled |

Two findings are not about the allocator and go up to the coordinator: the
musl build setting (C11) and the corruption report hook for the mimalloc
backend (D6, in sb3's `allocator.cpp`).

