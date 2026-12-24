# Rulings on the briefs of wave 3

2026-12-24, by the Coordinator. These answer the questions the ten briefs of wave 3 put under "For the Coordinator" and the mismatches their cross-check left open. Each ruling is numbered W1 to W92 after the gathered question it answers, and M1 to M15 for the mismatches. `planning/FOUNDATION.md` governs over these; they govern over the briefs. Three questions are the owner's and stay open in the briefs until the owner answers: W4, W53, W78. The principles applied throughout: one owner for one thing; the lower triangle holds, and a program that needs an answer from a program that is not its parent asks a question through MIR.Base by a published kind instead of gaining a parent; nothing STXlib has is rebuilt, and a shortfall is a request of STXlib; nothing is accepted as inert that a person would rely on; what the census of the owner's builds does not use is refused.

## The table of programs

- T1. `mir/object/include/mir/object/ids.hpp`, the dependency-free header of numeric enumerations, is admitted to every program and every module without being a parent (it is in every row).
- T2. Row 17 (IR) admits programs 3 and 4 for one module, `ask`, as rows 9 and 10 admit them per module (M4).
- T3. Row 21 (Priroda) gains parent 17 (W51).
- T4. Rows 24 (Driver) and 25 (Build) gain MIR.Boot's `manifest` module as a parent, for the policy table and the manifests. Driver gains nothing else: rendering, assembly and linking are questions of their owners (W73).
- T5. Row 28 (Forensics) gains no parent (W52, W83, W84).
- T6. Row 31 is added: `mir`, the shipped executable, with no module of its own beyond `main`, whose parents are 24 to 28. It passes the registration entries of programs 25 to 28 to Driver's `start`. `mir-<program>` tools stay as they are (W71).
- T7. Plan 4.11's deferred list gains late-parsed attribute arguments (W14). Plan 4.12 gains `scheme` and `debug`, and its done-when is split as abi.md states (W24). Plan 4.13 gains the module unit, and its done-when is split as sema.md's item 5 states (W15, W38). Plan 4.16 loses header reuse from its `module` module (W38). Plan 4.20's done-when is Mach's first done-when as mach.md states; the roots of setjmp aliasing and of the vectorizer's operand order go to Opt's brief, their machine-level classes staying Mach's (W47).

## Requests of STXlib added

In FOUNDATION.md's order of work these follow R18, in this order.

- R21. A bounded, iterative demangler for the Itanium scheme and the Microsoft scheme (W32).
- R22. Publication of the records of `msvc_abi.hpp` and of the catch clause record that STXlib's Windows exception runtime reads (W32).
- R23. STXlib spells its CRC32 path `target("crc32")` and not `target("sse4.2")`, so that the per-function mark names exactly the instructions used (W40).
- R24. Creating a file with given POSIX permission bits through `files.hpp`'s atomic replacement, and reading the process's file-creation mask. One request, replacing MIR.Link's earlier request for executable bits (W82, M9).
- R25. Reads of the never-moving array (R3) below a published count, concurrent with appends above it, stated as a property and model-checked (W23).
- Where a soft-float or mathematical helper the back end needs is missing from STXlib (binary16 conversions and fused multiply-add below the 256-bit tier, binary128 on AArch64 Linux), it is a request of STXlib's mathematics, numbered when MIR.Mach's integrator lists the exact functions (W46).

## Cache

- W1. Confirmed: immutable delta layers over stacks, class base layers, consolidation at eight. Plan 4.5's assignment by change-frequency class and identity prefix is withdrawn.
- W2, M7. MIR.Base's brief is amended before its layouts freeze with every addition asked: Cache's (a) to (i); context reads; the compound read of a definition's property; one location per file; a translated callee trace stored by reference; the resident's live view; a per-kind nondeterminism flag.
- W3. One home: Cache's paths are the stored traces, through `ResolverOps::path_of`. Traces are not stored twice.
- W4. The owner's. Until answered, `layer` and `distill` are written against a local directory, which every option shares.
- W5. "Distillate" names Cache's attachable stack of layers only. MANIFEST.md's exported description of a package becomes the "export record", and its class `export-invalid`.
- W6. MIR.Boot's yard owns every scheduled job on the build host. MIR.Port and MIR.Forensics supply the commands it runs.

## Front, second part

- W7, M3. One registry of feature slots: their identifiers are in `ids.hpp`; MIR.Base's registry holds them all; MIR.Driver is the one that sets them from a request. Binary conventions stay `ConventionId`; the family is derived. The slots Base lacked are added under one name each, the names being Driver's brief's, and every brief uses those names.
- W8. A `macro_body` variant in MIR.Core's origin kinds, naming a context row.
- W9. `__clang_version__` and `__VERSION__` are the seed's strings: MIR stands as the seed before the owner's code. `--version` prints `clang version 23.1.7` with no prefix on its first line and MIR's own name and revision on the second (Driver's option (a)); the capabilities the `gf` prefix announces are claimed one by one as each exists, by the probes. `-fcf-protection=full` is accepted and sets nothing, `__CET__` is not defined and is a declared divergence, and Driver remarks on it once per request: the owner ruled that protection out on 2026-12-21. `-mbranch-protection=standard` and `-Xclang -cfguard` are slots, implemented before the targets they apply to enter (AArch64 at wave 6, Windows at M6) and refused on those targets until then; neither is ever accepted as inert.
- W10. MIR.Boot establishes from `seed.lock` whether the shipped seed carries the `<arch>-stx-windows-msvc` triples. If it does, the oracle runs under them. If it does not, option (a): the oracle runs under `<arch>-pc-windows-msvc` with the differences the Windows study states, and the Windows profile enters the done-when.
- W11. Accepted: two units' concurrent first use of a header may run its producer twice. Both answers are equal.
- W12. Base's simple resolver keeps one trace.
- M1. Catalogues. A catalogue transcribed from the seed's source (diagnostic kinds, attributes, builtins) is JSON, committed, and transcribed by a tool of MIR.Front's that reads `clang-tblgen --dump-json` output at the pinned revision. A catalogue a person writes (a program's own findings) is in the TOML subset. This is FOUNDATION ruling 7; front.md's format follows it.
- M2. The catalogue's record format and the generator that turns a catalogue into constant arrays move to MIR.Core `finding`, as a host tool of Core, so that every reporting program has it by inheritance. MIR.Front's catalogue tool keeps only the transcription.

## Parse

- W13. As written: `ParseActions` implemented by Sema and Express, with records from a Base-free header of Tree. Parse gains no parent.
- W15. A classification and name-resolution oracle as a MIR.Boot oracle tool on the seed's `libclang-cpp`. Oracle tools are the seed's side and outside STXlib's rules.
- W16, W20, W36, W50. The cross-check's settlements are confirmed: PpToken's fields and the Base-free token-kind header; the extraction of diagnostic kinds as Front's transcription tool; final overriders owned by Sema's `sema.class` and read by Abi; the poll contract in emit.md 3.3. MIR.Boot's census states whether managed code uses call-based thread-local models.
- W17. Reused namespace-scope chunks are keyed by the region digest.
- W18. A deferred slot's record is carried beside the chunk, as origins are, and is not in its identity.
- W19. Tree's `builtin.table` gains the column `operand_syntax`.
- W21. Granted: MIR.Boot's oracle kinds pp-stream, classification and structure projection.
- W22. One `attributes.json`, owned by Parse with every column; Sema reads it.

## Abi

- W24. IR's scalar memory representation moves to MIR.Object `target`. The demangler is STXlib's (R21).
- W25. One table of runtime entry names, in MIR.Object `target`, read by Abi and by IR `interpret`.
- W26. The seed's hash over the root-relative main-file path.
- W27. Debug information on Windows is DWARF in COFF, the same mechanism as on every system, at M6. No CodeView and no PDB.
- W28. Capability C7's fixtures are re-spelt to the six targets.
- W29. MIR.Facts owns C7's join; Abi answers the layout questions it asks.
- W30. Line tables only until M3; then a back-end question answered by MIR.Lower. No side table of the form carries type descriptions.
- W31. Structured exceptions are implemented only if `studies/mir-language-*.md` show the owner's code uses `__try`; otherwise the construct is refused with a finding and nothing is built for it. If built: the scope-table record is defined by MIR.Object `unwind` and filled by MIR.Emit, and the form represents the construct as scope regions with outlined filters.
- W33. The seed's source repository, revision and patch series are recorded in `seed.lock`.

## Sema

- W34. `ask.table` admits never-memoized session entries that take the local context.
- W35. Non-constant variable initializers are deferred chunks: one slot kind in Tree and Parse.
- W37. A fixed C-linkage scope in Tree's identity.
- W39. Sema and Express elaborate dependent declarations and expressions into patterns with recorded obligations, since scopes, lookup and the grammar of expressions are theirs. MIR.Template owns deduction, substitution, instantiation, ordering, constraints and modules, and discharges the obligations at substitution. Template's `pattern` module is the record of obligations and their discharge.
- W41. The gate is the seed's `-fsyntax-only` time; one tenth of it is the objective and is recorded, not gated.

## Mach

- W42. MIR.Object factors `classify` into classification and an exported assignment of argument ordinals.
- W43, M6. object.md is amended: frame operations are supplied by MIR.Emit `frame`; a no-op operation kind; exception-table handler data in place for `.xdata` on the Windows target; section contents as ordered views and fills; Priroda's numbers leave `target`.
- W44. Confirmed: Mach selects outline atomics, thread-local sequences and the poll as calls and pseudo-instructions with `helper.table` contracts, and Emit expands their bytes.
- W45. STXlib's outline helpers on Mach-O and COFF as on ELF.
- W46. STXlib's routine under its standard name where STXlib has one; a request of STXlib where it should; MIR.Runtime's helper library only for what is the compiler's own and no library's. No inline sequence longer than the call it replaces. Windows ARM64 is measured when the owner releases that host.
- W48. A test-only home-slot rewriter, so that tier-1 code executes in tests before `alloc0` exists.
- W49, M11. Insn's rows gain a full-or-merging write column per operand and flag unit.

## Priroda

- W52. Forensics and Facts reach Priroda's judges only as answers through the back-end table. Direct uses are struck.
- W53. The owner's.
- W54. On Windows: bytes and static counts only.
- W55. The stall level is deferred until `order` and `alloc` meet their done-when.
- W56. Callee bounds within a unit first; across units as a question through MIR.Base after M1. Not Opt's.
- W57. Gate: four times `alloc0`'s time per function. Objective: twice.
- W58. MIR-built against seed-built MIR on a fixed corpus, with STXlib's and GUI.Forms' kernels. MIR is not widened to compile LLVM.
- W59. Measured per-class read and write prices. The unreviewed table is not used.
- W60. MIR.Link, from a declared, hashed profile.
- W61. A record of proved trip bounds is added to the form's annotation channel and to Mach's carried channel.
- W62. Priroda's post-allocation component bounds, read by Opt `budget` as an answer.

## Emit

- W63. A question owned by MIR.Front, "the line table of a source", asked by Emit through MIR.Base by a kind and subject encoding published in a Base-only header of Front's. Positions are not written into the form, so a line shifting above a function does not change its body's identity.
- W64. The form gains the slot protector class, the text of `#pragma comment(linker)`, used and retain marks, naked and thunk marks, and the function entity identity.
- W65. The format of `.stxsym` is drafted with STXlib's diagnostics owner through GUI.Forms' Coordinator's queue before Emit's module that writes it is given to a coder. MIR.Link assigns function numbers.
- W66. Emit mints the Windows target's catch-clause constants from landing entries. The form does not know that table.
- W67, M11. One neutral branch relaxation, published by MIR.Insn.
- W68. Confirmed: Emit computes the C13 facts; Forensics gates them against the previous commit.
- W69. `.gehcont$y` is emitted for every landing exactly when the Control Flow Guard slot is set, and never otherwise.
- W70. IR's table gains a unit row answered by MIR.Lower.

## Driver

- W72. Distill class and profile masks in Base's kind registration; a `ToolEntry` in MIR.Core `cli`.
- W74. Each question Driver asks has its kind, subject encoder and projections published in a Base-only module of its owner (Front, Insn, Link), and `driver.assembled` and `driver.image` are split.
- W75. The plug-in words of the census are recognized by plug-in name and set the slot of the native capability that replaces the plug-in. Any other plug-in is refused.
- W76. `-flto=thin` is accepted as a slot that permits work across units. It promises nothing a person relies on.
- W77. Refused: `-march=x86-64-v2`, `-march=x86-64-v3`, `armv8.5-a+nosimd` and `-std=c++17` as whole-unit options. Those measurements and tools stay on the seed.
- W78. The owner's. Until answered, the resident is started explicitly.
- W79. Before Opt registers tiers, `-O1` to `-O3` are answered at the highest registered tier with a remark.
- W80. Every `-std=` but `c++20` and `c11` is refused; the owner's toolchain files state the compile-feature lists so that no probe runs. MIR.Port makes that change.
- W81, M10. Catalogue groups gain the member `costly`.

## Forensics

- W83. Payloads are answers of IR's back-end table with layouts in `FORM.md`. IR publishes `graph.hpp`.
- W84. Normal forms of tokens, trees, layouts and names are answers of questions their owners register, asked through MIR.Base by published kinds. No parent is added and Driver's parents do not widen.
- W85. Withholding is a session question. No forensic variant enters the persistent store.
- W86. A lineage side table beside the form, outside its identity.
- W87. MIR.Link always. The seed's linker is an oracle kind for comparison while the seed exists.
- W88. Only `differ` starts in wave 3.
- W89. A port on `stxlib::mcp` over the same commands, in wave 5, after the command line.
- W90. `export` stays while the seed exists.
- W91, M12, M13. All sent: a monotonic deadline that kills the process group in MIR.Order's `run`, with the outcome `deadline_reached`; MIR.Boot's oracle kinds ir-object, run-checked, link-objects and split-section object, with the others the briefs ask (name-resolution, vtable-layout, demangle, pp-tokens normal form); per-function-section unit objects from Driver.
- W92, M13. Oracle answers are stored under STXlib's own compression. No other codec exists anywhere in MIR; boot.md's storage is changed.

## The other mismatches

- M4. ir.md gains the module `ask` (the generated thunks and `register_ir`), whose parents are Base's `question`, `evaluate` and `demand` and Order's `task`.
- M5. ir.md gains: the generator as a library module `generate`; `graph.hpp`; the additions of W61, W64, W70 and W86; the memory representation leaves for Object (W24).
- M8. core.md gains the sections of R17 to R25 and BLAKE3's place in the order; the origin kinds of FOUNDATION ruling 13 and W8; the report format of ruling 14; `ToolEntry` (W72); the catalogue format and generator (M2).
- M9. link.md gains the library entry, `canonical_link_words` and `LinkObserverOps`, and its request of STXlib becomes R24.
- M14. tree.md gains what Parse, Sema and Abi ask of it, before its three tables freeze: the Base-free header of classification records, `operand_syntax`, the deferred-reference payload, the C-linkage scope, the fragment splice, local-context session entries, the initializer slot kind, and evaluated constants for bit-field widths.
- M15. The plan's table is changed as T1 to T7, and the seed builder's compiled-in copy with it.
