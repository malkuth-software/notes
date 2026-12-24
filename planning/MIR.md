# MIR: the complete plan

Draft 1, 2026-12-23. Written by the Coordinator from the owner's commission (projects `desks/stx_build/coordinator/COMMISSION-2026-12-23.md`), the Codex construction specification, and the eight studies in `studies/mir-*.md`. The owner's words win over everything here. Six questions are open with the owner; this draft is written under the option the Coordinator recommended for each, and section 2 says exactly what changes under another answer.

## 1. What MIR is

MIR is the total compiler system of STX.Build. It accepts C11 and C++20 source and produces linked programs and libraries for x86-64 and AArch64 on Linux, macOS and Windows, with no Clang or LLVM tool in the path. It is one program, `mir`, built from standalone systems that pass work to each other as work orders and keep every answer in one persistent database with the observations that justify it. Priroda is one of its systems.

The five things the owner said are needed map to systems as follows.

| The owner's need | System |
|---|---|
| "A persistent computational database system with dependency tracking and incremental invalidation" | MIR.Base |
| "work-order execution and scheduling systems" | MIR.Order |
| "a feature-addressed cache and applicability resolver" | MIR.Cache |
| "a build configuration and execution engine" | MIR.Build |
| "A analytical forensics system for giving the clues needed for detecting compiler misoptimization" | MIR.Forensics, fed by MIR.Facts |

Out of scope by the owner's ruling: network replication between cache servers; a versioned content-addressable repository and package manager; validation that retained and fresh products are equivalent; languages other than C and C++; architectures other than x86-64 and AArch64; AVX-512; WebAssembly.

## 2. Open questions and what each changes

| # | Question | Drafted under | If answered otherwise |
|---|---|---|---|
| 1 | First end-to-end path | C: own simple back end from the start, plus a test-only export of MIR.IR as LLVM text | A: delete the export module in MIR.Forensics. B: MIR.Mach, MIR.Priroda, MIR.Emit and MIR.Link start two waves later, and MIR.Lower targets LLVM IR first |
| 2 | Objective-C++ (76 files, 26,361 lines) | A: the macOS adapter is rewritten as C++ calling the Objective-C runtime by name; MIR never parses Objective-C | B: add a system MIR.ObjC between MIR.Sema and MIR.Lower. C: MIR.Driver hands `.mm` files to the seed forever on macOS |
| 3 | What MIR is written on | A: its own foundation, MIR.Core, with nothing above the operating system | B: MIR.Core shrinks to a shim over STXlib, and milestone M2 (MIR compiles MIR) moves after M3 (STXlib compiles) |
| 4 | Existing CMake builds | C: our repositories are ported to MIR.Build; an importer reads the graph CMake generates for projects that are not | A: no importer. B: no port; MIR.Build is only an executor |
| 5 | C++ conventions on Windows | C: STXlib's own target, Microsoft names, layout and type information with landing-pad exceptions | A: MIR.IR gains funclets and MIR.Abi a second exception model. B: MIR.Abi carries one scheme only and STXlib's Windows runtime is rewritten |
| 6 | Identity hash | New fast 128-bit content hash in MIR.Core until the owner's Merkle algorithm is located and measured | The hash module is replaced; nothing else changes, because every identity goes through one function |

Assumptions the owner has been told and has not overturned: libc++, libc and the unwinder remain source that MIR compiles behind the STXlib shim; MIR keeps Clang's binary conventions so its objects link with Clang-built ones; MIR gets its own linker, with relinking only what changed left for later.

## 3. Rules that bind every system

1. **The MIR dialect.** MIR is written in C++20 under the house style (`HOUSE_STYLE.md`, notes `main`), narrowed further so that MIR can compile itself early: no exceptions, no run-time type information, no standard library header of any kind, no operating-system header (every OS entry point is declared by us and bound by name), no `thread_local`, no object with a dynamic initializer at namespace scope, no floating-point arithmetic of the host (target arithmetic is computed in software), no variadic templates, no concepts, no partial specialization, no member pointers, no multiple inheritance. Class and function templates over types and integers are allowed. Virtual functions are allowed only where a system publishes a producer interface.
2. **No recursion over data.** The house style forbids recursion over run-time-shaped data. Every parser, tree walk, graph walk, substitution and evaluation uses an explicit work stack with a stated bound and a refusal when the bound is reached.
3. **Failures are data.** Every operation that can fail returns a result record naming what failed and what it left behind. A violated internal invariant stops the process at once through one trap function.
4. **Determinism.** The same inputs give the same bytes on every host, at every worker count, at every cache temperature. Nothing reads an address, a clock, an iteration order of an unordered structure, a thread identity or the host's instruction set. Tables iterate in insertion order. Ties keep incoming order.
5. **One mechanism on every system.** A facility exists on Linux, macOS and Windows through the same code, with only the named OS entry point differing, or it does not exist.
6. **The targets are declared, never detected.** x86-64 at the SSE2 baseline; AArch64 at Armv8.0-A with NEON, register x18 reserved. A function may opt in to AVX2 with FMA by a per-function mark; nothing else widens. The NUC has AVX-512, so a check on emitted code is the only guard against a leak, and it runs on every build.
7. **Arithmetic is strict.** No contraction, no reassociation, no fast-math, no errno-free shortcuts beyond those GUI.Forms already requests. The optimizer has no switch that relaxes this.
8. **Identity as Clang 23.** MIR predefines `__clang__` and `__clang_major__` 23 and the macro set recorded in `studies/mir-runtime-demands.md`, because libc++ chooses data layouts by compiler identity.
9. **Lower triangle.** Systems are numbered in section 4. A system includes headers only of systems above it in that table, and only those listed as its parents. Systems that must call each other in both directions do so by asking questions through MIR.Base, never by including each other. Inside a system the modules are numbered the same way.
10. **Every answer is stored with its observations.** No system keeps a private cache. Anything worth remembering is a question registered with MIR.Base.
11. **The seed is a test oracle, never a part.** Tests may run the seed compiler to compare against. No product path may.
12. **The owner's back-end rules stand.** The rules numbered in notes `planning/DESIGN.md` (one build per platform, no path does more work, no exit gets later, evictions priced, LLVM's preferences replaced by our own) bind MIR.Opt, MIR.Mach and MIR.Priroda.

## 4. The systems, in inheritance order

Nineteen programs. Each is a static library, a command-line tool named `mir-<name>` that exercises it alone, and its own tests. Each has one integrator and up to four coder seats.

| # | Program | Holds | Parents |
|---|---|---|---|
| 1 | MIR.Core | memory, containers, text, hashing, software arithmetic, OS boundary, threads, test runner | none |
| 2 | MIR.Boot | the seed, the seed builder, the build yard on the NUC, stage builds, the fixed point, distillate publication | 1 |
| 3 | MIR.Base | storage engine; questions, observations, traces, invalidation | 1 |
| 4 | MIR.Order | tasks, work orders, scheduler, external processes | 1, 3 |
| 5 | MIR.Cache | features, persistent selectors, applicability, layers, distillates, retention | 1, 3, 4 |
| 6 | MIR.Object | target descriptions, object model, ELF, Mach-O, COFF and archive readers and writers, instruction tables, encoders, decoders, assembler | 1 |
| 7 | MIR.Link | symbol resolution, the three linkers, binary utilities | 1, 6 |
| 8 | MIR.Front | files and coordinates, diagnostics engine, lexer, preprocessor | 1, 3, 4 |
| 9 | MIR.Tree | the typed program tree, entity identity, the question catalogue, the parser | 1, 3, 4, 8 |
| 10 | MIR.Sema | names, declarations, types, conversions, overloads, classes, initialization, C; the C++ binary conventions (layout, names, type information) | 1, 3, 4, 6, 8, 9 |
| 11 | MIR.Template | templates, deduction, substitution, constraints, constant evaluation, modules | 1, 3, 4, 8, 9 |
| 12 | MIR.IR | the intermediate representation, its text form, verifier and interpreter; lowering from the tree | 1, 3, 4, 6, 9 |
| 13 | MIR.Opt | analyses and transformations | 1, 3, 4, 12 |
| 14 | MIR.Mach | machine representation, legalization, selection, calls, frames, the per-function record, emission into objects | 1, 3, 4, 6, 12 |
| 15 | MIR.Priroda | ordering and register allocation | 1, 14 |
| 16 | MIR.Runtime | resource and intrinsic headers, helper library, startup objects, instrumentation runtimes | built by MIR itself; tests need 6, 7 |
| 17 | MIR.Build | the driver, build descriptions, configuration, graph, executor, importer | 1, 3, 4, 5, and every compiler system through questions |
| 18 | MIR.Facts | the fact store and the native checks | 1, 3, 4, 9, 12, 14 |
| 19 | MIR.Forensics | differential runs, bisection, emitted-code review, judges | 1, 3, 4, 6, 7, 12, 18 |

A twentieth piece of work, MIR.Port (GUI.Forms, STXlib, stx and the harness on MIR.Build, and the dogfood loop), starts when milestone M3 is reached and is described in section 7.

### 4.1 MIR.Core

Purpose: the only code every other system stands on, and the only place that touches the operating system. Modules in order:

1. `base`: fixed-width types, the trap, result records, checked integer arithmetic, alignment arithmetic.
2. `os`: declarations of the exact OS entry points used and one implementation per OS behind one interface: reserve, commit and release address space; open, read, write, positioned read and write, atomic rename, file identity, directory listing; map a file read-only; create and join a thread; wait on an address and wake it; a monotonic clock for cost records only; start a child process with pipes; read one environment variable; current directory.
3. `memory`: a chunked bump arena with marks and release to a mark; a page pool; a fixed-block pool. There is no general free. Every structure names the arena that owns it.
4. `containers`: span; fixed buffer; arena-backed growable array; open-addressing table whose iteration order is insertion order; interning table from byte strings to dense identifiers; bit set; sorted array map; bounded work stack that refuses when full; single-producer and multi-producer queues.
5. `text`: byte-string views, UTF-8 decoding and validation, integer and correctly rounded floating-point parsing and printing, formatting into a caller's buffer.
6. `hash`: one content hash of 128 bits with an incremental form, and one seeded-by-constant table hash. Every identity in MIR is the content hash of a kind byte followed by canonical bytes.
7. `number`: two's-complement integers of any fixed width; unbounded integers; IEEE binary32, binary64, binary128 and the x87 80-bit format in software, with all rounding modes and exception flags.
8. `thread`: atomics with spelled orders, a spin-then-park lock, once-only initialization without static constructors, a fixed worker group.
9. `simd`: the three tiers of `stxlib/simd.hpp` (scalar, 128-bit, AVX2 with FMA), one detection and one selection per process, and the byte kernels others need: classification by table, first-difference, first-match, the content hash's lanes.
10. `cli`: argument scanning and response files.
11. `test`: explicit test tables, a runner, golden comparison, a fixed-seed generator.

Done when: every module's tests pass under the seed with the address and undefined-behaviour sanitizers, on Linux x86-64 natively and AArch64 under emulation; the content hash and the software arithmetic agree with independent reference vectors; the hash, the number parser and the classification kernel give identical results at all three SIMD tiers.

### 4.2 MIR.Boot

Purpose: MIR is reconstructed from a specified seed, and until MIR.Build exists something must build MIR. Modules:

1. `seed`: the pinned description of the seed, our Clang 23.1.7 cut gf2 with its runtimes and sysroots, by file hashes; the step that makes it self-contained (it loads the host's libstdc++ today); the request to publish it, since it exists only on the NUC.
2. `manifest`: the line-oriented format every system uses to list its sources, its parents and its tests. It has no conditionals beyond OS and architecture and no computation.
3. `seedbuild`: one C++ file in the MIR dialect, compiled by a single seed command, that reads the manifests and builds any system and its parents in order, in parallel, with a content-keyed object directory. This is stage 0 and remains so forever.
4. `yard`: the layout on the NUC (`~/mir/<system>/`), a low-weight user slice that every build runs in, a two-slot build queue, a pause that freezes the slice without reading any process's command line, the mirror from an integrator's tree to the yard by content, and the rule that no measurement runs beside a build.
5. `stages`: stage 1 is MIR built by the seed; stage 2 is MIR built by stage 1; stage 3 is MIR built by stage 2. Stages 2 and 3 must be identical bytes.
6. `witness`: a second stage 1 built by GCC, an unrelated compiler; its stage 2 must equal the first stage 2.
7. `distill`: publication of a cold-loadable layer set (4.5) to a Git repository or a release, and the script-free bootstrap from it on a clean Linux, macOS or Windows machine and on a GitHub worker.

Done when (first): `seedbuild` builds MIR.Core in the yard from a clean directory with one command, twice, to identical bytes. Done when (last): section 8's finish line.

### 4.3 MIR.Base

Purpose: the persistent computational database. It stores every answer any system computes, the observations each answer rested on, and it decides what must be recomputed when the world changes. Modules:

1. `page`: a single-file store of 16 KiB pages, memory-mapped, with copy-on-write ordered maps (B+ trees) from fixed-width keys to fixed-width records. One writer; any number of readers on snapshots. A commit writes pages, then one of two alternating root records carrying a generation number and a hash, then forces both to disk. After any crash the store opens at the last complete root.
2. `blob`: append-only segment files of bounded size holding content-addressed byte strings, each framed with its identity, kind and length. A segment is immutable once full and is named by its own hash, so two stores that hold the same answers hold identical segment files.
3. `record`: every record carries its content identity and the generation at which it was last touched. These two fields are the whole of the trust model: a record is what its identity says, and the touched generation orders retention.
4. `history`: superseded answers remain addressable until a byte budget is exceeded; eviction removes the answers with the least avoided cost per byte first; an evicted answer's selector path is kept so that the answer is recomputed, not rediscovered. An answer that becomes useful again is promoted by touching it.
5. `question`: a question is a registered kind, the epoch of the rule that answers it, and a subject key. An observation is a typed read: a file's content by logical path, the outcome of a name probe in an ordered list of directories including the directories that did not have it, one feature slot, one environment value, or the projection of another question's answer. A trace is the ordered list of observations one evaluation made, each with the hash of the value seen.
6. `evaluate`: to answer a question in a view of the world, first consult the session's memo, then the resolver interface (which MIR.Cache implements), and only then start the producer as a task, recording its observations. A parent observes a child through the hash of the projection it read, so a child that is recomputed to the same projection does not disturb its parents. Under an identical prefix of observations the next observation must be the same; a producer that violates this is reported and its question is never reused.
7. `invalidate`: when the view changes, an answer is revalidated by replaying its trace in order and stopping at the first observation whose value differs. Cost is the length of one path, not the number of stored variants.

Done when: a model check of the commit protocol finds no interleaving of crash points that loses a committed generation or exposes a partial one; a generated workload of questions with random dependency graphs and random edits always returns the answer a from-scratch evaluation returns, while re-running only producers whose observed values changed; kill-at-random-point tests reopen cleanly.

### 4.4 MIR.Order

Purpose: every action in MIR is a work order, executed as a task. Modules:

1. `task`: a task is a step function, a frame stack in its own arena, and a state. A step returns done, needs these questions, or yield. No task blocks a worker.
2. `schedule`: a fixed group of workers with per-worker queues and stealing. A parked task records what it waits on. Before parking, the waits-for chain is walked; a cycle is returned to the asker as a cycle result, which language rules then judge. Equal questions in flight are joined to one producer. Priority is the remaining critical path, estimated from the costs stored with earlier traces of the same question.
3. `order`: the order record (operation, subject, features, permitted producers, tier, cost bound, cancellation) and the operations `resolve`, `plan`, `build`, `check`, `load`, `distill`. An order that only fetches never compiles. Orders are costed at tiers: tier 0 delivers a correct product at least cost, higher tiers spend more to improve it, and a caller states the tier it needs.
4. `process`: running an external program as a task with declared inputs and outputs, captured output and a recorded exit.
5. `resident`: keeping one `mir` alive between requests with its memo warm, and accepting later requests over a local pipe. Last, and optional for every milestone.

Done when: results are byte-identical at 1, 2, 4 and 8 workers over generated task graphs including cycles, cancellation and joined producers; no generated graph deadlocks; the critical-path order measurably beats arrival order on a recorded graph.

### 4.5 MIR.Cache

Purpose: an answer computed once is found again wherever its observations hold, on any machine, without searching variants. Modules:

1. `feature`: the registry of feature slots. A slot is a permanent number with a typed value: language and dialect, target architecture, target OS, binary conventions, arithmetic contract, optimization tier, instrumentation, debug policy, deployment floor, and registered project features. A feature set is a complete assignment and has an identity. Slots are never reused.
2. `selector`: for each question, a persistent decision structure rooted at the question: each node names the next observation, each edge is the hash of a value observed, each leaf is an answer with its cost. Finding an answer evaluates only the observations along one path. The set of feature slots on a path is that answer's mask; two requests that differ only in slots off the path share the answer.
3. `portable`: observations are spelled so that they hold across machines: files by content and by path relative to a declared root, tools by content, never by absolute path, host name, time or user.
4. `layer`: a store may be opened over read-only layers. A lookup tries the local store, then each layer in order. A layer is a directory of immutable segment files and one index; attaching it is mapping it.
5. `distill`: given roots and a closure profile (run, consume, test, reuse, rebuild), write the closure as a layer whose segments are grouped by how often their contents change, so that successive distillates of one project share most segment files and Git or rsync moves only the new ones.
6. `retain`: the byte budget, promotion and eviction policy of 4.3 applied across layers.

Done when: the four-row example of the construction specification (section 03.04: a rule that reads the borrow mode and consults the target conventions only when checking is on) yields three answers for four feature sets; an answer built on one machine is used on another with different absolute paths; a distillate attached on a clean machine answers a build order with no producer run; the second distillate after a one-file change adds only segments proportional to the change.

### 4.6 MIR.Object

Purpose: everything about the targets that does not depend on a source language. Modules:

1. `target`: for each of the declared targets, the data layout, the register sets and their classes, the C calling conventions (System V x86-64, AAPCS64, Apple's AArch64 variant, Windows x64, Windows AArch64), stack rules, thread-local access models, and the numbers Priroda prices with (`studies/mir-priroda-inventory.md`, "Numbers that define the generic targets").
2. `insn`: one declarative table per architecture describing every instruction MIR may emit or must accept from assembly: operands, encodings, flags read and written, memory behaviour, and cost class. The encoder, decoder, assembler and selector are all generated from this table by a host tool written in the MIR dialect.
3. `encode` and `decode`: bytes from instructions and back, for x86-64 (baseline, SSE2, and AVX2 with FMA) and AArch64 (base, NEON, and the SHA and CRC forms the intrinsics use).
4. `model`: the in-memory object: sections, symbols, relocations, groups, with nothing format-specific.
5. `elf`, `macho`, `coff`, `archive`: a reader and a writer for each, deterministic to the byte, including the import-library forms.
6. `asm`: an assembler for the `.S` dialects STXlib uses (GNU syntax for both architectures, Intel syntax on x86-64, macros, unwind and Windows unwind directives) and for inline assembly.

Done when: for every instruction form in the tables, over generated operands, the encoder's bytes equal the seed assembler's and the decoder inverts the encoder; every writer's output is accepted by the seed's linker and reader and re-read by our reader to the same model; STXlib's assembly files assemble to the same sections as under the seed.

### 4.7 MIR.Link

Purpose: turn objects and archives into programs and libraries. Modules: `resolve` (one deterministic symbol resolution core: order, strength, archives pulled whole or on demand, groups, visibility, exports, the recorded reason each definition won); `live` (reachability from roots, with the reasons kept); `layout` (section and segment placement, function order from measured call counts on every format); `elf` (static, position-independent and dynamic executables, shared objects, version scripts, thread-local relaxations, exception frame index); `macho` (both architectures, chained fixups, unique compact-unwind entries, linking against system libraries by name with no Apple file, exported symbol lists, the ad-hoc signature AArch64 requires); `pe` (import libraries from definition files, whole-archive, thread-local directory, unwind data, resources and manifests); `tools` (the roles of ar, lib, dlltool, nm, strip, objcopy, rc and mt that the census found in use, and a symbol and section dump for MIR.Forensics).

Done when: programs the seed's compiler produced as objects, linked by MIR.Link, run and behave as when linked by the seed's linker, on each format; the three defects our LLVM patches fixed in Mach-O output are absent by construction and are permanent tests; outputs are byte-identical across runs.

### 4.8 MIR.Front

Purpose: turn files into preprocessed token streams, understood once. Modules:

1. `file`: every read of the file system is an observation: content by logical path, and a name probe across an ordered list of directories that records each directory tried. Content is mapped, not copied.
2. `coordinate`: positions are stored as offsets within a content identity; lines, columns and presumed locations are computed on demand. Meaning never depends on a position, so moved text invalidates positions only.
3. `diagnostic`: stable diagnostic identities, severities set by policy, notes, fix ranges, deterministic ordering and rendering, with a mapping table from Clang's warning names.
4. `lex`: translation phases 1 to 3 and tokenization by bit-parallel classification over the SIMD tiers: classify bytes into planes, derive token boundaries by bit operations with carries across blocks, and fall to an exact scalar continuation for the residue (raw strings, line splices, universal character names). The product for a file is one compact token array keyed by content and the lexical profile alone.
5. `prep`: the directive interpreter. Preprocessing a file is a function of the macro definitions it tested, the includes it resolved and the pragma state it read; all are recorded as observations, so the result (its token runs referring into source token arrays, its materialized expansions with origin chains, the macro changes it leaves, its include edges) is reused in any translation unit where those observations hold. It implements everything `studies/mir-runtime-demands.md` lists under the preprocessor, including the attribute pragma libc++ issues at every `namespace std`.

Done when: for every file of libc++, STXlib, stx and GUI.Forms under every configuration in the census, the token stream after preprocessing equals the seed's (`-E` compared token for token); the lexer's three tiers agree on all of them and on generated adversarial input; a header included from two units with the same observations is preprocessed once.

### 4.9 MIR.Tree

Purpose: the contract between the parser and every semantic system, and between semantic systems. Modules:

1. `store`: the typed tree is held in chunks, one per top-level declaration or instantiation. A chunk is flat arrays of fixed-size nodes addressed by 32-bit indices, with side arrays for rare data. Nothing in a chunk is a pointer.
2. `entity`: a stable identity for every declared thing, derived from its scope path, name and signature, and for internal-linkage things from the unit too. A chunk's identity is the hash of its canonical content with every reference replaced by the referenced entity's identity. Equal declarations in different translation units therefore have equal identities.
3. `schema`: node kinds for types, declarations, expressions, statements, templates and their arguments, for C11 and C++20, keeping written form and canonical form apart, and keeping a pattern and each of its instantiations linked both ways.
4. `ask`: the catalogue of questions through which semantic systems call each other, each with its subject, its answer schema and its owner: classify a name at a point; look a name up in a scope with a lookup kind; the members and bases of a class; complete a type; the layout of a record on a target; the candidate set and the winner of a call; a conversion sequence; deduce arguments; instantiate a declaration or a definition; whether a constraint is satisfied; the value of a constant expression; the checked body of a function; the lowered body of a function at a tier.
5. `print`: canonical printing of types, signatures and entities, and a tree dump in the JSON projection the harness reads today.
6. `parse`: a non-recursive parser for C11 and C++20 over preprocessed tokens. It keeps an explicit stack of grammar states, resolves the grammar's ambiguities by asking `classify` and by bounded tentative parses with a token mark and an arena mark, and produces untyped syntax per declaration for the semantic systems to elaborate. Function bodies and class member bodies are skipped by delimiter matching and parsed on demand.

Done when: every declaration in the preprocessed corpus parses, with an oracle for classification taken from the seed's tree dump; printing a parsed tree and reparsing it is a fixed point; chunk identities are equal across units for the same header content and unequal after any token change inside.

### 4.10 MIR.Sema

Purpose: the meaning of C and of non-template C++. Modules in order: `type` (interned canonical types, qualifiers, completeness); `abi` (record layout, virtual table layout, name mangling, type information and exception type records under the Itanium conventions and under STXlib's Windows target; the demangler); `scope` (scopes, declarations in source order, visibility intervals, using relationships, hiding); `lookup` (unqualified, qualified, argument-dependent and member lookup, returning the winner, the losers that mattered and the places searched that had nothing, each as an observation); `declare` (declarators, linkage, redeclaration, attributes including the semantic ones GUI.Forms depends on, enumerations, namespaces); `class` (members, bases, access, special members and their triviality, virtual functions, overriding, friends); `convert` (standard and user-defined conversion sequences, reference binding, value categories); `overload` (candidate sets, ranking, operators); `express` and `state` (every expression and statement form, lifetime of temporaries, cleanups, exceptions specifications); `init` (every initialization form, aggregates, designated initializers, large generated tables without quadratic cost); `c` (the places C11 differs).

Done when: the typed tree MIR builds for the non-template corpus agrees with the seed's on the type of every expression, the entity every name resolves to, every implicit conversion and every chosen overload, as extracted from the seed's tree dump; all layouts, virtual tables and mangled names agree with the seed's on generated class hierarchies for every target.

### 4.11 MIR.Template

Purpose: everything that is computed at compile time. Modules: `pattern` (checked dependent definitions with names bound at the definition where the language says so, and deferred obligations recorded); `deduce` (deduction from calls, from types, from partial specializations; class template argument deduction); `substitute` (substitution over the tree by explicit work stack, with failure as a value inside deduction and as a diagnostic outside it); `instantiate` (specializations materialized from the selected pattern and canonical arguments on demand, at declaration or definition completeness, explicit instantiation, joined across concurrent demands, each instantiation a chunk whose identity does not depend on which unit asked); `order` (partial ordering of templates and of constrained declarations); `constrain` (normalization, satisfaction, subsumption, with a negative result stored and invalidated like a positive one); `evaluate` (the constant evaluator: an abstract machine over the tree with an abstract store of objects, subobjects, lifetimes and pointer provenance, target arithmetic from `number`, heap allocation during evaluation, step limits as results); `builtin` (the type-trait and other intrinsics libc++ needs with no fallback); `module` (C++20 named modules, whose interface files are simply database answers, and header reuse: a header's declarations are taken from the database in any unit where the observations of its chunks hold).

Done when: libc++'s headers parse and instantiate as used by STXlib, stx and GUI.Forms, with every `static_assert` in those trees agreeing with the seed; libc++'s own test files for the type traits and for constant evaluation give the seed's verdicts; an instantiation demanded by a second unit is found, not recomputed.

### 4.12 MIR.IR

Purpose: one representation between meaning and machines. Modules:

1. `form`: functions of basic blocks in static single assignment form over integers of 1 to 128 bits, the four float formats, pointers and vectors of 128 and 256 bits. Aggregates live in memory. An instruction that carries a no-overflow or in-bounds promise has undefined behaviour when executed with operands that break it; there is no deferred undefined value, so moving such an instruction to where it may execute more often requires dropping the promise. Reading uninitialized memory yields unspecified but stable bits. Calls name a calling convention. Exceptions are calls with a second successor leading to a landing block that lists what it catches and whether it cleans up: one exception form for every target. Every instruction carries an origin: source range and inlining chain.
2. `text`: a readable form with a parser and printer that round-trip exactly, so every later system is tested from text without a front end.
3. `verify`: the invariants of the form, checked after every producer.
4. `interpret`: an interpreter with a checked memory model. It is the reference meaning of the form: front-end output is run in it before any back end exists, and a transformation is judged by running the function before and after on the same inputs.
5. `lower`: from the typed tree to the form: expressions, statements, object lifetimes and cleanups, constructor and destructor variants, virtual calls and thunks, virtual tables and type information as data, guarded statics, thread-local access, atomics, the intrinsics, and calls classified for the target's C conventions with the classification written explicitly into the signature.

Done when: the C conformance programs and the non-GUI test programs of STXlib, lowered and interpreted, behave as when compiled by the seed; text round-trips over all of them; the verifier rejects each of a generated set of malformed functions for the stated reason.

### 4.13 MIR.Opt

Purpose: fewer instructions and fewer stalls without changing meaning, priced as the owner prescribed. Each transformation is an action with a number, prerequisites, the facts it invalidates and the work it adds and removes. Actions are applied in a recorded sequence so that any one can be withheld by number. Modules: `analyse` (dominators, loops, liveness, alias and escape, value ranges, effect summaries per function composed bottom-up over the call graph, each summary a bound in the sense of DESIGN.md: a lower bound always, an upper bound sometimes); `simplify` (promotion of memory to values, scalar replacement, folding with target arithmetic, algebraic rewrites from a rule table, dead code, common subexpressions, control-flow cleanup); `interprocedural` (inlining and specialization judged by realized cost, devirtualization of final calls, dead argument and dead function removal); `loop` (invariant motion, induction simplification, strength reduction, unrolling of small fixed loops); `memory` (dead stores, redundant loads across provably non-interfering stores, block copies); `vector` (loop and straight-line vectorization at 128 bits, and at 256 bits only inside functions marked for AVX2 with FMA, never reassociating floating point); `budget` (the two-way pass of the owner's theory: accumulate costs from the leaves of the call graph upward, then allocate the budget from the top downward).

Done when: every action, on every function of the corpus, leaves the interpreter's behaviour unchanged on generated inputs; the counting judge shows instructions no higher than the seed's `-O2` on the twelve Clang-sized files compiled from GUI.Forms and STXlib, and then no more cycles.

### 4.14 MIR.Mach

Purpose: from the form to object code. Modules: `mach` (the machine representation: target instructions over virtual and physical registers, with the explicit legality edges Priroda requires); `call` (argument and return placement for each convention, variadic calls, tail calls); `select0` (tier 0: each form instruction expands to a fixed sequence with every value in memory; this is the correctness baseline and the fastest compile); `select1` (tier 1: legalization and pattern selection generated from the instruction tables, keeping competing address modes and flag-setting forms as offers where a later choice can reverse the preference); `frame` (stack layout, prologue and epilogue, stack probes, the stack protector); `record` (one complete per-function record from which unwind tables in each format, the exception tables, debug line and frame information, and STXlib's symbol section are all derived; nothing downstream re-derives any of it); `special` (function tracing with its exact register and symbol contract, safe-point polls of ManagedThread at conventions version 2, outline atomics by STXlib's names, thread-local sequences); `emit` (encoding through MIR.Object, branch relaxation, literal and jump tables, relocations, sections, groups); `review` (per-function facts at emission: frame size, loops, spills and reloads, unwind class against `noexcept`, a body hash; for every target).

Done when: every program of 4.12's list, compiled at tier 0 and linked by MIR.Link, runs correctly on Linux x86-64 natively and AArch64 under emulation; tier 1 passes the same and the four known miscompile cases from our patch series; the emitted-code check finds no instruction outside the declared baseline.

### 4.15 MIR.Priroda

Purpose: the order of instructions and the registers they live in. It takes in, unchanged, the engine in `priroda/` (8,271 lines, no LLVM), and the two LLVM-free cores now on branch `registers`: the gate (pricing, judging, the legality check, the eager buncher, backwards placement and slide) and the budget solver (one cut per value, prices, cost curves, two levels). Modules: `supply` (the ten interfaces of the inventory study, built from MIR.Mach's representation); `alloc0` (a simple allocator for tier 1 bring-up, correct before clever); `order` (the d order and demand shaping); `alloc` (the budget allocator for both architectures, with the per-kind prices of retirement and wait the owner asked for on 2026-12-23, each price an interval over the family and the plan required to hold at both ends); `judge` (the counting judge and the repeat-proof timing judge, rebuilt to run on every OS, starting with Linux performance counters on the NUC).

Done when: output is legal by the independent check on every function; against `alloc0` and against the seed's allocator, weighted spills, reloads, copies, recomputations and saves are no higher; the timing judge's spread across three separate runs lies within its own error; then instructions and cycles are no higher than the seed's on the twelve files.

### 4.16 MIR.Runtime

Purpose: what a compiled program needs that the compiler must bring. Modules: `resource` (the freestanding headers); `intrinsic` (the 481 intrinsics in use, as headers over MIR builtins); `helper` (the arithmetic and other routines generated code calls, by the exact names and register contracts STXlib expects, omitting those STXlib supplies); `start` (startup and termination objects for Linux, replacing GCC's); `check` (instrumentation for the checked build: first by the entry points of the existing sanitizer runtimes, which MIR compiles from source, so that GUI.Forms' sanitized test gate keeps working; then a mode built on STXlib's allocator, which removes the allocator conflict that blocks the owner's interceptor port).

Done when: a C++ program using exceptions, thread-locals, 128-bit arithmetic and atomics, compiled and linked by MIR alone, runs on each target with no library from GCC or LLVM's compiler runtime; the sanitized STXlib tests run and report as under the seed.

### 4.17 MIR.Build

Purpose: one command from a repository to its products, and a no-change rebuild that costs one lookup. Modules: `driver` (a command line compatible with the surface the census recorded for the compiler, the three linker flavours and the utilities, including the identity lines scripts parse; it turns an invocation into a compile order); `describe` (the build description: targets, sources, features, predicates over features, rules for custom actions with declared inputs and outputs, host tools built for the machine that runs them; a description is data, with no loops or functions, and generated lists come from actions that emit description fragments, loaded in discovery waves); `configure` (resolving a request to one complete feature set, once); `graph` (the minimum set of actions for the requested products, with test obligations kept apart from build obligations); `execute` (actions as questions: a build is asked of MIR.Base, so an unchanged tree is one lookup and an edited file re-runs exactly the producers whose observations changed, down to the declaration); `import` (reading the graph CMake generates, for projects not ported); `explain` (why each thing was rebuilt, from the first differing observation).

Done when: MIR builds itself through MIR.Build with `seedbuild` no longer needed past stage 0; a no-change rebuild of GUI.Forms completes in under a second; the numbers in `studies/mir-build-cache-baseline.md`, "The numbers to beat", are each beaten.

### 4.18 MIR.Facts

Purpose: the program facts that Clang plugins, clang-tidy, tree dumps and object dumps supply today, as native answers. One fact store keyed by entity identity replaces the five separate call graphs. The eighteen capabilities C1 to C18 of `studies/mir-plugin-capabilities.md` are its contents, each built where its facts first exist: unit facts and source maps in MIR.Front; annotations, entity identity, typed expression facts, record facts and the native diagnostics (among them the dangling-reference and thread-safety analyses GUI.Forms enforces as errors) over MIR.Tree; per-function control flow and data flow, the effect-program verifier, the literal-to-sink flow with its table, and the whole-program graph with its exception, coverage, recursion and allocation judges over MIR.IR; emission-time facts and metadata sections over MIR.Mach. Each check is a producer whose findings are answers, so a check re-runs only where its facts changed. A mapping table carries today's rule identifiers.

Done when: each capability passes the fixtures the study names for it, with baselines re-spelled against MIR identities.

### 4.19 MIR.Forensics

Purpose: clues. When MIR's output is wrong or poor, a person is told where and why with the smallest evidence. Modules: `differ` (compile the same unit with MIR and the seed, run both, compare behaviour; and for the front end alone, compare trees and preprocessed tokens); `swap` (link a program from MIR's objects with one unit or one function taken from the seed's, and search for the smallest swap that changes behaviour; possible because MIR keeps Clang's binary conventions); `withhold` (search the recorded sequence of optimization actions for the first one whose removal changes behaviour); `reduce` (shrink a failing input by declarations, then statements, then tokens); `trace` (for any emitted instruction: the form instruction, the source range, and the decisions that kept it); `export` (MIR.IR printed as LLVM text for the seed's back end, test-only, to tell front-end faults from back-end faults and to run GUI.Forms' tests before MIR's back end is mature); `review` (the owner's three checks, on every target and silent until they matter: a spill inside a call-free innermost loop, the same address reloaded every iteration around a store that cannot interfere, unwind machinery in a path that cannot throw); `judge` (bytes, instruction counts and repeat-proof timing, shared with MIR.Priroda).

Done when: each tool finds a planted fault of its kind in a generated program and names it; the differ runs on every commit of every compiler system over the corpus.

## 5. Milestones

| | Milestone | Reached when |
|---|---|---|
| M1 | A program runs | a C program passes through Front, Tree, Sema, IR, Mach at tier 0, Object and Link, and runs on the NUC |
| M2 | MIR compiles MIR | stage 2 and stage 3 are identical on Linux x86-64; possible early because the MIR dialect needs no library header |
| M3 | The libraries compile | libc++ as used, STXlib and stx build and pass their tests |
| M4 | GUI.Forms compiles | GUI.Forms and its tests build on the NUC and the tests run after every MIR commit |
| M5 | Good and fast | output no worse than the seed's by the judges; the numbers to beat are beaten |
| M6 | Everywhere | AArch64 Linux, macOS and Windows as targets; macOS and Windows as hosts; a GitHub worker bootstraps from a distillate |
| M7 | Independent | section 8 |

Under question 1's option C, GUI.Forms' tests can run on MIR's front end through `export` before M1's back end is mature, which is the earliest dogfood available.

## 6. Waves

A system starts when the code it inherits exists and builds, so each piece is written against real code.

| Wave | Starts when | Programs started | Integrators running | Coder seats (at most) |
|---|---|---|---|---|
| 0 | the owner has ruled | Core, Boot | 2 | 8 |
| 1 | Core builds in the yard | Base, Order, Object, Front, Forensics (`differ`, `judge`) | 7 | 28 |
| 2 | Base and Order build; Object writes ELF | Cache, Link, Tree, IR (`form`, `text`, `verify`, `interpret`) | 11 | 44 |
| 3 | Tree's schema and catalogue are fixed; IR's form is fixed | Sema, Template, IR (`lower`), Mach, Runtime, Facts | 16 | 64 |
| 4 | M1 | Opt, Priroda, Build | 19 | 76 |
| 5 | M3 | Port; AArch64, Mach-O and COFF seats in Object, Link and Mach take their second targets | 20 | 80 |

A seat is filled only while its integrator has a written piece for it. Research agents stay on call and are not counted.

## 7. How the work is run

- **Integrators.** Each program has one persistent integrator, a session of its own on Opus 5.5, with up to four coder seats it starts and keeps. It gives each coder one module at a time in the order of section 4, merges their branches, mirrors its tree to the yard, builds and tests there through the slot queue, fixes small breakage, and pushes `mir/<program>` and then `main`.
- **Coders** write a module and its tests in their own worktree and branch, and report what changed, what was not checked and what would prove it wrong. They do not build, push or merge.
- **Between integrators.** An integrator that needs something from another program writes it to that program's inbox at its desk and messages its integrator directly. Interfaces are the headers under `mir/<program>/include/`; only the owning integrator changes them.
- **To the Coordinator, three reasons only:** a need that requires further design and coding beyond what is written; a successful build of a done-when; a tie over which program a solution belongs in.
- **Desks.** `projects/desks/stx_build/<program>/README.md` is each integrator's desk, kept true; `inbox/` beside it takes other integrators' requests.
- **Tests** are written for classes of fault, never for one fix, and compare against the seed wherever the seed can answer.
- **The laptop compiles nothing.**
- **MIR.Port** (from M3): build descriptions for STXlib, stx, GUI.Forms, its tests, the harness and the devkit; the dogfood loop that builds and runs GUI.Forms' tests after every MIR commit; the macOS adapter's rewrite, which changes GUI.Forms' sources and is therefore agreed with GUI.Forms' Coordinator first.

## 8. The finish line

MIR is finished when all of the following hold, in the owner's words "reconstructed from a specified seed, including the ability to compile itself, reproduce its own executable under identical conditions, and establish independence from the toolchain it originally replaced":

1. From the published seed and the repository alone, one command builds stage 1, stage 2 and stage 3, and stages 2 and 3 are identical bytes, on each host.
2. Stage 2 built from the GCC witness equals stage 2 built from the seed.
3. With every Clang and LLVM program removed from the machine, stage 2 rebuilds MIR, STXlib, stx and GUI.Forms, and their tests pass.
4. A clean machine attaches a published distillate and has STX.Build with a GUI.Forms cache in minutes, and builds a GUI.Forms application in a few more.
5. Then: documentation on the M4 in GUI.Forms' style, and STX.Build's own repository moves onto STX.Build.
