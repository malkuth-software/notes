# MIR: the complete plan

**The foundation changed on 2026-12-24.** MIR is built on STXlib and libc++ by the owner's correction; `planning/FOUNDATION.md` states the rules and governs wherever this plan or a brief says otherwise. In particular rule 1 of section 3 (the narrow dialect), section 4.1 (MIR.Core as a foundation), the task stacks of section 4.3, the header-free seed builder of section 4.2 and the order of milestones M2 and M3 are superseded there.

Draft 2, 2026-12-23. Written by the Coordinator from the owner's commission (projects `desks/stx_build/coordinator/COMMISSION-2026-12-23.md`), the Codex construction specification, the eight studies in `studies/mir-*.md`, and the critique of draft 1 (`results/MIR-critique-draft1.md`: 96 findings from eight critics, 94 upheld by a second reader). All 20 upheld blockers are cured in this draft. Of the 67 major and 7 minor findings, those that change structure are folded in here; those that are detail inside one program are carried into that program's brief, and the critique is a required input to every brief. The owner's words win over everything here. All six questions put to the owner are ruled, with one sub-choice left under question 4 (the syntax of the build manifest); section 2 records each ruling in the owner's words.

The plan fixes structure: which programs exist, what each holds, what each inherits, in what order they start, and how each is judged. It does not fix detail. Before a program starts, the Coordinator writes its brief, which gives every module's data layouts, algorithms, formats, limits and tests.

## 1. What MIR is

MIR is the total compiler system of STX.Build, public under Apache-2.0 WITH LLVM-exception. It accepts C11 and C++20 source and produces linked programs and libraries for x86-64 and AArch64 on Linux, macOS and Windows, with no Clang or LLVM tool in the path. It is one program, `mir`, built from standalone programs that pass work to each other as questions and keep every answer in one persistent database with the observations that justify it. Priroda is one of its programs.

| The owner's need | Program |
|---|---|
| "A persistent computational database system with dependency tracking and incremental invalidation" | MIR.Base |
| "work-order execution and scheduling systems" | MIR.Order, with the order records in MIR.Base |
| "a feature-addressed cache and applicability resolver" | MIR.Cache, with the feature registry in MIR.Base |
| "a build configuration and execution engine" | MIR.Build |
| "A analytical forensics system for giving the clues needed for detecting compiler misoptimization" | MIR.Forensics, fed by MIR.Facts |

Out of scope by the owner's ruling: network replication between cache servers; a versioned content-addressable repository and package manager; validation that retained and fresh products are equivalent; languages other than C and C++; architectures other than x86-64 and AArch64; AVX-512; WebAssembly.

## 2. Open questions and what each changes

| # | Question | Drafted under | If answered otherwise |
|---|---|---|---|
| 1 | First end-to-end path | **Ruled by the owner, 2026-12-24 ("Accept."):** own simple back end from the start, plus a test-only export of the intermediate form as LLVM text | — |
| 2 | Objective-C++ (76 files, 26,361 lines) | **Ruled by the owner, 2026-12-24 ("Accept."):** the macOS adapter is rewritten as C++ calling the Objective-C runtime by name; MIR never parses Objective-C | — |
| 3 | What MIR is written on | **Ruled by the owner, 2026-12-23: "accepted on own foundation".** MIR.Core | — |
| 4 | Existing CMake builds | **Direction from the owner, 2026-12-24:** "I would accept a port but it requires maintaining another script language. CMAKE is a well established choice. I dont know how to proceed here, but i recognize the need to replace CMAKE/MAKE type configuration with something at the very least somewhat philosophically similar to cargo." MIR.Build's description is therefore a declarative manifest in Cargo's manner and never a script language; our repositories are ported to it; `import` reads the graph CMake generates for outside projects. Its syntax is the one sub-choice still open | — |
| 5 | C++ conventions on Windows | **Ruled by the owner, 2026-12-24:** "On windows, gui.forms does not build with microsoft's conventions. its more specific than this and we already ported quite a bit and have an elaborate system. use that exact system. in other word : C." MIR emits STXlib's own Windows system exactly as it is built today; a study documents it before any brief states it | — |
| 6 | Identity hash | **Ruled by the owner, 2026-12-23:** "objects get blake3 or something even faster- we are not worried about securing in motion. we're only worried about unique fingerprints". Identities are BLAKE3. A file that travels ends in a trailer holding the digest of its own contents, which shows only that nothing is missing; there are no keys, certificates or signatures | — |

Assumptions told to the owner and not overturned: libc++, libc and the unwinder remain source that MIR compiles behind the STXlib shim; MIR keeps Clang's binary conventions so its objects link with Clang-built ones; MIR has its own linker.

## 3. Rules that bind every program

1. **The MIR dialect.** MIR is written in C++20 under the house style (`HOUSE_STYLE.md`, notes `main`), narrowed so that MIR can compile itself early: no exceptions; no run-time type information; no standard library header; no operating-system header (every OS entry point is declared by us and bound by name); no compiler intrinsic header (SIMD is written with the generic vector extension that the seed, GCC and MIR all accept); no `thread_local`; no object with a dynamic initializer at namespace scope; no host floating-point arithmetic (target arithmetic is computed in software); no variadic templates, concepts, partial specialization, member pointers or multiple inheritance. Class and function templates over types and integers are allowed. MIR declares no virtual function: an interface with more than one implementation is a constant-initialized record of function pointers taking a leading context pointer. MIR's own assembly is unpreprocessed, one file per calling convention.
2. **No recursion over data.** Every parser, tree walk, graph walk, substitution and evaluation uses an explicit work stack with a stated bound and a refusal when the bound is reached.
3. **Failures are data.** An operation that can fail returns a result record naming what failed and what it left behind. A violated internal invariant stops the process through one trap function.
4. **Determinism.** The same inputs give the same bytes on every host, at every worker count, at every cache temperature. Nothing reads an address, a clock, the iteration order of an unordered structure, a thread identity or the host's instruction set. Tables iterate in insertion order. Ties keep incoming order.
5. **One mechanism on every system.** A facility exists on Linux, macOS and Windows through the same code, with only the named OS entry point differing, or it does not exist.
6. **The targets are declared, never detected.** The compilation-wide baseline is SSE2 on x86-64 and Armv8.0-A with NEON on AArch64, register x18 reserved. A per-function mark may add exactly the sets the trees use today behind STXlib's run-time selection: the 256-bit tier as STXlib defines it (AVX2, FMA, F16C, BMI1 and BMI2, and the VEX forms of the earlier vector instructions); the scalar CRC32 instructions on both architectures; SHA-2 on AArch64. Outline atomics stay run-time detected as now. A generic vector wider than the function's width is split in registers and never widens the instruction set. The NUC has AVX-512, so a check on emitted code is the only guard against a leak; it runs on every build.
7. **Arithmetic is strict.** No contraction, no reassociation, no fast-math. `#pragma clang fp contract(off)` is accepted and changes nothing. The optimizer has no switch that relaxes this.
8. **Identity as Clang 23.** MIR predefines `__clang__`, `__clang_major__` 23 and the macro set recorded in `studies/mir-runtime-demands.md`, with `__BITINT_MAXWIDTH__` fixed at 128, because libc++ chooses data layouts by compiler identity.
9. **Lower triangle.** Programs are numbered in section 4. A program includes headers only of its listed parents, all numbered above it. Parents are listed per module where a program's modules differ, and a module starts when its own parents build. Programs that must call each other in both directions do so through the demand table of MIR.Tree `ask`, a table of function pointers filled by an explicit start-up call, never by including each other.
10. **Two kinds of question.** A persistent question (a chunk, a declaration, an instantiation, a function body, a layout, an object, a link) is stored in MIR.Base with its trace. A session question (classify a name, look a name up, rank a conversion, pick an overload) is memoized for the length of the evaluation that asked it and never stored; what it read enters the asking producer's trace as projections. No program keeps any other cache.
11. **The seed is a test oracle, never a part.** Tests may run the seed compiler to compare against. No product path may.
12. **The owner's back-end rules stand,** restated in MIR's terms from notes `planning/DESIGN.md`. The incumbent that any ordering or allocation must not worsen is MIR.Mach's tier-1 selection order with MIR.Priroda's simple allocator. Legality comes only from MIR.Mach's explicit edges. No path does more work, no exit gets later, and evictions are priced: each numbered MIR.Opt action and each MIR.Priroda decision is admitted under these, and MIR.Emit `review` checks after frame layout that the order Priroda chose survives. One build per platform must be very good on the better chip and not degraded on the lesser; MIR.Priroda `judge` owns that comparison.

## 4. The programs, in inheritance order

Each program is a static library, a tool named `mir-<name>` that exercises it alone, and its own tests. Each has one persistent integrator and up to four coder seats.

| # | Program | Holds | Parents |
|---|---|---|---|
| 1 | Core | memory, containers, text, hashing, software arithmetic, the OS boundary, threads, test runner | none |
| 2 | Boot | the seed, manifests, the seed builder, the yard on the NUC, the corpus and its oracles, stage builds | 1; `stages` runs MIR.Driver as an external program |
| 3 | Order | tasks, scheduler, external processes | 1 |
| 4 | Base | storage; features; roots and views; questions, traces, evaluation, validation; epochs; order records | 1, 3 |
| 5 | Cache | persistent selectors, layers, distillates, retention | 1, 3, 4 |
| 6 | Object | target descriptions, the object model, unwind and line records, ELF, Mach-O, COFF, archives | 1 |
| 7 | Insn | instruction tables and their generator, encoders, decoders, the assembler | 1, 6 |
| 8 | Link | symbol resolution, the three linkers, binary utilities | 1, 6, 7 |
| 9 | Front | coordinates, diagnostics, lexer; files, name registry, preprocessor | 1 for the first three; 1, 3, 4, 6 for the rest |
| 10 | Tree | tree storage, types, entity and definition identity, the schema, the builtin catalogue, the demand table, printing | 1, 3, 4, 6, 9 |
| 11 | Parse | the parser | 1, 9, 10 |
| 12 | Abi | record layout, virtual tables, names, type information, per convention | 1, 3, 4, 6, 10 |
| 13 | Sema | scopes, lookup, declarations, classes | 1, 3, 4, 9, 10, 11, 12 |
| 14 | Express | conversions, overloads, expressions, statements, initialization, flow graphs, C | parents of 13, and 13 |
| 15 | Eval | constant evaluation, the builtins | 1, 3, 4, 10, 12, 13, 14 |
| 16 | Template | patterns, deduction, substitution, instantiation, ordering, constraints, modules | 1, 3, 4, 10, 13, 14, 15 |
| 17 | IR | the intermediate form, text, verifier, interpreter | 1, 6 |
| 18 | Lower | from the typed tree to the form | 1, 3, 4, 6, 10, 12, 17 |
| 19 | Opt | analyses, transformations, instrumentation, safe points | 1, 3, 4, 17 |
| 20 | Mach | machine representation, calls, selection at two tiers | 1, 3, 4, 6, 7, 17 |
| 21 | Priroda | ordering, register allocation, the judges | 1, 3, 4, 20 |
| 22 | Emit | frames, the per-function record, special sequences, emission into objects, review | 1, 3, 4, 6, 7, 17, 20, 21 |
| 23 | Runtime | resource and intrinsic headers, helper library, startup objects, checked-build runtimes | compiled by MIR; tests need 8, 22 |
| 24 | Driver | the `mir` executable, producer registration, pipeline questions, the command line, the resident service | 1, 3, 4, 5, and one registration header from each of 6 to 23 |
| 25 | Build | descriptions, configuration, graph, execution, export, tests, queries, import, explanation | 1, 3, 4, 5, 24 |
| 26 | Facts | the fact questions' checks and judges, the rule table | 1, 3, 4, and the demand table of 10 |
| 27 | Lint | the native diagnostics that replace the warning set, clang-tidy and the analyzer | parents of 26, and 26 |
| 28 | Forensics | differential runs, swapping, withholding, reduction, tracing, export, review | 1, 3, 4, 6, 7, 8, 17, 24 |
| 29 | Port | STXlib, stx, GUI.Forms, its tests, the harness and the devkit on MIR.Build; the dogfood loop | 25 |
| 30 | Docs | the documentation of all of STX.Build | none in code |

### 4.1 Core

The only code every other program stands on, and the only place that touches the operating system. Modules in order: `base` (fixed-width types, the trap, result records, checked integer and alignment arithmetic); `os` (declarations of the exact entry points used, the definition and stub text needed to link against them on each OS with no vendor file, and one implementation per OS behind one interface: reserve, commit and release address space; open, read, write, positioned read and write, atomic rename, file identity and times, directory listing; map a file read-only; an advisory whole-file lock; create and join a thread; wait on an address and wake it; a monotonic clock for cost records only; start a child process with pipes; one environment variable; the current directory); `memory` (chunked bump arena with marks, page pool, fixed-block pool; no general free; every structure names the arena that owns it); `containers` (span, fixed buffer, arena-backed growable array, open-addressing table iterating in insertion order, interning table, bit set, sorted array map, bounded work stack that refuses when full, single-producer and multi-producer queues); `text` (byte views, UTF-8, integer and correctly rounded floating-point parsing and printing, formatting into a caller's buffer); `hash` (one 128-bit content hash with an incremental form; one constant-seeded table hash; every identity in MIR is the content hash of a kind byte followed by canonical bytes); `number` (two's-complement integers of any fixed width; unbounded integers; IEEE binary16, binary32, binary64 and binary128 and the x87 80-bit format in software, all rounding modes and flags); `thread` (atomics with spelled orders, a spin-then-park lock, once-only initialization without static constructors, a fixed worker group); `context` (the switch between task stacks, in assembly per convention; the only code in MIR that changes the stack pointer); `simd` (the three tiers of `stxlib/simd.hpp`, one detection and one selection per process, kernels written once over the generic vector extension and factored by lane: classification by table, first difference, first match, the hash's lanes); `cli` (argument scanning, response files); `test` (explicit test tables, runner, golden comparison, fixed-seed generator).

Done when: every module's tests pass under the seed with the address and undefined-behaviour sanitizers on Linux x86-64 natively and AArch64 under emulation; the hash and the software arithmetic agree with independent reference vectors; the hash, the number parser and the classification kernel agree at all three tiers; the macOS and Windows bindings pass the same tests when cross-built on the NUC and run on the M4 and on RAVEN.

### 4.2 Boot

MIR is reconstructed from a specified seed, and until MIR.Build exists something must build MIR. Modules: `seed` (the pinned description of the seed, our Clang 23.1.7 cut gf2 with its runtimes and sysroots, by file hashes; the step that makes it self-contained, since it loads the host's libstdc++ today; its publication, since it exists only on the NUC; and a pinned host GCC, installed on the NUC, as the witness compiler); `manifest` (the line-oriented format in which every program lists its modules, each module's sources and parents, its tests, and generator steps: a line that runs a host tool built earlier in the same manifest to produce sources; no conditionals beyond OS and architecture, no computation); `seedbuild` (one C++ file in the MIR dialect, compiled by a single seed command, that reads the manifests and builds any module and its parents in order, in parallel, into a content-keyed object directory; stage 0 forever); `yard` (the layout on the NUC, a low-weight user slice that every build runs in, a two-slot build queue, a pause that freezes the slice without reading any process's command line, the mirror from an integrator's tree to the yard by content, the rule that no measurement runs beside a build, and the run hosts: the M4 for Mach-O programs, RAVEN for Windows AArch64, with Windows x86-64 runs waiting on a connected host); `corpus` (the pinned inputs every done-when names, stored by content: every file of libc++ as used, STXlib, stx, GUI.Forms and its tests with each census configuration and the exact seed command line; a set of C conformance programs under a licence we can carry; MIR's own sources; the twelve judge files; and the oracle harness that runs the seed over them and stores its tokens, tree dumps, layouts, objects and program outputs as answers); `stages` (stage 1 is MIR built by the seed, on the NUC, for every host by cross-building; stage 2 is MIR built by stage 1 and stage 3 by stage 2, each run natively on its host; each stage runs against a fresh, empty store with no layer attached; a measured call-count profile is a declared, hashed input of a stage build or function layout from counts is off; stages 2 and 3 must be identical bytes); `witness` (a second stage 1 built by the pinned GCC; its stage 2 must equal the first stage 2).

Done when (first): `seedbuild` builds Core in the yard from a clean directory with one command, twice, to identical bytes; the corpus's oracle answers exist for preprocessing. Done when (last): section 8.

### 4.3 Order

Every action in MIR is executed as a task. Modules: `task` (a task is an entry function running on a stack of its own, with a private arena; it parks in the middle of ordinary code on a set of events and is resumed on any worker, so no producer is written as a state machine and no task blocks a worker; only a persistent question parks, and a session question is an ordinary call); `schedule` (a fixed worker group with per-worker queues and stealing; a priority supplied by the submitter; cancellation; results independent of worker count and stealing order); `process` (an external program as a task: an explicit environment and working directory, captured output, a recorded exit; staging the directory with only the declared inputs is MIR.Build's).

Done when: generated task graphs give identical results at 1, 2, 4 and 8 workers, with cancellation; none deadlocks; a parked task costs no worker.

### 4.4 Base

The persistent computational database: every answer any program computes, the observations each answer rested on, and the decision of what must be recomputed when the world changes. Modules in order:

1. `segment` and `locate`: all stored bytes are frames in append-only segment files of at most 64 MiB, each frame carrying its kind, length and content identity; a sealed segment is immutable and named by its own digest. A local, rebuildable location directory maps an identity to its place and holds the local facts beside it: the generation at which the object was last touched and its cost. These two fields and the identity are the whole trust model.
2. `trie`: every persistent map is a canonical prefix trie over 16-byte keys whose pages, at most 16 KiB each, are themselves stored objects named by content. A node is a leaf exactly when its entries fit one page, so the set of entries alone determines every page and the root's identity: two stores holding the same entries hold the same pages, whatever the order of insertion.
3. `root`: a generation is one root record naming the roots of the store's tries. A commit writes pages, synchronizes, and replaces the root record by an atomic rename. After any crash the store opens at a committed generation.
4. `share`: several `mir` processes at once. Each process appends only to its own staging segments. One process holds a lease, taken with the whole-file lock, and merges its batch of trie updates with one root change per batch, at the end of a build or after a bounded batch, never per answer. A process without the lease reads snapshots and stages.
5. `history`: superseded answers stay addressable under a byte budget; eviction takes the least avoided cost per byte first; selector nodes are under the same budget, and an evicted answer leaves a tombstone on its path so the answer is recomputed, not rediscovered; a useful answer is promoted by touching it. This is the extent of rollback: an earlier state is reached by asking for it while its answers are still held.
6. `feature`: the registry of feature slots: permanent numbers with typed values for language and dialect, target architecture, target OS, binary conventions, relocation model, arithmetic contract, optimization tier, instrumentation, debug policy, deployment floor, and registered project features. A feature set is a complete assignment with an identity.
7. `root_names`: named roots. A stored answer holds paths only as a root and a relative path, and tools only by content. Local spellings are rendered when outputs are written, in a step that is never stored. A path outside every root makes its question unstorable.
8. `view`: the world one build sees: a Merkle root over the declared roots, built from a persistent table from path, file identity, size and times to content hash. Metadata only decides whether to hash again; content is the truth. A directory is read and hashed once per view, and a name probe is a byte-exact lookup in that listing, so a negative probe is validated by the listing's hash and a case-ambiguous match is a refusal.
9. `question`: a persistent question is a registered kind, the epoch of the rule that answers it, and a subject key. Each kind registers its projections: the named parts of its answer that others may observe, each hashed when the answer is produced. An observation is a typed read of a file's content, a name probe across an ordered list of directories, a feature slot, an environment value, or a projection of another answer. A trace is the ordered list of observation steps one evaluation made; a step that asks several questions at once is one batch recorded in the sorted order of question identity, and its answers are delivered together.
10. `epoch`: a rule's epoch is the content identity of the producing module's code and tables together with its answer schema, computed from the manifests by the stage build, never maintained by hand and never the hash of the `mir` binary. A change of schema alone may register a converter from the old answers. Old-epoch paths are kept under the history budget.
11. `evaluate`: to answer a persistent question in a view: consult the session's memo; then the resolver interface, which MIR.Cache implements; then submit the producer as a task to MIR.Order, recording its observations. Equal questions in flight are joined to one producer. Before a task parks, the waits-for chain over questions is walked, and a cycle is returned to the asker as a cycle result for language rules to judge. A task's priority is the remaining critical path, estimated from the costs stored with earlier traces. Under an identical prefix of observations the next step must be the same; a kind and epoch that violate this are reported and not reused until the epoch changes.
12. `validate`: demand-driven. To reuse an answer, replay its trace in order; an observation of another answer first validates or recomputes that answer, then compares the projection hash; replay stops at the first difference. A child validated once in a view is marked and not validated again. A child recomputed to the same projection does not disturb its parents.
13. `order`: the work-order record (operation, subject, features, permitted producers, tier, cost bound) and the operations `resolve`, `plan`, `build`, `check`, `load`, `distill`. An order that only fetches never compiles. Orders are costed at tiers: tier 0 delivers a correct product at least cost and higher tiers spend more to improve it.

Done when: a model check of the commit and lease protocols finds no interleaving of crash points that loses a committed generation or exposes a partial one; a generated workload of questions over random dependency graphs, with random edits, always returns what a from-scratch evaluation returns while running only producers whose observed values changed; a no-change view costs one metadata sweep and no producer; killing at random points reopens cleanly; two processes writing at once lose nothing.

### 4.5 Cache

An answer computed once is found again wherever its observations hold, on any machine, without searching variants. Modules: `selector` (for each question a persistent decision structure: each node names the next observation step, each edge is the hash of what was observed, each leaf is an answer with its cost; finding an answer evaluates only the steps along one path; the feature slots on a path are that answer's mask, and requests differing only in slots off the path share the answer; identical suffixes are stored once); `layer` (a store may be opened over read-only layers; a lookup is one walk over the union of the local nodes and every layer's nodes at each step; a layer is a directory of immutable segment files and a Merkle-paged index with a small root file; attaching it is mapping it); `distill` (given roots and a closure profile of run, consume, test, reuse or rebuild, write the closure as a layer; records are assigned to segments by change-frequency class and identity prefix, never by insertion order, so successive distillates of one project share most segment files and Git, rsync or a release moves only the new ones; publication to a Git repository or a release and the script-free attach on a clean machine); `retain` (the byte budget, promotion and eviction of 4.4 applied across layers).

Done when: the four-row example of the construction specification (section 03.04) yields three answers for four feature sets; an answer built on one machine is used on another with different absolute paths; a distillate attached on a clean machine answers a build order with no producer run; the distillate after a one-file change adds segments proportional to the change.

### 4.6 Object

Everything about the targets that depends on neither a language nor an instruction. Modules: `target` (for each declared target: data layout, register sets and classes, the C calling conventions including the vector convention the Windows target uses, stack rules, thread-local access models, relocation models, and the numbers Priroda prices with, from `studies/mir-priroda-inventory.md`); `model` (the in-memory object: sections, symbols, relocations and fixups, groups and their selection rules, with nothing format-specific); `unwind` (one abstract per-function frame and line record with encoders and decoders for every format: `.eh_frame`, compact unwind, `.pdata` and `.xdata`, the debug line and type sections; the assembler, MIR.Emit and MIR.Link all use this one module); `elf`, `macho`, `coff`, `archive` (a reader and a writer for each, deterministic to the byte, including import-library forms).

Done when: every writer's output is accepted by the seed's linker and reader and re-read by our reader to the same model; unwind records round-trip through every format and decode the seed's own output.

### 4.7 Insn

Modules: `table` (one declarative table per architecture for every instruction MIR may emit or must accept from assembly: operands, encodings, flags read and written, memory behaviour, cost class, and Priroda's lane and tick class; the data is transcribed by a host tool from machine-readable sources, Arm's published A64 specification and an openly licensed x86 encoding database, and covers exactly the closure of what the two selection tiers emit, the intrinsics in use, STXlib's assembly files and inline assembly); `gen` (the host tool, in the MIR dialect, that turns tables into encoder, decoder and assembler code); `encode` and `decode` (x86-64 at the baseline and the marks of rule 6; AArch64 at the baseline and its marks); `asm` (the assembler for the `.S` dialects STXlib uses and for inline assembly templates, with macros and the unwind directives of every format).

Done when: for every form in the tables, over generated operands, the encoder's bytes equal the seed assembler's and the decoder inverts the encoder; STXlib's assembly files assemble to the same sections as under the seed.

### 4.8 Link

Modules: `resolve` (one deterministic resolution core: order, strength, archives pulled whole or on demand, groups, visibility, exports, and the recorded reason each definition won); `live` (reachability from roots with reasons); `layout` (placement, and function order from measured call counts on every format); `elf` (first the dynamically linked position-independent executable against glibc, bound eagerly, which is what the seed's objects expect, what ships today and the route of milestone M1; then shared objects with version scripts; then static position-independent executables on llvm-libc with every thread-local sequence relaxed to the local form; the exception frame index); `macho` (both architectures, chained fixups, unique compact-unwind entries, binding to system libraries by name from the generated declarations STXlib's tools already produce, held as a database answer per SDK floor, exported symbol lists, the ad-hoc signature AArch64 requires); `pe` (import libraries from definition files, whole-archive, base relocations, directive sections, group selection including associative sections, the thread-local directory, unwind data, resources and manifests); `tools` (the roles of ar, lib, dlltool, nm, strip, objcopy, rc and mt that the census found in use, and the dumps MIR.Forensics reads).

Done when: objects the seed's compiler produced, linked by MIR.Link, run and behave as when linked by the seed's linker, on each format on its run host; the defects our LLVM patches fixed in Mach-O output are absent and are permanent tests; outputs are byte-identical across runs.

### 4.9 Front

Files into preprocessed token streams, understood once. Modules: `coordinate` (positions stored as offsets within a content identity; lines, columns and presumed locations computed on demand); `diagnostic` (stable identities in a range per program, severities by policy, notes, fix ranges, deterministic order and rendering, the table from Clang's warning names); `lex` (translation phases 1 to 3 and tokenization by bit-parallel classification over the SIMD tiers, with an exact scalar continuation for the residue; one compact token array per file, keyed by content and lexical profile); `file` (every read of the file system is an observation through MIR.Base `view`; content is mapped, not copied); `names` (the registry of builtin, attribute, feature, extension and warning names that the `__has_*` tests and `__is_identifier` consult, and the predefined macros derived from MIR.Object `target` and the feature slots); `prep` (the directive interpreter: preprocessing a file is a function of the macros it tested, the includes it resolved and the pragma state it read, all recorded, so its result is reused in any unit where those hold; it implements everything `studies/mir-runtime-demands.md` lists, including the attribute pragma libc++ issues at every `namespace std`; the position macros change token content and so are observed like any other token; presumed position becomes an observation only when a later program evaluates a position builtin).

Done when: for every corpus file under every census configuration the token stream after preprocessing equals the seed's; the lexer's three tiers agree on the corpus and on generated adversarial input; a header included from two units under the same observations is preprocessed once. From this point the first dogfood loop runs: every GUI.Forms unit through `prep` against the seed, after every commit.

### 4.10 Tree

The contract between the parser and every semantic program, and between semantic programs. Modules: `store` (the typed tree in chunks, one per top-level declaration or instantiation: flat arrays of fixed-size nodes addressed by 32-bit indices, side arrays for rare data, no pointers); `type` (the canonical type nodes, their interning and their identity; computing a canonical form from written syntax stays with the semantic programs); `entity` (an entity's identity is its enclosing entity's identity, its kind, and its name, or for an unnamed entity its ordinal among unnamed entities of that kind in the pattern in source order; template parameters are identified by depth and index; the identity includes module attachment, and for internal linkage the unit; a definition's identity is the hash of its defining chunk and is separate, and every question about a property of a class or function takes the definition identity as its subject); `schema` (node kinds for types, declarations, expressions, statements, templates and arguments, for C11 and C++20, keeping written and canonical form apart and linking each pattern with its instantiations both ways; a chunk's answer is its tree and its scope delta: the ordered declarations it adds, the redeclarations it merges and what they add, the specializations it registers and the classes it completes; the state of a scope at a point is the ordered fold of the deltas before it, and a question whose answer depends on a point takes the unit view and the position in that fold as its subject); `builtin` (the catalogue of MIR builtins: identifier, signature and constant-evaluation behaviour, with the 481 intrinsics in use expressed over it; mapping a builtin to instructions belongs to MIR.Mach); `ask` (the demand table and the complete list of questions through which programs call each other, each with subject, answer schema, projections and owner; a call between programs that is not in it is a defect); `print` (canonical printing of types, signatures and entities, and the tree dump in the JSON projection the harness reads).

The catalogue in `ask`, by owner. Sema: classify a name at a point; look a name up in a scope with a lookup kind; the members and bases of a class definition; the emission set of a unit (inline functions, virtual tables under the key-function rule, type information, implicit instantiations, guards, thread-local wrappers). Express: a conversion sequence; the candidate set and winner of a call, with argument-dependent lookup including the friends that instantiating associated classes injects; the checked body of a function; the flow graph of a checked body; the typed-expression facts of a body. Abi: the layout of a record definition on a target; the size and alignment of a vector type; the mangled name of an entity on a target; the virtual-table layout of a class and the slot and adjustment of a method; the thunks a class needs; the bytes of its type information; the debug type description. Eval: the value of a constant expression; whether a call is to an immediate function. Template: deduce arguments; instantiate a declaration or a definition at a point, with its dependent lookups and completeness tests as observations; whether a constraint is satisfied; the special-member summary of a completed class (candidates, the eligible set after satisfaction and ordering, deletion, triviality). Lower: the lowered body of a function at a tier. Opt: the optimized body; the refusal record of a transformation. Mach, Priroda, Emit: the selected, allocated and emitted function at a tier; the post-allocation cost of a function. The fact kinds of MIR.Facts are registered here as well, each answered by the program at whose depth the fact exists.

Done when: identities over a hand-built set of elaborated declarations are equal across units for equal content, unequal after any token change inside, and stable for unnamed entities under unrelated edits; the dump round-trips.

### 4.11 Parse

A non-recursive parser for C11 and C++20 over preprocessed tokens: an explicit stack of grammar states; the grammar's ambiguities resolved by asking `classify` and by bounded tentative parses with a token mark and an arena mark; untyped syntax per declaration for the semantic programs to elaborate. Deferred and parsed on demand, each with its terminating token set and a stated rule for `<` while skipping: function bodies with their constructor initializers and handler blocks, default arguments, exception specifications, default member initializers, and lambda bodies in default template arguments.

Done when: every declaration of the preprocessed corpus parses, with classification answered from the seed's tree dump until MIR.Sema answers it; printing and reparsing is a fixed point. From this point the dogfood loop also parses every GUI.Forms unit.

### 4.12 Abi

The C++ binary conventions, for the Itanium scheme and for STXlib's Windows target. Modules: `layout` (record layout including empty bases, `no_unique_address`, bit-fields, packing and alignment, and vector types' size and alignment); `vtable` (virtual-table and virtual-table-table layout, thunks); `mangle` and `demangle` (names, including ABI tags and module attachment); `rtti` (type information and exception type records); `special` (triviality for the purposes of calls, the trivial-ABI mark STXlib uses).

Done when: on generated class hierarchies and on every record of the corpus, layouts, virtual tables and mangled names equal the seed's for every target.

### 4.13 Sema

Modules: `scope` (scopes as ordered folds of scope deltas, visibility intervals, using relationships, hiding); `lookup` (unqualified, qualified and member lookup, returning the winner, the losers that mattered and the places searched that had nothing); `declare` (declarators, linkage, redeclaration and merging by definition identity, attributes including the project annotations inherited across redeclarations, patterns and overrides, enumerations, namespaces); `class` (members, bases, access, virtual functions, overriding, friends, completion); `emit` (the emission set of a unit).

Done when: over the C conformance programs and MIR's own sources, every name resolves to the entity the seed's dump names; the template-dependent corpus is judged when MIR.Template builds.

### 4.14 Express

Modules: `convert` with `overload` and `init` as one module, because the language defines them through each other (conversion sequences, reference binding, value categories, candidate sets and ranking, every initialization form, aggregates and designated initializers, large generated tables without quadratic cost); `express` and `state` (every expression and statement form, temporaries and their lifetimes, cleanups, exception specifications, the vector extension's element-wise operators, extended inline assembly operands and constraints, the returns-twice calls); `flow` (a source-level flow graph per checked body, seeing cleanups and temporaries); `c` (where C11 differs).

Done when: over the same corpus as 4.13, the type of every expression, every implicit conversion and every chosen overload equals the seed's.

### 4.15 Eval

Modules: `machine` (the constant evaluator: an abstract machine over the checked tree with an abstract store of objects, subobjects, lifetimes and pointer provenance, target arithmetic from Core `number`, heap allocation during evaluation, step limits as results, no process address in any answer); `builtin` (the type-trait and other intrinsics libc++ needs with no fallback, and constant evaluation of the builtin catalogue).

Done when: every `static_assert` in the corpus agrees with the seed; libc++'s own tests for type traits and constant evaluation give the seed's verdicts.

### 4.16 Template

Modules: `pattern` (checked dependent definitions with names bound at the definition where the language says so, and deferred obligations recorded); `deduce`; `substitute` (over the tree by explicit work stack, failure as a value inside deduction and a diagnostic outside it); `instantiate` (specializations materialized on demand at declaration or definition completeness at a point of instantiation, explicit instantiation, joined across concurrent demands; the answer's observations make reuse in another unit a replay of those lookups there); `order` (partial ordering of templates and of constrained declarations); `constrain` (normalization, satisfaction, subsumption; a negative result is stored and invalidated like a positive one); `module` (named modules: attachment, the merge of global-module-fragment declarations with textual inclusions by definition identity, an import filter that separates visibility from reachability, interface files as database answers; and header reuse: a header's chunks are taken from the database in any unit where their observations hold).

Done when: libc++'s headers instantiate as STXlib, stx and GUI.Forms use them; an instantiation demanded by a second unit is found, not recomputed; `import gui_forms` works against GUI.Forms' module.

### 4.17 IR

One representation between meaning and machines. Modules: `form` (functions of basic blocks in static single assignment form over integers of 1 to 128 bits, the five float formats, pointers, and vectors of any element count whose memory layout MIR.Abi answers. An instruction carrying a no-overflow or in-bounds promise has undefined behaviour when executed with operands that break it; there is no deferred undefined value, so moving such an instruction to where it may execute more often requires dropping the promise. A pointer carries an allocation identity and an offset; in-bounds means within or one past the end of that allocation; converting a pointer to an integer exposes its allocation, and the reverse may take any exposed one. Loads and stores may be volatile, which forbids removing, merging, widening or reordering them among volatiles. Atomic load, store, exchange, compare-exchange and read-modify-write carry their orders; there are fences. A function is in the default floating-point environment or is environment-ordered, in which case its floating-point operations keep their order and count. Calls name a convention; a call may be returns-twice. An inline-assembly instruction carries its template, typed operands with constraints, clobbers and effects; a module may carry assembly. Exceptions are calls with a second successor leading to a landing block that lists what it catches and whether it cleans up. A variable-location instruction carries debug information. Every instruction carries an origin. An annotation channel carries what Priroda needs from above: alias classes per access, block frequencies in 1/65536, demands per block exit, callee bounds per call site.); `text` (a readable form that round-trips exactly, so every later program is tested without a front end); `verify`; `interpret` (the reference meaning of the form: memory carries a definedness bit per byte and allocation identities; breaking a promise, dividing by zero, shifting out of range, or using undefined bytes in a branch, an address or visible output ends the run with the verdict undefined, naming the instruction; external calls are bound to exactly Core's OS entry points and recorded).

Done when: text round-trips over generated functions; the verifier rejects each of a generated set of malformed functions for the stated reason; the interpreter agrees with seed-compiled programs on hand-written form programs covering every instruction.

### 4.18 Lower

From the typed tree to the form: expressions, statements, object lifetimes and cleanups, constructor and destructor variants, virtual calls and thunks, virtual tables and type information as data, guarded statics, thread-local access, atomics, the builtins, calls classified for the target's C conventions with the classification written into the signature, the undefined-behaviour checks of the checked build with their data records, and the emission set.

Done when: the C conformance programs and MIR's own tests, lowered and interpreted, behave as when compiled by the seed. The STXlib programs are judged at milestone M3.

### 4.19 Opt

Fewer instructions and fewer stalls without changing meaning, priced as the owner prescribed. Each transformation is an action with a number, prerequisites, the facts it invalidates and the work it adds and removes; actions run in a recorded sequence, so any one can be withheld by number, and each is admitted under rule 12. Modules: `analyse` (dominators, loops, liveness, alias and escape, ranges, effect summaries per function composed bottom-up over the call graph, each a bound in the sense of DESIGN.md; and the refusal record: when a transformation is refused, the exact interfering write, call, escape or unknown that refused it, with its source line, as a stored answer, from which refactor recommendations for people are drawn); `simplify`; `interprocedural` (inlining and specialization judged by realized cost, read as an observation of the post-allocation cost question; devirtualization of final calls; dead arguments and functions); `loop`; `memory`; `vector` (at the function's width, never reassociating floating point); `instrument` (address, memory and thread checking and coverage for the checked build, at every tier, honouring the no-instrument marks); `safepoint` (where ManagedThread's polls go: natural loops, trip bounds, call classes); `whole` (the whole-program step, as an order that asks these questions again over all units' stored bodies); `budget` (the two-way pass of the owner's theory: accumulate costs from the leaves of the call graph upward, then allocate the budget from the top downward).

Done when: every action, on every function of the corpus, leaves the interpreter's verdict and behaviour unchanged on generated inputs; instructions are no higher than the seed's `-O2` on the twelve judge files, and then cycles.

### 4.20 Mach

Modules: `mach` (target instructions over virtual and physical registers with the explicit legality edges Priroda requires; the annotation channel preserved; the target numbers and the register-class oracle carried for Priroda); `call` (argument and return placement, variadic and tail calls); `select0` (tier 0: each form instruction expands to a fixed sequence with every value in memory; needs no allocator); `select1` (tier 1: legalization, splitting and widening vectors in registers to the function's width, and pattern selection from a table owned here, keyed by MIR.Insn instruction identities, form operations and builtin identifiers, keeping competing address modes and flag-setting forms as offers).

Done when: the 4.18 programs, at tier 0 through MIR.Emit and MIR.Link, run correctly on Linux x86-64 natively and AArch64 under emulation; tier 1 with Priroda's simple allocator passes the same and the four known miscompile cases from our patch series.

### 4.21 Priroda

The order of instructions and the registers they live in. Modules: `port` (the engine in `priroda/` and the two LLVM-free cores on branch `registers`, the gate and the budget solver, re-expressed in the MIR dialect on Core's containers, arenas and result records, with any host floating point replaced); `supply` (the ten interfaces of the inventory study, built from MIR.Mach's representation and its annotation channel, with callee bounds as a database answer per strongly connected component of the call graph); `alloc0` (a simple allocator, correct before clever; it starts beside Mach); `order` (the d order and demand shaping); `alloc` (the budget allocator on both architectures, with the per-kind prices of retirement and wait the owner asked for on 2026-12-23, each an interval over the family, the plan holding at both ends); `judge` (bytes, instruction counts, the repeat-proof timing judge, and the better-chip and lesser-chip comparison, on every OS, starting with Linux performance counters on the NUC; MIR.Forensics uses it).

Done when: output is legal by the independent check on every function; against `alloc0`, weighted spills, reloads, copies, recomputations and saves are no higher; the timing judge's spread across three separate runs lies within its own error; then instructions and cycles are no higher than the seed's on the twelve files.

### 4.22 Emit

Modules: `frame` (stack layout, prologue and epilogue, stack probes, the stack protector); `record` (one complete per-function record, from which unwind tables in each format, exception tables, debug information and STXlib's symbol section are all derived through MIR.Object `unwind`; nothing downstream derives any of it again); `special` (function tracing with its exact register and symbol contract, the safe-point poll sequence at conventions version 2, outline atomics by STXlib's names, thread-local sequences per relocation model); `harden` (only what the census shows in use; the owner ruled out CET on 2026-12-21); `emit` (encoding through MIR.Insn, branch relaxation, literal and jump tables, relocations, sections, groups, metadata sections); `review` (per-function facts at emission, for every target: frame size, loops, spills and reloads, unwind class against `noexcept`, a body hash, the check that Priroda's order survived, and the check that no instruction lies outside rule 6).

Done when: 4.20's done-when, which runs through this program; the exception runtime suites of STXlib pass on each target; the unwind uniqueness and no-exceptions checks pass.

### 4.23 Runtime

Modules: `resource` (the freestanding headers); `intrinsic` (the intrinsic headers over the builtin catalogue); `helper` (the routines generated code calls, by the exact names and register contracts STXlib expects, omitting those STXlib supplies, and the generic atomics library); `start` (startup and termination objects for Linux, replacing GCC's); `check` (first, building the existing sanitizer runtimes from source so GUI.Forms' sanitized gate keeps working; then a checked mode on STXlib's allocator, which removes the conflict that blocks the owner's interceptor port).

Done when: a C++ program using exceptions, thread-locals, 128-bit arithmetic and atomics, compiled and linked by MIR alone, runs on each target with no library from GCC or LLVM's compiler runtime; the sanitized STXlib tests report as under the seed.

### 4.24 Driver

Modules: `register` (the one start-up call that fills the demand table and the producer registry from every compiler program); `pipeline` (the pipeline questions: the preprocessed unit, the object of a unit at a tier, an assembled file, a linked image, the error findings of a unit); `command` (first the compile and link surface milestone M1 needs; then the surface the census recorded for the compiler, the three linker flavours and the utilities, the identity lines scripts parse, dependency files, canonicalization of every path argument to a root); `resident` (one `mir` kept alive with its memo and layers warm, taking later requests over a local pipe with the operations of the construction specification's section 04.04; no network transport).

Done when (first): one command turns a C file into a running program through every compiler program, which is milestone M1. Done when (last): the corpus's recorded command lines are accepted unchanged.

### 4.25 Build

Modules: `describe` (targets, sources, features, predicates over features, rules for custom actions with declared inputs and outputs, host tools built for the machine that runs them; a description is data with no loops or functions, and generated lists come from actions that emit description fragments, loaded in discovery waves); `configure` (one complete feature set per request, resolved once); `graph` (the minimum actions for the requested products, test obligations apart from build obligations); `execute` (actions as questions, so an unchanged tree costs one view sweep and an edit re-runs exactly the producers whose observations changed; an external action runs staged, its interpreter and module closure identified by content, its dependency output read back as observations, and an action that cannot be so described is run every time with its outputs observed by content, so everything after it can still stop early); `export` (a built tree's targets with their usage requirements and products, carried in a consume distillate and read by `describe` in another repository); `test` (labels, timeouts, filters, wrappers, runner assembly, results as answers); `query` (dependencies, commands and a compilation database for the tools that read Ninja's records today); `import` (the graph CMake generates); `explain` (why each thing was rebuilt, from the first differing observation).

Done when: MIR builds itself through MIR.Build; a no-change rebuild of GUI.Forms takes under a second; each row of "The numbers to beat" in `studies/mir-build-cache-baseline.md` is beaten.

### 4.26 Facts and 4.27 Lint

One fact store keyed by entity and definition identity replaces today's five separate call graphs. Each of the eighteen capabilities of `studies/mir-plugin-capabilities.md` belongs to exactly one program:

| Capability | Owner |
|---|---|
| C1 unit facts; C2 source map | Front |
| C5 entity identity and printing | Tree, with mangling answered by Abi |
| C4 project annotations | Sema |
| C7 record facts and layout | Abi |
| C6 typed expression facts; C9 flow and data flow | Express |
| C10 effect-program verification; C11 literal-to-sink flow and its table; C12 whole-program graph with the exception, coverage, recursion and allocation judges; the edit channel of C2 | Facts |
| C3 construct-pattern findings; C8 the native diagnostics, about thirty analyses including the dangling-reference and thread-safety checks GUI.Forms enforces as errors | Lint |
| C15 safe-point placement; the instrumentation of C18 | Opt |
| C13 emission-time facts; C16 tracing; C17 the per-function record; metadata sections of C14 | Emit |
| export control of C14 | Link |

Each check is a producer whose findings are answers, so it re-runs only where its facts changed. A table carries today's rule identifiers. Done when: each capability passes the fixtures the study names for it, with baselines re-spelled against MIR identities.

### 4.28 Forensics

Clues, silent until they matter. Modules: `differ` (compile the same unit with MIR and the seed and compare behaviour; for the front end alone, compare tokens and trees; it runs over the corpus after every commit of every compiler program); `swap` (link a program from MIR's objects with one unit or one function taken from the seed's and search for the smallest swap that changes behaviour); `withhold` (search the recorded sequence of optimization actions for the first whose removal changes behaviour); `reduce` (shrink a failing input by declarations, statements, then tokens); `trace` (for any emitted instruction: the form instruction, the source range, and the decisions that kept it); `export` (the form printed as LLVM text for the seed's back end; a test path only, under rule 11, used to tell front-end faults from back-end faults and to run GUI.Forms' tests before MIR's back end is mature; retired when MIR.Port's loop runs on MIR's own back end); `review` (the owner's three checks on every target: a spill inside a call-free innermost loop, the same address reloaded every iteration around a store that cannot interfere, unwind machinery in a path that cannot throw; and the fence map for people, from MIR.Opt's refusal records).

Done when: each tool finds a planted fault of its kind in a generated program and names it.

### 4.29 Port

Build descriptions for STXlib, stx, GUI.Forms, its tests, the harness and the devkit; the dogfood loop that builds and runs GUI.Forms' tests after every MIR commit; and the macOS adapter's rewrite, which changes GUI.Forms' sources and is agreed with GUI.Forms' Coordinator first.

### 4.30 Docs

Documentation of all of STX.Build in GUI.Forms' documentation style, built as a readthedocs-type site on the M4, by workers given specific documentation instructions. It starts when, in the owner's words, "the coding is done, building, and in a reasonable status and not before": every program's done-when is met for its first targets and milestone M4 is reached.

## 5. Milestones

| | Milestone | Reached when |
|---|---|---|
| M1 | A program runs | one `mir` command takes a C program through every compiler program at tier 0 and it runs on the NUC |
| M2 | MIR compiles MIR | stages 2 and 3 are identical on Linux x86-64; after M3, because MIR is written on STXlib (FOUNDATION.md) |
| M3 | The libraries compile | libc++ as used, STXlib and stx build and pass their tests |
| M4 | GUI.Forms compiles | GUI.Forms and its tests build on the NUC and run after every MIR commit |
| | Then, in the owner's order | documentation (4.30); STX.Build's own repository moves onto STX.Build; continual improvement |
| M5 | Good and fast | output no worse than the seed's by the judges; the numbers to beat are beaten |
| M6 | Everywhere | AArch64 Linux, macOS and Windows as targets; macOS and Windows as hosts; a GitHub worker bootstraps from a distillate |
| M7 | Independent | section 8 |

Dogfooding on GUI.Forms starts long before M4: its units are preprocessed against the seed from 4.9's done-when, parsed from 4.11's, and its tests run on MIR's front end through `export` as soon as MIR.Lower handles them.

## 6. Waves

A module starts when every one of its own parents builds in the yard. The table gives the programs first started in each wave.

| Wave | Starts when | First started |
|---|---|---|
| 0 | the owner has ruled on question 3 | Core; Boot (`seed`, `manifest`, `seedbuild`, `yard`, `corpus`) |
| 1 | Core builds | Order; Object; Front (`coordinate`, `diagnostic`, `lex`); IR (`form`, `text`, `verify`) |
| 2 | Order builds; Object's `target` and `model` build | Base; Insn; Tree; IR (`interpret`); Link (once Object writes ELF) |
| 3 | Base builds; Tree's schema and catalogue are fixed; Insn encodes x86-64 | Cache; Front (`file`, `names`, `prep`); Parse; Abi; Sema; Mach; Priroda (`port`, `supply`, `alloc0`, `judge`); Emit; Driver; Forensics (`differ`) |
| 4 | Sema resolves names for C; the form is fixed | Express; Eval; Template; Lower; Runtime |
| 5 | M1 | Opt; Priroda (`order`, `alloc`); Build; Facts; Lint; the rest of Forensics |
| 6 | M3 | Port; the second targets in Insn, Object, Link, Mach and Emit (AArch64, Mach-O, COFF) |
| 7 | the trigger of 4.30 | Docs |

At most 100 agents work at one time, integrators and coders together. A seat is filled only while its integrator has a written piece for it, and a program whose done-when is met keeps its integrator and gives up its seats. Research agents stay on call.

## 7. How the work is run

- **Briefs.** Each program's brief, and each piece an integrator gives a coder, is written to the owner's direction, which every brief carries word for word: "Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system."
- **Integrators.** One persistent integrator per program, a session of its own on Opus 5.5, with up to four coder seats it starts and keeps. It gives each coder one module at a time in the order of section 4, merges their branches, mirrors its tree to the yard, builds and tests there through the slot queue, fixes small breakage, and pushes.
- **Coders** write a module and its tests in their own worktree and branch and report what changed, what was not checked and what would prove it wrong. They do not build, push or merge.
- **Between integrators.** A request goes to the other program's inbox at its desk and by message to its integrator directly. A program's interface is the headers under `mir/<program>/include/` and its entries in `ask`; only the owning integrator changes them.
- **To the Coordinator, three reasons only:** a need that requires further design and coding beyond what is written; a successful build of a done-when; a tie over which program a solution belongs in.
- **Desks.** `projects/desks/stx_build/<program>/README.md`, kept true, with `inbox/` beside it.
- **Tests** are written for classes of fault, never for one fix, and compare against the seed wherever the seed can answer.
- **The laptop compiles nothing.**

## 8. The finish line

The owner: "We are not finished until the entire compiler and its supporting infrastructure are able to be reconstructed from a specified seed, including the ability to compile itself, reproduce its own executable under identical conditions, and establish independence from the toolchain it originally replaced."

1. From the published seed and the repository alone, one command builds stage 1, stage 2 and stage 3 on a fresh store, and stages 2 and 3 are identical bytes, on each host.
2. *Removed by the owner's ruling of 2026-12-24 (FOUNDATION.md, ruling 35).* The seed is the Clang 23.1.7 toolchain the owner already ships, with STXlib; no second compiler witnesses the build, no other configuration is supported, and once MIR compiles itself MIR may require MIR.
3. With every Clang and LLVM program removed from the machine, stage 2 rebuilds MIR, STXlib, stx and GUI.Forms, and their tests pass.
4. A clean machine attaches a published distillate and has STX.Build with a GUI.Forms cache in minutes, and builds a GUI.Forms application in a few more.

## 9. Amendments after the critique of the briefs

Nine critics attacked the ten briefs of waves 0 to 2 on 2026-12-23; 88 findings were upheld by a second reader (`results/MIR-critique-briefs.md`), and each is now a binding amendment at the end of the brief it names. Those that change this plan's structure:

- **Core** gains the storable position and origin records, the diagnostic record (`finding`), the `IdentityKind` enumeration with a range per program, and atomics ahead of everything that needs them; `table_hash` is frozen and may appear in stored formats.
- **Front** keeps the diagnostic catalogue tool, the policy and rendering; the record itself is Core's, so programs numbered below Front can report findings as data.
- **Base** holds the generic demand table. **Tree** owns the table of semantic questions and **IR** the table of back-end questions, so programs that do not inherit Tree can still ask and answer.
- **Object** publishes first a dependency-free header of the numeric enumerations every program shares: targets, conventions, thread-local models, section roles and the instruction-set marks of rule 6. It defines one format-neutral reference record and alone maps it to each format's relocation kinds.
- **A question whose answer depends on where it is asked** keeps that point out of its identity and records what it read there as observations, so that an instantiation made in one unit is reusable in another.
- **Boot**: stages 2 and 3 are built by the seed builder driven by a compiler lock written from stage 1, so milestone M2 does not wait for MIR.Build; generated headers are staged by the seed builder and never committed; a program builds against its parents as published on `main`.
