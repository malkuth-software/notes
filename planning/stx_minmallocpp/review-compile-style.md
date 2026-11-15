# stx_minmallocpp: compile and house-style review

Commit f8cf9c6 on `claude/stx-minmallocpp`. Read only; no compiler, CMake or
tool was run, so every verdict below is by reading. Paths are relative to the
repository root; line numbers are the commit's. Marks: ERROR (will not compile
or link), WARNING (compiles with a diagnostic under `-Wall -Wextra -Wpedantic
-Wconversion -Wshadow`), STYLE, COMMENT (a false or stale statement).

The working tree moved during the review: `CMakeLists.txt` now has an
uncommitted edit (the direct test gains `-fno-exceptions`, a
`STXLIB_STX_MINMALLOCPP_CHECKS` definition and a `stxlib_stx_minmallocpp_surface`
test) and `tools/check_stx_minmallocpp_surface.py` is new and untracked.
Neither is reviewed here. The sources were unchanged when last checked.

Result in one paragraph: one probable hard error (Clang with libc++, which is
every CI configuration, macOS, FreeBSD and MSYS2 CLANG64), no other compile or
link error found, no warning found under the flags, a clean pass on the
mechanical house rules (no `auto`, no `->`, no lambda, no structured binding,
no trailing return, every `return` a name or literal), and a list of false
comments and smaller style deviations.

---

## Part 1. As the compiler

### ERROR

**E1. `src/state/stx_minmallocpp/region.cpp:13` (declared `region.hpp:57`).
`constinit std::atomic<u32> directory[directory_cells]{};` Probable; computed,
not observed.**

- What the compiler says (Clang with libc++): `error: variable does not have a
  constant initializer`, with the note `constexpr evaluation hit maximum step
  limit; possible infinite loop?`.
- Why. C++20 makes `std::atomic<T>`'s default constructor non-trivial, so
  Clang's constant evaluator runs it for every element (it copies one result
  only for a trivial constructor). It charges one step per constructor body
  and allows 1,048,576 steps per evaluation (`-fconstexpr-steps`). libc++'s
  chain for `atomic<unsigned>()` is five bodies: `atomic()`,
  `__atomic_base<T, true>()`, `__atomic_base<T, false>()` (user-provided in
  C++20), `__cxx_atomic_impl(T)`, `__cxx_atomic_base_impl(T)`. 262,144 x 5 =
  1,310,720 steps. Without `constinit` Clang would fall back silently to a
  run-time loop; with it, that is an error.
- Where it does not fail: libstdc++ has two bodies (524,288 steps); GCC
  evaluates one element and repeats it.
- Reach. `region.cpp` is compiled into `stxlib_stx_minmallocpp_direct_tests`
  unconditionally (CMakeLists.txt:677-687), so this breaks every
  configuration, not only `STXLIB_ALLOCATOR=stx_minmallocpp`. CI builds Linux
  with `-stdlib=libc++` (`.github/workflows/ci.yml:88-117`).
- The other static tables are fine: `structure` costs about 21,000 steps; the
  heaps and `empty_page` construct no atomics in bulk.
- Fix, preferred (source only): plain integer cells read and written through
  `std::atomic_ref`, which the tree already uses (`atomic_rules.cpp:34-37`).
  `region.hpp:57` becomes `extern constinit u32 directory[directory_cells];`
  with two inline accessors (load acquire, store release) and a
  `static_assert` on `std::atomic_ref<u32>::is_always_lock_free` (also needed
  by `tools/check_std_rules.py`, rule `atomic-lock-free`: `atomic_ref<u32>` is
  asserted nowhere today). `region.cpp:13` becomes `constinit u32
  directory[directory_cells]{};`, which is not evaluated per element. Call
  sites: `region.cpp:222`, `:328`, `:345`, `allocator.cpp:57`.
- Fix, alternative (Clang only): `set_source_files_properties(
  src/state/stx_minmallocpp/region.cpp PROPERTIES COMPILE_OPTIONS
  "-fconstexpr-steps=4194304")`, guarded by the compiler id (GCC rejects the
  option). A source property reaches both targets that compile the file.
- Do not fix by dropping `constinit`: a run-time initialiser would zero cells
  that an earlier static constructor's allocation had set.

No other ERROR found. What was checked and holds, per the request:

- **Identifiers, declaration order, definitions.** Every function is declared
  before use (`ensure_started`, `integrity_stop` through `heap.hpp:110`,
  `page.hpp:255`). Every out-of-line definition matches its declaration. No
  anonymous-namespace function is unused or referenced from another
  translation unit.
- **Includes.** `<atomic>` and `<bit>` reach every user through
  `layout.hpp`/`page.hpp`; `<new>` is in `heap.cpp:34` for the placement new
  at `:364`; `<cstdlib>` is in both host files. One gap, not an error today:
  S1.
- **Name lookup.** `thread_ending(...)` from `os::(anonymous)` finds
  `stx_minmallocpp::thread_ending`. `stx_minmallocpp::allocate` from
  `stxlib::state` resolves through `stxlib`.
  `&stxlib::stx_minmallocpp::os::thread_callback`
  (minmallocpp_os_windows.cpp:105) is found by qualified lookup through the
  unnamed namespace's implicit using-directive, in the same translation unit.
  The tests' using-declarations and the using-directive in
  `stx_minmallocpp_tests.cpp:27` introduce no ambiguity.
- **`constinit`, `constexpr`, `inline`.** `inline constinit` `empty_word` and
  `empty_page` (page.hpp:286-287) are constant-initialised with trivial
  destructors. `constinit Heap unbound_heap{}`/`ended_heap{}` (heap.cpp:38-39):
  the default member initialisers take addresses of inline variables, which
  are constant. `extern constinit thread_local Heap* current_heap`
  (heap.hpp:74) with its definition (heap.cpp:40) is valid on GCC and Clang.
  `std::bit_width`, `countr_zero`, `popcount`, `has_single_bit` are called on
  unsigned types and their `int` results are cast explicitly.
- **Static asserts, by hand.**
  - `class_bytes`: 0 -> 16; 7 -> 128; 8 -> 5 << 5 = 160; 55 -> 8 << 16 =
    524,288. `class_of`: 1 -> 0; 16 -> 0; 17 -> 1; 128 -> 7; 129 -> 8 (last =
    128, octave 7, quarter 0); 161 -> 9; 256 -> 11; 257 -> 12. In general
    class 8 + 4j + q has size (5 + q) << (5 + j); its last byte gives octave
    7 + j and quarter q for every q, so the round trip holds.
  - Capacities: class 0: 65,536 / 16 = 4,096 (64 words); class 31 (8,192): 8;
    class 32 (10,240, 8 slices): 51; class 43 (65,536): 8; class 44 (81,920,
    64 slices): 51; class 55: 8. All within 8..4,096; `class_table_holds()`
    is true.
  - `sizeof(PageMeta)`: 4+4+8+8+4+4+8+2+1+1+4+8+8 = 64.
  - page.hpp:168-174: 16,384 x 4 = 65,536; 16,384 x 64 = 16 slices = 21 - 5;
    16,384 x 64 x 8 = 128 slices = 149 - 21 = 277 - 149; 277 < 288; 288 % 16
    = 0.
  - region.hpp:92: 1 << 14 = 16,384. region.hpp:123: floors of the lists of
    1, 8, 64 are 1, 8, 64. `sizeof(Heap)` = 2,752 = 43 x 64, and 1,024 heaps
    are exactly 43 slices.
- **Aggregates and designated initialisers.** Every struct initialised with
  braces is an aggregate (default member initialisers, `alignas` and atomic
  members do not change that). Every designated list is in declaration order
  and complete, except `Heap{.owner = owner_orphan}` (heap.cpp:44), whose
  other members have default member initialisers, so neither GCC nor Clang
  gives `-Wmissing-field-initializers`.
- **`[[nodiscard]]`.** No result is discarded; atomic read-modify-writes whose
  result is unused are cast to `void`.
- **Const-correctness.** `place_of(const PageMeta&)` only converts the
  address to an integer. `allocate_singleton` binds `make_page`'s result to
  `const PageMeta&` and only calls `place_of` on it (heap.cpp:484-485).
  `release_batch(const Batch&, ...)` copies `void*` elements out of the const
  vector. No `PageMeta&` parameter receives a const object.
- **Integer types.** No narrowing or sign-changing implicit conversion found.
  `usize`/`uptr` against `u64` on LP64 are distinct types of one width and
  signedness, which neither `-Wconversion` nor Clang's `-Wsign-conversion`
  reports; on LLP64 they are one type. Promoted `u8` operands (region.cpp:61,
  :79) are known non-negative. Under `STXLIB_INTEGER_CHECKS` every
  subtraction is guarded (`word - 1` after `word != 0`, `cell - 2` after
  `cell >= 2`); no intended wrap.
- **`-Wshadow`.** No local or parameter has the name of a namespace-scope
  variable visible to it. `index`, `round` and `page_bytes` as locals shadow
  functions only, which neither compiler reports.
- **Placement new** (heap.cpp:364): valid; slot addresses are multiples of 64.
- **`std::thread` arguments** (direct tests :234, :252, :280, :341):
  `std::cref`/`std::ref` match the reference parameters; counts are passed as
  `usize` values; `rounds` is a `constexpr` local bound to a forwarding
  reference, which is allowed.
- **ODR and the header-only test.** `stx_minmallocpp_tests.cpp` odr-uses only
  constexpr functions and `class_table`; `collect`, `LockScope` and the table
  accessors are inline and unused, so no reference to `integrity_stop`,
  `os::yield`, `directory` or `structure` is emitted. It links alone. The
  direct test defines every symbol it references and does not link
  `stxlib_state`, so nothing is defined twice.
- **Windows file.** `thread_callback`'s type is exactly
  `PIMAGE_TLS_CALLBACK`'s pointee (the top-level `const` on `reason` does not
  enter the type). `_tls_used` is mingw-w64's (`tlssup.c`). `.CRT$XLY` sorts
  between the runtime's `XLA` and `XLZ`; the section is not COMDAT, so the
  linker keeps it; mingw's own `.CRT$XL*` variables are non-const too.
  `module` as a parameter name is legal. `WIN32_LEAN_AND_MEAN` keeps every
  name used.
- **POSIX file.** `pthread_key_t exit_key{}` is valid for every host's type.
  The destructor is `void(void*)`. `<sched.h>` is included. `MAP_ANON` is
  visible on glibc and musl (the drivers define `_GNU_SOURCE` for C++ even
  with `CMAKE_CXX_EXTENSIONS OFF`), on macOS and on FreeBSD;
  `pages_posix.cpp:50` relies on the same.

### WARNING

None found under the flags on any target. Two things that would turn into
diagnostics if the surroundings change:

- `src/hosted/windows/minmallocpp_os_windows.cpp:34`: `#define
  WIN32_LEAN_AND_MEAN` is unguarded; a command-line definition would give
  `-Wmacro-redefined`. Listed as S6.
- `proofs/esbmc/stx_minmallocpp.cpp` is not built by CMake. It includes
  `region.hpp` and so `<atomic>`; the existing harnesses include `<bit>` but
  none includes `<atomic>`. Whether the pinned ESBMC accepts it is
  unverified.

### CMake

Correct as written:

- The option block now precedes `add_library(stxlib_state ...)`;
  `stxlib_sanitized` is set earlier (:77-81); the mimalloc block still follows
  the target. Source lists are complete for the library and the direct test.
- `Threads::Threads` (:28), `stxlib_test_warnings` (:629) and
  `stxlib_frame_pointers` (:468) are defined before use.
- The new executables do not link `stxlib::boundary`, so they set what it
  would have given them (include directories, `cxx_std_20`). The rest is
  directory-level and reaches them: the floating-point options, the MinGW
  printf definition, the libc++ shuffle definition, the integer-check flags
  and, with `STXLIB_EXCEPTIONS=OFF`, `-fno-exceptions`. Windows needs
  kernel32 only.
- `stxlib_check_float_flags` passes (both targets inherit `-ffp-contract=off`
  from :137). `stxlib_check_exception_flags` passes in both modes (ON: only
  libraries are required; OFF: the directory option supplies the flag and
  neither test throws). `stxlib_no_exception_symbols` scans `stxlib_state`
  only, built with `-fno-exceptions`.
- `tools/check_std_rules.py` over `src`: `pthread.h` is under `src/hosted/`;
  `std::atomic<u32>`, `<u64>` and `<uptr>` are asserted lock-free in the tree
  (`page.hpp:67`, `atomic_rules.cpp:31`); no other rule matches.

To change:

- **C1 (STYLE).** CMakeLists.txt:677-692. The direct test compiles the
  allocator's sources with the test's options: exceptions on (unless
  `STXLIB_EXCEPTIONS=OFF`) and default visibility, so it is not the code as
  shipped. The uncommitted edit adds `-fno-exceptions` to the whole target,
  which covers the first half. Cleaner: an OBJECT library of the five sources
  with `${stxlib_warnings} -fno-exceptions` and hidden visibility, linked into
  the test and added to `stxlib_check_exception_flags` (:1170) and the object
  scan (:1088).
- **C2 (note).** The new tests are unconditional, so any compile failure in
  the allocator stops every configuration (see E1). That is the intent
  ("in every configuration"); it makes E1 urgent.
- **C3 (note).** `.tags_checked = true` (state_calls.cpp:37) switches on
  `death_tests.cpp`'s `foreign_free` and `foreign_delete` cases in every build
  type with this backend. They then expect the host's `free` to end the
  process when handed an address inside an mmap region of ours. macOS and
  glibc very likely do; the UCRT's behaviour is not established. Run the
  death tests with `-DSTXLIB_ALLOCATOR=stx_minmallocpp` on each host before
  relying on the claim in `memory.hpp:46-50`.

---

## Part 2. House style

### Conforming (checked over every new file)

No `auto`, no `->` (pointers are `(*p).m` throughout), no lambda, no
structured binding, no trailing return, no ranges pipeline, no defaulted
comparison, no recursion. Every `return` returns a named value, a literal, an
enumerator or a reference to a named object, stricter than the existing code
(`pages_posix.cpp:56` returns a factory call). Single-line `if (...) return
x;` matches `src/state/allocator.cpp`. Locals are initialised and `const`
where not written. Locks are held by a scope object. Counters that issue
slots check exhaustion first (`heap.cpp:357`, `region.cpp:208`, `:314`).

### STYLE

- **S1. `tests/stx_minmallocpp_direct_tests.cpp:234, :252, :280, :341`.**
  `std::ref`/`std::cref` without `<functional>`. It compiles only through
  transitive includes (libstdc++'s `<thread>`; libc++'s `<thread>` in C++20
  mode). `tests/trampoline_tests.cpp:11` includes it for the same use. Fix:
  add `#include <functional>`.
- **S2. `tests/stx_minmallocpp_direct_tests.cpp:90, :93, :291, :294`.**
  Ordering (`std::sort`, `std::binary_search` with `<`) and subtracting
  pointers into different allocations: the order is unspecified and the
  subtraction is undefined by the letter; house style section 1 counts
  undefined behaviour in tests as a defect. Fix: keep the addresses as
  `std::uintptr_t` (a `std::vector<std::uintptr_t>`), sort and subtract the
  integers.
- **S3. `heap.hpp:76` and `allocator.hpp:38`.** `Released` and `Release` are
  the same two-state enum under two names; `allocator.cpp:83` converts one to
  the other and `state_calls.cpp:28` converts again to `ReleaseOutcome`. Fix:
  one enum (declare `Release` in `heap.hpp` or a small shared header, have
  `release_remote` return it, delete `Released` and the conversion).
- **S4. `heap.cpp:140`.** `make_page` returns the page and lacks
  `[[nodiscard]]` (section 11: mark consequential results). Same for the test
  helpers `aligned_to` (direct tests :39) and `next_list`
  (`stx_minmallocpp_tests.cpp:72`).
- **S5. `heap.cpp:249-250`.** `PageMeta* candidate` beside `bool claimed`: a
  flag beside the value it qualifies (section 2). Fix: a named helper under
  the lock that returns the claimed page or null, with the "list is empty"
  case told apart by the count already read at :248, or a two-state result.
  Same shape, smaller: `Batch::allocated` beside `Batch::blocks` (direct
  tests :196) repeats what a null entry already says.
- **S6. `src/hosted/windows/minmallocpp_os_windows.cpp:34`.** Existing Windows
  files guard the macro and define `NOMINMAX` (`pages_windows.cpp:16-22`).
  Fix: the same five lines.
- **S7. `heap.cpp:48`, `minmallocpp_os_posix.cpp:46-49`,
  `minmallocpp_os_windows.cpp:41`.** `inline constexpr` inside an unnamed
  namespace; existing code and `state_calls.cpp:19` write `constexpr`.
- **S8. `region.hpp:65-74`.** `RegionHeader`'s fields have no initialisers
  while every other record here initialises each field (section 3). Add
  `{}`/`{0}`, or say in the comment why not.
- **S9. `heap.cpp:279-283` and `:466-470`.** "Declare a `RunPlace`, assign it
  inside a lock scope", twice. Fix: one helper that takes the lock and
  returns `const RunPlace` (section 6).
- **S10. `heap.cpp:393`, `:497`.** The orphan lock is held across calls that
  take the structure lock; the order (orphan, then structure; never the
  reverse) is true but stated nowhere (section 5: state the lock order). One
  line at `orphan_lock` (:45).
- **S11. Contracts.** No comment on `link_first`, `link_last`, `unlink`
  (heap.cpp:52-87; `unlink` requires the page to be in that queue),
  `allocate_in` (:338), `free_heap_slot` (:370, takes the lock itself),
  `floor_to_page`, `ceiling_to_page`, `unit_committed` (region.cpp:135-168).
  `unlist`'s lock requirement is only in the section title (:89).
- **S12. `region.hpp:141`.** `std::atomic<uptr>` is used but `page.hpp:67`
  asserts only `u32` and `u64` lock-free; the tree-wide assert is in
  `atomic_rules.cpp`, which `stxlib_state` does not compile. Add
  `std::atomic<uptr>::is_always_lock_free` to the assert in `page.hpp`.
- **S13. `region.cpp:58, :72, :76`.** One statement holds two calls, an index
  and a guarded write. Section 9 asks for one recognisable operation; a named
  `set_run_previous(name, value)`/`set_run_next` pair would say it.
- **S14. Bare `u32` for four different things** (section 3): owner identity
  and page state (`page.hpp:99-117`; `allocator.cpp:80-81` compares both
  forms side by side), directory cell values (`region.hpp:51-53`) and run
  names (`region.hpp:90`). At least owner and state deserve wrapped types.
- **S15. Preconditions are stated, never asserted** (section 2):
  `layout.hpp:101, :114, :129`, `region.hpp:99`, `take_run`.
  `src/state/allocator.cpp` asserts nothing either, so this follows the
  existing module, but the rule is unmet.

For the owner, not to settle locally (the appendix's rule for disagreements):

- **S16. `heap.hpp:23-26`.** A heap slot's owner identity is reused by a later
  thread. House style section 3: "An identity is never reused." The comment
  argues why it is sound here; the rule has no such exception.
- **S17. `HugeRecord::next_free` (`region.hpp:144`), `Heap::next_free`
  (`heap.hpp:67`), `PageMeta::next`/`previous`/`list_class`
  (`page.hpp:143-147`).** Fields that belong to an inactive phase, or serve
  two phases (section 2: "do not declare them"). Usual in an allocator's
  64-byte metadata; needs a stated exception.
- **S18. `heap.cpp:207`, `:305`, `minmallocpp_os_posix.cpp:59`,
  `page.hpp:83`.** `for (;;)` retry loops and the spin lock have no bound of
  their own; they end when other threads stop interfering. `heap.hpp:33-36`
  and `region.hpp:12` promise bounded slow paths. Either state the bound per
  loop or narrow the promise to "bounded when uncontended".

### COMMENT (false, stale or overstated)

- **K1. `page.hpp:73-74`.** "Holders make only constant-time edits and at
  most one host call." False for the structure lock: `take_run` under it can
  reserve a region (`os::reserve` is up to 3 host calls on POSIX, up to 24 on
  Windows) and commits per unit; `free_page` holds it over decommits;
  `trim_heap` holds it over `decommit_idle_units` (every unit of every
  region). False for the orphan lock, which is held across a whole
  `allocate_in` (heap.cpp:393-394) and `claim_into` (:497-498). Fix: state
  the real bounds, by reference to `region.hpp`.
- **K2. `region.hpp:8` and `:195-196`.** "at most one host call per commit
  unit touched", "one host commit per uncommitted unit". `commit_unit`
  (region.cpp:158-160) makes three `os::commit` calls per unit: free words,
  remote words, data. Fix: "three".
- **K3. `region.cpp:206`.** "Two host calls": two `os::` calls; `os::reserve`
  is itself several. **`region.hpp:22-23`**: "the length itself" is the length
  minus 2^first.
- **K4. `layout.hpp:13`.** "(region.hpp gives the table)". The slice table is
  in `page.hpp:6-17`.
- **K5. `layout.hpp:24-25`.** "the worst internal waste is 25%". True above
  about 48 bytes and measured against the request (129 -> 160). Below that
  the 16-byte step wastes more: 1 -> 16, 17 -> 32 (47% of the block).
- **K6. `os.hpp:11-14`.** The host calls are listed as mmap, mprotect, munmap,
  sched_yield (VirtualAlloc, VirtualFree, SwitchToThread). The interface
  also reaches `sysconf`, `abort`, `pthread_key_create`, `pthread_setspecific`
  (`GetSystemInfo`, `abort`); the POSIX file's header (:23-26) says two of
  those are unconfirmed for cancellation, which this comment's "None of these
  calls" does not carry. `abort` raises SIGABRT, so a client handler can run:
  "call back" is not excluded for `stop`. The file headers
  (`minmallocpp_os_posix.cpp:2-4`, `minmallocpp_os_windows.cpp:2-4` "kernel32
  only") omit `abort` too.
- **K7. `os.hpp:57-58, :71-72`.** "call thread_ending(context) ... with the
  context that thread armed". On Windows the callback passes null for every
  thread (`minmallocpp_os_windows.cpp:46`); `allocator.cpp:107-109` says so,
  the interface comment does not.
- **K8. `page.hpp:23-24`.** "have the size and representation of the integer
  (checked below)". Only the size and lock-freedom are asserted (:65-68);
  representation is the assumption, as `proofs/REPORT.md` words it.
- **K9. `page.hpp:19-20`.** "Zero is the empty value of every table."
  `PageMeta::list_class`'s empty value is `not_listed` (0xff), not 0.
  Harmless (`make_page` sets it before the page is published and nothing
  reads it earlier), but the sentence is not true as written.
- **K10. `allocator.cpp:9-10` and `heap.hpp:83-84`.** "One thread_local read;
  ... no call." `stxlib_state` is a shared, position-independent library by
  default, where an `extern thread_local` is reached through
  `__tls_get_addr` (ELF) or the TLV thunk (macOS): a call. mimalloc's target
  gets `-ftls-model=initial-exec` for this (CMakeLists.txt:322); this one
  does not. The fast path is also a count-trailing-zeros and a load and store
  of `page.live`, beyond what is listed.
- **K11. `tests/stx_minmallocpp_direct_tests.cpp:7`.** "every size class".
  `round_trips` uses 25 sizes and `pages_fill_and_drain` five; many classes
  (48, 80, 96, 224, 320, ...) are never allocated. Fix: loop over
  `class_table` (the header is already included), or reword.
- **K12. `tests/stx_minmallocpp_direct_tests.cpp:228-229`.** "(its pages come
  back through the remote words)". Only the last, current page does. The 19
  full pages were abandoned when they filled; the releasing thread has no
  heap, so its first release into each claims it for the orphan heap
  (`heap.cpp:496-499`), where it stays. The second batch is served by one
  collected page and fresh pages.
- **K13. `include/stxlib/memory.hpp:16-17, :23-24, :30-34`.** The header's
  prose still describes two backends and `src/state/allocator.cpp`; only the
  enum comment (:46-49) mentions the third.

Checked and true: the size-class arithmetic in `layout.hpp:17-33`; the slice
numbers in `page.hpp:8-17` against the constants; "288 = 18 units"; "1 to
16,096 slices"; "512 slices"; "1 TiB of regions"; the `block_index` bound;
the protocol table in `heap.cpp:6-16` against the code; the tests' "65,536 =
585 * 112 + 16", "blocks of this class are 112 bytes apart", the coprime
strides, "more blocks than one page holds" for each of the five sizes, and
`cases > 6000000` (13 alignments x 524,288 = 6,815,744).

---

## Outside the brief, one line each

- `PROVENANCE.md` has no entry for stx_minmallocpp; the code is described as a
  conversion of mimalloc v3 (MIT). Whether a notice is owed is the owner's
  call.
- A thread that only releases parks every abandoned page it touches in the
  orphan heap, which is collected only when an orphan-served thread allocates
  that class; `trim` skips it (`allocator.cpp:102`). Memory is retained, not
  lost.

## Must fix

1. E1: `region.cpp:13`, the `constinit` array of 262,144 atomics (Clang with
   libc++; every configuration, through the direct test). Confirm on the
   first M4 build.
2. K1, K2: the lock and host-call bounds in `page.hpp:73-74` and
   `region.hpp:8, :195` are false against `region.cpp`.
3. K10: "no call" on the allocate fast path is false in the shared build.
4. K4, K6, K11, K12: wrong file reference, incomplete host-call list, two
   test comments that claim more than the tests do.
5. S1, S2: `<functional>`; pointer ordering and subtraction in the tests.
6. S3, S4: the duplicate `Release`/`Released` enum; `[[nodiscard]]` on
   `make_page`.
7. S16, S17, S18 need the owner's word, not a local fix.
