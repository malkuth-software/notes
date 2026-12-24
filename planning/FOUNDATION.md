# MIR's foundation: STXlib

2026-12-24. This document replaces the foundation the plan and the first briefs were written on. It governs wherever a brief, an amendment or the plan says otherwise.

## The owner's rulings

> erm, what are you doing? we have our own json reader in sxtlib, and if you dont dogfood stxlib then there's no point doing MIR, since MIR is supposed to build on top of STX/libc++

> if you want to rewrite or demand certain behaviors of our JSON reader like having an option for it to not allow recursion then that's alright. But I expect everything- everything to use STX's allocator, transcendentals, and to make good use of the available algorithms in it.

The Coordinator had started MIR on a foundation of its own, MIR.Core, with no library header, reading the owner's "accepted on own foundation" of 2026-12-23 as acceptance of that. That reading is withdrawn. What MIR.Core built is the source of several contributions to STXlib listed below; nothing else of it remains in MIR's path.

## The rules

1. **MIR is written on STXlib.** Every allocation in MIR goes through STXlib's allocator. Every container, view, text type, reader, writer, file, thread, wait, process, clock, hash, search, sort, map and mathematical kernel that STXlib provides is used from STXlib. No program of MIR implements a facility STXlib has, in whole or in part, for any reason, including to make MIR easier to compile.
2. **Where STXlib falls short, the shortfall is a request of STXlib,** stated as a behaviour and delivered as a branch of STXlib handed in to STXlib's own integrator through GUI.Forms' Coordinator's queue. MIR keeps a facility of its own only when nothing like it belongs in STXlib by STXlib's own stated scope.
3. **MIR's language is STXlib's.** MIR is written in C++20 under the house style and under every rule STXlib sets for itself and its consumers (`studies/mir-on-stxlib.md`, section 4): failures as data and no exceptions; no `std` type in a public header; the allocator and membrane rules; STXlib's naming. MIR's own code additionally uses no run-time type information, no recursion over data, and no host floating point in target arithmetic. The narrow dialect of the first Core brief, and every ban in it that STXlib's own headers break (constructors and destructors, concepts, variadic templates, the compiler's type-trait builtins), is withdrawn.
4. **libc++ is used as STXlib uses it.** MIR includes a standard header only where STXlib's rules allow a consumer to.
5. **Transcendentals are STXlib's.** Wherever MIR evaluates a mathematical function, in constant folding or anywhere else, it calls STXlib's kernels, which give the same bits on every host. Target arithmetic in formats a host cannot be relied on to have stays in software in MIR (rule 7).
6. **Fingerprints are BLAKE3** by the owner's ruling of 2026-12-23. STXlib has BLAKE2s and SHA-256 and no BLAKE3, so BLAKE3 is a request of STXlib; the study's suggestion of SHA-256 in its place was not accepted and is not followed.
7. **MIR keeps:** the software arithmetic of target number formats (fixed-width integers to 128 bits, unbounded integers, IEEE binary16, binary32, binary64 and binary128 and the x87 format with per-target rules, exact literal conversion), because STXlib's numeric text is for host formats; command-line scanning; the test runner; the stored finding, position and origin records; the allotment of identity kinds; and everything that is compiler or build-database logic. All of it stands on STXlib's types and allocator.

## Requests of STXlib

From `studies/mir-on-stxlib.md`, section 3, with the Coordinator's rulings. Each is one branch of STXlib, written in STXlib's style with STXlib's kind of tests, by MIR's coders, starting from what MIR.Core built and proved where that exists.

| # | Behaviour | Ruling |
|---|---|---|
| R2 | A general arena with marks and a fixed-block pool, over STXlib's allocator | Requested. From Core's `memory` |
| R3 | The never-moving growable array, which exists privately, made public with typed handles | Requested |
| R4 | File mapping: read-only, and shared writable with flush; one fault mechanism on every host | Requested. From Core's `os` |
| R5 | Opening an existing file for reading and writing without truncating it | Requested |
| R6 | Durable rename and directory synchronization | Requested |
| R7 | The change time among a file's facts | Requested |
| R8 | Child processes with a complete environment, a working directory, bytes for standard input, standard output and standard error apart, and the killing of a whole process group | Requested. From Core's `os` |
| R11 | The table hash made public and frozen, so it may appear in stored formats | Requested |
| R12 | Byte-classification kernels over 64-byte blocks at the three SIMD tiers | Requested. From Core's `simd` |
| R14 | A bit set | Requested |
| R16 | A check of a JSON object's members against a set: unknown and missing members refused | Requested; this is the strictness the owner asked of manifests |
| new | BLAKE3, scalar and at the two vector tiers, with an incremental form, against the official vectors | Requested. From Core's `hash` |
| R1 | Reserved address ranges with commit on demand | Not requested. MIR's structures are built from allocator blocks and the never-moving array; nothing reserves address space |
| R9 | Task stacks and switching between them | Not requested now. See below |
| R10 | Multi-lane SHA-256 | Not requested. Fingerprints are BLAKE3 |
| R13 | Priority re-key in the priority queue | Not requested. MIR.Order re-inserts and discards the stale entry |
| R15 | A public exact big integer | Not requested. It stays in MIR's `number` unless STXlib asks for it |

## Tasks run on threads

The first briefs gave every task a stack of its own and a context switch written in assembly. STXlib's stack anchor, stack walker, trace engine and ManagedThread safe points all assume one stack per thread, so that mechanism could only be built inside STXlib, as a deep change. MIR does not ask for it. A task of MIR.Order runs on an STXlib thread; a task that must wait blocks on STXlib's address-keyed wait; the scheduler bounds the number of tasks running at once to the worker count and starts or wakes another when one blocks. A producer is still ordinary straight-line code, and no producer is a state machine. The cost is a kernel switch per park and a thread per parked task; tasks are coarse, so it is accepted, measured in MIR.Order's done-when, and revisited only if the measurement says so.

## The bootstrap

Stage 0 can no longer be one header-free source file that knows nothing but itself. It is, in order: a pinned list of seed-compiler commands, written out in full with no logic, that builds the part of STXlib MIR stands on and the seed builder; then the seed builder, itself written on STXlib, building everything from manifests. The list is generated by the seed builder from the manifests and committed, and a test regenerates it and compares.

The part of STXlib that MIR stands on is `stxlib_state` and `stxlib_boundary` whole and the named subset of `stxlib_algorithms` (`studies/mir-on-stxlib.md`, section 5.2). Building it without CMake must reproduce what section 6 of that study lists: the mathematical kernels compiled twice on x86-64 with different definitions; STXlib's own `math.h` first among system includes; two sources compiled with exceptions; one header generated at configure time; and about eight configure-time probes, each of which becomes a declared fact of the target. STXlib therefore carries a manifest in MIR's format in its own repository, and is the first repository so described.

Milestone M2, MIR compiling MIR, now follows M3: MIR must compile STXlib and the libc++ STXlib uses before it can compile itself. GUI.Forms needs both in any case, so no work is added; two milestones change places.

## What becomes of MIR.Core

MIR.Core's integrator and seats stay. Their work is now, in this order: the contributions to STXlib above, each ported from Core's proven code into STXlib's style on a branch of STXlib; then MIR.Core as it remains, which is `number`, `cli`, `test`, `finding` and the identity rules, rewritten onto STXlib's types. Core's published headers stay on `main` until the programs that would have inherited them are rewritten, and are then removed in one commit.

## Rulings on what the rewrites left open

The ten briefs were rewritten onto this foundation on 2026-12-24 and each rewrite left points undecided. These rulings settle the ones that cross programs. Where neither a brief nor a ruling settles a point, the integrator settles it, records it at its desk and tells the integrators it touches; a point that changes an interface between programs comes to the Coordinator.

**All programs**

1. MIR's own code declares no virtual function. An interface with several implementations is a record of function pointers with a context pointer. What STXlib does in its own headers is STXlib's affair.
2. Every traversal over data runs on an explicit work stack whose storage comes from the allocator, never from the thread's stack, with a stated bound and a refusal when the bound is reached.
3. Failures use STXlib's `OperationResult`, `OperationStatus` and `ErrorRecord` with STXlib's existing kinds: `invalid_argument` for malformed input from outside MIR, including a stored object whose bytes do not match its identity; the limit kind for a bound reached. An outcome that is not a failure is a value in a successful result, in an enumeration the program defines: a cycle among questions, a path that changed during a build, bytes that decode to no instruction, an answer absent under a load order. No new error kind is requested of STXlib.
4. No program waits for STXlib's integrator to merge a request. MIR.Core's integrator keeps, in MIR's clone of STXlib, one integration branch: the pinned STXlib head with every request branch merged in the order written. The yard builds MIR against that branch, and its revision is the pin recorded in MIR's lock. A program whose brief names a request starts when that request's branch is on the integration branch. When STXlib's own `main` carries the requests, the pin moves there and the integration branch ends.
5. A contribution to STXlib is written as STXlib writes: its naming, its result and error types, its way of writing SIMD kernels under its tiers, its conventions for hashers (a finished hasher is left as after reset), its kind of tests. Header placements and names in the briefs are proposals; STXlib's integrator decides them and MIR adapts.
6. Handles into the never-moving array are STXlib's `Identity<Tag>`. No new handle type is added.
7. Every table a person edits and a generator reads (node kinds, questions, builtins, the form's instructions, diagnostic catalogues) is written in the manifest's TOML subset and read through the one reader of `planning/MANIFEST.md`. Tables a tool transcribes from an outside source are JSON, read with STXlib's JSON reader. A generator is a host tool on STXlib.
8. Mathematical functions are folded at compile time only where the call binds to STXlib's kernel under the unit's features, and then with that kernel, so that the folded value is the value the program would compute. Arithmetic proper, in every target format, is MIR.Core `number`.

**Requests of STXlib, added or made exact**

9. R7 also gives the identity and facts of an open file, so that a file swapped between identification and opening is detected.
10. R11 fixes the table hash as a function of bytes read in little-endian order on every host.
11. R17: the reader of `planning/MANIFEST.md`'s TOML subset, yielding STXlib's JSON document. R18: whatever canonical JSON writing STXlib's writer lacks for that specification. R19: an interning index keyed by arbitrary bytes, since names in object files need not be UTF-8. The order of work on the requests is: R2, R3, BLAKE3, R11, R4 to R7, R19, then R8, R12, R14, R16, R17, R18.
12. A mapping of a file that later shrinks is the caller's error; MIR maps only its own immutable files. Requests need serve only Linux, macOS and Windows on the two architectures, and report unsupported elsewhere.

**Core**

13. The stored position is a source-table index and an offset. The origin record gains the kinds the preprocessor needs: scratch text from pasting and stringizing, a pragma operator, the result of a builtin macro, the predefined macros, and the command line. A finding's argument is a kind, a payload length and payload bytes, never a session handle.
14. The program numbers, eight identity kinds per program, and finding identities as the program number times 2^24 plus an index, are ratified as MIR.Core's integrator set them. The test runner writes `ok <name>` and `FAIL <name>`, with times to a separate sink, so that its report is deterministic. The `number` seat continues without waiting for the contributions.

**Order and Base**

15. An evaluation asked from a task runs inline on the asker's thread, as a nested call, unless that question is already in flight on another thread, in which case the asker blocks until it finishes. The questions of a batch are spawned as tasks up to the bound on live tasks and the rest run inline in order. Nesting is bounded: beyond a stated depth the child is spawned on a fresh thread and the asker blocks, so that no thread's stack grows with the depth of the dependency chain. The number of threads therefore follows the parallelism and not the number of waiting evaluations, and the bound on live tasks, 2,048 unless measured otherwise, stays under every host's limit on threads. The objective is a measured overhead per task of at most twenty microseconds on the build host; the decision for threads is revisited if tasks cost more than a twentieth of a cold build's processor time.
16. MIR.Base's integrator fixes the byte layouts of the answer, trace, step and observation records, the trie pages and the empty-trie identity in one document before coders start, and sends it to the Coordinator, who has it attacked before it is frozen. The demand table is an array in MIR.Base, zero at start and filled once by MIR.Driver before any task runs. A kind's epoch covers the STXlib modules its producer inherits, taken module by module from STXlib's manifest, never STXlib as a whole. Names are compared for the ambiguous-probe refusal with STXlib's case folding.

**Boot**

17. The seed's and the witness's lock files keep SHA-256 pins; they pin files that arrive from outside before MIR exists. The source kind follows the extension. STXlib's configure-time header becomes a generator step in STXlib's manifest. STXlib is configured for MIR as static libraries on STXlib's own allocator with tracing off; MIR.Boot's integrator proposes the remaining settings and the per-target facts from section 6 of the mapping study and brings to the Coordinator any that another program can observe. MIR.Boot writes STXlib's manifest and hands it in as a branch of STXlib. The seed builder runs natively on every host, built for it by stage 1. libc++ enters stages 2 and 3 through a manifest of its own; until that exists the seed's prebuilt libraries are linked. The oracle takes Front's lexical profile record and Front's normal form for raw tokens as Front's brief states them, and the corpus records, for every linked program, the seed's expanded linker arguments with root-relative paths.
18. The GNU witness is tried once: if the pinned GNU compiler compiles the part of STXlib MIR stands on without a change to STXlib's source, the witness stands; otherwise it is withdrawn from the finish line and the Coordinator tells the owner.

**Object, Insn, Link**

19. There is one reference record and no separate fixup type. A frame record decoded from `.eh_frame` or compact unwind has its rows as primary and its operations derived where the shape allows; one built by the assembler or decoded from Windows data has its operations as primary. Readers take a mapped view (R4) and writers replace the output file whole and atomically. The shared enumerations are `mir/object/include/mir/object/ids.hpp`. The per-target floating-point rules are data of MIR.Object `target`, in MIR.Core `number`'s record.
20. STXlib's assembly sources reach MIR.Insn's tests already preprocessed, through the oracle, until MIR.Front preprocesses. The padding sequences are observed from the seed's assembler and committed as facts. STXlib's XML reader joins the part of STXlib MIR stands on, for the transcription of Arm's instruction description.
21. MIR.Link refuses LLVM bitcode inputs and reads no Apple text stub; it emits the compact relative-relocation table only when the invocation asks for it; it owns the scan of its own argument language.

**Front, Tree, IR**

22. Front's first modules are, in order, `lex`, `coordinate`, `diagnostic`: the lexer produces the line starts that `coordinate` indexes. Lexer diagnostics are a section of the token array. The table of builtin, attribute and feature names is a data file of MIR.Front's first part, owned by Front's integrator with rows supplied by Tree's; MIR.Tree's catalogue takes its numbers from it. A printer measures and then writes; no growable text writer is requested.
23. MIR.Tree `store` inherits MIR.Core's finding records and not MIR.Front. A floating-point contraction pragma that is not `off` is a diagnostic and none is recorded in a chunk. An empty namespace definition carries its delta in a chunk of its own. A chunk's identity excludes its source and origin tables with its origin array. Type interning begins under one mutex and is measured.
24. MIR.IR keeps the record its rewrite chose, with a third operand in the extension array, and the masked shifts. Exception matching in the interpreter on Windows follows the desk study of the Windows system. MIR.IR's integrator drafts the table of back-end questions, the intrinsic table and the list of STXlib boundary functions the interpreter binds, and sends them to the Coordinator before they are frozen. When every thread of an interpreted program is blocked, the simulated clock advances to the earliest deadline.

**The manifest**

25. `planning/MANIFEST.md` is the specification of format 1 and is published. Its requests of STXlib are the ones numbered here: its S1 (the surface reader) with J2 (positions of values and member names in a document) is R17; its W1 (canonical writing) is R18; its M1 (the member check) is R16. Its J3 is not requested: MIR computes a byte column from the byte offset and the text. MIR.Core's integrator writes these as it writes the other requests; MIR.Boot's `manifest` module holds schema checking and normalization and converts the existing manifests in one commit when the reader is on the integration branch.
26. The manifest gains no per-source options to describe STXlib. Each thing STXlib's CMake build does that format 1 does not express is met another way: the kernels compiled twice become two small sources in STXlib that each select a variant and include the shared text, which is a request of STXlib (R20) and leaves its CMake build working; the two sources that need exceptions are not in the configuration MIR builds; the configure-time header is a generate step; each configure-time probe is a declared fact of the target. MIR.Boot's integrator, writing STXlib's manifest, establishes exactly what remains inexpressible after these, STXlib's own `math.h` ahead of the system's among them, and brings the smallest change of schema that meets it to the Coordinator, who rules before the format moves.

**The membrane**

27. The owner, 2026-12-24: "stxlib's designed to run inside a membrane. we also run inside that membrane. this allows us to override lots of things very intelligently, and to transparently and intelligently insert upgrades later over functions in our own libc." MIR is inside the membrane. Every program of MIR is built as STXlib's own code is built: STXlib's overriding headers stand ahead of the system's; every caller, compiler-emitted calls included, binds to STXlib's implementation under the standard name where STXlib has one; the C library beneath is our own, with LLVM's libc as its fallback, wherever STXlib already stands on it, and whatever STXlib's configuration links on that host until then. MIR follows STXlib here and never gets ahead of it. The manifest's `system_headers` key is the declaration of the membrane's overriding layer, and reaches every MIR program through its dependence on STXlib. Code that MIR compiles for others is inside or outside the membrane by what it links, as today. The seed alone is outside: it is Clang, built statically on LLVM's libc with no glibc.
28. Format 1 gains, by rulings sent to MIR.Boot on 2026-12-24: `system_headers` on a library, with `place` either `first` or `c_library`; `internal_headers` on a library, a private include root shared by the targets of one package; and on a package `rules`, `ordinary` or `house`, and `exceptions`, true or false. Nothing else, and no compile word in any manifest.
29. In the `mir-program` kind the qualifier `stxlib` is admitted in `uses`, naming a library of STXlib's package, resolved by the builder from STXlib's own manifest. The program table gains STXlib as row 0, the parent every program may name. STXlib's revision is pinned in `mir-lock.json` at the root of stx_build as the one repository entry `stxlib`; the seed builder and the yard's mirror take it from there and refuse any other; MIR.Core's integrator moves it by a commit when the integration branch moves. A build is a function of the repository alone.
30. The manifest's open items, ruled 2026-12-24 and written into `planning/MANIFEST.md`: a collision of include names is refused wherever it can be seen and never settled by an order of search, the one admitted repetition being a system header at `first` over the same name at `c_library`; a file under both a `sources` tree and `internal_headers` is an internal header; a library holding any kind of header is not empty; a fragment may not add or alter `system_headers` or `internal_headers`; the words the `house` rules and `exceptions = false` select are one people-edited policy table of MIR.Driver, transcribed from what the owner's repositories build with today; a distillate carries no dependency's `rules` or `exceptions`; installed system headers stand apart from the public include root.
31. From MIR.Boot's draft of STXlib's manifest, ruled 2026-12-24. `system_headers` takes no `when`: a C library's headers for one system are a library of their own, conditioned as a target and at `place = "c_library"`; the overriding layer is another library, unconditioned. `house` is exactly what STXlib's build sets at the pinned revision, transcribed: its warning set as warnings, with thread-safety and dangling as errors. Strict arithmetic (no contraction, no fast-math) is not a word of `house`: it is MIR's rule for every compile under any `rules`. The frame pointer follows the `instrument` slot and the target, as rows of the same policy table. One file under a union of conditions across slots is said with a feature; the format gains no disjunction and the engine no rule that knows a feature of STXlib.
32. R20 is written without a macro that names a namespace: each selector opens `namespace stxlib::math::<variant>` around the kernel's text, which has no namespace or include of its own, and the 256-bit selector carries the target pragma. The format gains no per-source definitions, and STXlib's gate is asked for no exception: the build switches cease to exist and their baseline entries are removed. The proof is every frozen hash of the mathematical suite equal to those of the build before the rewrite.
33. The manifest's last open items, ruled 2026-12-24. The reader compares headers of one kind within one manifest; every collision across kinds or packages is found in layer 3, so each kind of collision has one place of report. The lock of MIR's programs is the format's lock with exactly one entry, whose url is that of row 0 of the program table; it is written by `seedbuild lock --stxlib <revision>` from the yard's mirror and later by `mir lock` to the same bytes; an epoch records STXlib's revision as it records a parent's commit. A `stxlib.<library>` reference names an exported library, and STXlib's libraries stand last in a program image's sequence, in their own order of dependence. A system directory holds system headers and nothing else. The policy table that holds the words of `house` is one file in MIR.Boot's tree, read by the seed builder now and by MIR.Driver later; there are never two.

**The seed**

34. The owner, 2026-12-24, answering three routes put as a, b and c (a static seed on musl; on a full build of LLVM's libc; on our own libc, STXlib's shim and services over the pure half of LLVM's libc): "C." The seed stands on the owner's own libc, as every other product does, and is inside the membrane. This overrules the last sentence of ruling 27 and the static LLVM-libc route sent to MIR.Boot. The owner's ruling of 2026-12-13 governs what that libc is: LLVM's libc "is the audited fallback for gaps and the test oracle for math; it is not a base". What the own libc lacks on Linux for a program the size of the compiler is written as contributions to STXlib and handed in through GUI.Forms' Coordinator's queue. The seed proven on 2026-12-24 stays the working builder until the specified seed exists, and the static rehearsal on musl stays a rehearsal.
