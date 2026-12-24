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

## Second set, after the rulings were applied and checked

2026-12-24. These answer what the editors could not write without a choice and what the two checkers found. Where one contradicts a ruling above, it says so and governs.

- S0, standing. A name, a signature, a field order, a numeric width, a kind ordinal, or a registration value (a distill class, a profile mask) that a brief leaves unwritten is settled by the integrator of the program that owns it, written in that program's public header and its desk, and told to the integrators of the programs that use it. It comes to the Coordinator only when two integrators disagree or when settling it would move a thing from one program to another. A brief that says the Coordinator names such a point is corrected to say this.

**The table**

- T8. Rows 7 (Insn) and 8 (Link) admit programs 3 and 4 for one module each, `ask`, as row 17 does. `insn.assembled` and `link.image` are registered there. Driver asks them, `driver.assembled` and `driver.image` cease to be Driver's kinds, and Driver includes no module of Object, Insn or Link beyond registration and `kinds` headers. This completes T4 and W74.
- T9. A program that answers questions other programs ask publishes one module `kinds`: headers only, including nothing but MIR.Base's headers, MIR.Core's and `ids.hpp`, holding each such question's kind, subject encoder and projections. A `kinds` module is admitted to every program that inherits MIR.Base without its program becoming a parent; a manifest names it in `uses` as `<program>.kinds`. This covers `front.kinds`, `insn.kinds`, `link.kinds`, `driver.kinds`, and the per-owner headers that IR's and Tree's generators emit.
- T10. An include of `ids.hpp` or of a `kinds` module is a header input of the including module's epoch.
- T11. The plan gains row 0 (STXlib, FOUNDATION ruling 29) and loses its text from before the foundation: row 1's holdings, rule 1 of section 3, and every sentence FOUNDATION.md supersedes. Its sections 4.6, 4.16, 4.17 and 4.22 follow W24, W25, W39, W43 and X24. Row 2 says `stages` runs `mir` (row 31).

**Rulings**

- X1. `Location`, a root name identity and a root-relative path, is defined in MIR.Core `finding`. Front, Link and Driver use Core's.
- X2. `-mgeneral-regs-only` sets a slot named `general_registers_only`. The slot enumeration is in `ids.hpp`; its type name and width are Object's integrator's with Base's and Driver's (S0).
- X3. MIR.Sema registers `sema.ast_normal_form`, the tree's normal form of a unit. Tree's dump and the oracle's normal form are flat: one record per node with a reference to its parent, so no document is deep, and no request is made of STXlib for a deeper writer. Tree registers no kind of its own; `register_tree` registers its tool name and catalogue.
- X4. The array of epochs is generated by an `@epochs` step in the manifest of each executable that opens a store (row 31, and a `mir-<program>` tool that does) and is passed to `start` in its request. Driver's library includes no generated header of epochs, so each executable has one definition.
- X5. MIR.Front registers `front.policy_groups` (subject: the policy words in command order; answer: the costly groups not ignored, with their effective severities) and `front.findings_rendered_free` (findings that belong to no unit). Every rendering question is a session question and is never stored, since its answer holds line numbers and root-relative paths.
- X6. `front.line_table`'s subject is the unit facts identity with a source's content identity, one row per instance of that file in the unit. MIR.Lower's unit row carries the unit facts identity, from which Emit forms the subject. The subject of the token normal form is the unit facts identity. The unit facts are Front's kind; Driver's kind 193 for them is withdrawn.
- X7. No request of STXlib for performance counters: a facility on some systems only is not STXlib's. Counters are measured by the yard, with a pinned external tool, and enter Priroda's judge as declared, hashed inputs. `judge_counts` is a job of the yard whose commands MIR.Priroda supplies: W6's owners are `port`, `forensics` and `priroda`. A judge's verdict is not an answer; Forensics and Facts read only `priroda.body`'s projections.
- X8. W26 is reversed. The Microsoft anonymous-namespace hash is BLAKE3, truncated, over the root-relative main-file path. Names of internal linkage need not equal the seed's; the oracle comparison normalizes them as a declared divergence. No request is made for the seed's hash function.
- X9. Requests of STXlib. R19's statement includes finding and inserting with a caller-supplied hash. R20 stands after R18 and before R21. R24 is restated: a flag `executable` on `files.hpp`'s atomic replacement, honoured by each system's convention (on POSIX the execute bits under the process's mask; on Windows nothing); no permission bits and no mask are exposed. R26: the AArch64 outline helpers for atomics on Mach-O and COFF as on ELF (W45), after R25.
- X10. W92 is corrected: STXlib has no public codec. MIR's code holds no codec and requests none. Oracle answers are the seed's side: an external compressor from the yard's pinned tools root stores them and the same reads them for a test.
- X11. A module's epoch takes the epochs of the STXlib libraries in its closure, computed over those libraries' sources at the pinned revision, and never STXlib's revision as a whole; the revision is recorded in the output tree. This makes FOUNDATION rulings 16 and 33 one statement.
- X12. `path_of` is keyed by question and trace identity, and MIR.Cache keeps the index from trace identity to path. The nesting depth of inline evaluation is fixed by Base's integrator from measured stack use and published in `evaluate.hpp`.
- X13. Under MIR a C unit given no `-std` is `c11`. This is a declared divergence from the seed's default, and the oracle is asked with `-std=c11` stated. The dialect slot has two values.
- X14. The optimization slot records the level the request asked for, so the predefines equal the seed's; the tier that answers is a separate fact (W79).
- X15. The macOS targets enter the done-when of Front's second part at wave 6. Now it holds Linux and the two Windows targets.
- X16. `DeferredSlotKind` is defined once, in the header generated from Tree's `tree.table`; Parse reaches it through Tree. Late-parsed attribute arguments are a slot kind. Parse defers every variable initializer as a slot by syntax alone; Sema decides at elaboration which are evaluated at once. The local-context record is declared in a Base-free header of Tree's `ask`, as `classify.hpp` is, and implemented by Sema.
- X17. `builtin.table` has two sources joined by Tree's generator on the builtin's name: the transcribed columns in JSON, from Front's transcription tool, and the written columns in the TOML subset. A name in one and not the other fails the generator.
- X18. The form's signature gains an instance-method flag.
- X19. The run of plan 4.18's programs through Emit and Link at tier 0, and at tier 1 through `alloc0`, is MIR.Emit's done-when.
- X20. After M3, MIR.Object gains a module `debug` that encodes type descriptions from MIR.Lower's answer; Emit drives it. A fill in section contents is a length and one repeated byte.
- X21. An answer whose trace reads a session answer is a session answer. MIR.Base carries that from subject to every answer downstream, so nothing persistent derives from a forensic variant (W85).
- X22. The yard runs `mir-forensics differ` once for each commit of main not yet reported, coalesced, against its first parent.
- X23. Priroda. Until a lesser host is measured, `price.table` has no lesser-end columns and `order` and `alloc` price with the better end's, saying so in every report. "Read and write prices" in W59 are the per-class retirement and wait as priroda.md has them. W57's gate is the aggregate over the corpus at four times, with no single function above sixteen. The cross-unit question of W56 and the ordering by call counts of W60 are proposed by Priroda's and Link's integrators when their waves come; nothing is built for them before.
- X24. Every profile obeys the distill masks, reuse and rebuild included. Each kind's class and masks are set by its owner with MIR.Cache's integrator (S0).
- X25. boot.md follows FOUNDATION rulings 26, 34 and 35 and the policy table: the seed is the toolchain the owner ships, with no text of wrappers, publication or a glibc floor; no per-source definition and no `MIR_SANITIZE`; MIR's sources take their words from `mir/boot/policy.toml` alone; the seed builder passes no `-W` word to a MIR-built stage.
- X26. order.md: every `run` takes a deadline; `deadline_reached` returns both captured streams empty; a stream over its bound is the outcome `output_limit_reached`, naming the stream.
- X27. Forensics' ladder rungs are named L0 to L9, so that R names only requests of STXlib.
- X28. A finding's argument is Core's record as its integrator has it: text, integer, name, and a `data` kind printed by the issuing program. front.md follows it; no ranges are allotted per program.

## The owner's answers, 2026-12-24

The owner's words are verbatim at the Coordinator's desk (`DECISIONS.md`, 2026-12-24). They close W4, W53 and W78.

- W4. Both b and c, for two different things. The live cache is published on a branch rewritten at each consolidation, the deltas kept between: history stays bounded and a fetch transfers only new layers. Stable versions are published as release assets: a distillate consolidated at a named version, from which a clean machine bootstraps. The owner: "some things on C or as i said distilled from cache into a version on C that can be bootstrapped from. ie, stable versions", and "C is more agreeable to abuse than B", so the branch carries only the current stack and what is large and lasting goes to releases. Ordinary history (a) is not used. MIR's own format is the delta: a layer is immutable and content-addressed, so a push sends exactly the layers the remote lacks, and Git's own delta search is turned off for them.
- W53. Linux on the Pi 4. The owner: "yes, the pi4 is fine. beating clang, alone, is a win. retaining that win elsewhere -or extending it- is very favorable." Priroda's done-when is therefore to beat the seed on the better hosts; the family judge on the lesser chip is reported and is no gate. The Pi 4 serves GUI.Forms' FreeBSD work today, so Linux goes on a card of its own, written at the machine and never over the network, and nothing of the FreeBSD system is touched; MIR.Priroda's integrator asks for it through the Coordinator when `order` and `alloc` are near their done-when, not before.
- W78. Neither option as put. The owner: "inherently, it always remains online, because its a build system on a build server." The resident is a standing service of the build host: the yard starts it with the machine and keeps it up, clients connect to it, and it has no idle end. A request made where no resident runs is answered in the client's own process.

## Third set, closing the round

2026-12-24. Four points the second application brought back, each of which would move a thing between programs or set two rulings against each other. `planning/draft/w3-verify.json` lists every point left to an integrator under S0, by owning program. These four are applied to the briefs with the changes `planning/FACTORY.md` brings, in one pass.

- X29. X21's reach. The session mark arises only where a subject names a session answer, and passes through observations of marked answers. A context read, and a reuse through Base's session memo whose primitive observations the asker records as its own, leave the asker persistent. Sema's chunks and Abi's answers persist.
- X30. T9 amended. The per-owner headers of a table are generated by the table's owner, in its `ask` module, and are that program's `kinds` module: `tree.kinds` and `ir.kinds`. No owner of a row declares a `kinds` module of generated headers of its own.
- X31. A module that includes `ids.hpp` names MIR.Object's `ids` library in its manifest's `uses`. T1 admits it to every row; the manifest still says it.
- X32. X5 covers the rendering of findings only. `front.preprocessed` and the token normal form are persistent: a printed answer is an output whose line markers are its content, and is the one kind of stored answer that holds line numbers.
- X33. The second compiler as witness is withdrawn by FOUNDATION ruling 35: boot.md loses the witness lock, the `witness` module and `--compiler witness`, and FOUNDATION rulings 17 and 18 no longer provide it.
- X34. A C++ unit given no `-std` is `c++20` under MIR, as a C unit is `c11` (X13): a declared divergence, with the oracle given `-std=c++20`.
- X35. The origin and source tables of the form, of a machine function and of `priroda.body` stand beside the body and outside its identity, as FOUNDATION ruling 23 has them for Tree's chunks. A line inserted above a function changes no body's identity (W63).
- The owner's answers to W4, W53 and W78 are written into the briefs in the same pass as `planning/FACTORY.md`'s changes, since the owner's later words (FOUNDATION rulings 39 to 41) change what those briefs say of the standing system altogether.
