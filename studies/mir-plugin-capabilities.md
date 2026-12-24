# MIR study: what the GUI.Forms ecosystem asks of Clang, and the native capabilities that replace it

Status: a study, not committed. Written 2026-12-23 from text search and reading only. Nothing was compiled, built, tested or analysed on this machine, and nothing in any tree was changed.

## 0. Scope, sources and conventions

### Trees read

| Tree | Branch | HEAD |
|---|---|---|
| `~/Developer/work/windows-stx/gui_forms` | `claude/callback-failed` | `d89ec800fb36b97483fcf30fb131765bd6f6f059` (2026-12-21) |
| `~/Developer/work/windows-stx/gui_forms_tests` | `claude/fold-2026-12-22` | `be0df9e5e1435659546b47e12739f0a6f0a21ccb` (2026-12-22) |
| `~/Developer/work/windows-stx/stxlib` | `claude/fold-2026-12-22` | `1fdfc66d5d3b01d01729a2bd6c0aa619499af6b7` (2026-12-22) |
| `~/Developer/work/windows-stx/stx` | `claude/fold-2026-12-22` | `d90ba7fc161f68712e399af7c434c7774f38d15b` (2026-12-22) |
| `~/Developer/work/windows-stx/template_harness` | `claude/fold-2026-12-22` | `b2c2c01a8a2e8773b6090a202583c20888c29ab4` (2026-12-22) |
| `~/Developer/work/checkpoint/gui_forms_devkit` | — | `a6a2dc31516e2961036bb8da64ef87f6e4d30f2f` (2026-12-22) |
| `malkuth-software/toolchain-cache` (via `gh`, read-only) | `main` | `381e9f003d099112692e0eb2868fa9d8b25b5b72` (2026-12-09) |

The newest toolchain-cache branch is `claude/fold-2026-12-22` at `7f3338a22e`; its patch series and recipe are described in §7.

Two other places are cited because the trees depend on them:
- `~/Developer/work/diagnostics`, which is not a git repository;
- `~/Developer/work/audit`, also not a git repository, which holds `tools/gfsym` and the call-graph analysis.

### Method
- I read `gui_forms/tools/localizable_plugin/*`, `cmake/LocalizablePlugin.cmake`, the effect and cast fixtures, and `tools/opt_lint` myself.
- Four read-only reader agents swept the rest, each reporting `file:line` citations:
  - the stxc_passes tools;
  - exception_graph, house_policy_check, d15_rewrite and managed_safepoints;
  - the Python checks and the AST projection;
  - codegen, sections, sanitizers, debug information and toolchain-cache.
- I spot-checked a sample of their citations (the fixture head lines, the `diagnostics/clang/trace` files, the audit tools and the patch names). I did not re-verify every line number.

### Conventions
- **[obs]** means read in the code.
- **[inf]** means my inference.
- Paths are relative to the tree named in the section.

### What this study is for
MIR replaces Clang entirely. Every question our gates and runtime now put to Clang must become a question MIR answers natively, in MIR's own terms. Each item therefore ends in a capability specification with five parts:
- the question asked;
- the facts needed, named in language terms;
- the point in compilation where those facts exist;
- the output schema;
- the fixtures that define acceptance.

The table in §12 orders the capabilities by how early their facts exist.

---

## 1. Inventory: every point of contact with Clang or LLVM

| # | Program or check | Kind of contact | Built against | Where it runs | Gate |
|---|---|---|---|---|---|
| P1 | `gui_forms/tools/localizable_plugin`, action `gui_forms_localizable`: the localizable pass and the effect pass | `-fplugin` frontend plugin (`PluginASTAction`, `AddBeforeMainAction`) that injects declarations into codegen | Clang 23 headers only; links the compiler's `libclang-cpp`/`libLLVM` DLLs on Windows | Every toolkit compile while the plugin is usable | Compile errors (effects); a runtime table (literals) |
| P2 | Same plugin, action `gui_forms_casts`: the cast pass, STXC G3 | `-fplugin` frontend action | same | Every first-party toolkit compile (`GUI_FORMS_CAST_CHECK=ON`) | Compile errors |
| T1 | `stxlib/tools/stxc_passes/rewrite/stxc_rewrite` (+ `cond_init`, `managed_profile`), with copies in stx and gui_forms (§2.1) | LibTooling, `RecursiveASTVisitor`, Clang `CFG` | LLVM 23 (fatal otherwise) | CI: stx `passes`, stxlib `debug` leg, gui_forms `source-gate-shards-linux-x64` | STXC D1/D2 baselines |
| T2 | `gui_forms/tools/exception_graph/exception_facts` | LibTooling | LLVM 23 | `exception-graph.yml`, a required check | G-EXC-1 |
| T3 | `gui_forms/tools/house_policy_check` | LibTooling | unversioned Homebrew LLVM | by hand (macOS) | ledger and closure |
| T4 | `gui_forms/tools/d15_rewrite` (also driven by `refactor/optional_rewrite`) | LibTooling rewriter | LLVM 23 | by hand | none (a codemod) |
| T5 | `audit/tools/gfsym` | LibTooling symbol and edge extractor | LLVM 22 | by hand, one audit | feeds the E1 recursion snapshot |
| L1 | `stxlib/tools/managed_safepoints` | LLVM new-PM pass, as a plugin (`-fpass-plugin`) or built into clang/lld via toolchain-cache | LLVM 23.1.7 | profiled ManagedThread content | a runtime contract |
| L2 | `-fstx-trace` (toolchain-cache patch 0012, `diagnostics/clang/trace`) | a patched Clang driver, frontend attributes and MachineFunction passes (x86-64, AArch64) | gf2 LLVM | traced builds | runtime tracing; the kernel check is a compile error |
| L3 | `<arch>-stx-windows-msvc` (patch 0011, `diagnostics/clang/windows-stx.patch`) | patched CodeGen exception ABI | gf2 | STXlib's own Windows runtime | runtime ABI |
| D1 | clang-tidy gates: `check_cert_tidy.py`, `check_analyzer.py`, the stxc `tidy` passes | Clang diagnostics, read as text | the distribution's clang-tidy | CI gate shards | baselines |
| D2 | Compiler warnings as data: `check_state_machines.py` (`-Wswitch*`), `lifetime_lint.py`, `warning_baseline.py`, `win_syntax_check.py`; `-Werror=` sets | diagnostics text | the compiler | CI and by hand | gates and reports |
| J1 | `-Xclang -ast-dump=json` consumers: the harness AST projection (`clang_ast.py`, `clang_ast_json.py`), `api_reference.py`, `internal_allocations/membrane.py`, `stxlib/tools/macos_api` | AST dump | the compiler | harness review aids, docs, M4, generators | various |
| J2 | `-Xclang -fdump-record-layouts`: `abi_audit.py` | layout dump | the compiler | CI | the ABI audit |
| O1 | Object-file readers: `opt_lint.py`, `stack_frames.py`, `compare_codegen.py`, `check_object_surface.py`, `check_no_exceptions.py`, `check_outline_atomics.py`, `check_unwind_unique.py`, `abi_audit exports`, `PeTables.cmake`, `CheckCAbiExports.cmake`, `macos_api/probes.py` | `llvm-objdump`, `nm`, `llvm-readobj` | the distribution's tools | CI | gates |
| I1 | `check_internal_allocations.py` + `internal_allocations/ir.py` | textual IR via `llvm-dis` of ThinLTO bitcode | the distribution's tools | M4 (CMake target); unit tests in CI | ratchet |
| R1 | Runtime readers of compiler output: the localizable and effect note tables, `.stxshdw`, the managed text section bounds, the unwind tables (`__unwind_info`, `.eh_frame`, `.pdata`/`.xdata`), `.CRT$X??`, TLS directory, `_load_config_used`, `.stxmod` | sections and symbols | — | every program | correctness |

**Text-only, not compiler consumers** [obs]. No compiler subprocess appears in these files:
- `export_annotations.py`;
- `check_lifetime_rules.py` (and the harness rule set it runs);
- `check_lifetimebound.py`;
- `check_stxc_smells.py`, apart from the imported call-graph snapshot;
- `check_std_rules.py` + `std_rules.toml`;
- `abi_class_tables.py`, `check_abi_handles.py`;
- `control_registry.py`, `control_schema.py`, `member_manifest.py`;
- `check_casts.py`, `cast_smells.py`;
- `check_value_conversions.py`, `check_exact_reserve.py`, `check_member_views.py`, `check_local_invalidation.py`, `check_iteration_appends.py`, `check_index_arithmetic.py`, `check_layers.py`, `check_platform_headers.py`;
- `destructor_index.py`, `module_exports.py`, `consumer_shield.py`;
- `check_globals.py`, `check_wait_rules.py`;
- `ic_deduce.py`, `ic_typestate.py`;
- `check_membrane_lint.py`.

Several of them approximate a semantic fact lexically, and a MIR query would replace the guess. §6 records which.

**Not found anywhere** [obs]:
- AST matchers (`MatchFinder`), `PPCallbacks`, `clang-query`;
- `-ftime-trace`, `-H`, `/showIncludes`, `-fsave-temps`, `-Rpass`, optimisation records;
- automated `-fstack-usage`;
- XRay, `-finstrument-functions`, `-fpatchable-function-entry`, stack maps and statepoints;
- coverage mapping, PGO;
- `init_priority`, constructor attributes, `tls_model`;
- `-gsplit-dwarf`, PDB flags, build-id use, minidumps.

---

## 2. Frontend plugin: `gui_forms_localizable` and `gui_forms_casts` (P1, P2)

### 2.1 Build and load [obs]

**Source.** `gui_forms/tools/localizable_plugin/`:
- `localizable_plugin.cpp` (787 lines);
- `effect_pass.cpp` (1518 lines);
- `cast_pass.cpp` (421 lines);
- `header_closure.py`, which lists the about 400 Clang headers used.

**Build.**
- The plugin is its own CMake project, built by ExternalProject from `cmake/LocalizablePlugin.cmake`.
- `GUI_FORMS_LLVM_ROOT` is required. The build is fatal unless `llvm-config.h` says major 23 (`tools/localizable_plugin/CMakeLists.txt:9-40`).
- It loads no `LLVMConfig.cmake`. It uses headers, plus the Windows import libraries of `libclang-cpp.dll` and `libLLVM-23.dll`.
- It is built with `-fno-rtti` (`CMakeLists.txt:61`) and never with the toolkit's toolchain file, runtime or sanitizers.

**Configure-time proof.**
- The main configure builds the plugin and compiles a probe unit with it, then checks that the probe object holds the note names and literals (`LocalizablePlugin.cmake:74-137`).
- Any failure skips the plugin with one status line.
- `GUI_FORMS_EFFECT_VERIFY_REQUIRED`, which Linux CI sets, makes a failure fatal instead.

**Options.**
- `GUI_FORMS_LOCALIZABLE_PLUGIN` (ON);
- `GUI_FORMS_EFFECT_VERIFY` (ON; OFF passes `effects=off`);
- `GUI_FORMS_CAST_CHECK` (ON).
- The plugin is turned off on some hosts (`CMakeLists.txt:70,76`).

**Load lines.**
- Literal and effect passes: `-fplugin=<path> -fplugin-arg-gui_forms_localizable-root=<rel-root> [-fplugin-arg-gui_forms_localizable-effects=off]`, applied by `gui_forms_compile_with_localizable_plugin(target [SOURCES])` (`LocalizablePlugin.cmake:328-364`).
- Cast pass: `-fplugin-arg-gui_forms_casts-root=<root> -fplugin-arg-gui_forms_casts-dir=<d>... -fplugin-arg-gui_forms_casts-skip=<d>...`, added to every toolkit compile through `add_compile_options` (`:163-201`).
- Under clang-cl every option gets the prefix `/clang:`.
- All plugin options are `$<BUILD_INTERFACE:>` only, so they are never exported.
- `OBJECT_DEPENDS` on the plugin file makes a new plugin recompile its sources.

**Root handling.**
- Under Ninja the root is relative, so that ccache can share objects across worktrees.
- It is resolved from real paths (`:340-350`).
- [inf] This is a cache-key concern that MIR's work-order keys must own.

**Consumers that strip it.** `exception_facts` and other LibTooling programs drop `-fplugin*`, `-fpass-plugin*` and `-Xclang -load/-add-plugin` from the commands they replay (`exception_facts.cpp:920-948`).

**Excluded from object review.** `opt_lint` excludes the plugin's objects by default.

### 2.2 The localizable pass

**Question.** Which string literals reach, without computation, a parameter or field annotated as a localizable property? Each one must be recorded with its call site.

**Annotation.** `GUI_FORMS_LOCALIZABLE(property)` expands to `[[clang::annotate("gui_forms.localizable:<property>")]]`. The prefix is checked at `localizable_plugin.cpp:79`.

**Traversal.** `Finder : RecursiveASTVisitor` with `shouldVisitTemplateInstantiations()=true` and `shouldVisitLambdaBodies()=true` (`:178-179`). The visitors:
- **`VisitCallExpr`.**
  - Uses `getDirectCallee()`.
  - For a `CXXOperatorCallExpr` to a `CXXMethodDecl`, argument 0 is the object, and `OO_Equal` with 2 arguments on a `MemberExpr` LHS is an assignment to an annotated field.
  - Each argument *i* is checked with `parameter_property(callee, i)`. That function searches every `redecls()` parameter's `AnnotateAttr`, then `getTemplateInstantiationPattern()`, then every `overridden_methods()` entry, to depth 16 (`:111-141`).
  - `member_cell_call` covers a `CXXMemberCallExpr` whose implicit object argument, after `IgnoreParenImpCasts`, is a `MemberExpr` naming an annotated field. Every argument carries that field's property, which covers `items.append("x")` (`:271-291`).
- **`VisitCXXConstructExpr`**: the constructor's parameter annotations.
- **`VisitLambdaExpr`**: for a generic lambda, traverses each `getDependentCallOperator()->specializations()`.
- **`VisitInitListExpr`**: takes the semantic form. For a record that is not an array, it skips `getNumBases()` initialisers and pairs `fields()` with inits, so annotated fields in aggregate initialisation are found.
- **`VisitBinaryOperator`**: `BO_Assign` to a `MemberExpr` with an annotated `getMemberDecl()`.

**Literal flow (`collect`, depth ≤ 8, `:322-389`).**
- It passes through:
  - `IgnoreParenImpCasts`, `ExprWithCleanups`, `MaterializeTemporaryExpr`, `CXXBindTemporaryExpr` and any `CastExpr`;
  - both arms of an `AbstractConditionalOperator`;
  - a string `UserDefinedLiteral`'s argument 0;
  - a `CXXConstructExpr`'s argument 0;
  - `CXXStdInitializerListExpr`;
  - every `InitListExpr` init;
  - a `DeclRefExpr` or `MemberExpr` to a non-parameter `VarDecl` that is `isConstexpr()` or const-qualified, through its `getAnyInitializer()` (depth+1).
- It ends at a `StringLiteral` that is `isOrdinary()` or `isUTF8()`.

**Facts recorded per literal.**
- Location: `getExpansionLoc(literal begin)`, then `getPresumedLoc`, giving the file (normalised absolute with `remove_dots` and forward slashes, then made relative to `root=`, comparing real paths), line and column.
- The enclosing function, found by walking `ASTContext::getParents`:
  - the first `FunctionDecl` that is not a lambda's call operator;
  - named by `getTemplateInstantiationPattern()`'s `getQualifiedNameAsString()`;
  - with the suffix `::<lambda>` if the walk passed a lambda;
  - `<global>` at namespace scope.
- The bytes: `getBytes()`.
- The variant name: `v-` followed by 12 hex digits of FNV-1a-64 of the bytes (`:143-161`).
- Deduplicated on (file, line, column, property, function).

**Output: a section in the object** (`:494-610`). One ELF-note-shaped blob per translation unit, all u32 little-endian:
- header: `namesz=9, descsz, type=0x47464c01`, then the name `"GUIForms\0"` padded to 12;
- description: count, then per record `property, name, file` (each length-prefixed), `line, column`, `function` (length-prefixed) and `literal` (length-prefixed);
- the blob is padded to a multiple of 4.

**How it is emitted.**
- A synthesised `static const char __gui_forms_localizable_table[N]` VarDecl is handed to the code generator with `HandleTopLevelDecl`.
- It carries the attributes `SectionAttr`, `AlignedAttr(4)`, `NoSanitizeAttr{"address","hwaddress"}`, `UsedAttr` and `RetainAttr`.
- Section by format:
  - Mach-O `__DATA,__gui_forms_loc`;
  - COFF `.gfloc$m`;
  - ELF `.note.gui_forms.loc` (SHT_NOTE, so the linker puts it in PT_NOTE).
- Nothing is emitted if the unit had any error.

**Read back.**
- `gui_forms/src/core/text/localizable/gui_forms_notes.hpp` (`parse_gui_forms_notes`) reads the notes through `stxlib/include/stxlib/images.hpp:92-120`:
  - Mach-O: `getsectiondata`;
  - PE: the section header by its 8-byte `$`-grouped name;
  - ELF: every PT_NOTE segment.
- `gui_forms::localizable_literals()` exposes them.
- `gui_forms/CMakeLists.txt:275-278` keeps the sections through `--gc-sections`.

**Diagnostics.** One error: `unknown gui_forms_localizable argument '%0'`.

**Acceptance.** The configure probe: the object must contain the note and the literal. There are no reject fixtures, because this pass never rejects.

### 2.3 The effect pass

**Question.** For every effect registered in the unit, is its `run` (and `setup`) code inside the effect language, and is its static operation bound within the declared budgets? On success it records the bounds; on failure it fails the compile.

**Discovery** (`effect_pass.hpp`; `effect_pass.cpp:1428-1518`).
- Effects: every instantiation of `gui_forms::make_effect_entry<E>`.
- Signal programs: every instantiation of `gui_forms::plots::make_signal_entry<P>`, found by namespace path plus name.
- Each needs E's definition.

**Inputs read from E.**
- E's declaration is constant-evaluated (`read_declaration`; `APValue`): `name`, `cost.fixed`, `setup_cost` and `state_budget`.
- For signals: `operations_per_sample`, and the constant `gui_forms::plots::signal_sink_capacity`.
- Methods found by name and arity: `run`/3 and `setup`/2, or `run`/2 for signals.

**State rules.**
- `isTriviallyCopyable()`.
- No pointer or reference members, searched recursively through member types (`find_borrowing_members`).
- `getTypeSizeInChars(E)` must not exceed `state_budget`.

**The walk.**
- It starts from `run` and `setup` and covers every statement and expression.
- A callee is followed into its body (it must be visible) unless it is vocabulary (an `AnnotateAttr "gui_forms.effect_vocabulary"`, with a declared fixed cost, looked up through redeclarations and the instantiation pattern) or admitted.
- Admitted without a walk: `std::array::operator[]`, `size`, `empty`, `front`, `back` and `data`, plus `std::move`, `std::forward` and `std::as_const`.
- Each function's cost is memoised. Meeting a function that is still being walked is recursion.

**Refused constructs.** Each is an error at the construct, followed by the note `while verifying effect '<name>'`. The texts are at `:309-791`:
- recursion;
- an opaque callee (body not visible);
- `<cmath>` and host libm calls;
- `while` and `do` loops, `goto`, inline assembly, throw/try, `dynamic_cast`, `typeid`;
- `new`/`delete`, and standard owning types;
- `std::function`;
- atomics;
- writes to globals, and reads of mutable globals;
- taking a function's address;
- pointers to members;
- static locals;
- calls through function pointers;
- virtual calls;
- `for` loops that are not bounded. A loop is bounded only when it is a range-for over a constant extent, or a `for` whose condition compares the loop variable with a constant, whose variable is not written in the body, and whose condition can fail.

**Cost model** (design note §3, `:12-19`):
- each arithmetic, comparison or logical operator costs 1;
- a verified call costs 1 plus its body; a vocabulary call costs its declared cost;
- a loop costs (body + 2) × the trip count derived from a constant comparison;
- `if`/`?:` take the larger branch; `switch` takes the sum of its body;
- assignment, member access, indexing, casts and trivial copies cost 0;
- sums saturate at 2^64−1.

**Over budget.** An error, `... the static bound of run is N operations, over its declared fixed budget (cost.fixed) of B`, plus one note per loop: `this loop: P passes × Q operations a pass = R`.

**Output.** A note of type `0x47464c02` in the same section. Its description is a count, then per effect `name` (length-prefixed), `bound`, `setup_bound` and `state_size` (u32). Signal programs are named `signal:<name>`. Without the pass, effects are labelled unverified at run time (`EffectRegistry::unverified_count`) and a `#warning` is printed.

**Fixtures.** `gui_forms_tests/tests/effect_pass/*.cpp` (21 files), each with a head line `// expect: reject <regex> | accept | warn <regex>`, matched by `gui_forms_tests/cmake/check_effect_pass.cmake` against the build output:
- **Accept:** `passes`, `signal_passes`.
- **Warn:** `unverified` (`effects progress_stripes, ... are unverified: their bounds are not checked`).
- **Reject** (message regex):

| Fixture | Expected message |
|---|---|
| `allocation` | `may not allocate: 'new' and 'delete' are refused` |
| `cmath_call` | `may not call '[^']*sin': <cmath> \(the host's libm\)` |
| `function_pointer` | `may not (take the address of 'effect_case::doubled'|call through a function pointer)` |
| `global_write` | `may not write the global variable 'effect_case::frames_drawn'` |
| `loop_variable_written` | `... its loop variable 'index' is written in the body` |
| `not_equal_below_limit`, `not_equal_past_limit` | `its loop variable never fails the condition` |
| `opaque_call` | `may not call 'effect_case::defined_elsewhere': its body is not visible to the effect pass` |
| `over_budget` | `static bound of run is [0-9]+ operations, over its declared fixed budget \(cost.fixed\) of 100.*this loop: 1000 passes` |
| `oversized_state` | `an effect's state \(its sizeof\) must fit its declared state_budget` |
| `pointer_state` | `its state member 'borrowed_' is a pointer or reference` |
| `recursion` | `may not recurse: 'effect_case::halved'` |
| `signal_cmath_call` | as `cmath_call` |
| `signal_over_budget` | `... operations_per_sample 1 .* signal_sink_capacity 1024\) of 1024.*this loop: 256 passes` |
| `unbounded_for` | `its condition is not a comparison of the loop variable with a constant` |
| `virtual_call` | `may not make a virtual call \('effect_case::Shape::area'\)` |
| `while_loop` | `may not use a 'while' loop` |

### 2.4 The cast pass (STXC G3)

**Question.** In first-party files, does a pointer cast provably violate the aliasing or constness rule?

**Visitors** (`cast_pass.cpp`, with `shouldVisitTemplateInstantiations=true`):
- `VisitCXXReinterpretCastExpr` checks aliasing.
- `VisitCXXConstCastExpr` checks constness.
- `VisitCStyleCastExpr` checks aliasing for `CK_BitCast`/`CK_LValueBitCast` and constness for `CK_NoOp`.

**Aliasing rule** (`cast_pass.hpp:9-19`).
- One side's pointee is `char8_t`, `char16_t`, `char32_t` or `wchar_t` (`BuiltinType` kinds Char8, Char16, Char32, WChar_S, WChar_U). The other side is a different type, and the target is not a byte type (`Char_S`, `Char_U`, `UChar`, or `std::byte`, which is a TagDecl named `byte` in std).
- The result is used in place: dereferenced, subscripted, or passed to the standard library (other than memcpy, memmove, memcmp and memset) or to a first-party function. This applies directly or through a local the cast initialises, found through ParentMap walks.
- Handing it to a system-header function, or storing it in a member, a global or a return value, is left to the lexical `cast_smells.py`.

**Constness rule.** A cast that removes const and whose result is written through at once: assigned, compound-assigned, incremented or decremented, through `*`, `[]` or a member.

**Scope.**
- The file of `getExpansionLoc(cast)` must have a real path under a `dir=` entry and under no `skip=` entry.
- `root=` and at least one `dir=` are required. Without them the error is `gui_forms_casts needs root= and at least one dir=`.

**Diagnostics.** Errors at `cast.getBeginLoc()`:
- `this cast reads %0 objects as %1 in place, which the aliasing rule forbids (STXC G3); copy the units, or view bytes with stxlib::byte_view`;
- `this cast removes const and the result is written through (STXC G3); take a mutable reference from the owner instead`.

**Object output.** None.

**Fixtures.** `gui_forms_tests/tests/cast_pass/`:

| Fixture | Expectation |
|---|---|
| `admitted` | accept |
| `char16_direct`, `char16_read` | reject `reads 'char16_t' objects as 'unsigned short' in place` |
| `char8_view` | reject `reads 'char' objects as 'char8_t' in place` |
| `const_write` | reject `removes const and the result is written through` |

---

## 3. LibTooling programs

### 3.1 `stxc_rewrite`: the STXC D1/D2 tool rules (T1)

**Copies.** `stxlib/tools/stxc_passes/rewrite/` and `stx/...` are byte-identical in C++ and Python. `gui_forms/...` is older:
- it lacks `managed_profile.{cpp,hpp}`, its fixtures and the managed code in `stxc_rewrite.cpp`;
- its last rewrite commit is `9f884bb1e`, against stxlib `c603cd8b`;
- even so, the README calls gui_forms the master copy.

The copies differ in `passes.toml` (integer spellings, helper lists, which passes exist) and in their baselines.

**Build.**
- `find_package(LLVM/Clang)`; fatal unless major 23; links `clang-cpp`.
- The driver `stxc_passes.py build-tool` takes LLVM from `--llvm-dir`, then `$STXC_LLVM_DIR`, then `/opt/homebrew/opt/llvm@23`, then `/usr/lib/llvm-23`.
- Linux CI installs the official `LLVM-23.1.7-Linux-*.tar.zst` through `template_harness/harness/linux_llvm.py`, pinned in `toolchain.lock:81-93`.

**Invocation.**
- `stxc_rewrite -p BUILD --mode check|collect|fix --rules R --paths SCOPE --spelling ... [--decay-helpers ...] [--extent-checks ...] [--virtual-base-helpers ...] [--alias-namespace ...] [--export-fixes F] [--names N] UNIT`, one process per unit.
- `managed-profile` is the exception: one process over every profiled unit, in shard 1.
- Extra arguments: `-w`, `-resource-dir=`, `-stdlib++-isystem` and `-isysroot`. LibTooling cannot locate Clang's resource directory from an unresolved compiler word.

**No matchers and no PPCallbacks.** Every rule is a `RecursiveASTVisitor` or a `clang::CFG` dataflow. The visitors differ:
- `Visitor` (comma, public-data, integer) sees only patterns as written. Its findings inside macro expansions are silently dropped.
- `ConversionVisitor` visits instantiations, skips system-header declarations, and maps a macro location with `getFileLoc`.
- `cond-init` uses `getExpansionLoc`.

**Rules, with the facts each consumes.**

| Rule id(s) | Facts |
|---|---|
| `stxc-comma` | `BinaryOperator BO_Comma`; `CXXOperatorCallExpr OO_Comma` |
| `stxc-public-data` (fix) | `CXXRecordDecl` written with the `class` tag (the token text at `getBeginLoc`) with a non-implicit public field. Skips lambdas, implicit records and non-explicit specialisations. Identity is the USR of the canonical declaration. The fix rewrites `class` to `struct`, inserts `private` on base specifiers with `AS_none` written access, and inserts `\nprivate:` after the brace when the first member is not an `AccessSpecDecl`. Elaborated `class X` TypeLocs are also rewritten. |
| `stxc-integer`, `-spelling`, `-platform`, `-count-down`, `-step`, `-counter-use` (fix) | `BuiltinTypeLoc` of Int, UInt, Short, UShort, Long, ULong, LongLong and ULongLong, with the written token text. Target widths: int 32, short 16, long long 64, `getIntTypeByWidth`. `getSizeType()`. Suppressed inside `extern "C"`, the alias namespace, alias typedefs and `main`'s signature. Container loop counter: a `ForStmt` with a single `VarDecl` of a covered kind; size-bounded comparison; step +1; literal start; every use classified through parents as an array index, `operator[]` with a size_t parameter, a call argument with a size_t parameter, or a comparison with a literal or size-typed operand. |
| `stxc-narrow-multiply` | `BO_Mul` or `BO_MulAssign` whose computed type (`getComputationResultType`) is canonically `int` while an operand, before promotion, is unsigned and narrower than int. Bounds come from `EvaluateAsInt` or the type's maximum. Reported when `l > (2^(w-1)-1)/r`. |
| `stxc-array-decay`, `-array-decay-parameter` | `CastExpr CK_ArrayToPointerDecay`, implicit or explicit. Allowed: a string literal, `__func__`, a named const char array initialised by a literal, a conditional of those, the base of a subscript, inside a helper function, or an array registered by an extent-check constructor in scope (`isBeforeInTranslationUnit` ranges). Also the semantic form of `InitListExpr`, and a `ParmVarDecl` whose `getOriginalType()` is an array. |
| `stxc-dangerous-conversion-view-temporary` | An implicit `CK_ConstructorConversion` or `CK_UserDefinedConversion` to a view class (gsl::Pointer, or one of std::span, basic_string_view, stxlib View, MutableView, TextView, gui_forms BasicBorrowedSpan, BorrowedText, BorrowedPointer) from a temporary non-view (`MaterializeTemporaryExpr` or `CXXBindTemporaryExpr`, or a record prvalue), not covered by `lifetimebound` or by gsl Owner→Pointer inference. Reported when the view outlives the statement: the parent chain reaches a `VarDecl`, `FieldDecl`, `ReturnStmt`, `CXXCtorInitializer` or an assignment RHS. |
| `-owner-upcast` | `std::unique_ptr<Base, default_delete>` built, assigned or `reset` from `Derived*` or `unique_ptr<Derived>`, where `Derived` derives from `Base` and `Base` has no virtual destructor (recursively through bases). |
| `-null-text` | `std::basic_string`/`basic_string_view` from a character pointer (constructor, `=`, `+=`, `append`, `assign`) that is not proved non-null. Proved by a literal, `__func__` or decay; `c_str`/`data`; `std::array<_, N>0>::data`; `exception::what` overrides; `returns_nonnull`; a callee in the unit all of whose returns are safe; a dominating null test (conditional, `&&`/`||`, `if`, or an early-exit `if` for const names); a const variable with a safe initialiser. |
| `stxc-virtual-base` | `CK_DerivedToBase`/`CK_UncheckedDerivedToBase` whose base path has `isVirtual()`, unless the object is named by value or the code is inside a helper |
| `stxc-cond-init-local`, `-member`, `-member-state`, `-buffer`, `-out`, `-abi` | An intraprocedural CFG (`AddInitializers`, `setAllAlwaysAdd`, `PruneTriviallyFalseEdges`; limits 6000 blocks and 64 visits per block) with path literals (≤32 facts, ≤8 literals per fact). Slots traced: scalar locals, constructor members of `this`, C arrays and `std::array` buffers (≤64 elements), out-parameters. Interprocedural summaries of callees in the unit (depth <4; virtual only if `final`), with per-parameter effects never, always, when_true, when_false or sometimes. C ABI `struct_size` versioned records use `getFieldOffset`/`getTypeSizeInChars`. Uses are classified as LValueToRValue read, write, update, out argument, escape, or unevaluated. |
| `stxc-managed-uncovered-callee`, `-virtual-call`, `-indirect-call`, `-foreign-callback`, `-inline-target`, `-inline-asm`, `-longjmp`, `-exception` | See §3.2 |

**Outputs.**
- **Findings.** A sorted, deduplicated set of lines `<abs real path>:<line>:<col>: warning: <msg> [stxc-<rule>]`.
- **Coverage.** `stxc-coverage\t<key>\t<count>` lines.
- **Collect mode.** `candidate\t<usr>\t<qualname>`.
- **Fixes.** `clang::tooling` `TranslationUnitReplacements` YAML `{MainSourceFile, Replacements:[{FilePath, Offset, Length, ReplacementText}]}`, applied by `clang-apply-replacements`.
- **Exit codes.** 2 for a usage error, 3 when a unit did not compile, otherwise 0. Findings never set the exit code.
- **Baselines** (in the driver).
  - Lines are `path\trule\tcollapsed source line\tverdict`, under a `# state: pending|recorded` header.
  - The key is (path, rule, collapsed source text), with no line or column.
  - Matching is by multiset.
  - The gate fails on new, stale or unreviewed entries, and on growth against a ref.

**Fixtures.** `stxlib/tools/stxc_passes/fixtures/`. A line ending `// expect: <rule>` must be reported with that rule, and no other line may be reported:
- **`conversions/`** (`narrow_multiply`, `array_decay`, `dangerous_conversion`, `virtual_base`, each `.fail`/`.pass`, plus `value_preserving.pass`), run with fixed helper lists:
  - narrow_multiply: 7 marks;
  - array_decay: 13 marks;
  - dangerous_conversion: 23 marks;
  - virtual_base: 3 marks.
- **`cond_init/`** (`locals`, `members`, `buffers`, `out_parameters`, `abi`), with exact rejected lines (for example locals 11, 41, 51, 63 and 86). Coverage must show `units==1`, `functions>0` and `reads-judged+abi-accesses>0`.
- **`managed_profile/`**: see §3.2.
- **FixtureTests**, for the fix rules:
  - after the fix, the tree must compile under `-fsyntax-only`;
  - a second run must be idempotent;
  - third-party, host and ObjC files must stay byte-identical;
  - `typedef unsigned int u32;` must stay as written, while `using count = int;` must become `i32`.

**Tidy and warning passes run through the same driver.** These are Clang semantics that MIR must re-provide, listed in §4.

### 3.2 `managed_profile`: whole-program safe-point coverage (stxlib and stx only)

**Question.** Starting from every `stxlib::ManagedThread::start(fn)` root, does every reachable call land in profiled code, aware (STXlib) code or a declared boundary? A call that does not lands in foreign code, where a condemned run cannot reach a safe point.

**Unit selection.** A unit is profiled when its command line defines `STXLIB_MANAGED_PROFILE` (the last `-D`/`-U` wins, read from `PreprocessorOpts().Macros`). A profiled unit compiled with C++ exceptions is itself a finding, `managed-exception`.

**Facts collected per unit.** The visitor sees instantiations, implicit code and lambda bodies. Function identity is the USR of the canonical declaration, with `@loc@<file loc>` as fallback. It records:
- definitions;
- boundary declarations: any redeclaration with `annotate("stxlib.managed.boundary")`;
- aware declarations: the name starts with `stxlib_`, or the outermost namespace is `stxlib`;
- project declarations;
- `isPureVirtual`, and override edges;
- call edges: direct calls, constructors, non-trivial destructors of temporaries and locals, references to functions or methods, and lambda call operators;
- virtual sites that cannot be devirtualised (`getDevirtualizedMethod`);
- indirect calls;
- setjmp/longjmp-family builtins;
- inline asm (`AsmStmt`);
- an address taken of an inline or implicitly instantiated externally visible function (`managed-inline-target`);
- callback arguments;
- loop counts.

**Judge.**
- Reachability runs from the roots plus namespace-scope callbacks, or from every definition when there is no root. It follows edges and base→overrider links and stops at boundaries.
- Each site is classified as boundary, aware, covered (defined in a profiled unit) or foreign. A foreign call is reported only when it lands in a project declaration.
- A virtual call is reported if any overrider that is not pure and not a boundary is undefined and not aware.

**Coverage keys.** `managed-units-profiled/unprofiled`, `-functions(-reachable)`, `-roots`, `-boundaries`, `-loops-covered`, `-calls-{boundary,aware,covered,foreign,virtual,indirect}`.

**Blind spots it states.** End-of-full-expression destructors other than bound temporaries; allocation functions; type erasure (`std::function`).

**Fixture.** `fixtures/managed_profile/{content.cpp, exceptions.cpp, plain.cpp}`:
- marks in `content.cpp`:
  - uncovered-callee at 14 and 45 (the second from a lambda in an instantiation);
  - foreign-callback at 48;
  - inline-target at 49;
  - indirect-call at 50;
  - virtual-call at 52;
  - inline-asm at 53;
- `exceptions.cpp:1` gives managed-exception;
- `transaction` (a boundary) and `never_started` (unreachable) give nothing;
- coverage must show 2 units profiled, 1 unprofiled and 1 root, and at least 1 each of boundaries, loops-covered, calls-aware, calls-boundary and calls-covered.

### 3.3 `exception_facts` and the exception graph (T2; gate G-EXC-1)

**Question.** Over the whole program, does every thrown type get caught, or reach a declared edge? Nothing may leave a noexcept function, a destructor or an edge.

**Extraction** (`exception_facts.cpp`). `UnitVisitor` visits instantiations, implicit code and lambda bodies; `BodyWalker` visits implicit code but not instantiations. It emits tab-separated records ending in `END`:

| Record | Meaning |
|---|---|
| `N id noexcept(1\|0\|d) file line name` | A function |
| `K id region parent types` | A try region |
| `T id region type\|^R\|...\|std::bad_alloc` | A throw |
| `C id region callee` | A call |
| `A id region target` | An address taken |
| `G id region target callee` | A function passed to a callee |
| `H id region target callee` | A callable object handed on |
| `I id region std_function\|unique_callback` | A type-erased call |
| `P target signature` | A function address in a constant initialiser |
| `X id region signature` | A call through a pointer of that signature |
| `O base override` | An override |
| `B type base` | A direct base |

**Facts behind the records.**
- **Ids.** `index::generateUSRForDecl`, with `@@<file>` appended when the function is not externally visible or is `main`.
- **noexcept.** From `FunctionProtoType::getExceptionSpecType()`:
  - a destructor whose spec is `EST_Unevaluated` or `EST_Uninstantiated` gives `d`;
  - otherwise `canThrow()==CT_Cannot` gives 1, else 0.
- **Try regions.** `getCaughtType()` per handler; `...` for catch-all.
- **Throws.** A bare `throw;` resolves to the innermost handler's type, or to `^R` inside a catch-all.
- **Callees.** Resolved through `getDirectCallee`, `getConstructor`, `getOperatorNew` and `getOperatorDelete`.
- **Allocation.** Replaceable global `operator new` that is not nothrow throws `std::bad_alloc`.
- **Type-erased calls.** `std::function::operator()` and `stxlib::detail::UniqueCallbackOf::operator()`.
- **Pointer calls.** The member pointer of `.*`/`->*`; a nothrow pointee prototype emits nothing.
- **Type printing.** Canonical types are printed with `SuppressTagKeyword` and `FullyQualifiedName`.
- **Signatures.** Canonical return and parameter types, `...`, then ` const`, ` &` or ` &&`; the exception spec is excluded.
- **ObjC.** `ObjCMethodDecl` bodies, and `ObjCMessageExpr` with a static `getMethodDecl`.
- **Locations.** `getExpansionLoc` → real path, relative to `--root`; the line is the expansion line.

**Judge** (`check_exception_edges.py graph`).
- A worklist fixed point:
  - a noexcept callee passes nothing on;
  - a virtual call reaches its overrides;
  - an address taken counts as a call;
  - X records link to every P of the same signature;
  - more than 24 types collapse to `...`;
  - `catches()` walks the B bases, with the std hierarchy built in;
  - G becomes A unless the callee is a declared boundary.
- Configuration: `exception_edges.toml` holds edges, boundaries and exempts by path glob plus a name regex, with an optional signature regex matched against declaration heads read lexically by `exception_scan.py`.
- Output: `FINDING <check> <path> <function>: <detail>`, `STALE ...`, `SUMMARY`. Exit 0, 1 or 2.
- The baseline `<path> <function> <count>` is currently empty.

**Second consumer.** The N records are packed into `opt-lint-facts/noexcept.facts.gz` for `opt_lint`'s unwind pass (`exception-graph.yml:725-735`).

**Fixtures.** `tools/exception_graph/fixtures/*.in`, checked by `check_fixtures.py` with `expect:` (per-field fnmatch), `expect-none:` and `expect-only: END`. The assertions include exact USR and signature strings:
- `c_unit`: END only.
- `catch_all`: `K * 1 0 ...`, `T * 0 int`, `T * 0 ^1`.
- `constant_tables`: `P * void (Control &, int)`, `X * 0 void (int)`.
- `gate_member_names`: `G c:@F@gated# 0 c:@F@hit# *call_failing_fast*` and `c:@S@Part@F@dispose#`.
- `handed_callables`: H to the Open, OpenT and Generic `operator()` USRs.
- `objc_body.mm`.
- `rethrow`: `T c:@F@cleanup# 0 ^1`.
- `template_arguments`.
- `templates_and_lambdas`: `std::bad_alloc` and `Failure`.
- `typed_and_catch_all`: `K * 1 0 Failure|...`, `B Failure Base`.
- `unique_callback`: I records; a namespace lookalike gets no I.

[inf] Every existing fixture embeds Clang's USR grammar and its type printer. The MIR replacement should define its own stable symbol identity and type spelling, and rewrite the fixtures against it, rather than imitate USRs.

### 3.4 `house_policy_check` (T3)

**Question.** Which constructs of the C++ house subset does the code use, which are admitted with an exception id, and which are violations?

**Visitor** (`shouldVisitTemplateInstantiations=false`). Construct, its disposition, and its exception id where admitted:

| Construct | Disposition |
|---|---|
| `AutoTypeLoc` (auto, decltype(auto)) | violation; auto rewrites from `getDeducedType`, spelled by `TypeName::getFullyQualifiedName` |
| `LambdaExpr` | violation |
| `DecompositionDecl` | violation |
| `MemberExpr` with `isArrow` (pointer `->`) | violation; a byte rewrite to `(*base).` |
| Trailing return | violation |
| `consteval` | admitted, O-002-consteval |
| Defaulted comparison | violation |
| `if constexpr` | admitted, O-004 |
| `RequiresExpr` | violation |
| `decltype` | violation |
| Coroutines | violation |
| Designated initialisers | review, O-007 |
| Concept specialisations | review, O-009 |
| `std::any`, `std::ranges`, `std::span` in canonical type strings | `std::span` admitted, O-002-span |
| `std::has_single_bit` | admitted, O-008 |
| `std::any` on Control tag members | admitted, O-011-tag |

**Scope.** Spelling location, not in a system header, under `/include/` or `/src/`.

**Enclosing symbol.** The first named function, found by walking `getParents` up to 48 levels.

**Outputs.** JSON `gui.forms.house-policy-findings/v1` `{mode, sourceScope, sourceRoot, findingCount, findings:[{path,line,column,enclosingSymbol,constructKind,replacementCategory,disposition,exceptionIdentifier}]}`, plus two plans:
- `gui.forms.pointer-arrow-rewrites/v1`;
- `gui.forms.auto-type-rewrites/v1`, with a safe flag and a reason.

Closure mode fails on any violation.

**Tests.** `test_checker.py`:
- a bad source must yield all 13 kinds;
- the admitted source in closure mode must exit 0.

### 3.5 `d15_rewrite` / `optional_rewrite` (T4)

**What it is.** A typed vocabulary migration (std → stxlib) in three phases, each with a JSON schema:
- **plan**: USR entities with strict and soft edges;
- **closure**: union-find across units and configurations;
- **rewrite**: byte edits with groups and roles, plus residue for every refusal.

**Facts used.**
- TypeLoc chains (template specialisation, typedef, auto, qualified, reference, pointer, array, function).
- `getTemplateInstantiationPattern`, and mapping an instantiation back to its pattern by identical source range.
- `overridden_methods`; `DeclContext::lookup` for sibling overloads.
- Annotations `gui_forms::d15_bridge` and `DeprecatedAttr`.
- Exception-spec state for copy, move and destroy, including `isNothrow(false)`.
- Special-member queries: user-declared, defaulted-deleted, trivial.
- `Lexer::makeFileCharRange` and `isMacroArgExpansion`: macro arguments are rewritten, macro bodies refused.
- UTF-8 validity of literals.

**Fixtures.** 30 directories under `tools/d15_rewrite/tests/fixtures` and 8 under `refactor/optional_rewrite/tests/fixtures`. Each has input, expected output, residue substrings and an idempotence check. It is not in CI.

### 3.6 `gfsym` (T5)

**Where it is.** `~/Developer/work/audit/tools/gfsym`, built with LLVM 22 LibTooling. It is not in the listed trees, but `gui_forms/tools/stxc_smells/recursion_cycles.txt` derives from it.

**Records.**
- U (entity by USR);
- D (definition with metrics);
- R (edge: call, vcall, ref, type, base:*, override, friend, maybe, self; an `i` prefix marks an edge seen only in an instantiation, mapped back to the pattern);
- M (mangled name);
- F (feature fact);
- I (include).

**Pipeline.** `extract.py`/`merge.py` load `audit.db`. `analyze.py` runs Tarjan SCC over call, vcall and self edges and writes `analysis.json["recursion"]`. `check_stxc_smells.py --import-cycles` writes `recursion_cycles.txt`. It is a frozen snapshot from one macOS arm64 configuration, never recomputed in CI.

---

## 4. Clang diagnostics and analyses consumed as facts (D1, D2)

**Text format the gates parse.** `path:line:col: warning|error: message [flag-or-check]`. The regexes are:
- `stxc_passes.py:116-118` `FINDING_LINE`;
- `check_cert_tidy.py:75`;
- `check_state_machines.py:168`;
- `lifetime_lint.py:49`;
- `warning_baseline.py:35`.

Baselines key on (path, rule id, collapsed source line), so message wording may change, but rule ids may not.

**What each source computes.**

| Source | Analysis MIR must provide |
|---|---|
| `-Wswitch`, `-Wswitch-enum`, `-Wswitch-default` (`check_state_machines.py`, which also scrapes enumerator names from the message; the stxc `switch-default` pass; tidy `bugprone-switch-missing-default-case`) | Enumeration coverage of case labels after constant evaluation; whether `default` hides cases; switches without a default |
| `-Wshadow-all` (shadow, -field, -field-in-constructor(-modified), -uncaptured-local, -ivar) | Name-hiding analysis at each declaration |
| `-Wconversion`, `-Wsign-conversion`, `-Wshorten-64-to-32`, `-Wimplicit-int/float-conversion`, `-Wdouble-promotion`; tidy `bugprone-narrowing-conversions` | Every implicit conversion with value-range (IntRange) knowledge |
| `-Wunused*` (variable, but-set, parameter, function, member-function, private-field, const-variable, local-typedef, lambda-capture, template) | Use, set-but-unused and capture use |
| `-Werror=thread-safety` (core), `GUARDED_BY` and capability attributes | Thread-safety capability analysis, which `check_globals.py` relies on to classify `guarded` globals |
| `-Werror=dangling`, `[[clang::lifetimebound]]`, gsl Owner/Pointer, including the inferred annotations on std types | Intraprocedural dangling-reference analysis. `check_lifetimebound.py` only requires the annotation lexically; Clang does the semantic check. |
| `-Xclang -fexperimental-lifetime-safety` (`lifetime_lint.py`, report only) | Intraprocedural stack-lifetime dataflow |
| `-Werror=` self-assign(-field), unreachable-code(-return), vla, unused-result, unguarded-availability(-new) | The standard warnings, failing the build |
| tidy `hicpp-exception-baseclass` | A thrown class must derive from `std::exception` |
| tidy `readability-isolate-declaration` (fix) | Split multi-declarator `DeclStmt`s, with exact declarator token ranges |
| tidy `google-readability-casting` (fix) | Classify a C-style or functional cast as static, const or reinterpret, and rewrite it |
| tidy `cppcoreguidelines-init-variables` (fix, `MathHeader=<cmath>`) | Uninitialised locals, with a type-appropriate zero |
| tidy `readability-implicit-bool-conversion` (fix; `AllowInteger/PointerConditions=false`) | Implicit bool conversions, with a precedence-aware rewrite |
| tidy `cppcoreguidelines-special-member-functions` (`AllowSoleDefaultDtor=false`, `AllowMissingMoveFunctions=false`) | The user-declared special-member set per record |
| `check_cert_tidy.py`: `cert-err33-c`, `cert-err58-cpp`, `bugprone-exception-escape` | A discarded C-library result; a throwing static or thread_local initialiser; interprocedural throw reachability from noexcept functions, destructors, move, swap and `main` |
| `check_analyzer.py`: the clang-analyzer families core, cplusplus, optin.cplusplus, security (minus DeprecatedOrUnsafeBufferHandling), unix, deadcode, nullability | Path-sensitive symbolic execution. The baseline `analyzer_baseline.txt` lines are `<path> \| <check> \| <key> \| <verdict>`. |
| `win_syntax_check.py` | A cross-target syntax check for x86_64 and aarch64 `-pc-windows-msvc`, with a libc++ overlay. It needs only "does the unit compile for target T". |

---

## 5. AST, layout, object and IR dumps consumed (J1, J2, O1, I1)

### 5.1 The harness AST projection

**Files.** `template_harness/harness/clang_ast.py`, `clang_ast_json.py` and `clang_ast_libclang.py`.

**Backends.**
- `HARNESS_AST_READER=json` runs the compile command from the database with `-o -MT -MF -MQ -MD -MMD -c` and launchers removed, and appends `-fsyntax-only -Wno-everything -Xclang -ast-dump=json`.
- The other backend uses libclang in process.

**Stream parsing.** The dump is streamed and never held whole. Top-level declarations are found by Clang's exact pretty-print indentation, and the current file by `"file"` lines, skipping `includedFrom`.

**The projected `Node`.**
- Fields: kind, file, begin/end byte offsets, in_macro, name, a unit-local identity, qualified, target, target_kind, opcode, postfix, arrow, value, type, constant, implicit, access, tag, definition, children, roles, arguments, writes, parameters.
- Named roles per kind: If (init, variable, condition, then, else); Switch; While; Do; For; CXXForRange; Conditional; Binary and CompoundAssign (left, right); Unary (operand); ArraySubscript (base, index); Member (object); Call (callee); CXXMemberCall (callee, object); Return (value); Var and Field (init).

**Projection rules.**
- Templates read as their pattern; instantiations are never read.
- Implicit casts and temporaries are seen through.
- `*Attr`, `*Type`, implicit declarations and default-argument nodes are dropped.

**Facts derived heuristically from type strings.**
- Const methods: the regex `\)\s*const`.
- Parameter types, by splitting the function type.
- Whether an argument is written: a non-const lvalue reference parameter.

**Consumers.** All in the harness, none in GUI.Forms, STXlib or the devkit, and all review aids rather than gates:
- `check_loop_branches.py` (E2), `check_const_restrict.py` (E3), `check_copies.py` (E5), `codemod_records.py` (C3).
- Tests: `test_clang_ast.py` (19).
- CI: `harness-state-machines.yml:303-367`.

### 5.2 Other AST dumps

**`api_reference.py`** (documentation).
- Command: `-ast-dump=json -ast-dump-filter=gui_`.
- Kinds: records, enums, methods, constructors, destructors, functions, function templates, fields, vars, aliases, typedefs, enum constants, class templates, namespaces, access specifiers, parameters.
- Keys: qualType, desugaredQualType, access, tagUsed, completeDefinition, spellingLoc, offset, isImplicit.

**`internal_allocations/membrane.py`** (M4 only).
- Command: `-ast-dump-filter=gui_forms` over a unit including every public header.
- Writes `membrane_types.txt` and `membrane_functions.txt`.

**`stxlib/tools/macos_api` (`ast_stream.py`, `probes.py`).** The generator of STXlib's own macOS API headers.
- Dumps the macOS SDK umbrella headers per architecture and language (`-x objective-c++ -std=gnu++20 -fobjc-arc` or `-x c++`).
- Consumes ObjC interface, protocol, category, method, property and ivar declarations, records, enums, typedefs, functions and vars.
- Consumes the attributes Packed, Aligned, MaxFieldAlignment, ObjCBoxable, ObjCRootClass, ObjCReturnsInnerPointer, ObjCMethodFamily, NS/CF Returns(Not)Retained, NSReturnsAutoreleased, NS/CF Consumed, NSConsumesSelf.
- Also uses `-E -dD` and `-dM` macro dumps, trial compiles, run-time value probes, `llvm-objdump --macho -r/--bind/--lazy-bind/--weak-bind/--dylibs-used`, and `llvm-nm -m`.
- Tests: 33.
- [inf] MIR must ingest Apple SDK headers as Objective-C++ to regenerate these; this is the hardest frontend dependency after C++ itself.

### 5.3 Record layouts

**`abi_audit.py`.**
- Command: `clang -x c -std=c11 -ffreestanding -target <T> -I include -fsyntax-only -Xclang -fdump-record-layouts-complete -Xclang -fdump-record-layouts -` with `#include "gui_forms/c/gf_abi.h"`.
- Targets: `x86_64-w64-windows-gnu`, `x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`.
- Facts: per struct sizeof and alignment, and per field offset, compared against the header parse, the by-value limit of 16 bytes and pointer size 8.
- Its `probe` command also writes static-assert probes.

### 5.4 Object files

| Check | Command | Facts | Verdict |
|---|---|---|---|
| `stack_frames.py` | `llvm-objdump -d -r -C --no-show-raw-insn`; `-t -C` on Mach-O | Frame size per function, simulated from up to 64 prologue instructions (x86-64 push, sub, chkstk; AArch64 sub with lsl #12, pre-indexed stp, x9 realign) | Fail above 256 KiB; report from 64 KiB. Tests: 20. |
| `compare_codegen.py` | `llvm-objdump -d -r --no-show-raw-insn`, `llvm-nm --defined-only -n` | Normalised body hash per mangled function; linkonce copies hashed as a set | Codegen equivalence for restructures. Tests: 11. |
| `check_object_surface.py` | `nm -P` | Defined and undefined symbols per component | Undefined leaves must be in a per-host allowlist |
| `check_no_exceptions.py` | `nm -P` | References to `__cxa_*`, personalities, `_Unwind_*`, `__clang_call_terminate`, `__CxxFrameHandler3/4`, `_CxxThrowException`, `stx_throw`/`rethrow`/`personality_v1` | STXlib objects contain none; the probe must contain them |
| `check_outline_atomics.py` | `nm -P` | `__aarch64_<op><size>_<ord>` helpers lie in `[stxlib_outline_atomics_begin,end)`; no `__aarch64_have_lse_atomics` | Outline atomics come from STXlib |
| `check_unwind_unique.py` | `llvm-objdump --unwind-info` | Duplicate second-level compact-unwind function offsets (the ld64.lld bug) | Fail on a duplicate |
| `abi_audit exports`, `CheckCAbiExports.cmake`, `PeTables.cmake`, `CheckSystemImports.cmake` | `llvm-readobj --coff-exports`, `nm -gjU`, `nm -D`, `objdump -p` | Export and import tables | The exact allowlist |
| `opt_lint.py` | §8 | | |

### 5.5 IR

**`check_internal_allocations.py`.**
- Input: the members of ThinLTO bitcode archives (`GUI_FORMS_LTO=ON` Release), each piped through `llvm-dis`.
- Facts: per function its linkage (instantiated, meaning linkonce/weak/available_externally; local, meaning internal/private) and every `@symbol` named in its body; per global every symbol in its initialiser (vtables); `source_filename`; demangling with `llvm-cxxfilt`.
- Rule: a first-party function must not reach an allocation sink through non-first-party nodes. The sinks are `_Znw*`/`_Zna*`, MSVC `??2@`/`??_U@`, the malloc family, Win32 and COM allocators, glib, and libc++ members compiled into libc++.
- Output: `<library> <module> <function> -> <owner|direct> -> <sink>`.
- Tests: 20.

---

## 6. Facts approximated lexically today (call graphs, recursion, stack, borrows)

**Call graph.** Five independent computations exist [obs]:
- `gfsym` → SCC, a snapshot;
- `exception_facts` → the exception graph;
- `internal_allocations/ir.py`, at IR level;
- the effect pass's in-compiler walk;
- `managed_profile`.

A sixth is lexical: `check_iteration_appends.py` matches calls by name within a class. None is shared.

**Recursion bounds.**
- `check_stxc_smells.py` reads `// recursion-bound: <limit expr>; stack <N> bytes per level` comments above each definition in a cycle of the snapshot.
- Definitions and constants are found lexically.
- The per-level stack figures are typed in by hand from a manual `-fstack-usage` run at `6ebed1b4b` (`gui_forms/tools/stxc_smells/recursion.txt:4`). STXlib's copy says its figures are "not yet -fstack-usage measurements".

**Stack per frame.** Only `stack_frames.py`, which reads disassembled prologues.

**Exception propagation.** Two sources:
- `exception_facts` with the graph judge;
- tidy `bugprone-exception-escape`.

STXlib's no-exceptions proof is `nm`.

**Borrows.**
- "Checked borrows" (`GUI_FORMS_CHECKED_BORROWS`, `include/gui_forms/borrow/borrowed_view/borrowed_view.hpp`, `cmake/Hardening.cmake:26-55`) are a **runtime** library mode, not a static check.
- The static side is:
  - the lexical `check_lifetimebound.py` (annotation required on view-returning declarations; exemption `// lifetimebound: none`);
  - `check_member_views.py`, `check_local_invalidation.py`, and the harness `check_lifetime_rules.py` (borrow-refuses-temporaries, foreign-type-from-declaration);
  - Clang's `-Wdangling`;
  - `stxc-dangerous-conversion-view-temporary`;
  - the report-only `lifetime_lint.py`.

**Other lexical stand-ins for semantic facts.**
- `destructor_index.py`: trivial destructors. Its docstring says the real answer is "the definitionData of each CXXRecordDecl".
- `check_std_rules.py`: the type of `to_string`'s argument, via the lexical `TypeIndex`.
- `check_stxc_smells.py`: float-equality operand types, the same way.
- `exception_scan.py`: declaration heads for signature regexes.
- `export_annotations.py`: mangled-name globs.
- `module_exports.py`: the export set of the named module.
- `abi_class_tables.py`: member tables from headers.

[inf] Each is a query MIR can answer exactly. They are listed as cheap wins in §11, not as dependencies.

---

## 7. Codegen features, attributes and passes of our own (L1–L3, R1)

### 7.1 ManagedThread safe points (L1)

**Two passes.** `stxlib/tools/managed_safepoints/pass.cpp`, 1272 lines; also built into clang, opt and lld-LTO by toolchain-cache `extensions/managed_safepoints`.

**BoundariesPass.** Registered at `registerPipelineStartEPCallback`.
- Reads `llvm.global.annotations` for `"stxlib.managed.boundary"`. A boundary function gets `"stxlib-managed-boundary"` and `noinline`, and loses `alwaysinline`.
- Every other definition is tagged `"stxlib-managed-pending"`.

**SafepointsPass.** Registered at OptimizerLast (skipped on LTO prelink under `lto=backend`) and at FullLinkTimeOptimizationLast; `isRequired`, so it also runs at -O0 and on optnone.

Functions that qualify:
- exact definitions with the pending tag;
- not naked;
- not already managed or a boundary;
- not named `stxlib_managed_*`.

Loops (it uses LoopInfo, ScalarEvolution and CycleInfo):
- Cost is the instruction count, plus call-cost (64) per non-intrinsic call, plus unpolled inner work.
- A loop with `getSmallConstantMaxTripCount` × cost ≤ interval (16384) is not polled.
- Otherwise an innermost, call-free, single-latch counted loop (an `icmp` of `phi+±1` against an invariant bound) is strip-mined with K = interval/cost, capped at 2^(bits−2).
- Every other loop is polled at each latch.
- Irreducible cycles are polled at the header.

Entry poll: in any function with non-intrinsic calls, after the static allocas.

Calls:
- No bracket:
  - an aware callee (mangled prefixes `_ZN6stxlib`, `stxlib_`, `@stxlib@@`);
  - a profiled callee;
  - an intrinsic;
  - inline asm;
  - `returns_twice`.
- A fixed `foreign_depth±1` bracket: a boundary, or an exact non-ODR uninstrumented definition.
- A runtime range-checked bracket: indirect, interposable or foreign declarations.
- A linkonce_odr or weak_odr callee is cloned to an internal `<name>.stxlib_managed` and redirected.
- 51 lock functions get `foreign_locks` accounting: pthread, os_unfair_lock, Win32 CS/SRW, MSVC `_Mtx_*`, libc++ mutexes.
- A bracketed `invoke` or musttail call is an error.

Emitted code:
- TLS `stxlib_managed_poll_words` (`[16 x i8]`, general-dynamic, align 16) through `llvm.threadlocal.address`. On COFF it is a per-module TLS pointer, resolved by `stxlib_managed_poll_resolve()`.
- A poll is `load atomic monotonic i32 @0`, then `icmp ne 0` with branch weights 1:(2^20−1), then a cold `stxlib_managed_poll_slow()`.
- Brackets: atomic add and subtract at @4. Lock accounting at @8. A tail call becomes `TCK_None`, followed by a poll after the call.

Marking:
- The attribute `"stxlib-managed"="1"`.
- A section: ELF `stxlib_managed_text`, Mach-O `__TEXT,__stxmanaged`, COFF `.text$stxmanaged_m`.
- Bounds:
  - ELF `__start_`/`__stop_stxlib_managed_text`;
  - Mach-O `section$start/end$__TEXT$__stxmanaged`;
  - COFF the comdat markers `__stxlib_managed_begin` (0xA5, `.text$stxmanaged_a`) and `__stxlib_managed_end` (0x5A, `$z`).

**Runtime ABI v2** (`stxlib/src/core/managed_poll.hpp`): `struct alignas(16) Words { atomic<u32> condemn@0, foreign_depth@4, foreign_locks@8, reserved }`. `managed_thread.cpp` `may_take` requires `foreign_depth==0 && foreign_locks==0`. [inf] The runtime range check against the section bounds is documented but I found no reader.

**Tests.**
- `check.cpp`, a FileCheck substitute, with one ctest per `.ll`:
  - aware_call, backedge_unknown, boundary;
  - coff_mark, coff_words, coff_strip;
  - entry_poll, foreign_call, indirect_call, invoke_refused, irreducible, linkonce_clone, lock_calls;
  - lto_full_backend, lto_full_prelink, lto_full_prelink_backend, lto_thin_prelink, lto_thin_backend_once, lto_thin_backend_pending;
  - macho_mark, nested_bound, nested_polled, small_bounded, strip_mine.
- `tests/clang_profile.cmake` compiles `e2e_content.cpp` with `-O2 -fno-exceptions -S -emit-llvm -fpass-plugin` and requires:
  - `"stxlib-managed"="1"` and `"stxlib-managed-boundary"`;
  - `call void @stxlib_managed_poll_slow()`;
  - the `llvm.threadlocal.address` of `@stxlib_managed_poll_words`;
  - `stxlib.depth.in` and `stxlib.depth.out`.

### 7.2 `-fstx-trace` function tracing (L2)

**Where it is.** `diagnostics/clang/trace/{StxTrace.h, X86StxTrace.cpp, AArch64StxTrace.cpp, apply.py}`, which is toolchain-cache patch 0012.

**Frontend.**
- A driver flag `-fstx-trace`/`-fno-stx-trace`, and a CodeGen option.
- Two attributes: `[[clang::stx_untraced]]` and `[[clang::stx_kernel]]` (Function and ObjCMethod). Without the patch, `STXLIB_UNTRACED` and `STXLIB_KERNEL` fall back to `annotate("stx.untraced")` and `annotate("stx.kernel")`.
- IR function attributes: `"stx-trace"`, unless the function is marked; `"stx-kernel"`, also put on declarations.

**Selection.**
- A function is traced if it has at least 32 non-meta MachineInstrs or any loop.
- Naked functions, thunks and unmarked functions are skipped.
- The thresholds are options.

**Kernel check** (-O1 and above). A `stx_kernel` function may call only:
- another kernel;
- a noreturn function;
- the mem* and `*_chk` functions, bzero, sqrt(f) and fma(f);
- compiler-emitted externals.

An indirect call is refused.

**x86-64 sequence.**
- Entry: `cmpb $0, stx_trace_word(%rip); jne cold`; the cold path is `leaq body(%rip), %r11` followed by a tail jump to `stx_trace_enter`.
- Return: a conditional tail jump to `stx_trace_leave` at RET64.
- `ENDBR64` stays first.
- On Win64, `stx_trace_leave_frame` is called before the epilogue.
- Skipped exits: CLEANUPRET, CATCHRET, exits that read EFLAGS, and r11 tail calls.

**AArch64 sequence.**
- `adrp x16; ldr w16; cbnz w16, cold`, then `adr x17, next; b stx_trace_enter` or `b stx_trace_leave_to`.
- On Windows: `SEH_Nop` codes, placed before `SEH_EpilogEnd`.

**Runtime.** `stxlib/src/hosted/trace/*`:
- 16-byte events `{u64 ticks; u64 subject_and_kind}`;
- the engine is built with `-mgeneral-regs-only -fno-stx-trace`;
- CMake probes `check_cxx_compiler_flag(-fstx-trace)`;
- tests use `[[clang::musttail]]` across traced functions.

**Owner rulings recorded in `diagnostics/BUILD_PLAN.md`.**
- Tracing is a shared-word test plus a branch: "Use the branch".
- One complete compiler-written record per function: number, address range, marks, restore rules, landing pads and actions. `.pdata`, compact unwind, `.eh_frame`, DWARF and PDB are conversions from it: "Never propose the partial record again".
- Trace rings come from a fixed pool; clocks are `rdtsc`/`cntvct`.
- A 32-byte always-on gate record.
- A `<image>.stxsym` symbol file matched by build id.

The record and the symbol file are not yet written [obs].

### 7.3 Exceptions and unwind (L3, R1)

**`<arch>-stx-windows-msvc`** (patch 0011):
- Microsoft names, type descriptors and ThrowInfo;
- Itanium landing pads with the personality `__stx_personality_v1`;
- a throw is `__cxa_allocate_exception` followed by `__stx_throw(obj, ThrowInfo)`; a rethrow is `__stx_rethrow`;
- each catch clause is a comdat `__stx_catch.<flags>.<TypeDescriptor>` `{i32 flags, imagerel TypeDescriptor}` in `.xdata`;
- no funclets.

**The runtime reads, natively:**
- Mach-O `__unwind_info` and `__eh_frame`;
- ELF `.eh_frame` (a DWARF CFI interpreter, including `DW_CFA_GNU_args_size`);
- Windows x64 and ARM64 `.pdata`/`.xdata` (including `save_next`).

Every function needs an unwind entry:
- `-fasynchronous-unwind-tables` everywhere;
- `-funwind-tables` for `stxlib_state` on Apple;
- on Windows x64, a frame-pointer function without an entry is killed without the handler being called.

**Exports.** ELF version `STXLIB_EXCEPTIONS_1`: `__cxa_*`, `__gxx_personality_v0`, `_Unwind_Resume`, `_Unwind_Backtrace`, `_Unwind_GetIP` and the rest. Also `__objc_personality_v0`.

**Known miscompiles carried as patches** (toolchain-cache `claude/fold-2026-12-22`, `llvm/23.1.7/series.toml`, vendor `gf2`):
- 0007 BasicAA setjmp;
- 0009 Windows ARM64 CATCHRET clobbering x0;
- 0010 postra-machine-sink of EH pads (LLVM #224802; on gf1 the workaround is `-mllvm -disable-postra-machine-sink`);
- 0013 SLP operand-order tie-break, so that compilers built on libc++ and on libstdc++ emit identical code;
- lld-macho fixes 0001–0006, including duplicate `__unwind_info` entries, which `check_unwind_unique.py` guards.

[inf] These are the regression classes the MIR backend's forensics must cover from day one.

### 7.4 Sections and symbols read at run time (R1)

| Producer | Section and symbols | Reader |
|---|---|---|
| Localizable and effect notes (§2) | `__DATA,__gui_forms_loc` / `.note.gui_forms.loc` (PT_NOTE) / `.gfloc$m`; u32 LE note format | `gui_forms_notes.hpp`, `stxlib/images.hpp` |
| Debugger anchor | `.stxshdw` (MSVC `#pragma section` + `__declspec(allocate)` + `/INCLUDE:`; Mach-O `__DATA,.stxshdw`; ELF `used,retain`); `AnchorDescriptor{"STXSHDW1", struct_size, layout_key, registry_address,…}` | VS Concord filter; `debugger_anchor_tests.cpp` |
| Managed text | §7.1 bounds | ManagedThread (range check) |
| Windows startup | `.CRT$XIA/XIZ`, `$XCA/XCZ` (the compiler emits dynamic initialisers to `.CRT$XCU`), `$XLA/XLZ/XLC/XLD/XLY`, `$XDA/XDZ`, `.tls`/`.tls$ZZZ`, `_tls_used` in `.rdata$T`, `_load_config_used` (fixed offsets: SecurityCookie 88, guard check/dispatch 112/120, guard tables), `__security_cookie`, `__chkstk`, `.stxmod` `ModuleMark{"\0STXMOD1",…}` | STXlib's Windows startup and runtime |
| Test regions | `__DATA,__stxtest`, `.stxtest`, `.note.stxtest` | `images_tests.cpp` |

**Registries.** There are no static-constructor registries and no linker sets [obs]. The control registry, event catalog, message packs and embedded data are generated sources, and MCP tools register at run time. `check_globals.py`, `check_exit_statics.py` and `cert-err58-cpp` police static initialisation.

### 7.5 Attributes, builtins, pragmas and flags MIR must accept [obs; counts are from the reader]

**Attributes.**
- Standard: `nodiscard` (about 23k), `noreturn`, `maybe_unused`, `fallthrough`, `no_unique_address` (plus `msvc::no_unique_address`), `likely`, `unlikely`, `assume`, `deprecated`.
- Clang: `lifetimebound`, `annotate` (strings `gui_forms.localizable:*`, `gui_forms.effect_vocabulary`, `gui_forms::d15_bridge`, `stxlib.managed.boundary`, `stx.untraced`, `stx.kernel`, `early_exit.<kind>` ×11), `musttail`, `trivial_abi` (with `__is_trivially_relocatable`), `reinitializes`, `no_sanitize`.
- Thread safety: `capability`, `scoped_lockable`, acquire, release and try-acquire, `guarded_by`, `pt_guarded_by`, `no_thread_safety_analysis`.
- gsl: `Owner` and `Pointer`.
- GNU: `used`, `retain`, `section`, `aligned`, `visibility`, `noinline`, `always_inline`, `cold`, `returns_nonnull`, `nothrow`, `format`, `target("crc"|"sse4.2"|"avx2"|"fma")`, `no_stack_protector`, `vector_size`, `ext_vector_type`, `weak`, `weak_import`.
- ObjC ARC family (`ns_*`, `cf_*`, `objc_precise_lifetime`).
- Calling conventions: `pcs("aapcs-vfp")`, `__vectorcall`, `sysv_abi`.
- `__declspec`: `dllimport`/`dllexport`, `selectany`, `uuid` (with `__uuidof`), `novtable`, `align`, `allocate`.

**Pragmas.**
- `push_macro`/`pop_macro` (1,440 each, the consumer shield).
- `clang fp contract(off)`, `STDC FP_CONTRACT`.
- `clang attribute push(target(...), apply_to=function)` via `_Pragma`.
- `GCC target`, `clang loop vectorize(disable)`, `unroll`.
- `pack` (846), `comment(linker,"/INCLUDE:...")`, `section`, `const_seg`, `function`.
- `clang assume_nonnull`, `clang system_header`, `clang diagnostic`, `message`.

**Builtins.**
- Overflow arithmetic; the bit operations popcount, clz and ctz; the fp classification family.
- `bit_cast`, `launder`, `addressof`, `is_constant_evaluated`, `offsetof`, `operator_new`/`operator_delete`.
- `convertvector`, `shufflevector`, `prefetch`, `trap`, `alloca(_with_align)`, `frame_address`, `return_address`, `expect`, `assume`, `unreachable`, `bswap32`, setjmp/longjmp.
- Target intrinsics: `ia32_pause`, `ia32_crc32*`, `arm_yield`, `arm_dmb`, `arm_crc32*`.
- `__CFStringMakeConstantString`.
- Headers: `<immintrin.h>`, `<arm_neon.h>`, `<cpuid.h>`.

**Language and flags.**
- C++20 and C11, extensions off.
- `consteval`, `constinit thread_local` (161 uses, default TLS model), `std::source_location`, designated initialisers.
- One named module (`modules/gui_forms.cppm`, through clang-scan-deps); no `import std`.
- Objective-C++ with `-fobjc-arc` and `-fno-objc-msgsend-class-selector-stubs`.
- `-fno-exceptions` (STXlib, enforced at configure), `-fno-rtti`, `-ffp-contract=off` (70 uses; STXlib refuses every fast-math flag).
- `-ffunction-sections -fdata-sections`; `--gc-sections`, `-dead_strip`, `/OPT:REF /OPT:NOICF`. ICF is off deliberately, because code compares function addresses.
- ThinLTO.
- Hardening: `-fstack-protector-strong`, `-fcf-protection=full`, `-mbranch-protection=standard`, CFG (`-Xclang -cfguard`, `/guard:cf`, `-mguard=cf`), `-z relro -z now`.
- PIC.
- Outline atomics on Linux and FreeBSD arm64.
- Export control: version scripts, `-exported_symbols_list`, `.def` files with `Name=gf_compat_Name`.

**Sanitizers.**
- ASan+UBSan (`-fno-sanitize-recover=undefined`; `-fno-sanitize=function` on macOS, because with ld64.lld it makes C++ exceptions uncatchable).
- TSan, with an instrumented libc++, because statically linked `__cxa_guard_*` is otherwise invisible.
- MSan with origins and an instrumented libc++.
- STXLIB_INTEGER_CHECKS: signed and unsigned overflow, shift, implicit truncation and sign change, float-cast, pointer overflow; `-fno-sanitize-recover=all`; opt-out `no_sanitize("unsigned-integer-overflow",…)`.
- libFuzzer (`fuzzer`, `fuzzer-no-link`).

**Runtime sanitizer APIs called.** `__asan_(un)poison_memory_region`, `__asan_address_is_poisoned`, `__sanitizer_get_allocated_begin/size`; STXlib's Windows libc hands its heap to the ASan allocator (the only "interceptor port"); `__has_feature(*_sanitizer)`.

**Not used.** Coverage mapping and PGO. `ci_main_coverage.py` is tree-receipt reuse, not code coverage.

---

## 8. Emitted-code review: `opt_lint` (item 4)

**Input.** `llvm-objdump -d -r --symbolize-operands --no-show-raw-insn`, `-t` and `--unwind-info` of each **AArch64 Mach-O** object of a macos-arm64 build, restricted to library scope (about 750 of 870 objects, `LIBRARY_EXCLUDES`); `llvm-cxxfilt --strip-underscore`; optionally the exception facts' N records (`opt_lint.py:1127-1151`).

**CFG.** Basic blocks split at `b`, `b.cond`, `cbz`, `cbnz`, `tbz` and `tbnz` and at their targets; a relocated `b` is a tail call. Natural loops come from dominators. A retreating edge whose target does not dominate its source is irreducible: it is counted, and a loop holding one of its blocks is skipped. Innermost means the loop holds no other header (docstring, `:39-49`).

**Passes** (docstring, `:4-38`):
- **spill.** A load or store whose base is `sp` (or `x29` when the prologue makes it the frame pointer) inside an innermost loop, outside the prologue and epilogue.
  - Loops that call are counted, not reported.
  - Paired byte slots (a small string's size byte, an optional's flag) are ignored.
  - The plugin's objects are excluded.
- **reload.** In a call-free loop, a load with an unwritten base register and a constant offset, while the loop also stores through a different base.
  - A store to the stack does not count.
  - Acquire and exclusive loads are never candidates.
  - A load of an address the loop also stores to is not flagged.
- **unwind.** In a function the facts mark noexcept: calls to `___cxa_*`, `__Unwind_Resume` or the standard library's `__throw_*`, or a compact-unwind entry with a personality and an LSDA. Each finding is classed:
  - `terminate`: the implicit terminate pad (`___clang_call_terminate`, or `std::terminate` / `___cxa_begin_catch` followed by terminate); counted, not gated;
  - `contained`: the function catches internally;
  - `escape`: contradicts the facts.

**Symbol mapping for unwind.** The demangled qualified name, with the return type, parameters, the function's own template arguments, `std::__1::` and ABI tags removed, must equal a fact's qualified name. A looser key drops every template argument list. A key with disagreeing facts is ambiguous and maps nothing.

**Output.**
- `opt_lint.json`: findings, the objects read, and the unwind evidence per function.
- `opt_lint_summary.txt`.
- **Gate**, against `tools/opt_lint/baseline.txt`:
  - lines are `<pass> | <object> | <mangled symbol> | <site> | <reason>`;
  - sites are `loop` (`loop #2`…), `ldr #0x18`, or the unwind class;
  - results: NEW, STALE, UNREVIEWED (a reason of TODO), with exit 0, 1 or 2;
  - current lines: 637 reload, 189 spill and 1482 unwind.

**CI.** The macOS arm64 native job runs `run` and `check --passes spill,reload`, then uploads `opt-lint-objects-<commit>`. The unwind check runs in whichever job finishes second (the macOS job or `exception-graph`). The step has a one-minute budget, with the instruction "Never raise the limit".

**Tests.** `test_opt_lint.py` uses recorded objdump text (fixtures `spill.objdump`, `reload.objdump`, `unwind.{objdump,symbols,unwind,facts.gz}`):
- spill: found in an innermost loop; not flagged outside loops, in the prologue or epilogue, or in an outer loop; an irreducible loop is skipped and counted; a calling loop is counted; paired byte slots are ignored; x29 counts only as a frame base; plugin objects are excluded.
- reload: found with an aliasing store; not flagged for a stored address, without a store, with a call, or with a written base, a written offset or ordered loads.
- unwind: the terminate pad is expected; a real throw or catch in noexcept is found; throwing functions are not checked; a guard abort before terminate is the terminate pad; mixed overload sets are ambiguous; copy members take their own overload's fact; special members are told apart.

`test_opt_lint_check.py` tests the gate.

[inf] The existing review exists only for AArch64 Mach-O, because x86-64 and ELF/COFF were never written. It recovers loops, frame bases and noexcept from machine code. MIR has each of these as a fact before emission, so the native capability is a query over MIR's machine IR keyed by MIR's own symbol identity, for every target, with the same three verdicts.

---

## 9. Debugger, symbolizer and crash reports (item 5)

**Debug information** [obs].
- Only defaults: no `-gdwarf-N`, split DWARF, `-gcodeview`, PDB flags or build-id use.
- `-g` and `-gline-tables-only` (sanitizer, TSan and profile builds); `-fdebug-compilation-dir=.` and `-ffile-prefix-map=<src>=gui_forms`, for cache sharing and reproducibility.
- `dsymutil` under `-g` on macOS.
- Windows packages are stripped with `llvm-strip --strip-unneeded`; no symbols are kept or uploaded.

**Stack capture.**
- `stxlib/stack_trace.hpp` walks the frame-pointer chain within the recorded stack bounds, falling back to `_Unwind_Backtrace`.
- Windows uses `RtlCaptureStackBackTrace`, which needs frame records on arm64 (`-fno-omit-frame-pointer` is always set there).
- Up to 128 frames.
- Line format: `#i 0x<16hex> <image>+0x<off>[ <symbol>+0x<off>]`.

**Symbolisation.**
- In process: `stxlib::describe_address`, using `dladdr` or a walk of the PE export directory (deliberately not DbgHelp), plus demangling.
- `fail_fast.cpp` prints image+offset, looking up return addresses one byte back.
- Out of process: `llvm-symbolizer` (`trace_report.py --functions=linkage --demangle --no-inlines`; `diag_hang.sh`), ASan `symbolize=1`, and `perf report`. The NUC maps `addr2line` to `llvm-symbolizer`.

**Crash reporting.**
- `SetUnhandledExceptionFilter`; the exception runtime answers fault dispatch with "continue search".
- No minidump, crashpad or breakpad.
- The Visual Studio Concord filter reads `.stxshdw`; Just-My-Code uses `[DebuggerNonUserCode]`.

**Planned** (`diagnostics/BUILD_PLAN.md:46-64`). One complete per-function record written by the compiler; a `<image>.stxsym` file matched by build id; DWARF and PDB as conversions from it. Nothing of this is written yet.

[inf] MIR need not emit DWARF or PDB for our own tools. It must emit them for foreign debuggers (lldb, VS, perf) and for sanitizer symbolisation, as conversions from MIR's per-function record, which is the owner's ruling.

---

## 10. Capability specifications

Each capability is phrased as the question MIR answers, the facts in language terms, the point where they exist in MIR, the output schema, and the acceptance fixtures (existing, to be ported). They are named by MIR phase. Where existing output formats are Clang-shaped (USRs, `-ast-dump=json`, tidy check names), the specification keeps the **verdict** and the **baseline key** and replaces the Clang-shaped identity with MIR's own. [inf] for every design choice in this section.

### C1. Unit facts: command, defines, language, target
- **Question.** For a unit: its language, target triple, define set (with -D/-U order resolved), exceptions on or off, and include closure.
- **Facts.** The resolved configuration; the macro table at the end of the command line; the included files with their system/first-party class (including `#pragma clang system_header`).
- **Point.** Before preprocessing (the configuration); during preprocessing (the closure).
- **Output.** A unit record `{unit id, source, target, language, defines[], exceptions, includes[{file, system}]}`.
- **Replaces.** `PreprocessorOpts().Macros` (managed-profile selection); `ninja -t deps` and `compile_commands.json` scraping (stxc change selection, gate sharding, check_cert_tidy narrowing); `-E -dD`/`-dM` (macos_api).
- **Fixtures.** managed_profile's unit selection (2 profiled, 1 unprofiled); stxc `--changed-from` selection tests.

### C2. Source map and the edit channel
- **Question.** For any program entity or expression: its spelling and expansion location, macro-argument versus macro-body origin, presumed line and column (ignoring `#line`), byte range of the written tokens, real path relative to a root. And: apply a set of byte edits atomically and idempotently.
- **Facts.** The token stream with expansion provenance; file identity by real path.
- **Point.** Preprocessing and lexing.
- **Output.** Location `{file (root-relative real path), offset, line, column, expansion: {file, offset} | none, macro: arg|body|none}`. Edit `{file, offset, length, text, group, role}`, merged across units with conflict detection.
- **Replaces.** clang-apply-replacements YAML, stxc `--export-fixes`, house_policy rewrite plans, d15 edit JSON.
- **Fixtures.** The stxc FixtureTests (idempotence, third_party and ObjC untouched); d15 `v1_overlaps` and `v2_merged_bridges` (conflicting edits); the macro fixtures (`narrow_multiply.fail` reports at the macro use; array_decay "inside a macro").

### C3. Syntactic-pattern findings (house subset, lexical rules)
- **Question.** Where does the code use a construct from a named set, written by the user (not in system headers, not implicit)?
- **Facts.** Construct kinds as written:
  - the comma operator (built-in or overloaded);
  - `class` versus `struct` keys, written access of bases, presence of access specifiers;
  - auto and decltype(auto) placeholders and what they deduce;
  - lambdas, structured bindings, `->` member access, trailing returns, consteval, defaulted comparisons, `if constexpr`, requires-expressions, decltype, coroutines, designated initialisers, concept-ids;
  - named std entities in types or references;
  - `#define` kinds, `<cctype>` use, virtual default arguments;
  - multi-declarator declarations.
- **Point.** After parsing, with names bound (before instantiation).
- **Output.** A finding `{rule, disposition: violation|admitted|review, exception id?, location (C2), enclosing entity (C5 id), message}`, plus optional edits (C2).
- **Replaces.** house_policy_check; stxc comma, public-data and the text passes; tidy isolate-declaration.
- **Fixtures.** house_policy `BAD_SOURCE` (13 kinds) and `ADMITTED_SOURCE`; stxc text-rule tests; the public-data collect/fix tests.

### C4. Annotations: a first-class property channel
- **Question.** Which entities carry a project annotation (namespaced key plus argument), and does it reach codegen?
- **Facts.** Annotation key and value on declarations, parameters and fields, inherited across redeclarations, instantiation patterns and overridden methods. The current keys are:
  - `gui_forms.localizable:<p>`, `gui_forms.effect_vocabulary(fixed, per_pixel)`, `gui_forms::d15_bridge`;
  - `stxlib.managed.boundary`, `stx.untraced`, `stx.kernel`, `early_exit.<kind>`.
- **Point.** Parsing; queryable from semantic analysis through codegen and LTO. Today the only channel to the IR is `llvm.global.annotations`.
- **Output.** `{entity id, key, value}`, visible to every later phase, and as function attributes in machine IR.
- **Design note.** These are native MIR attributes, not strings. `annotate` should remain only as the portable spelling.
- **Fixtures.** The managed_profile boundary (`transaction` is not reported); `boundary.ll`; the localizable probe; d15 `v1_bridge`.

### C5. Stable entity identity and printing
- **Question.** What is the stable, cross-unit, cross-configuration identity of a declaration, and its canonical printed type and signature?
- **Facts.** The qualified name with template arguments; the internal-linkage disambiguator (file); the canonical type with namespaces fully qualified and no tag keywords; the function signature (return, parameters, variadic, cv and ref qualifiers, without the exception spec); the mangled name per target ABI (Itanium and MSVC).
- **Point.** Semantic analysis.
- **Output.** `{id, qualified name, pattern id?, signature text, mangled[target]}`. The id grammar is MIR's own.
- **Replaces.** USRs (exception_facts, managed_profile, stxc public-data, d15, gfsym); the demangled-name join that opt_lint and internal_allocations do through `llvm-cxxfilt`; the mangled-glob guessing in `export_annotations.py`.
- **Fixtures.** The exception_graph fixtures, ported from USR strings to MIR ids (signature strings such as `void (Control &, int)` keep their meaning); the opt_lint mapping tests (mixed overload set ambiguous; a special member tells its own fact); `export_annotations selftest`.

### C6. Typed expression facts: conversions, temporaries, constant values
- **Question.** For every expression: its type, value category, implicit-conversion chain with exact kinds, the temporaries it materialises and their lifetime extension, the resolved callee (function, constructor, conversion operator, operator new/delete, rewritten operator), and its integer, boolean or rvalue constant value with a side-effect flag.
- **Facts.**
  - Conversion kinds: lvalue-to-rvalue, no-op, array decay, derived-to-base with base path and virtuality, constructor conversion, user-defined conversion, integral, floating, boolean and pointer conversions.
  - The usual-arithmetic-conversion computation type.
  - Null-pointer-constant classification.
  - Both syntactic and semantic initializer lists, with fields paired to inits after bases.
  - The implicit object argument; the operator-call operand shift.
  - Instantiation versus pattern links; parent queries.
- **Point.** Semantic analysis, per instantiation.
- **Output.** A queryable typed tree. The tree is the API; there is no dump format to preserve. A JSON dump for docs is optional (`api_reference.py`, `membrane.py`).
- **Consumers.**
  - stxc narrow-multiply, array-decay, dangerous-conversion, virtual-base and integer counters;
  - the localizable literal flow;
  - the cast pass;
  - d15;
  - the harness projection (E2/E3/E5/C3);
  - the tidy narrowing, implicit-bool, c-style-cast and init-variables checks.
- **Fixtures.** stxc `conversions/*.{pass,fail}.cpp` (46 marks plus `value_preserving`); cast_pass ×5; `test_clang_ast.py` (19); house_policy auto-rewrite reasons.

### C7. Declaration and record facts, and layout per target
- **Question.** For each record:
  - its bases (virtual or not), fields (access, annotation, type), and special members (user-declared, defaulted, deleted, trivial, implicitly deleted);
  - its exception spec for copy, move and destroy;
  - trivially copyable, trivially relocatable, `trivial_abi`;
  - virtual destructor (recursively), final;
  - gsl Owner/Pointer (declared or inferred for std types);
  - sizeof, alignof and field offsets per target.
- **Facts.** As stated; layouts for the five ABI triples.
- **Point.** Semantic analysis. Layout needs the target and comes before codegen.
- **Output.** `{record id, bases[], fields[{name, offset, size, access, annotations}], size, align, special_members{...}, traits{...}}`.
- **Replaces.** `-fdump-record-layouts` (abi_audit); `destructor_index.py`; tidy special-member-functions; effect state rules; d15 eligibility; cond-init ABI `struct_size` checks.
- **Fixtures.** `test_abi_audit_exports`; effect `oversized_state` and `pointer_state`; stxc `cond_init/abi.cpp`; the special-members baseline (330 entries) as a regression oracle.

### C8. Standard warnings and lint analyses, as native diagnostics
- **Question.** The analyses of §4: switch coverage, shadowing, narrowing with value ranges, unused, thread-safety capabilities, dangling with lifetimebound and Owner/Pointer, init-variables, implicit-bool, special members, thrown base class, discarded C results, throwing static initialisers, self-assign, unreachable code, vla, unused result, unguarded availability.
- **Facts.** C6, C7, plus name lookup, and the capability and lock state per scope.
- **Point.** Semantic analysis; dangling and thread-safety need a per-function CFG (C9).
- **Output.** A diagnostic `{rule id, severity, location, message, args{...}, fixes[]}`. A machine-readable stream is primary; the text line `path:line:col: severity: message [rule]` is a rendering of it. Rule ids are MIR's own, with a mapping table from the current `clang-diagnostic-*` and tidy names so existing baselines carry over.
- **Fixtures.** `test_state_machines.py` (43); `test_check_cert_tidy` (9); the stxc tidy fixtures and baselines (shadow 119/122, narrowing 85/88, special-members 327/330, unused); `test_check_analyzer` (6) plus `analyzer_baseline.txt`.
- **Note.** The static analyser (path-sensitive) is the largest single item. Treat it as its own MIR subsystem, after C9 and C12.

### C9. Per-function control-flow and dataflow
- **Question.** For each function body: its CFG with initialisers, try regions and handlers, no-return marks, and true/false successors; reaching definitions of scalar locals, members of `this`, buffer elements (up to 64) and out-parameters along feasible paths; per-callee summaries.
- **Facts.** C6 plus the CFG, path conditions over locals compared with constants or enumerators or null, and callee summaries within the unit.
- **Point.** After semantic analysis, before lowering. This is MIR's high-level IR.
- **Output.** cond-init findings `stxc-cond-init-{local,member,member-state,buffer,out,abi}` at the read's location, plus the coverage counters listed in §3.1.
- **Fixtures.** `fixtures/cond_init/{locals,members,buffers,out_parameters,abi}.cpp`, with exact lines; `-null-text` guard cases in `dangerous_conversion.{fail,pass}.cpp`.

### C10. Bounded-program verification and the effect record
- **Question.** Is a registered effect or signal program inside the effect language, and is its saturating static operation bound within its declared budget? Emit the proof record into the object.
- **Facts.**
  - Instantiations of the registration templates.
  - Constant evaluation of the declaration object.
  - Visible callee bodies; vocabulary annotations with costs.
  - Loop shapes: range-for over constant extents; `for` loops comparing the loop variable with a constant, where the variable is unwritten and the condition can fail.
  - The forbidden-construct set (§2.3).
  - The state record's traits and size.
- **Point.** Semantic analysis over instantiations. Saturating arithmetic is done in the frontend.
- **Output.** Errors with the exact texts of §2.3, each with a note naming the effect and one note per loop. Plus the note record `0x47464c02` (C14).
- **Fixtures.** `gui_forms_tests/tests/effect_pass/*.cpp`, 21 cases with head-line regexes.

### C11. String-literal flow to annotated sinks, and the literal table
- **Question.** Which ordinary or UTF-8 literals reach a parameter or field annotated `gui_forms.localizable:<p>` without computation? The routes are calls, constructors, operator=, member calls on annotated cells, aggregate initialisation, built-in assignment, and constant variables up to depth 8.
- **Facts.** C4, C6, the enclosing entity (named after its pattern; lambdas get the suffix `::<lambda>`), and the expansion location.
- **Point.** Semantic analysis over instantiations, including generic-lambda specialisations.
- **Output.** The record `{property, name "v-"+fnv1a64[0:48 bits] hex, file, line, column, function, literal}` in note `0x47464c01` (C14).
- **Fixtures.** The configure probe. [inf] Add accept fixtures for each route, because no per-route fixture exists today.

### C12. Whole-program symbol graph
- **Question.** Over all units of a configuration:
  - the call, virtual-call, override, address-taken, callback-passed, callable-handed, type-erased-call (`std::function`, `UniqueCallbackOf`), call-by-signature and constant-table edges;
  - try regions with caught types; throw types (including rethrow resolution and `std::bad_alloc` from allocation);
  - noexcept state (yes, no, deferred for implicit destructors);
  - base classes;
  - annotations (boundaries, aware namespaces);
  - per-unit profile membership;
  - inline asm, setjmp and longjmp sites.
- **Facts.** C5 ids, C6 resolved callees, C7 bases, C4, C1 unit membership.
- **Point.** Semantic analysis per unit; merged at link or by a whole-program query in the database. It must update incrementally per unit.
- **Output.** A typed edge store, queryable. The judges ported onto it:
  - **Exception escape** (G-EXC-1): `FINDING <check> <path> <function>: <types> may leave this <edge|noexcept function>`, with the same toml edge, boundary and exempt configuration.
  - **Managed coverage**: findings `managed-*`, with the coverage keys.
  - **Recursion**: SCCs over call and vcall edges, joined with `// recursion-bound:` declarations and with C13 frame sizes. This replaces the gfsym snapshot and the hand-typed stack figures.
  - **Allocation reach**: first-party → sink through non-first-party nodes (internal_allocations), computed on MIR's lowered IR so that libc++ members compiled into the library are seen.
- **Fixtures.** `exception_graph/fixtures/*.in` (10), with ids re-spelled; `managed_profile/` (marks and coverage); `test_check_exception_edges` (21); `test_check_internal_allocations` (20); `recursion_cycles.txt` (295 lines) and `recursion.txt` as the current oracle.

### C13. Codegen-time facts per function: frame, loops, unwind, body hash
- **Question.** For each emitted function and target:
  - its frame size and stack-probe use;
  - its natural loops (innermost, call-free, irreducible);
  - stack spills and reloads inside innermost call-free loops, after register allocation;
  - constant-address reloads across stores through another base;
  - unwind machinery (personality, LSDA, calls to the throw and resume family) in a function that semantic analysis marked noexcept;
  - a normalised body hash.
- **Facts.** Machine IR after register allocation and frame lowering, joined with the C5 id and the C12 noexcept state, so no demangling join is needed.
- **Point.** After register allocation and prologue/epilogue insertion, at emission.
- **Output.**
  - `{id, object, frame_bytes, probes, loops[{innermost, calls, irreducible, spills[], reloads[{mnemonic, offset}]}], unwind{class: none|terminate|contained|escape, evidence}, body_hash}`.
  - Gate keys, unchanged: `<pass> | <object> | <id> | <site> | <reason>`.
  - Frame-size verdict: 256 KiB fail, 64 KiB report.
- **Fixtures.** The `test_opt_lint.py` cases (§8), ported from objdump text to MIR machine-IR fixtures per target; `opt_lint/baseline.txt` (2,308 lines) as the regression oracle on macOS arm64; `test_stack_frames.py` (20); `test_compare_codegen.py` (11).

### C14. Object metadata sections and symbol control
- **Question.** Emit per-unit metadata blobs into named sections with retain/used, a given alignment, no sanitizer redzones and per-format names. Emit section start/stop bounds per format. Control exports (version scripts, export lists, `.def` files) and visibility.
- **Facts.** The target's object format; the metadata payloads (C10, C11, C15); the export set (`GUI_FORMS_API`, `GF_ABI_EXPORT`, `STXLIB_STATE_API`) — which MIR knows exactly, removing `export_annotations.py`'s globbing.
- **Point.** Codegen and link.
- **Output.**
  - The note format (u32 LE `namesz=9`, descsz, type, `GUIForms\0` padded to 12, then the description padded to 4).
  - Sections:
    - Mach-O `__DATA,__gui_forms_loc`;
    - ELF `.note.gui_forms.loc`, SHT_NOTE in PT_NOTE;
    - COFF `.gfloc$m`.
  - The `.stxshdw` anchor.
  - The `.CRT$X??` and TLS directory sections, `_load_config_used`, `.stxmod`.
  - Linker-kept regions under `--gc-sections`, `-dead_strip` and `/OPT:REF`.
- **Fixtures.** `stxlib/tests/images_tests.cpp` (`__stxtest`, `.stxtest`, `.note.stxtest`); `debugger_anchor_tests.cpp`; the localizable probe; `check_outline_atomics`, `check_object_surface`, `CheckCAbiExports` and `PeTables` against the shipped allowlists.

### C15. Safe-point instrumentation (ManagedThread)
- **Question.** Make every profiled function reach a poll within a bounded number of operations, bracket foreign calls, account lock calls, and mark and section the instrumented code.
- **Facts.** Profile membership (C1); boundary and aware annotations (C4); natural loops and cycles with reducibility; maximum trip counts (scalar evolution); call classification (exact definition, ODR, interposable, intrinsic, inline asm, returns_twice); the lock-function table.
- **Point.** Mid-level IR after optimisation; again at the LTO backend, exactly once per function.
- **Output.** The exact runtime ABI v2 of §7.1: symbols, TLS words, offsets, section and bound names, attribute names. The ABI is the contract, and `managed_poll.hpp` moves with the pass.
- **Fixtures.** The 24 `.ll` cases, ported to MIR IR; `clang_profile.cmake` e2e strings, restated as MIR facts; managed_thread runtime tests.

### C16. Function tracing and the kernel rule
- **Question.** Insert the entry and exit word test and branch into qualifying functions (at least 32 instructions, or any loop; not untraced, naked or a thunk). Refuse a kernel function that calls a non-kernel.
- **Facts.** The marks (C4); the machine-instruction count and loops (C13); call targets.
- **Point.** Late machine IR, after prologue/epilogue insertion and before emission. It must interact correctly with CET (`endbr64` first), Windows SEH epilogues and tail calls.
- **Output.** The exact sequences and runtime symbols of §7.2: `stx_trace_word`, `stx_trace_enter` (body address in r11 or x17), `stx_trace_leave`, `stx_trace_leave_to`, `stx_trace_leave_frame`. The kernel diagnostic is a compile error.
- **Fixtures.** `diagnostics/clang/trace/tests`; `stxlib/tests/trace/conformance.cpp` (musttail across traced functions).
- **Owner ruling, binding.** MIR writes the one complete per-function record (C17) at the same point.

### C17. The per-function record, unwind tables and debug-info conversions
- **Question.** For each function: its number, address range and marks; per-PC restore rules; landing pads and actions; catch types. From that record, every platform form: `.eh_frame` (CFI, including `GNU_args_size`), Mach-O compact unwind (`__unwind_info`, unique second-level entries, nothing for empty sections), Windows `.pdata`/`.xdata` x64 and ARM64 (`save_next`, `SEH_Nop`, epilogue rules), the `stx-windows-msvc` catch tables (`__stx_catch.<flags>.<TypeDescriptor>`, `__stx_personality_v1`), DWARF line tables and full DWARF, and later PDB.
- **Facts.** The final machine code, the frame layout, EH regions from semantic analysis, source locations (C2).
- **Point.** Emission and link.
- **Output.** The record plus the conversions. Also `<image>.stxsym` matched by build id (planned).
- **Fixtures.**
  - `check_unwind_unique.py` (4);
  - `check_no_exceptions.py`;
  - STXlib's exception runtime tests on all hosts;
  - the four known miscompiles as standing fixtures: setjmp aliasing; ARM64 CATCHRET x0; post-RA sinking of EH pads; SLP operand order across host C++ libraries.
  - `diagnostics/clang/scan_pads.py` as a detector of their class.

### C18. Sanitizer and hardening instrumentation
- **Question.** Instrument for ASan, UBSan (including the integer-check set), LSan, TSan, MSan with origins, and libFuzzer. Honour `no_sanitize`. Emit stack protector, CET (`-fcf-protection=full`), BTI/PAC (`branch-protection=standard`), Control Flow Guard tables, and outline atomics.
- **Facts.** Codegen; attributes (C4).
- **Point.** Mid-level IR (sanitizers) and machine IR (CET, BTI, CFG tables).
- **Output.** Calls into the existing compiler-rt ABI (ported), and the guard tables `__guard_fids_*` and the rest.
- **Fixtures.** The sanitizer CI suites; `slot_poison.hpp` API use; the TSan libc++ variant requirement; the macOS UBSan `function` defect (do not reproduce it).

---

## 11. What constrains MIR's design (inference)

1. **The plugin model is the real dependency, not Clang's API.**
   - Two passes fail the compile (effects, casts), and one injects declarations into codegen (the literal and effect tables).
   - MIR needs in-compiler analyses with three abilities: emit errors with notes; read annotations through instantiations; append retained, unsanitised, per-format metadata to the unit's object.
   - These should be native MIR modules, not loadable plugins. The plugin build's whole failure surface goes away: version pinning, about 400 headers, the probe compile, cache keys on the plugin file, and stripping `-fplugin` in every LibTooling replay.
2. **Facts are needed at five depths, and each consumer today re-parses to reach its depth.**
   - The depths: preprocessing (C1, C2); typed tree over instantiations (C3–C7, C10, C11); the per-function CFG (C9); whole-program graph (C12); machine code (C13, C16, C17).
   - The persistent computational database should store each depth's facts per unit, keyed by C5 identity, so the graph judges and opt_lint join on ids instead of demangled names.
3. **Templates are judged on instantiations, and findings are reported on patterns.**
   - The localizable pass, the effect pass, the cast pass, the stxc ConversionVisitor, exception_facts, managed_profile and d15 all depend on the instantiation→pattern link and on parent queries.
   - The harness projection reads patterns only.
   - MIR's typed tree must keep both, with the link.
4. **Identity strings are baked into fixtures.**
   - USRs (`c:@F@hit#`), Clang-printed signatures (`void (Control &, int)`), tidy and `clang-diagnostic-*` rule ids in baseline keys, and Itanium mangled names in opt_lint keys.
   - Plan one porting step per gate that re-spells fixtures and baselines against MIR ids, plus a mapping table for rule ids. Do not imitate Clang's spellings.
5. **Four lexical guesses become exact queries.** Trivial destructors, `to_string` and float-equality operand types, mangled export globs, and the module export set. The hand-typed `-fstack-usage` figures and the frozen recursion snapshot become C12 plus C13 recomputed per build. The owner's "derive, don't assert" favours this.
6. **The static analyser and clang-tidy are the largest re-provision.** They are about 30 tidy and warning analyses plus path-sensitive analysis. Baselines key on (path, rule, source line), so MIR may change message text without losing verdicts, but each rule's verdict set must match.
7. **Objective-C++ and the Apple SDK** are needed by exception_facts (ObjC methods and messages), macos_api (the whole SDK dump, ARC attributes) and the `.mm` sources. This is a frontend scope decision MIR must make early.
8. **The runtime ABIs that the codegen passes implement are contracts with STXlib** and must be reproduced exactly:
   - managed poll words v2 and section bounds;
   - the stx_trace entry and exit symbols and registers;
   - `__stx_personality_v1` and the catch tables;
   - the `.CRT`/TLS layout, `_load_config_used` offsets and `.stxmod`;
   - the GUIForms note format.

### Gaps and inconsistencies seen [obs]
- **Stale master copy.** gui_forms' stxc_passes copy is older than stxlib's and lacks managed-profile, yet its README calls it the master.
- **Unversioned build.** house_policy_check builds against unversioned Homebrew LLVM. gfsym uses LLVM 22.
- **Unpublished toolchain.** toolchain-cache `main` is older than the gf2 branch, and gf2 is not published as a release. Linux and Windows CI use official LLVM 23.1.7 archives without our patches (0011 windows-stx, 0012 stx-trace, 0010 EH-pad sink).
- **Missing workaround.** The `-mllvm -disable-postra-machine-sink` workaround is absent from `gui_forms/cmake/llvm.cmake` on `claude/callback-failed`, though present in `gui_forms_fold_gates`.
- **Unread section bounds.** The managed section bounds are documented as read by the runtime, but I found no reader.
- **Missing fixtures.** The localizable pass has no per-route fixtures.
- **Single-target review.** opt_lint covers AArch64 Mach-O only.

---

## 12. Native capabilities MIR must provide

Ordered by how early in compilation the needed facts exist.

| # | Capability | Facts become available | Replaces (today) | Acceptance fixtures |
|---|---|---|---|---|
| C1 | Unit facts: configuration, defines, include closure with system class | Configuration and preprocessing | `PreprocessorOpts().Macros`, `ninja -t deps`, compdb scraping, `-E -dD/-dM` | managed_profile selection; stxc change-selection tests |
| C2 | Source map and edit channel (spelling, expansion, macro-arg, presumed loc, real paths; atomic idempotent edits with conflict detection) | Lexing and preprocessing | SourceManager/Lexer use in all tools; tooling Replacements YAML; rewrite-plan JSONs | stxc FixtureTests; d15 overlap fixtures; macro-site marks |
| C3 | Construct-pattern findings with dispositions | Parsing with names bound | house_policy_check; stxc comma, public-data and text passes; tidy isolate-declaration | house_policy BAD/ADMITTED; stxc text tests |
| C4 | Native project annotations, inherited across redeclarations, patterns and overrides, visible through codegen and LTO | Parsing → every later phase | `[[clang::annotate]]`, `llvm.global.annotations`, patched `stx_untraced`/`stx_kernel` | managed boundary; `boundary.ll`; d15 `v1_bridge` |
| C5 | Stable entity identity, canonical type and signature printing, mangling per ABI | Semantic analysis | USRs, Clang PrintingPolicy, `llvm-cxxfilt` joins, export globs | exception_graph fixtures (re-spelled); opt_lint mapping tests; `export_annotations selftest` |
| C6 | Typed expression facts: conversion kinds, temporaries, resolved callees, constant evaluation, semantic init lists, instantiation↔pattern, parents | Semantic analysis per instantiation | RecursiveASTVisitor reads in the plugin, stxc, exception_facts, d15; `-ast-dump=json` projections | stxc `conversions/*` (46 marks); cast_pass ×5; `test_clang_ast` (19) |
| C7 | Record facts and per-target layout (bases, fields, special members, traits, Owner/Pointer, size, align, offsets) | Semantic analysis (+target) | `-fdump-record-layouts`; `destructor_index.py`; special-member tidy; effect state checks | abi_audit tests; effect `oversized_state`/`pointer_state`; `cond_init/abi.cpp` |
| C8 | Native diagnostics for the warning and lint set (switch, shadow, conversion ranges, unused, thread safety, dangling, init, implicit-bool, special members, cert, thrown base), with a rule-id mapping and fixes | Semantic analysis (+C9 for flow rules) | `-W*`, `-Werror=*`, clang-tidy checks, diagnostic-text regexes | `test_state_machines` (43); `test_check_cert_tidy` (9); stxc tidy baselines |
| C9 | Per-function CFG and dataflow: path-sensitive initialisation, null proofs, callee summaries | After semantic analysis, high-level IR | `clang::CFG` in cond_init; null-text guards; experimental lifetime safety | `fixtures/cond_init/*`; null-text pass/fail cases |
| C10 | Bounded-program (effect and signal) verification, with the proof record | Semantic analysis over instantiations | the effect pass | `tests/effect_pass/*.cpp` (21) |
| C11 | Literal-to-annotated-sink flow, with the localizable table | Semantic analysis over instantiations | the localizable pass | the configure probe (+ per-route fixtures to add) |
| C12 | Whole-program symbol graph (calls, vcalls, overrides, address-taken, callbacks, type-erased calls, signatures, try regions, throws, noexcept, bases, profile membership), with the exception, managed-coverage, recursion and allocation-reach judges | Per-unit semantic analysis, merged at link or in the database | exception_facts + graph; managed_profile; gfsym + SCC snapshot; IR allocation reach | exception_graph fixtures (10); `managed_profile/*`; `test_check_exception_edges` (21); `test_check_internal_allocations` (20); `recursion_cycles.txt` |
| C13 | Codegen-time per-function facts: frame size, loops, spills and reloads, unwind class against noexcept, body hash, for every target | After RA and prologue/epilogue insertion | `opt_lint.py`, `stack_frames.py`, `compare_codegen.py` over objdump | `test_opt_lint` cases; opt_lint baseline (2,308); `test_stack_frames` (20); `test_compare_codegen` (11) |
| C14 | Object metadata sections, section bounds and export control per format | Codegen and link | plugin-injected VarDecls; `section`/`used`/`retain` attributes; version scripts and export lists; nm/readobj audits | `images_tests`; `debugger_anchor_tests`; object-surface and export allowlists |
| C15 | ManagedThread safe-point instrumentation, ABI v2 | Optimised mid-level IR and the LTO backend | `managed_safepoints` pass (plugin or built in) | 24 `.ll` cases; `clang_profile.cmake` e2e |
| C16 | Function tracing (entry/exit word test and branch) and the kernel rule | Late machine IR, before emission | patch 0012 `-fstx-trace` | `diagnostics/clang/trace/tests`; `trace/conformance.cpp` |
| C17 | The per-function record and its conversions: `.eh_frame`, compact unwind, `.pdata`/`.xdata`, stx-windows catch tables, DWARF (later PDB), `.stxsym` | Emission and link | Clang and LLVM EH and debug emission; patch 0011; lld unwind patches | `check_unwind_unique` (4); `check_no_exceptions`; exception runtime suites; the four known-miscompile fixtures |
| C18 | Sanitizer and hardening instrumentation (ASan, UBSan, integer checks, LSan, TSan, MSan, fuzzer; stack protector, CET, BTI/PAC, CFG tables, outline atomics) | Mid-level IR and machine IR | compiler-rt instrumentation passes | the sanitizer CI suites; `check_outline_atomics` |
