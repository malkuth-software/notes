# MIR on STXlib: what MIR's foundation needs and what STXlib already provides

Date: 2026-12-24. Research agent, read-only. Not committed. Nothing was compiled, built or run.

**Owner's rulings this study serves** (2026-12-24):
- "we have our own json reader in sxtlib, and if you dont dogfood stxlib then there's no point doing MIR, since MIR is supposed to build on top of STX/libc++".
- "if you want to rewrite or demand certain behaviors of our JSON reader like having an option for it to not allow recursion then that's alright. But I expect everything- everything to use STX's allocator, transcendentals, and to make good use of the available algorithms in it."

On Windows, per the owner: "use that exact system … C". That is STXlib's own-runtime target (§6.4).

**Trees read:**

| Tree | Path | HEAD |
|---|---|---|
| STXlib | `~/Developer/work/windows-stx/stxlib` | `1fdfc66d5d3b01d01729a2bd6c0aa619499af6b7` (2026-12-22) |
| stx | `~/Developer/work/windows-stx/stx` | `d90ba7fc161f68712e399af7c434c7774f38d15b` (2026-12-22); pins STXlib `f04c79d` in `stxlib.lock` |
| stx_auxlib | `~/Developer/stx_auxlib` | `b6e330a7…`. STXlib's ported predecessor; every module is superseded by STXlib's port ("Ported from stx_auxlib … at b6e330a" heads most STXlib headers) |
| stx_btree | — | not a separate checkout. Its code is in STXlib at `src/algorithms/stx_btree/` |

**The needs** were taken as a list, not as a design, from:
- `notes/planning/briefs/core.md` (with every amendment), `order.md`, `base.md` (§2–3), `front.md` (§2.3), `boot.md`;
- `planning/MIR.md` §3.

The rejected foundation is `trees/core/mir/core/` on `mir/core` (`b978733`), plus the seat branches `seat/core-1` (cli), `seat/core-3` (number: +5,002 lines) and `seat/core-4` (test).

**Citations.** `S:` = STXlib, `x:` = stx; paths and lines at the heads above.

---

## 0. The constraint that governs everything else

**MIR's dialect must widen to STXlib's language surface.** The rejected dialect (core.md §2 and its amendments) forbids:
- standard and OS headers;
- user-provided constructors and destructors;
- concepts, requires-clauses, variadic templates and partial specialization;
- `thread_local`;
- dynamic initialization.

STXlib's **public headers** themselves use:
- user-provided special members (`Unique`, `Shared`, `Vector`, `File`, `Thread`);
- constrained special members (`S:include/stxlib/optional.hpp:126-156`);
- concepts (`numeric_text.hpp:242`, `random.hpp:118`, `unique_callback.hpp:145-162`);
- `consteval` literal constructors (`text_view.hpp:81`, `error.hpp:111`, `path.hpp:112`);
- variadic packs and folds (`detail/construct.hpp:48`, `callback.hpp:25`);
- `[[clang::trivial_abi]]` (`shared.hpp:171`, `:348`);
- the type-trait intrinsics (`__is_same`, `__is_nothrow_constructible`, …).

STXlib's **sources** include libc++ 23 headers and, on the Linux and macOS hosts, the OS headers (§5). A MIR that dogfoods STXlib is therefore C++20 as STXlib writes it, under the house style plus STXlib's appendix. The rules of §4 replace core.md §2.

Kept from core.md as *MIR's own* rules, since they do not conflict with STXlib:
- no exceptions in MIR's own code;
- no RTTI in MIR's own code;
- no recursion over data;
- failures as data;
- determinism;
- no host floating point in target arithmetic.

---

## 1. Need by need: the STXlib facility that serves it

Hosts covered (the same everywhere unless a row says otherwise):
- Linux x86-64 and AArch64 (glibc and musl);
- Windows x86-64 and AArch64 on the own-runtime `*-windows-msvc` target;
- macOS AArch64.

The CI evidence is `S:.github/workflows/ci.yml:22` (linux-aarch64 at `:557-570`), `windows-arm64.yml`, and stx's `macos-15` legs (`S:docs/building.md:31-37`). macOS x86-64 has no CI leg in either tree, so it is untested; this is inference.

### 1.1 Allocation

| Need (core.md 3.3) | STXlib | Fitness |
|---|---|---|
| One allocator for all of MIR | `memory::allocate` / `allocate_at_least` / `release` (`S:include/stxlib/memory.hpp:112-157`), backed by stx_minmallocpp in `stxlib_state` (`S:src/state/stx_minmallocpp/allocator.hpp`) or the host C library. Selected **at build time** by `STXLIB_ALLOCATOR` (`S:CMakeLists.txt:515-520`); `backend()` reports it (`memory.hpp:96`). Exhaustion is a null return / `out_of_memory`; nothing throws, unwinds or calls a new-handler (`S:docs/modules/memory.md`, "The allocator") | **Fit.** This is the owner's "everything uses STX's allocator" |
| std containers inside MIR | `StdAllocator<T>` (`S:include/stxlib/std_allocator.hpp:45`): the container's storage comes from STXlib's allocator in any link; exhaustion fails fast | **Fit** for any std container MIR keeps. The membrane rule requires it: any internal std container on `std::allocator` is a defect (owner 2026-12-15, memory `our-allocator-inside-the-membrane`) |
| Reserved range committed on demand (`Range`) | **Absent publicly.** The allocator's own `os::reserve/commit/decommit` are private (`S:src/state/stx_minmallocpp/os.hpp:13-60`). `PageBlock::map(bytes)` maps whole zeroed pages, sealable read-only (`S:include/stxlib/pages.hpp:34-41`), with no reserve-then-commit | **Shortfall:** no public reservation with commit and decommit on demand |
| `Arena` (bump with marks), `PagePool`, `BlockPool` | **Absent.** The only arena is ManagedThread's private one (`S:src/core/managed_arena.cpp:1-7`). LogSegments (`S:src/algorithms/stx_hash/log_segments.hpp:1-16`, a never-moving segmented array) and the B-tree's pooled pages (`S:src/algorithms/stx_btree/pooled_page_allocator.hpp`) are private | **Shortfall:** no general arena, page pool or fixed-block pool |
| Fixed-region builds (bounded memory) | `STXLIB_MINMALLOCPP_FIXED_REGION` with `fixed_region.hpp` (`S:CMakeLists.txt:540-570`) | Fit; optional for MIR |

### 1.2 Containers, growth, views and handles

| Need (core.md 3.4) | STXlib | Fitness |
|---|---|---|
| `Span`, `Bytes` | `View<T>` / `MutableView<T>`: pointer plus count, read-only by default, `first`/`last`/`slice` checked by `STXLIB_REQUIRE` (`S:include/stxlib/view.hpp:1-110`) | Fit. Bounds are checked by requirement rather than refused as a result |
| `Buffer<T>` (fixed) | `Buffer<Element>`: owned, zero-filled, trivially copyable elements (`buffer.hpp:1-16`); `InlineVector<T, N>`: inline, `push` refuses when full (`inline_vector.hpp:1-20`) | Fit |
| `Vector<T>` that never moves, minting `Id<Tag>` | `Vector<Element>` (`vector.hpp`): growth doubles from 4 (`detail/growth.hpp`) and **relocates elements** (`vector.hpp:22-25`). Every allocating call returns `OperationStatus`. `Identity<Tag>` / `IdentityIssuer<Tag>` give typed 64-bit identities that refuse at exhaustion (`identity.hpp:1-15`) | **Partial.** Vector moves on growth; a never-moving growable array exists only privately (LogSegments) |
| `Table<K,V>` (insertion order), `Interner` | `HashIndex` (u64 keys) and `HashTextIndex` (UTF-8 keys, copied in) map key → dense slot, with a bounded worst case (`hash_map.hpp:1-47`). "Slots are dense: the index gives an erased key's slot to a later key" (`:21-22`). So iteration by slot is insertion order **only without erasure**. `HashTextIndex` is an interner | Fit for interning and lookup. Insertion-order iteration after erasure needs a side order array (MIR's layer) |
| `SortedMap` | `OrderedIndex` / `OrderedTextIndex` (B-tree; `ordered_map.hpp`); `FrozenMap` / `FrozenTextMap` (built once, optimal BST, `lower_bound`; `frozen_map.hpp:1-20`, `:102`) | Fit |
| `Bits` (bit set) | **Absent** | Shortfall (small) |
| `WorkStack` with bound | `InlineVector<T, N>` (refuses when full), or `Vector` with a stated cap checked by the caller | Fit |
| `SpscQueue` / `MpscQueue` | `detail::BatchQueue<Node>`: a lock-free MPSC Treiber batch queue, intrusive, GenMC-checked (`S:include/stxlib/detail/batch_queue.hpp:1-12`; `proofs/genmc/stxlib_batch_queue.c`). `Channel` (bounded, select, close; `channels.hpp:311`) | Fit for MPSC. No SPSC ring; Channel covers bounded handoff |
| Priority heap with sequence tie-break (Order) | `PriorityQueue` / `stable_heap_push` / `stable_heap_pop`: an insertion sequence breaks ties, so removal order is a function of the operations alone (`heap.hpp:1-30`, `:221-275`) | Fit. **No re-key** (Order's `raise_priority`): shortfall, or done in MIR by lazy re-insertion |

### 1.3 Text and UTF-8

The relevant pieces:
- `TextView`, with a consteval-validated literal (`text_view.hpp`);
- `Utf8String` (`text.hpp:74`) and `validate_utf8` (`text.hpp:28-31`; Unicode table 3-7, `detail/utf8.hpp`);
- `transcode.hpp` (UTF-8/16/32/WTF-8);
- `ascii.hpp`, and `search.hpp` (two-way search, linear worst case, no allocation; `search.hpp:1-30`);
- `case_folding.hpp`;
- `Path` (WTF-8, normalized; `path.hpp:1-20`).

**Fit** for all of core.md 3.5 except literal-specific parsing (digit separators, base prefixes), which belongs in MIR.Front's lexer, not a foundation.

### 1.4 Number text, and whether conversion is correctly rounded

`S:include/stxlib/numeric_text.hpp`, documented in `S:docs/modules/numeric-text.md`:
- integers in bases 2, 8, 10 and 16, with no prefix and no separators;
- `double` and `float` printing (shortest, fixed, scientific, general) and parsing.

Rounding:
- Results are `std::to_chars`/`from_chars`'s, correctly rounded (`numeric_text.hpp:19-26`).
- For macOS before 26 an own reader rounds exactly, using a big-integer comparison (`S:src/algorithms/numeric_text_real.hpp:1-31`).
- **Subnormals parse and print as zero of their sign** (numeric-text.md, "Subnormals").
- No hexadecimal floats.
- Only binary32 and binary64, through the host's types.
- JSON numbers: `number()` is the correctly rounded double, and integers are exact (`json.hpp:22-27`), via a private `BigInteger` (`S:src/algorithms/json/number.cpp:220-400`).

**Fit** for MIR's own text: diagnostics, manifests, JSON. **Unfit** for compiler literal conversion, which needs subnormals exact, hex floats, five formats and every rounding mode (§2 `number`).

### 1.5 Hashing, every kind present

| Function | Header | Width | Speed class | Use |
|---|---|---|---|---|
| BLAKE2s-256, keyed or unkeyed | `S:include/stxlib/hash.hpp:1-60` | 256 | cryptographic, portable scalar | precedence chain |
| SHA-256 | `hash.hpp:62-90` | 256 | portable scalar, no vector or hardware path | MCP skill digests |
| CRC-32C | `crc32c.hpp:1-10` | 32 | SSE4.2 / ARMv8 CRC instructions, run-time selected, slicing-by-8 fallback | damage detection (font pack) |
| `mix64` (SplitMix64 finalizer), `hash_bytes` | private: `S:src/algorithms/stx_hash/linear_table.hpp:95-99`, `text_order.hpp:30-44` | 64 | very fast | hash maps |
| FNV-1a | private: `syntax/grammar.hpp:50` | 32 | fast | syntax tables |
| CRC-32 (IEEE), Adler-32 | `x:stx_zlib/include/stx_zlib/checksum.hpp` | 32 | fast | zlib, PNG |
| SkChecksum | `x:stx_skia/skia/src/core/SkChecksum.h` | 32 | fast | Skia |

There is **no fast content hash**: no multi-lane SHA-256, no BLAKE3. The selfhash study (`studies/mir-selfhash.md`, accepted) chose SHA-256 with a multi-buffer kernel; STXlib's SHA-256 is the scalar half of that. **Shortfall:** the multi-lane kernel. A public 64-bit table hash is also missing; `mix64` is private.

### 1.6 JSON and XML readers

**JSON**: `S:include/stxlib/json_tape.hpp`, `json.hpp`; stx's `stx_json` wraps the same core.
- One flat state machine. "Nothing recurses" (`json_tape.hpp:17`).
- An explicit stack of at most `JsonLimits::depth` frames (default 64, ceiling 1,024; `:106-123`).
- `prepare()` sizes the node block from the input size alone.
- `JsonTapeReader` allocates nothing and reads into caller blocks. `JsonDocument::read` allocates its two blocks through STXlib's allocator (`json.hpp:15-20`).
- Limits, each with its own error: input bytes (4 MiB), depth, values (2^20), members (2^20), string bytes, number bytes (`:106-119`).
- Strict:
  - UTF-8 only, BOM refused;
  - lone surrogates refused;
  - control bytes refused;
  - **duplicate names refused** by default (`JsonDuplicates::refuse`, with bounded-work detection; `:42-50`, `:125-147`).
- **No notion of unknown keys.** There is no schema; refusing unknown keys is the consumer's query (`member(object, name)`, `json.hpp:147`).
- The writer is non-recursive, depth ≤ 128 (`json.hpp:254-302`).

**Fit as it stands.** The owner's offered option, "not allow recursion", already exists as `JsonLimits::depth` (set it to 1 or 2 for flat configuration). A manifest reader that refuses unknown keys can be written over `JsonDocument` in MIR, or requested as a schema-check helper (§3).

**XML**: `S:include/stxlib/xml.hpp:1-60`.
- A bounded reader, strict or lenient.
- No external entities, no namespaces.
- Every expansion counted against limits.
- A fixed-memory mode (`XML.md`).

Fit, though not needed if MIR configures in JSON.

### 1.7 Files

| Need (core.md 3.2, base.md 2) | STXlib (`S:include/stxlib/files.hpp`) | Fitness |
|---|---|---|
| open modes read, create-new, append, read-write | `FileMode::read`, `create_new`, `replace` (truncates), `append` (`:156-161`) | **Shortfall:** no "open existing for read and write without truncation" (needed for base.md's location directory and in-place updates) |
| positioned I/O | `read_at`, `write_all_at`; position unchanged on every host (`:218-243`); `set_size` (`:266`) | Fit |
| durable sync | `File::sync(Durability::{none, ordered, durable})`: F_FULLFSYNC, fsync or FlushFileBuffers (`:100-124`, `:211-215`) | Fit for files |
| atomic replace | `write_file(path, content, Durability)`: temp, flush, rename, with the directory flushed under `durable` (`:340-369`); `rename(from, to)` (`:466-470`) | **Partial:** `rename` has no durability or directory flush, so "seal by write, flush, rename, flush directory" for a segment written through a `File` cannot be made durable |
| file identity and times | `FileIdentity {volume, file}` (`:139-153`); `FileInformation {kind, size, modified}` (`:133-137`); `File::information()` (`:244-249`) | **Partial:** no change time (ctime). modified is a `WallTime` in ns |
| directory listing in byte order | `list_directory(path, limit)` → `DirectoryListing` sorted by bytes, with kind per entry (`:504-544`) | Fit |
| locking between processes | `FileLock::acquire(path, timeout)`: exclusive whole-file lock, polling every 10 ms; a zero timeout tries once (`:300-337`) | Fit for base.md's lease and presence files. No shared lock. Polling is acceptable there |
| mapping | **Absent** | **Shortfall:** read-only map and shared writable map with flush, needed by base.md 2.1–2.2 and 3.2 |
| real path, links | `absolute`, `resolve`, `read_link`, `create_link` (`:604-626`) | Fit |

### 1.8 Threads, pool, channels, queues, waiting, atomics

| Need | STXlib | Fitness |
|---|---|---|
| threads | `Thread::start(entry, context, stack_bytes)`; fixed 4 MiB default with a guard page on every host (`threads.hpp:699-713`, D11) | Fit |
| processor count | `processor_count` (`threads.hpp:119-122`) | Fit |
| parking or waiting primitive | `AtomicWord::wait/wait_until/notify_*`: futex on Linux, `__ulock` on macOS, WaitOnAddress on Windows (`atomic_word.hpp:1-45`, `:159-163`); `WakeChannel` (`wake.hpp`); `Mutex`, `ConditionVariable`, `OnceFlag` with capability marks (`threads.hpp:205`, `:564`, `:609`) | **Fit, and better than core.md's Parker and parking lot.** The wait is keyed by address in the kernel, so no Parker table is needed |
| atomics | `std::atomic` / `std::atomic_ref` in sources; `__atomic` builtins in headers. Model checks: GenMC on pool wake, batch queue, context wake, io cancel, io lanes, managed thread and the allocator (`S:proofs/genmc/*.c`), ESBMC (`proofs/esbmc/`) | Fit |
| worker group | `Thread`; `AtomicPool` fork-join batches (`thread_pool.hpp`); `TaskGroup` with channels (`channels.hpp:512`) | Fit |
| I/O loop | `io::Loop` and `LoopThread`: epoll, kqueue, poll or IOCP (`io.hpp:1-30`) | Fit; MIR needs it only for children's pipes |
| **switching between task stacks** (core.md 3.9a; order.md) | **Absent** (searched: no fiber, ucontext or stack switch). STXlib's stack-bounds anchor, stack walker and trace engine assume one stack per thread (`S:src/hosted/posix/trace_posix.cpp:35`, `stack_bounds_posix.cpp:55` name "a fiber" as where the walk finds nothing) | **Shortfall,** and one that must live in STXlib (§3) |

### 1.9 Child processes

`Child::start(ChildRequest)`, `wait(timeout)`, `kill`, and `read_output(limit[, context])`, on every host (`S:include/stxlib/children.hpp:91-180`). There is no shell, PATH search only for bare names, close-on-exec, default signals, and reaping.

**Shortfalls for MIR:**
- the child's **environment** is inherited, and cannot be given complete;
- there is no **working directory** field;
- **standard input is the null device** (`:31`), so bytes cannot be fed in;
- standard output and error are **merged into one pipe** (`:31-33`, `ChildStreams::capture`);
- `kill` ends the child, not a process tree.

### 1.10 Time

`IntervalTime`, `ElapsedTime` (monotonic) and `WallTime` (Unix ns) (`clocks.hpp`); `calendar.hpp`; `local_time.hpp` with tzdata compiled in. **Fit.**

### 1.11 SIMD level selection

`simd::Level {scalar, vector128, avx2_fma}`, fixed at the first `selected_level()`, overridable with `STX_SIMD_LEVEL` (`S:include/stxlib/simd.hpp:11-17`, `:19-41`, `:93-96`). Policy, quoted: "There is no AVX without AVX2, no SSE4 tier and no AVX-512 tier (owner, 2026-11-01)".

**Fit for selection.**

**Kernels.** STXlib's kernels use target intrinsics behind `#pragma clang attribute push(target(...))` (e.g. `S:src/algorithms/math/variant.hpp:38`), not the generic vector extension. No public byte-classification kernel exists: the JSON string scanner's is private (`S:src/algorithms/json/scan.hpp`, emmintrin and arm_neon). **Shortfall** for front.md 2.3's bit planes.

### 1.12 Mathematics

**Transcendentals.** `S:include/stxlib/math.hpp` provides:

| Group | Functions |
|---|---|
| trigonometric | sincos, sin, cos, tan, atan, atan2, asin, acos |
| exponential and logarithmic | exp, exp2, expm1, log, log2, log10, log1p, pow |
| other | hypot, cbrt |
| hyperbolic | sinh, cosh, tanh, asinh, acosh, atanh |
| half-turn | sincospi |

Each comes in float and double.

**The contract** (`math.hpp:8-35`):
- "Results are the same bits on every architecture and compiler";
- compiled with STXlib's own `-ffp-contract=off`;
- subnormals in and out are zero of their sign;
- accuracy is stated per function against double-double references;
- `sin` and `cos` of a float are proved correctly rounded on 2^-27 ≤ |x| ≤ 2^32.

**Fit** for any arithmetic MIR does in `double` for its own purposes: cost models, statistics. The owner requires these to be STXlib's.

**"Reference arithmetic"** is GUI.Forms' build switch `GUI_FORMS_REFERENCE_ARITHMETIC`:
- ON compiles every first-party target with `-ffp-contract=off` and defines the macro, so raster and value paths "fuse no multiply-add and every CPU gives the same bytes";
- OFF (deployment) lets the compiler contract (`gui_forms/CMakeLists.txt:149-158`, `:3912-3925`);
- STXlib itself is always uncontracted (`S:CMakeLists.txt:309`, and the refusal check `:3855-3890`).

**What does not exist** (searched):
- no software IEEE arithmetic in any format;
- no x87 80-bit format;
- no binary16 or binary128;
- no public wide-integer or `FixedInt` type.

Two private exact big-integer helpers exist (`json/number.cpp:231`, `numeric_text_real.hpp`), plus private exact float primitives: two_sum, Dekker, Shewchuk expansions (`S:src/core/float_exact.hpp:1-40`).

### 1.13 Sorting, searching, other algorithms

| Kind | Facilities |
|---|---|
| Search | `search.hpp`: two-way, ASCII case-insensitive |
| Maps and heaps | `heap.hpp`; the ordered, hash and frozen maps above |
| Random | `random.hpp`: ChaCha12 and xoshiro256++, frozen outputs; useful for MIR's test generators in place of core.md's xoshiro256** |
| Other | `precedence.hpp`, `calendar.hpp`, `rounding.hpp`, `case_folding.hpp`, `row_height_index.hpp`, `fft.hpp`, `conv.hpp`, `voting.hpp`, `syntax.hpp`, `markdown.hpp` |

**Sorting:** none of STXlib's own. STXlib uses `std::sort` under the rule "sort only with a total order", enforced in test builds by `_LIBCPP_DEBUG_RANDOMIZE_UNSPECIFIED_STABILITY` (`S:tools/check_std_rules.py:44-48`; `CMakeLists.txt:341-357`).

### 1.14 Compression

`x:stx_zlib` (`include/stx_zlib/{deflate,inflate,checksum}.hpp`): bounded streaming DEFLATE/zlib with explicit input, output and work limits, levels 0–9. There is also stx_fontpack's rANS coder (`x:stx_fontpack/src/codec_decode.cpp:142-170`, private). No zstd. Fit if MIR compresses segments; not required by the briefs.

### 1.15 Logging, tracing, diagnostics, MCP

**Failure and reporting:**
- `ErrorRecord` and `ErrorKind` (17 kinds; `error.hpp:36-52`);
- `fail_fast` (`fail_fast.hpp`), which is core.md's `trap` with a record;
- `require.hpp`;
- `stack_trace.hpp`, `debugger_anchor.hpp`, `console.hpp`.

**Tracing:** `tracing.hpp` and `tracing_marks.hpp` need the `-fstx-trace` compiler pass, which MIR must itself implement before it can trace MIR.

**MCP:** `mcp.hpp`, target `stxlib::mcp`, a JSON-RPC server over stdio pipes with `bind_tool` and schema validation. It fits MIR.Forensics and the resident service as an instrumentation port.

There is **no general logger**. That is not a shortfall the briefs need.

### 1.16 ManagedThread

`managed_thread.hpp:1-45`: a reclaimable run in a reserved range, its own arena, safe points through the LLVM plugin. **Not needed** by any brief. MIR must keep its arena interplay in mind: `memory.cpp` routes allocations to the ManagedThread arena when on one (`S:src/core/memory.cpp` includes `core/managed_runtime.hpp`).

### 1.17 Process entry, arguments, environment

| Need | STXlib | Fitness |
|---|---|---|
| decoded UTF-8 arguments | `process_arguments` / `ProcessArguments` (`process.hpp:72-160`), Windows by the CRT's rules (`S:src/core/command_line.hpp:1-15`) | Fit |
| one environment variable | `read_variable(name, limit)` (`environment.hpp:43`) | Fit |
| process id | `process_id` (`process.hpp:57-65`) | Fit |
| exit tasks | `register_exit_task` | Fit |
| entropy | `entropy.hpp` | Fit |
| shared libraries | `library.hpp` | Fit |
| loaded images | `images.hpp` | Fit. Executable path via images: inference, not checked |

---

## 2. The rejected foundation, module by module

| Module (state) | Verdict | Replacement, or what remains |
|---|---|---|
| `base` (merged; 370 + header) | **Superseded entirely** | `types.hpp` (fixed widths from predefined macros), `result.hpp` and `error.hpp` (`OperationStatus`, `OperationResult`, `ErrorKind` in place of `Status`), `fail_fast.hpp` (trap), `view.hpp` (Span), `identity.hpp` (Id), `casts.hpp` (byte views and representation casts). Checked add/sub/mul, endian loads and bit counts come from `<bit>` and the overflow builtins in STXlib's own style: no MIR module needed |
| `os` (in flight; ~4,700 lines, observe_os, .def/.tbd) | **Superseded in part** | Files, threads, clocks, children, environment, arguments, pages, entropy and atomic wait all come from STXlib, **including the vendor-header-free OS declarations**: STXlib's own Windows API headers and `.def` files (`S:src/hosted/windows/api/`), own CRT and libc, and own macOS headers for cross builds (`S:src/hosted/macos/api/`). Remaining shortfalls go to STXlib, not MIR (§3): reserve/commit, mapping, read-write open, durable rename, ctime, child environment/cwd/stdin/stderr, stack reservation |
| `memory` (merged; 419) | **Superseded in part** | The allocator is STXlib's. Range, Arena, PagePool and BlockPool remain and are requested of STXlib (§3) |
| `containers` (in flight; 168 + tests 1,044) | **Superseded in part** | Buffer, Vector, InlineVector, HashIndex/HashTextIndex (Table, Interner), OrderedIndex, FrozenMap (SortedMap), BatchQueue (MPSC), PriorityQueue. Remaining: never-moving Vector (LogSegments exists privately; request it made public), Bits, an SPSC ring (optional) |
| `text` (merged; 603) | **Superseded entirely** | text.hpp, text_view.hpp, detail/utf8.hpp, numeric_text.hpp, search.hpp, ascii.hpp, transcode.hpp. Literal spelling rules move to MIR.Front |
| `simd` (merged; 330 + tiers 465 + .S) | **Superseded in part** | Level selection is `stxlib/simd.hpp`, so the `.S` CPUID and XGETBV routine goes (STXlib detects in `S:src/algorithms/simd.cpp:52`, `:103`). Remaining: the byte-classification kernels (`mask_equal`, `mask_in_range`, `first_byte`, `first_difference`). Request them of STXlib as a public kernel family under the same tiers; MIR.Front uses them |
| `hash` (merged; BLAKE3 465 + 301 + AVX2) | **Superseded in part; BLAKE3 dropped** | The owner accepted SHA-256 as the content identity (selfhash study). STXlib has scalar SHA-256 (`hash.hpp:62-90`); the multi-lane SHA-256 kernel is requested of STXlib. `table_hash`: request STXlib publish its `mix64`/`hash_bytes`, or keep a frozen copy in MIR if it must be stored (core.md interfaces-7) |
| `thread` (merged; 359) | **Superseded entirely** | `AtomicWord` (wait keyed by address), `Mutex`, `ConditionVariable`, `OnceFlag`, `Thread`, `processor_count`, std atomics. The parking lot, Parker, the PARKER_INIT byte images and `cpu_relax` are no longer needed |
| `context` (not started) | **Not present in STXlib** | Request it as an STXlib capability (§3); not MIR-only |
| `number` (seat/core-3: FixedInt 1–128 bits, software IEEE for binary16, binary32, binary64, binary128 and x87 with FloatRules, plus hardware oracle data; 5,002 lines) | **Not present in STXlib** | Stays in MIR, as target arithmetic. Unbounded integers: STXlib has two private exact big-integer helpers. Literal conversion: STXlib's `numeric_text` is binary32/binary64 only, flushes subnormals and has no hex floats, so it cannot serve; MIR keeps correctly rounded literal conversion for all five formats and all rounding modes. It must use STXlib's allocator for BigInt storage, and STXlib's `math.hpp` for any transcendental (none is needed in IEEE emulation) |
| `cli` (seat/core-1; 521 + tests) | **Not present in STXlib** (only argument decoding) | Stays in MIR (option scanning, response files), as an ordinary consumer of `ProcessArguments` |
| `test` (seat/core-4) | **Not present as a public facility** | STXlib's harness is private (`S:tests/test_support.hpp:1-6`). MIR keeps its runner (seedbuild's line format), built on STXlib types, and adopts STXlib's `random.hpp` for generators |

---

## 3. Shortfalls, stated as behaviours to request

STXlib's stated scope, for judging placement:
- "the interfacing library between GUI.Forms and everything outside it … It is not a standard library" (`S:AGENTS.md:3-5`);
- "Interface modules live under `src/hosted/<family>/` … Nothing outside those directories issues a system call, includes an operating-system header or names a kernel object" (`:51-55`);
- "Mutable process-wide and per-thread state lives in `stxlib_state`" (`:56`);
- house style §7: "Avoid universal callable frameworks, private standard libraries, allocator hierarchies, and speculative portability layers."

The owner adds "everything to use STX's allocator … and to make good use of the available algorithms". Any OS access therefore *must* be STXlib's, and any general data structure belongs there.

| # | Behaviour to request | Belongs in | Why |
|---|---|---|---|
| R1 | **Reserved address range**: reserve N bytes of address space, commit and decommit sub-ranges on demand, release; report the reservation granularity (64 KiB on Windows) | STXlib (`pages.hpp` or `memory.hpp`) | OS call, so `src/hosted` only (AGENTS.md:51-55); the allocator already has it privately (`os.hpp`) |
| R2 | **A general arena**: bump allocation over a reserved range, with marks and rewind, decommit past a hysteresis, one owner thread. Also a **fixed-block pool** and a **page pool** carved from a few large reservations, so a range costs no mapping of its own (core.md amendment core-9) | STXlib (`memory.hpp`) | memory.md already names "arenas, pools held by explicit owners" as allocator clients; the membrane requires STXlib's allocator |
| R3 | **A never-moving growable array**: make `stx_hash::LogSegments` (floor(log2) segments, an element never moves) public, with typed handles | STXlib | exists privately (`S:src/algorithms/stx_hash/log_segments.hpp:1-16`) |
| R4 | **File mapping**: map a file read-only (offset, length), and map shared writable with an explicit flush; unmap; the same on all three OS; a mapping fault on a truncated file reported as one mechanism | STXlib (`files.hpp`) | OS; the owner's "no single-OS features" rule needs one mechanism |
| R5 | **Open an existing file for reading and writing without truncation** (FileMode `update`) | STXlib | small; needed for in-place index files |
| R6 | **Durable rename**: `rename(from, to, Durability)` flushing the directory (POSIX) or write-through (Windows), and `sync_directory(path)` | STXlib | exists inside `write_file` only (`files.hpp:340-369`) |
| R7 | **File change time** (ctime, or Windows ChangeTime) in `FileInformation` | STXlib | the view's metadata gate (base.md 3.2) |
| R8 | **Children with complete environment, working directory, standard-input bytes and separate output and error capture**, plus termination of the child's process group or job | STXlib (`children.hpp`) | OS; its own doc names stdin null and merged capture as settled behaviour (`children.hpp:31-33`), so this is an extension, not a fix |
| R9 | **Task stacks and context switching**: reserve a task stack (guard page, growth: MAP_NORESERVE on POSIX, PAGE_GUARD plus TEB StackBase/StackLimit/DeallocationStack on Windows); prepare; switch, saving callee-saved state per ABI (SysV x86-64, Win64, AAPCS64 on ELF, Mach-O and Windows); trim committed pages; announce switches to the sanitizers | **STXlib** | It changes the stack under STXlib's own per-thread stack anchor (`stack_bounds_*`), stack walker, shadow stack, trace engine and ManagedThread safe points, all of which assume one stack per thread. Only STXlib can keep them right. It is ABI assembly of the kind STXlib already owns (`src/hosted/exceptions/entries_*.S`, `trace/entries_*.S`) |
| R10 | **A multi-lane content hash**: SHA-256 over 4 lanes (vector128) and 8 lanes (avx2_fma), bit-identical to scalar, lanes over independent messages; with an incremental and a batch interface | STXlib (`hash.hpp`) | algorithms with tiered kernels are STXlib's pattern (`simd.hpp:11-17`); the owner accepted SHA-256 (selfhash study) |
| R11 | **A public 64-bit table hash** (`mix64` / `hash_bytes`), frozen and documented as stable, if MIR stores it | STXlib | exists privately; frozen stability is a contract STXlib can state |
| R12 | **Public byte-classification kernels**: for a 64-byte block, the bit mask of bytes equal to a value and of bytes in a range (bit i = byte i), plus first-difference and first-byte, under the three tiers, bit-identical | STXlib (`simd.hpp`, or a `scan.hpp` beside `search.hpp`) | the JSON scanner already has a private one; general text scanning |
| R13 | **Priority re-key** in `PriorityQueue`: raise an entry's priority, keeping the sequence tie-break | STXlib (`heap.hpp`) | small; deterministic order is the header's purpose |
| R14 | **Bit set**: set, clear, test, find-next-set, and, or, and-not over 64-bit words | STXlib | general; small |
| R15 | **Optional: a public exact big integer** (unbounded magnitude, the operations of core.md 3.8 BigInt), consolidating the two private copies | STXlib | only if STXlib wants it public; otherwise it stays in MIR `number` |
| R16 | **Optional: a JSON schema helper**: refuse members not in a given name set, report missing required members | STXlib (`json.hpp`) | the reader already refuses duplicates and bounds depth (`json_tape.hpp:42-50`, `:106-123`); unknown-key refusal is the only owner-offered behaviour missing |

**Specific to a compiler, and so kept in MIR:**
- target arithmetic (FixedInt, five IEEE formats, FloatRules, literal conversion);
- option scanning;
- the test runner's seedbuild format;
- everything from MIR.Boot upward.

---

## 4. Rules a program built on STXlib obeys

1. **Allocator and membrane.** Every allocation inside MIR is STXlib's:
   - `memory::allocate`, the owned vocabulary, or `StdAllocator<T>` for any std container;
   - `operator new` and `malloc` are never used for MIR's own storage (owner 2026-12-15).

   STXlib imposes nothing on foreign code: "no global `operator new`, `malloc` or symbol interposition is imposed on foreign code" (`S:AGENTS.md`, "Hard boundaries"). The program links one `stxlib_state` (shared or static) and every module shares it.
2. **std types and headers.** MIR may use libc++ 23. The governed facilities are checked by `tools/check_std_rules.py --profile consumer` (rules listed at `:109-207`):

   | Rule | Rule | Rule | Rule |
   |---|---|---|---|
   | regex | rand | strtok | strerror |
   | broken-down-time | clock | setjmp | qsort |
   | ato | tmpnam | system | locale-change |
   | locale-text | fenv | execution-policy | special-functions |
   | valarray | unbounded-copy | c-threads | pthread |
   | wide-text | | | |

   The stxlib profile adds no streams, no `std::format`, no `assert`, no locale and no recursive mutex. Use STXlib's names first: `prefer.hpp` (generated) lets a scope with `using namespace std;` resolve to STXlib's function objects (`S:include/stxlib/prefer.hpp:1-30`). Public std types at a membrane stay std (memory `membrane-reflects-types`).
3. **Failure as data and exceptions.**
   - Results are `OperationStatus` and `OperationResult`, with an `ErrorRecord` carrying `ErrorKind` and the foreign code.
   - Fail-fast is for defects.
   - STXlib's own code is `-fno-exceptions`; gates are the only catch sites (`gate.hpp`); an exception never crosses an STXlib boundary.
   - MIR built `-fno-exceptions` is shape B (`STXLIB_EXCEPTIONS=OFF`, `S:CMakeLists.txt:378-394`).
   - Every `thread_local` is trivially destructible.
   - Mutable process state is constant-initialized or lives in `stxlib_state`.
   - A callback must not `longjmp` out.
4. **Naming.**
   - Public functions are **function objects** (`struct read_file_t { … }; inline constexpr read_file_t read_file{};`). MIR's public API should follow so `prefer.hpp`-style lookup works.
   - Types are UpperCamel and functions snake_case.
   - Names are specific: `OperationStatus`, not `Status`. The rename was made because Xlib defines `Status` (stx.lock comment, 399c226). MIR's `Status` enum therefore goes.
5. **What STXlib's checkers would flag in a consumer:**
   - `check_std_rules.py` (above);
   - Clang `-Wthread-safety` on STXlib's annotated locks when MIR holds them;
   - `-Werror=dangling` with `STXLIB_LIFETIMEBOUND` views;
   - GUI.Forms' membrane class checker (an internal allocation off STXlib's allocator).

   STXlib-internal gates (`check_globals.py`, `check_public_headers.py`, `check_lifetimebound.py`, `stxc_passes`) are written for STXlib's tree. They can run over MIR's tree with their own allowance files. This is inference: they take paths as arguments.
6. **Reusing STXlib's tests and model checks.**
   - STXlib's `tests/*.cpp` (404 files, about 142,000 lines with tools and proofs) and its ctest definitions are MIR's first self-compilation corpus. Building STXlib with MIR and running them is the M3 dogfood test.
   - `proofs/genmc/*.c` (C11 atomics models) exercise MIR's C front end and atomics lowering.
   - The frozen-hash math tests (`tests/math_tests.cpp`) check that MIR's code generation keeps STXlib's bit-identical math.

---

## 5. The bootstrap cost

MIR must compile what it uses. These are measured on the smallest set of §5.2; see `studies/mir-language-stxlib-stx.md` for the whole-tree census.

**Language features**

**Public headers used by the set** (`types`, `view`, `text_view`, `result`, `error`, `memory`, `buffer`, `vector`, `optional`, `unique`, `shared`, `callback`, `unique_callback`, `hash_map`, `ordered_map`, `frozen_map`, `heap`, `text`, `path`, `files`, `threads`, `atomic_word`, `wake`, `children`, `clocks`, `json_tape`, `json`, `hash`, `crc32c`, `numeric_text`, `random`, `simd`, `math`, `process`, `environment`, `fail_fast`, `require`, `casts`, `identity`, `search`, `detail/*`):
- class and function templates;
- variadic packs and folds;
- concepts (3);
- requires-clauses, including constrained special members;
- `consteval` literal constructors with reference-to-array deduction;
- `constexpr`;
- `if constexpr`;
- designated initializers;
- callable-constant objects;
- user-provided special members with `= delete`;
- `noexcept`;
- `[[nodiscard]]`, `[[clang::trivial_abi]]`, `[[clang::lifetimebound]]`, `[[gsl::Pointer]]`, the thread-safety attributes, `[[clang::annotate]]`;
- type-trait intrinsics: `__is_same`, `__remove_cv`, `__is_nothrow_constructible`, `__is_function`, `__is_trivially_copyable`, `__is_nothrow_assignable`, `__is_trivially_destructible`, `__is_const`, `__is_volatile`, `__is_convertible`, `__underlying_type`, `__is_standard_layout`, `__is_reference`, `__is_enum`, `__is_constructible`, `__is_base_of`;
- builtins: `__builtin_memcpy`, `__builtin_memmove`, `__builtin_memset`, `__builtin_launder`, `__builtin_bit_cast`, `__builtin_addressof`, the overflow builtins, `__builtin_clz`, `__builtin_is_constant_evaluated`;
- the `__atomic_*` builtins;
- the predefined type macros.

**Sources** add:
- `constinit thread_local` with address initializers;
- inline asm:
  - `xgetbv` and `mrs` in `simd.cpp:52`, `:103`;
  - `xorps`/`cvtss2sd` in `math/kernel_support.hpp:118-124`;
  - AArch64 outline-atomics module asm (`hosted/elf/outline_atomics_aarch64.cpp`);
- `__attribute__((target(...)))`, `#pragma clang attribute push(target("avx2,fma"))` (math dispatch), `target("sse4.2"|"crc")` (crc32c);
- `unsigned __int128` (`json/number.cpp`);
- the SSE2, AVX2, FMA and NEON intrinsics of the math, json and crc kernels;
- `cpuid.h`;
- `#pragma STDC FP_CONTRACT OFF`;
- `.S` files only when the own exception runtime or tracing is on.

On Windows (own runtime), the set also needs:
- the own CRT and Windows API headers: MS C/C++ extensions, `__declspec`, `#pragma pack`, `__stdcall`;
- the startup and runtime sources: module-level asm, `.CRT$X*` sections, `#pragma comment(linker)`, `const_seg`;
- funclet EH, or the stx target's landing pads.

**libc++ 23 headers.** Each list gives the header and, in parentheses, the number of files including it.
- `stxlib_state`: `<atomic>` (6), `<bit>` (4), `<new>` (3), `<cstdlib>` (3), `<type_traits>` (2), `<cstring>` (2), `<cstdint>` (2), `<cstddef>` (2), `<memory>`, `<limits>`, `<cerrno>`. Host headers: `pthread.h`, `unistd.h`, `sys/mman.h`, `sys/syscall.h`, `sys/resource.h`, `sched.h`, `fcntl.h`, `pthread_np.h`.
- `src/core` (boundary): `<atomic>` (15), `<cstring>` (11), `<new>` (9), `<cstdint>`, `<type_traits>`, `<cxxabi.h>`, `<cstddef>`, `<bit>`, `<unwind.h>`, `<system_error>`, `<stdexcept>`, `<exception>`, `<cstdlib>`, `<charconv>`, `<cfloat>`.
- Hosted POSIX, Linux and macOS add about 60 OS headers: `unistd.h`, `fcntl.h`, `pthread.h`, `sys/*`, `poll.h`, `spawn.h`, `dirent.h`, `dlfcn.h`, `link.h`, `elf.h`, `sys/epoll.h`, `sys/event.h`, `mach/*`, `mach-o/*`, `crt_externs.h`, `dispatch/dispatch.h`, `ptrauth.h`, and more.
- Hosted Windows adds `<windows.h>` (25), `winsock2.h`, `psapi.h`, `process.h`, `shlobj.h`, `shellapi.h`, `knownfolders.h`, `bcrypt.h`, `avrt.h` and others, all STXlib's own.
- The algorithm subset: `<cstdint>`, `<cstddef>`, `<cstring>`, `<limits>`, `<bit>`, `<new>`, `<utility>`, `<atomic>`, `<type_traits>`, `<string_view>`, `<optional>`, `<cmath>`, `<array>`, `<span>`, `<cstdlib>`, `<system_error>`, `<string>`, `<memory>`, `<charconv>`, `<algorithm>`; plus `emmintrin.h`, `arm_neon.h` and `cpuid.h`.

**Front-end learning order** this implies:
1. predefined macros, the type-trait intrinsics and `__atomic`;
2. templates with packs and folds, special members and `noexcept`;
3. concepts and constrained special members (P0848);
4. consteval and constexpr evaluation;
5. then libc++'s own demands, the next study (`mir-language-stxlib-stx.md`, "What the front end must implement" item 2);
6. then inline asm, target attributes and the intrinsic headers;
7. last, the Windows MS extensions.

### 5.2 The smallest set of STXlib that serves §1

The set is the libraries `stxlib_state` + `stxlib_boundary` (**whole**) + a **subset of** `stxlib_algorithms`. The boundary cannot be split cheaply:
- `memory.cpp` depends on the ManagedThread runtime;
- `children.cpp` on `io`, `channels` and `pipes`;
- `capabilities.cpp` on the web backend (`S:src/core/*.cpp` include lists);
- the display surface is tiny where unsupported.

The algorithms subset: `hash`, `crc32c`, `simd`, `random`, `numeric_text`, `json/{allocating, document, number, tape_reader, writer}`, `hash_map`, `ordered_map`, `frozen_map`, the math sources (`constants`, `dispatch`, `flush`, 13 kernels), and `calendar`. `heap.hpp`, `search.hpp` and the `stx_btree`/`stx_hash` templates are header-only.

**Excluded:** glyphs, textlayout, fft, conv, drape, markdown, syntax, voting, settings, precedence, path_data, row_height_index, XML, mcp, dbus, audio. MCP joins when MIR.Forensics needs it.

---

## 6. How STXlib is built today, and what a manifest must carry

### 6.1 Sources (from `S:CMakeLists.txt`)

**`stxlib_state`** (`:574-606`, `:641-701`):
- Allocator `stx_minmallocpp`: `src/state/state.cpp`, `src/state/stx_minmallocpp/{state_calls, allocator, heap, region}.cpp`, plus `src/hosted/windows/minmallocpp_os_windows.cpp` (Windows) or `src/hosted/posix/minmallocpp_os_posix.cpp`.
- Host allocator instead: `src/state/state.cpp`, `src/state/allocator.cpp`.
- Always: `src/hosted/{windows,posix}/thread_exit_*.cpp` and `stack_bounds_*.cpp`.
- When tracing is on: `src/hosted/trace/engine.cpp` (`-mgeneral-regs-only -fno-stx-trace`) and `modules.cpp`; otherwise `src/hosted/trace/untraced.cpp`.
- When the own exception runtime is on: `src/hosted/exceptions/{catch_table, core, dwarf_frames, entries_<arch>.S, guarded, host_posix, outside_walk, symbols_itanium, types_itanium}.cpp`, plus `frames_macos.cpp` or `frames_elf.cpp`.
- AArch64 Linux: object `src/hosted/elf/outline_atomics_aarch64.cpp`.

**`stxlib_boundary`** (`:813-1112`):
- **47 files** under `src/core/*.cpp`, plus `src/hosted/c_library/c_library.cpp` and `src/hosted/cxx_runtime/{clocks, current_exception}.cpp`.
- Per host:
  - POSIX: 18 files under `src/hosted/posix/*` (`:868-886`);
  - macOS: 4 (`:887-891`);
  - Linux: 4 (`:892-896`);
  - Windows: 22 (`:977-1000`).
- I/O backend (`:1022-1035`):
  - Windows: `io_windows.cpp`, `io_blocking_windows.cpp`;
  - POSIX: `io_posix.cpp`, `io_blocking_posix.cpp`, plus `io_epoll.cpp` (Linux) or `io_kqueue.cpp` (macOS).
- Surface: `surface_unsupported.cpp`, or the Linux framebuffer pair when the headers exist (`:1047-1065`).
- Tracing on: `src/hosted/trace/entries_<arch>.S` and `module.cpp`.

**`stxlib_algorithms`** (`:1390-1500`): for MIR, the subset of §5.2.
- The math kernels are **compiled twice** on x86-64. Once into the library with `STXLIB_MATH_VARIANT=v128 STXLIB_MATH_DISPATCH_X86=1`, and once as the object target `stxlib_math_avx2_fma` with `STXLIB_MATH_VARIANT=avx2_fma STXLIB_MATH_AVX2_FMA=1` (`:1541-1556`).
- On AArch64, once, with `STXLIB_MATH_VARIANT=native`.
- **A manifest must be able to compile one source twice with different defines.**

### 6.2 Include directories and defines

**Include directories:**
- public: `include/`;
- private: `src/`;
- the generated directory `<build>/stxlib_generated` (boundary only);
- **`src/hosted/c_library/include` as a SYSTEM BEFORE include** on `stxlib_state`, PUBLIC, which supplies STXlib's own `math.h` (`:729-736`).

**Defines:**
- everywhere: the math region switches `STXLIB_MATH_REGION_{POW_DOUBLE, POW_FLOAT, LOG_FLOAT, HYPOT_FLOAT, TRIG_DOUBLE}` = 0/0/0/0/1 (`:1322-1340`);
- Debug: `STXLIB_FLOAT_CHECKS` (`:327`);
- AUTO switches (Debug and sanitizer builds): `STXLIB_SHADOW`, `STXLIB_ALLOCATION_TAGS`, `STXLIB_LOCK_CHECKS`;
- `STXLIB_STATE_SHARED` (public, when shared), `STXLIB_STATE_BUILDING`;
- `STXLIB_STATIC_CXX_RUNTIME` (own exceptions);
- `STXLIB_NO_EXCEPTION_RECORDER` (public, with `STXLIB_EXCEPTIONS=OFF`);
- `STXLIB_SURFACE_UNSUPPORTED` (Linux without the framebuffer);
- `STXLIB_CRC32C_DISPATCH=1` on `crc32c.cpp`;
- `STXLIB_OWN_MSVC_RUNTIME` on two sources (Windows own runtime);
- `_GNU_SOURCE` (Haiku only);
- `_LIBCPP_DEBUG_RANDOMIZE_UNSPECIFIED_STABILITY` (test builds).

### 6.3 Flags

- All targets: `-std=c++20 -ffp-contract=off -fno-fast-math -fno-math-errno -fstack-protector-strong` (`:309-322`).
- Warnings: `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wthread-safety -Werror=thread-safety -Werror=dangling` (`:274-299`).
- Libraries: `-fno-exceptions`, except the exception-recorder files, `src/core/exception_shadow.cpp` and `src/core/optional_copy.cpp` (plus `guarded.cpp`), which take `-fexceptions` (`:272`, `:1143`).
- Visibility hidden, inlines hidden, PIC.
- `-fno-omit-frame-pointer` in shadow builds and on Windows arm64.
- `-funwind-tables` (Apple) or `-fasynchronous-unwind-tables` with the own exception runtime.
- `-fno-semantic-interposition` (ELF shared state).
- LLVM 23 without the patched package: `-mllvm -disable-postra-machine-sink` (`:97-110`).
- `-fstx-trace` on traced targets when the compiler has it.

### 6.4 Libraries linked

| Host | Libraries |
|---|---|
| Linux glibc | Threads; `CMAKE_DL_LIBS`; with libc++ on glibc and no own exceptions, `-l:libgcc_s.so.1` (`:1206-1214`); `-z,nodelete` for a shared state |
| macOS | libSystem only (no framework for the set) |
| Windows | `bcrypt shell32 ole32 kernel32 mincore synchronization ws2_32 advapi32` (`:1204`), as import libraries made from STXlib's own `.def` files (`src/hosted/windows/api/lib/*.def`) |

On Windows the owner's "exact system" is STXlib's own-runtime target (`S:cmake/windows-msvc-own.cmake:1-60`):
- the own C library (`stxlib_libc.lib`, importing kernel32 only);
- the startup (`stx_msvc_startup.lib`) and the C++ runtime (`stxlib_msvc_runtime_*.lib`);
- libc++ 23 built static against the own headers with `_LIBCPP_NO_VCRUNTIME` (`tools/windows_libcxx`, `tools/windows_own_runtime.py`);
- the include order libc++, clang resource, own CRT, own API headers, under `-nostdinc`;
- the link `-fuse-ld=lld -nostdlib /NODEFAULTLIB`, with both detected Microsoft roots pointed at an empty directory (`:280-300`).

A MIR manifest for Windows reproduces this list, not MSVC's conventions.

### 6.5 Configure-time generation and probes

A manifest must reproduce these:
1. `file(CONFIGURE)` writes `stxlib_generated/managed_thread_shape.hpp` holding `build_slot_count` (default 8) and `build_slot_mib` (default 256) (`:1098-1110`). A manifest emits this file, or commits it per configuration.
2. Probes that choose sources or flags:
   - glibc versus musl (`:49-60`);
   - libc++ for the test-build randomizer (`:355`);
   - Windows arm64 (`:411`);
   - `-fstx-trace` (`:672`) and `-fno-semantic-interposition` (`:801`);
   - the Linux framebuffer headers (`:1051-1054`);
   - libc++ on glibc (`:1209`);
   - the clang banner for the `gf` package (`:105`).

   A manifest replaces each probe with a declared per-target fact.
3. Everything else generated is **committed**: the math, Unicode, case-folding, hinter, zone and pow5 tables (`.inc`), and the interface-check headers `detail/ic/*.hpp` and `*_ic_checks.hpp` (from `.ic.toml` by `tools/ic_declarations.py`). The table generators are opt-in (`STXLIB_BUILD_TOOLS`, `:1703-1720`). **No build-time code generation runs** beyond item 1.

---

## Use from STXlib as it is

| Need | STXlib facility | Header |
|---|---|---|
| allocation | `memory::allocate/release`, `StdAllocator<T>` | `memory.hpp`, `std_allocator.hpp` |
| fixed and growable storage | `Buffer`, `InlineVector`, `Vector`, `Unique`, `Shared` | `buffer.hpp`, `inline_vector.hpp`, `vector.hpp`, `unique.hpp`, `shared.hpp` |
| views, identities, results, errors, trap | `View`/`MutableView`, `Identity<Tag>`, `OperationStatus`/`OperationResult`, `ErrorRecord`, `fail_fast`, `STXLIB_REQUIRE` | `view.hpp`, `identity.hpp`, `result.hpp`, `error.hpp`, `fail_fast.hpp`, `require.hpp` |
| interning and maps | `HashTextIndex`, `HashIndex`, `OrderedIndex`, `FrozenMap` | `hash_map.hpp`, `ordered_map.hpp`, `frozen_map.hpp` |
| deterministic priority queue | `PriorityQueue` | `heap.hpp` |
| MPSC queue, channels | `detail::BatchQueue`, `Channel`, `TaskGroup` | `detail/batch_queue.hpp`, `channels.hpp` |
| text and UTF-8, search | `TextView`, `Utf8String`, `validate_utf8`, `transcode`, two-way search | `text_view.hpp`, `text.hpp`, `transcode.hpp`, `search.hpp`, `ascii.hpp` |
| number text for MIR's own output | `format_*`, `parse_*`, `TextWriter` | `numeric_text.hpp` |
| configuration and manifests | `JsonDocument` / `JsonTapeReader` with `JsonLimits::depth` and duplicate refusal; `JsonWriter` | `json.hpp`, `json_tape.hpp` |
| files | `File` (positioned I/O, `sync(Durability)`, `set_size`), `write_file` (atomic and durable), `FileIdentity`, `list_directory`, `FileLock`, `Path` | `files.hpp`, `path.hpp` |
| threads and waiting | `Thread`, `processor_count`, `Mutex`, `ConditionVariable`, `OnceFlag`, `AtomicWord::wait/notify`, `WakeChannel`, `StopToken` | `threads.hpp`, `atomic_word.hpp`, `wake.hpp`, `stop_token.hpp` |
| process | `ProcessArguments`, `read_variable`, `process_id`, exit tasks, entropy, libraries, images | `process.hpp`, `environment.hpp`, `entropy.hpp`, `library.hpp`, `images.hpp` |
| time | `IntervalTime`, `ElapsedTime`, `WallTime` | `clocks.hpp` |
| SIMD level | `simd::selected_level`, `detected_features` | `simd.hpp` |
| transcendentals | all of `math.hpp`, bit-identical across hosts | `math.hpp` |
| hashing | SHA-256 (scalar), BLAKE2s, CRC-32C | `hash.hpp`, `crc32c.hpp` |
| randomness for tests | ChaCha12, xoshiro256++ | `random.hpp` |
| compression (if wanted) | stx_zlib | `x:stx_zlib/include/stx_zlib/*.hpp` |
| instrumentation | MCP server | `mcp.hpp` |
| OS declarations without vendor headers (Windows, macOS cross) | own API, CRT and libc headers; `.def` import lists | `src/hosted/windows/api`, `crt`, `libc`; `src/hosted/macos/api` |

## Request of STXlib

| # | Behaviour | Where in STXlib |
|---|---|---|
| R1 | reserved address range with commit and decommit on demand; reservation granularity | `pages.hpp` / `memory.hpp` |
| R2 | general arena with marks; fixed-block pool; page pool carved from large reservations | `memory.hpp` |
| R3 | never-moving growable array (LogSegments made public) with typed handles | new public header over `stx_hash/log_segments.hpp` |
| R4 | file mapping: read-only, shared writable with flush; one fault mechanism | `files.hpp` |
| R5 | open existing for read and write without truncation | `files.hpp` |
| R6 | durable rename and directory sync | `files.hpp` |
| R7 | change time in `FileInformation` | `files.hpp` |
| R8 | children: complete environment, working directory, stdin bytes, separate stdout and stderr, kill the process group or job | `children.hpp` |
| R9 | task stacks and context switching per ABI, with stack-bounds, walker, trace and sanitizer cooperation | new capability under `src/hosted`, public header beside `threads.hpp` |
| R10 | multi-lane SHA-256 (vector128 ×4, avx2_fma ×8), bit-identical to scalar | `hash.hpp` |
| R11 | public frozen 64-bit table hash | `hash.hpp` (from `stx_hash`) |
| R12 | public byte-classification kernels over 64-byte blocks, three tiers | `simd.hpp` or a new scan header |
| R13 | priority re-key in `PriorityQueue` | `heap.hpp` |
| R14 | bit set | new small header |
| R15 | (optional) public exact big integer | new header (consolidating `json/number.cpp` and `numeric_text_real.hpp`) |
| R16 | (optional) JSON member-set check: unknown and missing members | `json.hpp` |

## Keeps in MIR because nothing like it belongs in STXlib

| MIR piece | Why it is MIR's |
|---|---|
| `number`: `FixedInt` 1–128 bits; software IEEE binary16, binary32, binary64, binary128 and x87 80-bit with every rounding mode, exception flags and `FloatRules`; correctly rounded decimal and hex literal conversion with exact subnormals; BigInt unless R15 lands | target arithmetic for a compiler. STXlib's numeric text is host binary32/binary64 only, flushes subnormals by STXlib's rule and has no hex floats. Storage comes from STXlib's allocator |
| `cli`: option scanning, response files | tool-specific; built on `ProcessArguments` |
| the test runner and seedbuild's line format | tied to MIR.Boot; built on STXlib types and `random.hpp` |
| Order's task scheduler, events and process tasks; Base's segments, tries, roots and leases; Cache, Front and the rest | compiler and build-database logic; built on R1–R13 and the facilities above |
| the `IdentityKind` allotment and identity rules | MIR's storage format |
