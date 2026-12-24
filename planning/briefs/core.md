# Brief: MIR.Core

Program 1 of MIR (`planning/MIR.md`, section 4.1). Parents: none. Tree: `mir/core/` in malkuth-software/stx_build. Integrator branch: `mir/core`.

The owner's direction for every instruction given to a coder, to be carried word for word in each piece the integrator hands out:

> Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system.

## 1. What to construct

Construct the foundation library on which every other program of MIR stands and the sole boundary between MIR and an operating system. MIR is a compiler system that must compile itself before it can compile any library; Core therefore determines what language the young compiler must accept, and every construct Core uses is a construct twenty-nine later programs will lean on and the front end must implement first. Minimize the language surface, the instruction count on hot paths, and the number of concepts, in that order of priority after correctness and determinism.

Core has eleven modules, numbered in inheritance order. A module includes only Core headers of lower number. Each module is one header `include/mir/core/<module>.hpp`, one or more sources `src/<module>*.cpp`, and tests `tests/<module>_test.cpp`. Declare every module, its sources, its parents and its tests in `mir/core/mir.manifest` in the format MIR.Boot publishes (`mir/boot/MANIFEST.md`). Provide the tool `mir-core` (`tools/main.cpp`) with subcommands that exercise one module each from the command line.

## 2. The dialect and the conventions

Write C++20 under the house style (`HOUSE_STYLE.md` on branch `main` of malkuth-software/notes; read it in full, storage addendum included) with these further restrictions, which hold for all of MIR.

Include no standard library header, no operating-system header and no compiler intrinsic header. Obtain the fixed-width types from the compiler's predefined type macros (`__UINT64_TYPE__`, `__SIZE_TYPE__`, `__PTRDIFF_TYPE__`, `__UINTPTR_TYPE__` and their siblings). Use no exceptions, no run-time type information, no `thread_local`, no namespace-scope or function-local object whose initialization is not constant, no variadic template, concept, requires-clause, partial specialization, pointer to member, multiple inheritance, virtual destructor, user-defined literal, lambda, `auto`, structured binding, range-for over a temporary, or coroutine. Class templates and function templates over type and integer parameters are admitted. Virtual functions are admitted only in an interface a program publishes for other programs to implement; Core publishes none. Perform no arithmetic in a host floating-point type anywhere; `float` and `double` do not appear in Core except as the names of target formats.

Admit exactly these compiler builtins, all common to Clang and GCC, each of which MIR must itself implement: `__builtin_memcpy`, `__builtin_memmove`, `__builtin_memset`, `__builtin_memcmp`, `__builtin_trap`, `__builtin_unreachable`, `__builtin_expect`, `__builtin_clzll`, `__builtin_ctzll`, `__builtin_popcountll`, `__builtin_bswap16/32/64`, `__builtin_add_overflow`, `__builtin_sub_overflow`, `__builtin_mul_overflow`, the `__atomic_*_n` family with `__atomic_compare_exchange_n`, `__builtin_shufflevector`, `__builtin_convertvector`, and the types `unsigned __int128` and `__attribute__((vector_size(N)))`. Admit the attributes `noreturn`, `noinline`, `always_inline`, `target("...")` on a function, `aligned`, `visibility("hidden")` and `used`. Anything else requires the Coordinator's word.

Every type stored in an arena or a container is an implicit-lifetime aggregate that is trivially copyable: no user-provided constructor, destructor or assignment. Containers move elements by byte copy and never run a destructor. A resource (a file, a mapping, a thread, a reserved range) is an explicit handle record released by a named function. Every datum has one owner named in its declaration's comment where it is not evident from the type.

Express no element access by index arithmetic in an interface. A container that hands out references to its elements mints typed handles: `Id<Tag>` wraps a 32-bit ordinal and carries a tag type naming its table, so a handle of one table does not compile against another. A container that mints handles is append-only for the life of its storage. Readers traverse by cursor. `Span<T>` exposes `data`, `count`, an unchecked subscript for use inside kernels, and checked `first`, `last` and `slice` that return a result. The owner's rule is that a violation is unrepresentable by design, not caught by a run-time check; under the sanitized test build, and only there, arenas poison their uncommitted and unused tails through the sanitizer's poisoning entry points, declared by Core behind the `MIR_SANITIZE` macro.

An operation that can fail for a reason outside the program's control returns a result. `Status` is one enumeration for all of MIR: `ok`, `missing`, `exists`, `denied`, `busy`, `limit`, `corrupt`, `invalid`, `unsupported`, `io`, `interrupted`, `exhausted`. `Result<T>` is the record `{Status status; T value;}`; a function with nothing to return returns `Status`. State in each declaration's comment what a failure leaves behind. A violated internal invariant, and exhaustion of the machine's memory, call `trap(Fault, site)`, which records the fault and site in a fixed global record, invokes the report hook if one is installed, and executes `__builtin_trap()`.

The same inputs produce the same outputs on every host, at every thread count. Read no clock, address, thread identity or host feature into any value that can reach an output; the monotonic clock exists for cost records only and the SIMD level selects among kernels that are required to agree bit for bit.

Name types in upper camel case, functions and variables in lower snake case, namespaces in lower case; everything lives in `mir::core`. Where the house style and this brief conflict, report it; do not choose.

The seed compiles each source with `-std=c++20 -fno-exceptions -fno-rtti -fno-threadsafe-statics -nostdinc -nostdinc++ -ffp-contract=off -fno-fast-math -fvisibility=hidden -Wall -Wextra -Werror`, no `-march` or `-mcpu`, and links with `-nostdlib++`. The baseline is SSE2 on x86-64 and Armv8.0-A with NEON on AArch64. The build host has AVX-512; nothing may come to depend on it.

## 3. The modules

### 3.1 `base`

Define the fixed-width integer types `u8` to `u64`, `i8` to `i64`, `usize`, `isize`, `uptr`; `Status`, `Result<T>`, `Fault` and `trap`; `Span<T>` and `Bytes` (a span of `const u8`); `Id<Tag>`. Provide checked `add`, `sub` and `mul` on `u64` and `usize` returning results; `align_up`, `align_down` and `is_power_of_two`; leading-zero, trailing-zero and population counts defined for zero; byte swaps; little-endian and big-endian loads and stores of 16, 32 and 64 bits from unaligned addresses by `__builtin_memcpy`. Provide `copy`, `fill`, `equal` and three-way `compare` over byte ranges with stated overlap rules.

### 3.2 `os`

Define the complete interface between MIR and an operating system, and implement it three times: Linux (binding glibc's functions by name), macOS (libSystem by name) and Windows (kernel32 and ntdll by name). Declare every foreign entry point yourself with its exact type; include no vendor header. Constants, structure sizes and field offsets that a declaration needs are observed facts: write `tools/observe_os.c`, a program that is compiled with a vendor's headers on that vendor's system and prints `include/mir/core/os_facts_<os>_<arch>.hpp`, and commit each generated file with a record of the system, compiler and date that produced it. Prefer kernel-stable structures (on Linux, `statx` and `getdents64` through libc's `syscall`) to library structures. Commit, beside the declarations, the text a linker needs to bind them without any vendor file: `os_link_windows.def` per DLL and `os_link_macos.tbd` per install name.

Paths are UTF-8 byte strings without a terminator; the Windows implementation converts at the boundary. Every function returns a `Status` or a `Result`. The interface, complete:

- Address space: `reserve(bytes)`, `commit(address, bytes)`, `decommit(address, bytes)`, `release(address, bytes)`, `page_bytes()`.
- Files: `open(path, mode)` with modes read, create-new, append and read-write; `close`; `read_at`, `write_at`, `append`; `size`; `sync(file)` and `sync_directory(path)`, which return only when the data is durable; `rename_replace(from, to)`, atomic; `remove`; `make_directory`; `facts(path)` returning kind, size, a file identity that is stable while the file exists, and modification and change times in nanoseconds; `list_directory(path, storage)` filling caller-supplied storage with the entry names in ascending byte order; `map_read(file, offset, length)` and `unmap`; `lock(file, exclusive, wait)` and `unlock`, an advisory whole-file lock with the same semantics on all three systems.
- Threads: `thread_start(entry, context)`, `thread_join`, `processor_count()`, and a parking primitive: a fixed-size `Parker` record with `park(parker)`, which blocks the calling thread until `unpark(parker)` and may return spuriously. Implement it with a mutex and a condition variable on Linux and macOS and with a slim reader-writer lock and a condition variable on Windows; this is the only blocking primitive in MIR.
- Time: `monotonic_ns()`.
- Processes: `spawn(command)` taking program, arguments, environment, working directory and the three standard streams as pipes or files; `wait`; `kill`; `pipe_read`, `pipe_write`.
- Process state: `environment(name, storage)`, `current_directory(storage)`, `write_out(bytes)`, `write_err(bytes)`, `exit(code)`.
- Entry: Core defines the process entry point of each system, decodes the arguments to UTF-8 and calls `int mir_main(Span<Bytes> arguments)`, which every MIR tool defines.

Translate every system error to a `Status` in one table per system. Retry interrupted calls inside the boundary. Leave no partially written file visible under its final name: writers write to a sibling name and rename.

### 3.3 `memory`

`Range` is a reserved span of address space committed on demand. `Arena` is a bump allocator over a `Range` with a stated reservation bound: `take(bytes, alignment)` returns storage and traps when the machine cannot commit; `try_take` returns a `limit` result when the reservation bound would be exceeded; `mark()` and `release_to(mark)` rewind, decommitting beyond a hysteresis threshold; `destroy` releases the range. Commit in steps that double from 64 KiB to 4 MiB. An arena is owned by one thread. `PagePool` hands out and takes back 16 KiB pages. `BlockPool` hands out fixed-size blocks threaded on a free list through the blocks themselves. There is no general allocation and no general free anywhere in MIR.

### 3.4 `containers`

`Buffer<T>`: fixed capacity in caller-supplied or arena storage; `push` returns `limit` when full. `Vector<T>`: owns a `Range`, grows by committing and therefore never moves; elements are reached by `Id` and by cursor; creation states the element bound. `Table<K, V>`: entries stored densely in insertion order in a `Vector`, found through an open-addressing index of 32-bit slots with linear probing at a load factor of at most 7/8; iteration is insertion order; removal marks an entry dead without disturbing order; the index alone is rebuilt on growth; the hash is `table_hash` over the key's bytes unless a key type supplies its own. `Interner`: byte strings to `Symbol` handles in first-interned order, bytes stored contiguously. `Bits`: a bit set over 64-bit words with set, clear, test, find-next-set, and, or, and-not. `SortedMap<K, V>`: a sorted `Vector` with branch-free binary search. `WorkStack<T>`: a stack with a bound stated at creation whose `push` returns `limit`; every traversal in MIR that would otherwise recurse uses it. `SpscQueue<T>`: a single-producer single-consumer ring. `MpscQueue<T>`: a multi-producer single-consumer queue that never blocks a producer.

### 3.5 `text`

`Text` is `Bytes`. Provide ordering, equality, search for a byte and for a substring, prefix and suffix tests; UTF-8 validation by a table-driven automaton, decoding of one scalar value with its length, and encoding; `Writer`, which formats into a caller-supplied buffer and reports truncation: bytes, unsigned and signed decimal, hexadecimal with width and fill; parsing of unsigned and signed integers up to 64 bits in bases 2, 8, 10 and 16 with digit separators and overflow reported as a result.

### 3.6 `simd`

Define three levels, as `stxlib/simd.hpp` defines them: scalar; 128-bit, the baseline of both architectures; 256-bit, x86-64 only, available when the processor and the operating system support AVX2 with FMA. Detect once per process and fix the selection at the first call; `MIR_SIMD=scalar|128|256` forces a level for tests. On x86-64 obtain the processor's identification and the extended control register through two routines in `src/simd_x86_64.S`, written for both the System V and the Windows calling conventions; AArch64 needs no detection.

Write every kernel once, as a function template over a tier type, factored by lane. A tier type names its vector type (a `vector_size` type of 16 or 32 bytes, or a 64-bit word for the scalar tier), its width, and static operations: load, splat, equality with a byte, membership in a byte range, bitwise operations, and reduction of a comparison to a bit mask by multiplying 64-bit lanes by a carry-free constant. Use only the generic vector extension; use no target intrinsic. Instantiate the 256-bit tier only inside wrapper functions marked `target("avx2,fma,bmi,bmi2,f16c")` into which the kernel template is force-inlined. Every tier of every kernel returns identical results; the tests run all tiers the machine supports over generated inputs of every length from 0 to 257 and every alignment. Provide the kernels `first_difference(a, b, count)`, `first_byte(bytes, value)`, `first_in_range(bytes, low, high)` and `mask_equal`, `mask_in_range` producing one bit per byte for a block of 64 bytes.

### 3.7 `hash`

The content hash is BLAKE3 in its unkeyed mode, implemented from the published specification: a scalar reference, a four-way tier over 128-bit vectors of four 32-bit lanes and an eight-way tier over 256-bit vectors, all through the tier types of `simd`, and an incremental `Hasher` with `begin`, `update` and `finish`. `Identity` is the first sixteen bytes of the 32-byte output; `Digest` is all thirty-two. `identity(kind, bytes)` hashes one kind byte followed by the bytes; every identity in MIR is produced by this one function, so that the algorithm can be replaced in one place. `table_hash(bytes)` is a separate 64-bit hash for in-memory tables, built on 64-by-64-to-128-bit multiplication with fixed constants; it is never stored.

### 3.8 `number`

`FixedInt` is a two's-complement integer of any width from 1 to 128 bits: wrapping and overflow-reporting addition, subtraction, multiplication, signed and unsigned division and remainder, shifts, comparisons, extension and truncation. `BigInt` is an unbounded magnitude with sign in arena storage: addition, subtraction, multiplication, division with remainder, shifts, comparison, conversion to and from decimal text.

Implement IEEE 754 arithmetic in software for binary16, binary32, binary64, binary128 and the x87 80-bit extended format, on integer representations only: addition, subtraction, multiplication, division, fused multiply-add, square root, remainder, quiet and signaling comparison, conversion between every pair of formats and to and from every `FixedInt` width, signed and unsigned. Every operation takes a rounding mode (to nearest even, toward zero, upward, downward, to nearest away) and a `FloatRules` record giving the target's choice where the standard leaves one (tininess detected before or after rounding, which operand's payload a NaN result takes, the default NaN), and returns the result with the five exception flags. Provide correctly rounded parsing of decimal and hexadecimal floating literals into every format under every rounding mode, by a fast path with an exact `BigInt` fallback, and printing both as the shortest text that reads back to the same value and to a requested number of digits.

### 3.9 `thread`

`Atomic<T>` over the `__atomic` builtins with the memory order spelled at every use. A parking lot over `os::Parker`: `wait(address, expected)`, `wake_one(address)`, `wake_all(address)`, keyed by address in a fixed table of queues. `Lock`: one word, spinning briefly and then parking. `Once`: one word, running an initializer exactly once without any static constructor. `WorkerGroup`: a fixed number of threads each running a caller-supplied function with a context pointer and its worker number, with `start` and `join`.

### 3.10 `cli`

Scan `Span<Bytes>` arguments without allocation: long options with and without a value, short options, positional arguments, the end-of-options marker, and response files with both GNU and Windows quoting, expanded to a stated depth bound.

### 3.11 `test`

A test is a named function taking a `Test&` context. Each test source defines one constant array of `{name, function}`; `tests/all.cpp` lists the arrays explicitly, since nothing may register itself at start-up. `check(test, condition, site)` records a failure and continues. Provide comparison against a golden file with a regeneration switch, a fixed-seed generator (xoshiro256** seeded from one 64-bit value) with helpers that produce byte strings, integers at boundary values and floating-point bit patterns weighted toward special cases, name filtering, deterministic output, and a non-zero exit on any failure.

## 4. Tests and the done-when

Write tests for classes of fault, not for instances. Compare against independent references wherever one exists: the published BLAKE3 test vectors; for the software arithmetic, the Berkeley TestFloat generators and, as a second witness, the hardware, by oracle programs the seed compiles for x86-64 and for AArch64 (run under emulation) that print the hardware's results and flags for the same generated operands; for number text, the seed's own parsing of the same literals. The `os` tests run against real files, threads and child processes under a directory named by `MIR_TEST_TMP`.

Core is done when all of the following hold in the yard: every module's tests pass when built by the seed, with and without the address and undefined-behaviour sanitizers, on Linux x86-64 natively and on Linux AArch64 under emulation; every SIMD tier the machine supports agrees with the scalar tier on every kernel and on the content hash; the macOS and Windows implementations of `os` pass the same tests when cross-built on the NUC and run on the M4 and on RAVEN (this clause may complete after wave 1 has started; say so when it does); two clean builds give identical bytes; no emitted instruction lies outside the baseline except in the functions marked for the 256-bit tier.

## 5. Order of work

`base` and the skeleton of `test` come first and are small; nothing else starts before `base.hpp` exists. Then four lines of work run side by side, each in inheritance order: `os` then `thread`; `memory` then `containers` then `cli` and the rest of `test`; `text` then `number`; `simd` then `hash`. Give each coder one module at a time with its section of this brief, the conventions of section 2 and the owner's direction above, and with the headers of the modules it inherits already merged.

The integrator alone builds, in the yard on the NUC, through the slot queue MIR.Boot provides; until `seedbuild` exists, compile single files with the seed directly under the same queue. Nothing is compiled on the laptop. Send requests to MIR.Boot's integrator directly. Contact the Coordinator for three reasons only: a need that requires design beyond what is written here; a successful build of the done-when; a tie over whether something belongs in Core or in another program.
