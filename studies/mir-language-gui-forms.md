# MIR front-end scope: the C, C++ and Objective-C++ surface of GUI.Forms, its tests and its devkit

Study date 2026-12-23. Method: `rg`/`grep` text search and reading only; no compiler, build, test or tree-wide analyzer was run, and nothing in any repository was changed. Counts are regex line matches over `*.c *.h *.cpp *.hpp *.cppm *.inc *.mm *.m` (docs directories excluded) unless a row says otherwise; they include comments and string literals unless a row says "verified", so treat them as upper bounds whose order of magnitude is reliable. Citations are `tree/path:line`, with tree prefixes `gui_forms/`, `gui_forms_tests/`, `gui_forms_devkit/`.

## 0. Trees read

| Tree | Path | Branch | HEAD |
|---|---|---|---|
| gui_forms | ~/Developer/work/windows-stx/gui_forms | claude/callback-failed | d89ec800fb36b97483fcf30fb131765bd6f6f059 (2026-12-21) |
| gui_forms_tests | ~/Developer/work/windows-stx/gui_forms_tests | claude/fold-2026-12-22 | be0df9e5e1435659546b47e12739f0a6f0a21ccb (2026-12-22) |
| gui_forms_devkit | ~/Developer/work/checkpoint/gui_forms_devkit | claude/fold-2026-12-22 | a6a2dc31516e2961036bb8da64ef87f6e4d30f2f (2026-12-22) |

### Vendored directories

| Directory | Contents | Compiled into a shipped target? |
|---|---|---|
| gui_forms/third_party/ | README.md, SKIA_BUILD_EVIDENCE.md, fetch_showcase_fallback_fonts.sh, .gitattributes, .gitignore — no source | No source here. The README (gui_forms/third_party/README.md:3-9) states every third-party source lives in the stx repository at the commit `stx.lock` pins and is built by `cmake/Stx.cmake` into the stx package, which **is linked into every shipped target**: stx_skia (Skia m152 derivative), stx_zlib, stx_png, stx_raster3d, stx_rtf2md, stx_fontpack, stx_vorbis, and STXlib (gui_forms/stx.lock:1-11). |
| gui_forms_devkit/pocket_reference/third_party/ | gui-forms.lock.json only | No source. |
| gui_forms_tests | none | — |

Nothing was excluded from the counts below. **Out of scope by the brief but in MIR's scope by consequence**: stx (stx_skia and the other packages), STXlib, LLVM libc++ 23 (the C++ library every target compiles against, gui_forms/cmake/llvm.cmake:223, gui_forms/cmake/llvm-windows-msvc.cmake:311), and the platform SDK headers (macOS SDK 15, glibc/X11/GLib/ATK on Linux, the Windows SDK or STXlib's generated Windows headers). None of these were read for this study; see §9.

## 1. Standards and source languages

### 1.1 Standards requested

| Target set | C++ | C | Extensions | Citation |
|---|---|---|---|---|
| GUI.Forms library, programs, tools | C++20 (`CMAKE_CXX_STANDARD 20`, `cxx_std_20` on every library) | C11 (`CMAKE_C_STANDARD 11`) | OFF for C and C++ (`-std=c++20`, `-std=c11`, not gnu) | gui_forms/CMakeLists.txt:102-107; gui_forms/CMakeLists.txt:1282; gui_forms/cmake/CAbi.cmake:395 |
| `import gui_forms;` module and its consumers | C++20, extensions OFF required (BMI compiled `-std=c++20`) | — | OFF | gui_forms/cmake/Module.cmake:31-32,64; gui_forms_tests/tests/module_consumer/CMakeLists.txt:10-18 |
| Tests | C++20 | C11 (C ABI consumers, `C_STANDARD 11 REQUIRED`) | OFF | gui_forms_tests/CMakeLists.txt:49-54; gui_forms_tests/tests/sdk_consumer/CMakeLists.txt:72; gui_forms_tests/tests/paint_contract_consumer/CMakeLists.txt:32 |
| Devkit, Pocket Reference, app template | C++20 | — | OFF | gui_forms_devkit/CMakeLists.txt:18-20; gui_forms_devkit/pocket_reference/CMakeLists.txt:12-14; gui_forms_devkit/harness/templates/app/CMakeLists.txt:47 |
| Objective-C++ (macOS host and macOS tests) | C++20 inherited; `-fobjc-arc` | — | — | gui_forms/CMakeLists.txt:2392; gui_forms_tests/cmake/sections/main.cmake:399 |
| Clang-API tools (not shipped) | C++17 against Clang/LLVM 23 headers | — | — | gui_forms/tools/exception_graph/build.sh:26; gui_forms/tools/localizable_plugin/header_closure.py:63 |
| libc++ 23 own build on Windows (by GUI.Forms' tooling) | `-std=c++26` | — | — | gui_forms/tools/own_runtime.py:256-257 |

No target requests C++23/26 for GUI.Forms code; no C17/C23; no `gnu++`/`gnu11`. Other options that change language acceptance: exceptions and RTTI on by default (no `-fno-exceptions`/`-fno-rtti` outside the kernel lab, gui_forms_tests/cmake/sections/kernel_lab.cmake:52); `-ffp-contract=off` globally under `GUI_FORMS_REFERENCE_ARITHMETIC` and per-file (gui_forms/CMakeLists.txt:3957, 4041); `-Werror` plus `-Werror=dangling,self-assign,unreachable-code(-return),vla,unused-result,thread-safety,switch,unguarded-availability` (gui_forms/CMakeLists.txt:81-82, 1148, 1287, 3977-4019); hardening `-fstack-protector-strong`, `-fcf-protection=full` (x86-64), `-mbranch-protection`, `-Xclang -cfguard` (gui_forms/cmake/Hardening.cmake:69-93); WebAssembly `-msimd128 -fwasm-exceptions` (gui_forms/cmake/emscripten.cmake:65, out of MIR's two-architecture scope).

Targets named by the build: x86_64/aarch64-pc-windows-msvc (Microsoft C++ ABI, clang GNU driver, lld-link; gui_forms/cmake/llvm-windows-msvc.cmake:1-5), x86_64-w64-windows-gnu (MinGW), x86_64/aarch64 Linux (glibc, and musl per gui_forms/cmake/llvm.cmake:293), arm64-apple-macos (deployment 14.0, SDK 15; gui_forms/cmake/llvm.cmake:213-215), x86_64 macOS from Linux (gui_forms/CMakePresets.json:38-66), plus Haiku, FreeBSD and Emscripten hosts.

### 1.2 Source languages (tracked files; lines by `wc -l`)

| Language | gui_forms files / lines | gui_forms_tests | gui_forms_devkit | Where |
|---|---|---|---|---|
| C++ sources `.cpp` | 1,126 / 639,983 | 849 / 368,494 | 112 / 36,657 | gui_forms: src/controls 235,478; src/core 233,906; src/surface 40,007; src/abi 33,934; src/render 21,752; src/host 15,212; tools 29,457; tests: tests/ 293,809 + subdirs; devkit: pocket_reference, programs, views, tests |
| C++ headers `.hpp` | 1,554 / 245,412 | 71 / 15,763 | 71 / 7,087 | gui_forms: include/gui_forms 846 files / 146,196; src/core 284 / 46,755; src/controls 156 / 13,384 |
| C++ module interface `.cppm` | 1 / 4,164 (generated) | 0 | 0 | gui_forms/modules/gui_forms.cppm |
| `.h` (C and C++) | 9 / 14,635 | 2 / 118 | 0 | include/gui_forms/c/gf_abi.h (7,878), gf_abi_classes.h, gf_c_shield_begin.h/end.h, drawing_c_api.h; src/abi/conformance |
| Textual include fragments `.inc` | 12 / 6,212 tracked (725,667 bytes) + build-generated ones | 3 / 1,258 | 0 | src/core/theme/stock_anatomies (305 KB), src/core/resources/fonts (183 KB), src/core/engine, src/surface/windows, demo |
| C `.c` | 42 / 14,507 | 12 / 4,334 | 0 | gui_forms: src/abi/conformance 35 / 12,967 (C ABI conformance kit, shipped as an archive, gui_forms/cmake/CAbi.cmake:395); proofs/genmc 5 / 1,473 (GenMC model inputs, not built by CMake); examples/reference 2 / 67; tests: tests/abi, tests/sdk_consumer, tests/paint_contract_consumer, tests/support, tests/hostile_macros |
| Objective-C++ `.mm` | 26 / 14,255 | 33 / 11,627 | 17 / 479 | gui_forms/src/surface/macos only; gui_forms_tests/tests/*.mm and tests/guest; devkit programs/host/macos and programs/file_manager_demoboard/src |
| Objective-C `.m` | 0 | 0 | 0 | — |
| Assembly `.s/.S/.asm` | 0 | 0 | 0 | — |
| Windows `.rc` / `.def` | 0 / 1 (42 lines) | 1 (3 lines) / 0 | 0 | gui_forms/src/surface/windows/win32_compat_shim.def; gui_forms_tests/tests/windows_program_icon |
| C# `.cs` (not MIR's) | 69 / 18,870 | 14 / 5,810 | 0 | bindings/csharp, generated/facade-v1 |
| Python (not MIR's) | 282 / 80,395 | 61 / 15,639 | 96 / 28,051 | tools, harness |

C-family total read: ~1.33 million lines (gui_forms ~939k, tests ~402k, devkit ~44k).

## 2. C++ features used

House rules fix a subset and explain most absences: "no `auto`, trailing returns or structured bindings; `(*pointer).member` instead of `->`; no lambdas; hand-written comparisons (no `= default`); no coroutines or ranges pipelines" (gui_forms/AGENTS.md:67-69, same at gui_forms_tests/AGENTS.md:80-82); "Admit templates, `constexpr`, `consteval`, `if constexpr`, packs, and folds"; "Exceptions and RTTI — Use them at failure, adapter, and dispatch boundaries" (gui_forms_devkit/HOUSE_STYLE.md:160-175). The rules are enforced by Clang-AST tools (gui_forms/tools/house_policy_check/house_policy_check.cpp:612 records `structured_binding`, :716-728 coroutine keywords).

| Feature | Lines / files | Representative citations | Note |
|---|---|---|---|
| `noexcept` | 25,009 / 2,372 | gui_forms/src/plots/plot_transform/plot_transform.cpp:12; gui_forms_tests/fuzz/helpbook_section_fuzz.cpp:68; gui_forms_devkit/views/data_workbench/data_workbench.hpp:58 | `noexcept(expr)` 40 / 19: gui_forms/src/core/collections/sequence_kernels.hpp:26; gui_forms/include/gui_forms/detail/process_static.hpp:57; gui_forms/demo/lab_controls/include/gui_forms_demo/easing_preview.hpp:25 |
| `[[nodiscard]]` | 16,779 / 1,793 | gui_forms/include/gui_forms/allocation/counted_allocator/counted_allocator.hpp:51; gui_forms_devkit/views/correspondence/correspondence.hpp:12 | `-Werror=unused-result` |
| `nullptr` | 15,915 / 1,537 | gui_forms/src/plots/colormap/colormap.cpp:279 | |
| `std::shared_ptr`/`weak_ptr`/`make_shared`/`enable_shared_from_this` | 15,182 / 1,529 | gui_forms/src/plots/series_view/series_view.cpp:68; gui_forms_tests/fuzz/form_document_fuzz.cpp:67 | the control-tree ownership model |
| `constexpr` | 13,044 / 1,884 | gui_forms/src/plots/colormap/colormap.cpp:69; gui_forms_tests/fuzz/inflate_protocol_fuzz.cpp:14; gui_forms_devkit/views/data_workbench/data_workbench.hpp:39 | constexpr functions ~579 / 189 |
| `final` / `override` / `virtual` | 9,858 / 2,359; 7,358 / 770; 1,462 / 388 | gui_forms/src/plots/plot3d_scene/plot3d_scene.cpp:762; gui_forms/src/graphics/coverage/coverage_raster.hpp:43; gui_forms_devkit/views/touch_start/touch_start.hpp:209 | single-inheritance class hierarchies dominate |
| Designated initializers (C++20) | 5,084 / 482 | gui_forms/demo/lab_controls/src/visual_inspector_view.cpp:529; gui_forms_tests/fuzz/inflate_protocol_fuzz.cpp:30; gui_forms_devkit/views/correspondence/correspondence_controls.cpp:267 | house rule "designated initializers for independent options"; nested in 300 KB generated tables (gui_forms/src/core/theme/stock_anatomies/stock_anatomies.inc:2) |
| Address of qualified name `&X::y` | 4,890 / 585 | gui_forms/src/plots/plot3d_scene/plot3d_scene.cpp:1039; gui_forms_tests/tools/callback_lab.cpp:126 | includes plain function addresses |
| Pointer-to-member types `X::*` | 124 / 29 | gui_forms/include/gui_forms/event/delegate/delegate.hpp:46; gui_forms/include/gui_forms/control/control/control.hpp:2453; gui_forms_tests/tests/owned_event_tests.cpp:344 | **member-function pointers as non-type template arguments** `<&X::method>` 432 / 146: gui_forms/lab/src/correspondence_view.cpp:68; gui_forms_tests/tests/rules_tests.cpp:658; gui_forms_devkit/pocket_reference/src/exhibits/node_graph_exhibit.cpp:305 — the delegate binding mechanism that replaces lambdas |
| `decltype(expr)` | 3,643 / 307 | gui_forms/lab/src/review_card.cpp:68; gui_forms_tests/tests/macos_compositor_tests.mm:101 | `decltype(auto)` 0 |
| `throw` / `try` / `catch` | 3,515 / 892; 2,025 / 730; 2,171 / 733 | gui_forms/demo/gallery.cpp:307; gui_forms/src/host/headless/services/headless_host_services.cpp:258; gui_forms_devkit/pocket_reference/src/main.cpp:251 | in src+include alone: 2,603 throw, 820 catch; `catch (...)` 425 / 171; `std::exception_ptr`/`current_exception`/`rethrow_exception` 100 / 36 (gui_forms/src/abi/stable/failure/abi_failure.cpp:84). Function-try-block 2 / 2 (gui_forms/src/runtime/program_allocator/program_allocator_replacement.cpp:152) |
| Nested namespace `a::b` | 2,903 / 1,464 | gui_forms/src/plots/plot_transform/plot_transform.cpp:9 | `inline namespace` 2, only in Clang tools |
| Function-local statics | ~2,691 / 669 (regex) | gui_forms/src/graphics/coverage/coverage_raster.hpp:57; gui_forms_tests/fuzz/form_document_fuzz.cpp:97 | thread-safe guarded init relied on by design (gui_forms/include/gui_forms/detail/process_static.hpp:10-13) |
| `std::unique_ptr` | 2,673 / 823 | gui_forms/demo/gallery.cpp:340 | |
| Templates (`template <` lines) | 2,172 / 465 | gui_forms/lab/src/sort.hpp:18; gui_forms_tests/benchmarks/focus_labs/composite_lab.cpp:148; gui_forms_devkit/views/process_control/process_control.cpp:242 | |
| — explicit/full specialization `template <>` | 276 / 50 | gui_forms/include/gui_forms/control/control_property_traits/control_property_traits.hpp:18; gui_forms_tests/tests/effect_pass/effect_case.hpp:23; gui_forms_devkit/pocket_reference/src/exhibits/plant_effects.hpp:38 | |
| — class partial specialization | ~207 / 53 (regex) | gui_forms/src/abi/drawing_c_api.cpp:152; gui_forms_tests/tests/effect_pass/effect_case.hpp:24 | includes a **constrained partial specialization** (`requires` on `ProcessStatic<T>`), gui_forms/include/gui_forms/detail/process_static.hpp:86-88 |
| — variadic templates / packs | 118 / 28; `sizeof...` 7 / 5 | gui_forms/include/gui_forms/allocation/library_memory/library_containers.hpp:145; gui_forms/include/gui_forms/event/event/event.hpp:320; gui_forms_tests/tests/support/named_callbacks.hpp:15 | |
| — fold expressions | dozens (68 regex lines / 53 files, many prose) | gui_forms/include/gui_forms/event/event/event.hpp:479 and :481 (`(0U + ... + sizeof(Bound))`); gui_forms/src/core/collections/array.hpp:113 | verified |
| — non-type template parameters (integral) | 123 / 59 | gui_forms/include/gui_forms/control/stable_id/stable_id.hpp:50 | `template <auto>` 0 |
| — alias templates | 22 / 7 | gui_forms/include/gui_forms/allocation/library_memory/library_containers.hpp:67; gui_forms_tests/tests/hostile_handlers/hostile_handlers_tests.cpp:231 | |
| — variable templates | 14 / 8 | gui_forms/src/core/collections/sequence_kernels.hpp:17; gui_forms/include/gui_forms/binding/property_type/property_type.hpp:333 | |
| — template template parameters | 0 | — | absent |
| — CTAD | 2 real uses | gui_forms_tests/tests/content_termination_tests.cpp:88 (`std::scoped_lock`); gui_forms_devkit/pocket_reference/src/interfaces/interface_catalogue.cpp:67 (`std::array`) | user-written deduction guides 0 |
| `enum class` / fixed underlying type | 1,397 / 660; 1,345 / 624 | gui_forms/src/runtime/automation/attach_server.cpp:106; gui_forms_devkit/views/touch_start/touch_input.hpp:33 | `using enum` 0 |
| `friend` | 1,542 / 410 | gui_forms/lab/include/gui_forms_lab/review_card_values.hpp:24 | hidden friends for hand-written comparisons |
| `static_assert` | 761 / 290 | gui_forms/src/audio/audio_bridge.hpp:27; gui_forms_devkit/views/process_control/process_control.cpp:594 | 241 assert a function call result (consteval checks) |
| `std::variant`/`get_if`/`holds_alternative` | 766 / 160 | gui_forms/src/controls/dialog_presentation/dialog_presentation.cpp:83 | |
| `std::function` | 569 / 141 | gui_forms/lab/src/rack_module_panel.hpp:19 | |
| `dynamic_cast` | 541 / 58 | gui_forms/src/controls/plots/plot_view/plot_view_live.cpp:432; gui_forms_tests/tests/gallery_interaction_tests.cpp:506 | 415 of them in one generated file, gui_forms/src/abi/stable/events/abi_event_catalog.hpp; allowed only there by policy (gui_forms/AGENTS.md:147) |
| `std::atomic` | 513 / 159 | gui_forms/src/core/resources/application_resources/application_resources.cpp:594 | |
| `requires` (clauses and expressions) | 474 / 258; requires-expressions 95 / 35 | gui_forms/include/gui_forms/types/same_representation/same_representation.hpp:56; gui_forms/src/abi/stable/events/abi_event_fields.hpp:343; gui_forms_devkit/harness/example_app/tests/greeter_tests.cpp:21 | `requires requires` 0 |
| `concept` definitions | 76 / 22 | gui_forms/include/gui_forms/plots/series_column/series_column.hpp:44; gui_forms_tests/tests/tree_list_view_tests.cpp:42 | constrained template params `template <Concept T>` 59 / 12 |
| `reinterpret_cast` / `const_cast` | 440 / 189; 36 / 21 | gui_forms/src/host/linux/settings/xsettings_parse.cpp:194 | checked by the cast pass plugin |
| `if constexpr` | 359 / 43 | gui_forms/include/gui_forms/allocation/library_memory/library_containers.hpp:113; gui_forms_devkit/pocket_reference/pack_coder/lz_coder.cpp:402 | |
| `char16_t`/`char32_t`; `wchar_t` | 245 / 69; 124 / 43 | gui_forms/src/platform/stxlib_bridge.hpp:210; gui_forms/include/gui_forms/c/gf_abi.h:16 | |
| Placement `new`; `operator new/delete` replacement | 96 / 45; 275 / 34 | gui_forms/src/graphics/graphics_scene/graphics_scene.cpp:811; gui_forms/src/runtime/program_allocator/program_allocator_replacement.cpp:152 | global replacement incl. sized/aligned forms (`__cpp_sized_deallocation`, gui_forms_tests/tests/program_allocator_opt_in_tests.cpp:84) |
| `typeid` / `std::type_info`, `type_index` | 159 / 112; 16 / 4 | gui_forms/src/controls/badge/badge.cpp:71; gui_forms/include/gui_forms/control/control/control.hpp:2059 | 142 in src+include: type identity keys for painting/state tables |
| `thread_local` | 92 / 50 | gui_forms/src/audio/clip.cpp:48; gui_forms/src/surface/windows/accessibility/windows_accessibility.cpp:1061 | trivially destructible only, by gate (gui_forms/tools/check_globals.py) |
| `union` | 85 / 65 | gui_forms/src/graphics/graphics_presenter/graphics_presenter.cpp:137 | anonymous struct/union members 0 |
| Multiple inheritance | 62 / 48 | gui_forms/src/host/surface/manager/surface_manager_internal.hpp:60; gui_forms_devkit/pocket_reference/src/exhibits/signal_analyser.cpp:533 | COM interface implementations on Windows (inference) |
| `std::bit_cast` | 50 / 24 | gui_forms/src/audio/clip.cpp:147 | needs `__builtin_bit_cast` in libc++ |
| `alignas` / `alignof` | 31 / 18; 29 / 18 | gui_forms/include/gui_forms/detail/process_static.hpp:79; gui_forms/src/audio/clip.cpp:325 | |
| `constinit` | 46 / 13 | gui_forms/src/core/allocation/library_memory/library_memory.cpp:26; gui_forms_tests/tests/support/test_watchdog.cpp:87 | |
| Spaceship `operator<=>` | 13 / 9, hand-written only | gui_forms/include/gui_forms/presentation/presentation_types.hpp:356; gui_forms/include/gui_forms/text/types/text_types.hpp:20 | defaulted `==`/`<=>` 0 (house rule) |
| `consteval` | 22 real / 14 | gui_forms/include/gui_forms/control/stable_id/stable_id.hpp:51 (consteval constructor from `const char(&)[N]`); gui_forms/demo/gallery_catalog.hpp:42; gui_forms/include/gui_forms/binding/property_type/property_type.hpp:323 | `if consteval` 0; `std::is_constant_evaluated` 1 file (gui_forms/src/core/collections/sequence_kernels.hpp:215) |
| `char8_t` / `u8""` | 16 / 11; 3 / 2 | gui_forms/src/controls/file_dialog/file_dialog_types.cpp:184; gui_forms_tests/tests/localizable_plugin_tests.cpp:112 | |
| `std::source_location` | 7 / 3 | gui_forms/include/gui_forms/control/control/control.hpp:1634; gui_forms_tests/tests/support/frame_wake.hpp:24 | needs `__builtin_source_location` |
| Lambdas | 15 / 3 (verified), tests/benchmarks only | gui_forms_tests/benchmarks/focus_labs/composite_lab.cpp:342; gui_forms_tests/benchmarks/focus_labs/exec_lab.cpp:61; gui_forms_tests/benchmarks/renderer_benchmark.cpp:102 | zero in gui_forms and devkit; generic lambdas and lambda template parameter lists 0 |
| `auto` | ~20 real uses, tests/devkit tools | gui_forms_tests/benchmarks/renderer_benchmark.cpp (15); gui_forms_devkit/pocket_reference/tools/figures_main.cpp | none in gui_forms src/include |
| `explicit(bool)` | 1 file | gui_forms/include/gui_forms/borrow/borrowed_view/borrowed_view.hpp:450 | |
| `[[no_unique_address]]` (+`[[msvc::no_unique_address]]`) | 1 file | gui_forms/include/gui_forms/borrow/borrowed_view/borrowed_view.hpp:87-92 | |
| `goto` | real in 2 test/tool files | gui_forms_tests/tests/windows_gdi_compat_shim_tests.cpp:188; gui_forms/tools/localizable_plugin/effect_pass.cpp:391 | |
| C-variadic `...` function | 1 | gui_forms/src/runtime/automation/attach_endpoint.hpp:380 | `va_list` 0 |
| Modules | 1 interface unit, 2 importers | gui_forms/modules/gui_forms.cppm:7-12 (global module fragment `module;`, `#include` of the umbrella and `gf_abi.hpp`, `export module gui_forms;`, 8 `export namespace … { using X; }` blocks, 4,130 exported using-declarations); gui_forms_tests/tests/module_consumer/main.cpp:13; gui_forms_tests/tests/hostile_macros/hostile_macro_module.cpp:10 | generated by tools/module_exports.py; built as a CMake `FILE_SET CXX_MODULES`, BMI exported with `IMPORTED_CXX_MODULES_COMPILE_OPTIONS` (gui_forms/cmake/Module.cmake:52-74). No module partitions, no header units, no `import std;`, no module maps |
| Coroutines | 0 | (keyword strings only: gui_forms/src/core/form_language/form_generator/form_generator.cpp:42) | absent |
| Structured bindings, user-defined literals, virtual inheritance in product code, `std::format`, `std::launder`, ranges pipelines | 0 | virtual bases appear only as Clang-pass fixtures: gui_forms/tools/stxc_passes/fixtures/conversions/virtual_base.pass.cpp:15 | absent (ranges: 3 mentions) |
| `long double` | 2 | gui_forms/src/core/binding/binding_schema/binding_schema.cpp:201 | |

Static initialization order: namespace-scope dynamic initialization is gated. Every mutable static must be atomic, a sync object, trivially destructible `thread_local`, a `ProcessStatic` (function-local, guarded, never destroyed), `GUARDED_BY`, or `constinit` written before threads (gui_forms/tools/check_globals.py:2-40). No `init_priority` or `__attribute__((constructor))` exists. Fact: no cross-TU initialization-order dependency is permitted by the gate. Inference: none exists. A whole-program pass would have to confirm it.

Deepest constant evaluation. Fact: the heaviest evaluations read are O(n²) `consteval` uniqueness checks over generated `constexpr std::array<…>` catalogues of 100 to 170 entries with `std::string_view` comparisons (gui_forms/demo/gallery_catalog.hpp:42-56, over gui_forms/demo/gallery_catalog.inc; gui_forms/include/gui_forms/binding/property_table/property_table.hpp:79; gui_forms/src/core/binding/property_table/local_entries.hpp:13). There are also constexpr joins of property tables (property_table.hpp:94) and large constexpr aggregate tables: 4,096-entry `std::array<uint16_t>` (gui_forms/src/core/engine/primitives/kernel/blue_noise_ranks.inc:2), 256-entry float tables (finish_tables.inc:2), and a 305 KB designated-initializer anatomy table (stock_anatomies.inc). No `-fconstexpr-steps`, `-fconstexpr-depth` or `-ftemplate-depth` override exists anywhere, so Clang's default limits (1,048,576 steps, depth 512) are sufficient. Not determinable by reading: the actual step count of the largest evaluation. Inference: it is of order 10⁵ steps, and constexpr allocation (`constexpr std::string/vector`) is unused (0 matches).

## 3. Attributes, builtins, pragmas, predefined macros, extension keywords

### 3.1 Attribute spellings (complete)

| Spelling | Lines / files | Citations | Wrapped by |
|---|---|---|---|
| `[[nodiscard]]` | 16,779 / 1,793 | see §2 | — |
| `[[noreturn]]` | 52 / 46 | gui_forms/src/controls/collections/row_height_index.cpp:51; gui_forms_tests/fuzz/theme_sheet_fuzz.cpp:25 | — |
| `[[maybe_unused]]` | 21 / 14 | gui_forms/tools/sequence_checks/growth.cpp:89; gui_forms_tests/benchmarks/creation_benchmark.cpp:79 | — |
| `[[fallthrough]]` | 3 / 2 | gui_forms/src/core/display/paint_list/paint_list_recording.cpp:1116; gui_forms/src/abi/stable/tables/abi_docking.cpp:662 | — |
| `[[no_unique_address]]`, `[[msvc::no_unique_address]]` | 3 / 1 | gui_forms/include/gui_forms/borrow/borrowed_view/borrowed_view.hpp:87-92 | `GUI_FORMS_NO_UNIQUE_ADDRESS` |
| `[[clang::lifetimebound]]` | macro 160 uses / 92 files | gui_forms/include/gui_forms/detail/lifetime_attributes.hpp:19 | `GUI_FORMS_LIFETIMEBOUND`, probed by `__has_cpp_attribute`; drives `-Werror=dangling` |
| `[[gsl::Pointer]]` | macro 9 / 4 | gui_forms/include/gui_forms/detail/lifetime_attributes.hpp:27 | `GUI_FORMS_VIEW` |
| `[[clang::annotate("…", args…)]]` | macros: `GUI_FORMS_LOCALIZABLE` 106 / 47, `GUI_FORMS_EFFECT_VOCABULARY` 37 / 2 | gui_forms/include/gui_forms/text/localizable/localizable_property.hpp:14 (stringizes `#property`); gui_forms/include/gui_forms/engine/effect/effect.hpp:41 (annotate with integer arguments) | read by the Clang plugin (§3.6) |
| `[[gnu::used]]` | 4 / 3 | gui_forms/include/gui_forms/build_profile/build_profile.hpp:78; gui_forms/include/gui_forms/borrow/borrowed_view/borrowed_view.hpp:147 | link markers kept in optimized units |
| `[[gnu::noinline]]`, `__attribute__((noinline))` | 4 / 2; 4 / 2 | gui_forms/src/core/borrow/borrowed_view/borrowed_view.cpp:80; gui_forms/src/core/layout/style_reader/layout_style_reader.cpp:839; gui_forms/tools/allocation_sites_probe/allocation_sites_probe.cpp:34 | |
| `__attribute__((returns_nonnull))` | macro | gui_forms/include/gui_forms/detail/lifetime_attributes.hpp:35 | `GUI_FORMS_RETURNS_NONNULL`, probed by `__has_attribute` |
| `__attribute__((visibility("default"/"hidden")))` | 9 / 9 | gui_forms/include/gui_forms/c/gf_abi.h:60; gui_forms/include/gui_forms/c/gf_callback_guard.hpp:35; gui_forms/include/gui_forms/export/application_export.hpp:32 | `GF_ABI_EXPORT`, `GUI_FORMS_API` (3,649 uses / 586 files) |
| `__declspec(dllexport/dllimport)` | 12 / 8 | gui_forms/include/gui_forms/c/gf_abi.h:55-57; gui_forms/include/gui_forms/export/application_export.hpp:25-27; gui_forms_tests/tests/guest/guest_test_module.cpp:24 | same export macros |
| `__attribute__((objc_precise_lifetime))` | 1 | gui_forms/src/surface/macos/services/appkit_host_services.mm:1296 | |
| Thread-safety capability attributes | `STXLIB_GUARDED_BY` 17, `STXLIB_NO_THREAD_SAFETY_ANALYSIS` 4 | gui_forms/src/core/xml/xml_document/xml_document.cpp:83 | macros defined in STXlib (not read); `-Werror=thread-safety` on gui_forms_core (gui_forms/CMakeLists.txt:1148) |
| `alignas(…)` | 31 / 18 | gui_forms/include/gui_forms/detail/process_static.hpp:79 | |
| ObjC nullability `_Nullable` | 16 / 1 | gui_forms/src/surface/macos/view/macos_view.hpp:96 | |

Absent: `[[likely]]`, `[[unlikely]]`, `[[assume]]`, `[[deprecated]]`, `[[carries_dependency]]`, `nodiscard("reason")`, `cleanup`, `constructor`/`destructor`, `section`, `weak`, `alias`, `vector_size`, `ext_vector_type`, `packed`, `aligned`, `__declspec(uuid/novtable/selectany/thread)` in our code.

### 3.2 Builtins and type-trait intrinsics (complete)

| Builtin | Uses / files | Citations |
|---|---|---|
| `__builtin_isfinite` | 62, mostly generated `*_ic_checks.hpp` | gui_forms/src/controls/plots/plot_axis_item/plot_axis_item_ic_checks.hpp:14; gui_forms/lab/src/correspondence_view_ic_checks.hpp:15 |
| `__builtin_prefetch` | 5 / 1 | gui_forms_devkit/pocket_reference/pack_coder/lz_coder.cpp:459 |
| `__builtin_mul_overflow` | 3 / 3 | gui_forms/src/render/frame/frame_kernel.cpp:2625; gui_forms/src/surface/windows/application/windows_host.cpp:2121; gui_forms/src/render/frame/frame_image_painter.cpp:492 |
| `__builtin_isnan` | 1 | gui_forms/include/gui_forms/types/saturating_cast/saturating_cast.hpp:39 |
| `__builtin_return_address(0)` | 1 | gui_forms/src/core/borrow/borrowed_view/borrowed_view.cpp:32 |
| `__builtin_frame_address(0)` | 1 | gui_forms_tests/tests/control_depth_tests.cpp:260 |
| `__builtin_trap` | 1 | gui_forms/examples/content_boundary/crashing_program.cpp:81 |
| `__is_nothrow_constructible(T)` | 2 | gui_forms/src/abi/stable/tables/abi_automation.cpp:258; gui_forms/src/surface/windows/application/windows_host.cpp:6576 |
| `__builtin_memcpy/memmove/memcmp/memset` | names only, inside the cast pass | gui_forms/tools/localizable_plugin/cast_pass.cpp:87 |

`__has_builtin` is never used. **libc++ 23's headers use many more builtins and trait intrinsics** (`__builtin_bit_cast`, `__builtin_source_location`, `__builtin_is_constant_evaluated`, `__type_pack_element`, `__make_integer_seq`, `__is_same`, `__remove_cvref`, …). Those headers were not read; MIR's list must come from libc++ (§9).

### 3.3 Pragmas (complete)

| Pragma | Uses / files | Citations |
|---|---|---|
| `#pragma once` | 1,691 headers | universal include guard |
| `#pragma push_macro("X")` / `pop_macro` | 1,440 / 1 each (generated consumer-macro shield over 1,439 names) | gui_forms/include/gui_forms/c/gf_c_shield_begin.h:7; gui_forms/include/gui_forms/c/gf_c_shield_end.h:5; included at gui_forms/include/gui_forms/c/gf_abi.h:3 |
| `#pragma clang fp contract(off)` | 47 / 47, under `#if defined(__clang__)` | gui_forms/src/controls/range_control/value_bar/value_text.cpp:25; gui_forms_tests/tests/engine_relief_tests.cpp:37; gui_forms_tests/tests/theme_language/theme_compiler_tests.cpp:48 |
| `#pragma clang diagnostic push/ignored "-Wdeprecated-declarations"/pop` | 15 / 3, ObjC++ only | gui_forms/src/surface/macos/accessibility/macos_accessibility_element.mm:1040; gui_forms_tests/tests/macos_compositor_probe.mm:190 |
| `#pragma message("…")` | 6 / 6, paired with `#warning` | gui_forms/src/plots/signal_program/signal_program.cpp:15; gui_forms_devkit/pocket_reference/src/exhibits/plant_effects.cpp:16 |

Absent: `pack`, `comment(lib)`, `section`, `weak`, `GCC …`, `STDC …`, `omp`, `clang loop`, `unroll`, `optimize`, `float_control`, `fenv_access`, `_Pragma`.

### 3.4 Predefined and feature macros tested in `#if`

| Macro | `#if` lines | Citations |
|---|---|---|
| `_WIN32` | 134 | (platform split throughout src/surface, src/host) |
| `__clang__` | 70 | gui_forms/src/plots/signal_program/signal_program.cpp:14; gui_forms/include/gui_forms/engine/effect/effect.hpp:39; gui_forms_devkit/pocket_reference/pack_coder/lz_coder.cpp:455 |
| `__has_feature(address/thread/memory/hwaddress_sanitizer)` | 14 / 8 / 7 / 5 | gui_forms/src/runtime/program_allocator/program_allocator_replacement.cpp:84; gui_forms/src/abi/stable/events/abi_event_fields.cpp:25; gui_forms_tests/tests/library_allocation_tests.cpp:82 |
| `__APPLE__` | 33 | |
| `__EMSCRIPTEN__`, `__EMSCRIPTEN_PTHREADS__` | 21, 4 | gui_forms_tests/tests/engine_finish_tile_tests.cpp:292 |
| `_MSC_VER` | 18 | gui_forms/include/gui_forms/c/gf_callback_guard.hpp:32 |
| `__SANITIZE_ADDRESS__`/`THREAD`/`HWADDRESS` | 14 / 9 / 5 | gui_forms/src/runtime/program_allocator/program_allocator_replacement.cpp:81 |
| `__GNUC__` | 14 | gui_forms/include/gui_forms/c/gf_abi.h:59 |
| `NDEBUG` | 14 | |
| `__aarch64__` + `__ARM_NEON`; `__SSE2__` / `_M_X64` | 9; 4 / 4 | gui_forms/src/core/collections/sequence_kernels.hpp:9-11 |
| `__linux__`, `__unix__`, `__FreeBSD__`, `__MINGW32__`, `__GLIBC__`/`__GLIBC_MINOR__` | 8, 1, 1, 3, 5/1 | gui_forms/src/surface/linux/services/linux_services.cpp:711; gui_forms/src/abi/conformance/gf_conformance_audio.c:20 |
| `__has_include(…)` | 4 / 3 (`<execinfo.h>`, `<atspi/…>`, `<stxlib/threads.hpp>`, `"gui_forms/gui_forms.hpp"`) | gui_forms/src/surface/posix/diagnostics/stack_text_posix.cpp:10; gui_forms_tests/tests/support/test_precompiled.hpp:41 |
| `__has_cpp_attribute`, `__has_attribute` | 4 / 1, 2 / 1 | gui_forms/include/gui_forms/detail/lifetime_attributes.hpp:17, :33 |
| `__cpp_exceptions`, `__cpp_rtti`/`_CPPRTTI`, `__cpp_sized_deallocation` | 4, 1, 1 (presence only; no `__cpp_*` value is compared) | gui_forms/include/gui_forms/detail/fail_fast_gate.hpp:80; gui_forms/include/gui_forms/c/gf_callback_guard.hpp:116; gui_forms_tests/tests/program_allocator_opt_in_tests.cpp:84 |
| `__OBJC__` | 2 | gui_forms/src/surface/macos/application/macos_host_start.hpp:12 |
| `__ARM_FEATURE_SHA2` | 2 | gui_forms_devkit/pocket_reference/pack_coder/sha256.cpp:6 |
| `_LIBCPP_VERSION`, `_LIBCPP_HARDENING_MODE(_NONE)` | 1, 2 | gui_forms_tests/tests/memory_gaps_tests.cpp:41 |
| `_POSIX_C_SOURCE` | 1 | |

Never tested: `__x86_64__` (the code uses `_M_X64`/`__SSE2__`), `__ARM_FEATURE_*` other than SHA2, `__AVX*__`, `__FMA__`, `__BYTE_ORDER__`, `__SIZEOF_*__`, `__OPTIMIZE__`, `__has_builtin`, `__has_embed`, `__COUNTER__`, `__DATE__`/`__TIME__`, `__FILE_NAME__`, `__BASE_FILE__`. `__FILE__`, `__LINE__` and `__func__` are used 21 times, in test CHECK macros (gui_forms_tests/tests/drawing_core_tests.cpp:27).

### 3.5 Compiler-specific keywords and extensions

| Construct | Status | Citations |
|---|---|---|
| `__restrict__` / `__restrict` | via `GUI_FORMS_RESTRICT` (30 uses / 7 files) on internal-linkage kernel parameters; direct `__restrict` in one benchmark | gui_forms/src/core/types/restrict/restrict.hpp:38-43; gui_forms/src/core/engine/primitives/kernel/box_blur.cpp:60; gui_forms_tests/benchmarks/focus_labs/composite_lab.cpp:180 |
| GNU extended `asm volatile("" : : "r"(x) : "memory")` | 12 / 5, benchmark tool only | §4 |
| `_Atomic` / `<stdatomic.h>` (C11) | 36 / 4 in GenMC proofs; `atomic_*_explicit` 181 / 7 in C conformance kit | gui_forms/proofs/genmc/gui_forms_wake_list.c:103; gui_forms/src/abi/conformance/gf_conformance_subsurfaces.c:131 |
| `__uuidof(T)` | 14 / 5 (Windows COM) | gui_forms/src/surface/windows/services/windows_toast_notifications.cpp:36; gui_forms/src/surface/windows/input/windows_direct_manipulation.cpp:91; gui_forms_tests/tests/windows_accessibility_uia_gallery_tests.cpp:772 |
| `WINAPI`/`CALLBACK`/`STDMETHODCALLTYPE` (calling-convention macros from SDK headers) | 377 / 32 | gui_forms_tests/tests/windows_accessibility_uia_text_tests.cpp:216 |
| Digit separators `1'000` | 450 / 144 | gui_forms/src/host/touch/touch_hid_descriptor.cpp:13 |
| Binary literals `0b…` | 52 / 3 | gui_forms/src/core/theme/dark_variant/dark_variant.cpp:32 |
| Raw strings `R"(…)"` | 62 / 19 | gui_forms/examples/reference/form_mockup.cpp:22 |
| `u`/`U`/`L`/`u8` literal prefixes | 259 / 71 strings, 310 / 67 chars | gui_forms/src/host/linux/accessibility/atspi_mapping.cpp:616 |
| `long long` | 279 / 86 | |
| `#import` (ObjC) | 64 / 49 | §7 |
| `__int128`, `_Float16`, `__fp16`, `__bf16`, `typeof`/`__typeof__`, statement expressions, computed goto, labels-as-values, zero-length arrays, flexible array members, anonymous structs, `__auto_type`, `__label__`, `__thread`, `__extension__`, `_Generic`, `_Complex`, VLAs (`-Werror=vla`), `alloca`, `setjmp`/`longjmp`, case ranges, hex floats, asm labels, `__try`/`__except`, `__forceinline`, explicit `__cdecl`/`__stdcall` | 0 in GUI.Forms' own sources | — (system headers will still bring several of them; §9) |

### 3.6 Clang capabilities the build relies on beyond the language

| Capability | Where | Citation |
|---|---|---|
| `-fplugin=` loading of the `gui_forms_localizable` plugin, with three passes: the localizable-literal table, which records literals passed to `[[clang::annotate("gui_forms.localizable:…")]]` parameters into a non-COMDAT object section `.gfloc` read at run time; the effect-program verifier, which reads `annotate("gui_forms.effect_vocabulary", fixed, per_pixel)` and fails the compile; and the cast pass, which applies aliasing/constness rules to every pointer cast | every first-party compile when usable | gui_forms/cmake/LocalizablePlugin.cmake:1-60, :170-175, :352-355; gui_forms/CMakeLists.txt:274-276; gui_forms/tools/localizable_plugin/ |
| LibTooling analyses: 21 STXC passes (`cctype`, `virtual-default-argument`, `macro`, `thrown-type`, `switch-default`, `one-declarator`, `c-style-cast`, `initialised`, `implicit-bool`, `comma`, `public-data-struct`, `shadow`, `narrowing`, `special-members`, `unused`, `integer-types`, `narrow-multiply`, `array-decay`, `dangerous-conversion`, `virtual-base`, `cond-init`) plus `house_policy_check`, `exception_graph`, `d15_rewrite` | CI gates | gui_forms/tools/stxc_passes/passes.toml:53-275 |
| `-Xclang -ast-dump=json` read by API-reference tests; `clang -x c -std=c11 -ffreestanding -target …` layout audit | tests and tools | gui_forms_tests/tests/api_reference_tests.py:61; gui_forms/tools/abi_audit.py:447 |
| Front-end diagnostics as gates: thread-safety analysis, `-Wdangling` with lifetimebound/gsl::Pointer, `-Wunguarded-availability`, `-Wunreachable-code-return`, `-Wself-assign-field`, `-Wswitch`, `-Wvla` | build | §1.1 |
| Sanitizers (ASan, TSan, MSan, HWASan) and `<sanitizer/asan_interface.h>` | sanitized trees | gui_forms/cmake/Hardening.cmake:55 |
| Precompiled headers with `REUSE_FROM` (tests; not on the MSVC ABI); the PCH comment records that a test source parses about 1,260 headers | tests | gui_forms_tests/cmake/TestPrecompiledHeader.cmake:1-30, :185 |

## 4. Inline and standalone assembly

There are no standalone assembly files (`.s`, `.S` and `.asm` are absent from all three trees). Inline assembly occurs only in gui_forms/tools/sequence_checks, a benchmark and proof tool driven by shell scripts and not built by CMake (gui_forms/tools/sequence_checks/check.sh:32 compiles with `-arch x86_64 -msse2 -mno-avx`).

| File:line | Architecture | Syntax | Purpose |
|---|---|---|---|
| gui_forms/tools/sequence_checks/compare.cpp:67, :175, :239, :241 | any (empty template) | GNU extended asm, constraints `"r"` and `"+r"`, clobber `"memory"` | optimization barriers that keep measured values live |
| gui_forms/tools/sequence_checks/publication.cpp:345, :397, :438 | any | same | same |
| gui_forms/tools/sequence_checks/io_window.cpp:292, :297; growth.cpp:51; measure.cpp:24, :31 | any | same | same |

Twelve statements in five files. None emits an instruction.

## 5. SIMD

| Item | Fact | Citations |
|---|---|---|
| Intrinsics headers | `<arm_neon.h>` (2 files), `<emmintrin.h>` (1 file); no `immintrin.h`, `arm_sve.h`, `wasm_simd128.h` or `intrin.h` in our code | gui_forms/src/core/collections/sequence_kernels.hpp:10, :12; gui_forms_devkit/pocket_reference/pack_coder/sha256.cpp:7 |
| NEON families | loads/stores `vld1q_{u8,u32,f32,f64}`, `vst1q_u32`; `vdupq_n_{u8,u16,u32,u64}`; compares `vceqq_{u8,f32,f64}`; `vandq_u8`; across-vector `vminvq_u8`; reinterprets `vreinterpretq_*`; `vrev32q_u8`; `vaddq_u32`; SHA-256 crypto `vsha256hq_u32`, `vsha256h2q_u32`, `vsha256su0q_u32`, `vsha256su1q_u32` (guarded by `__ARM_FEATURE_SHA2`) | gui_forms/src/core/collections/sequence_kernels.hpp; gui_forms_devkit/pocket_reference/pack_coder/sha256.cpp |
| SSE2 families | `_mm_loadu_{ps,pd}`, `_mm_set1_epi{8,16,32,64x}`, `_mm_cmpeq_{epi8,ps,pd}`, `_mm_castps_si128`, `_mm_castpd_si128`, `_mm_and_si128`, `_mm_movemask_epi8`; type `__m128i` | gui_forms/src/core/collections/sequence_kernels.hpp |
| Widest vector width | 128 bits on both architectures (NEON q-registers, SSE2 xmm); GCC/Clang vector extensions unused | — |
| Runtime dispatch | none in these trees; no `cpuid`, `getauxval`, `__builtin_cpu_supports` or `IsProcessorFeaturePresent`. Selection is compile-time `#if` only. The SIMD *level* is STXlib's, chosen at run time: "stx_vorbis's AVX2 synthesis chosen by stxlib::simd's level" | gui_forms/stx.lock:24; gui_forms/CMakeLists.txt:3697; gui_forms/cmake/Stx.cmake:349-355 |
| Target width flags | no `-march`, `-mcpu`, `-mavx*` or `/arch` in any GUI.Forms build file, so the x86-64 baseline (SSE2) and the AArch64 default apply | (search of *.cmake, CMakeLists.txt, *.toml, *.py, *.sh, *.json, *.yml) |
| Written SIMD-width policy | **none in these three trees.** The nearest statements: "In fused mode it spells out the fused operations supported by NEON or 128-bit SSE with FMA3." (gui_forms/docs/user/fourier.md:105-106, describing STXlib's FFT); "-msimd128 WebAssembly's 128-bit SIMD" (gui_forms/cmake/emscripten.cmake:18). Inference: the policy lives in STXlib, which was not read | |

## 6. Preprocessor

| Item | Count | Citations / note |
|---|---|---|
| `#include` directives | 45,351 / 3,900 files: 23,329 `<…>`, 20,240 quoted with a path, 1,806 quoted bare, 2,382 `"../…"` relative | gui_forms_tests/fuzz/property_range_fuzz.cpp:13; gui_forms/src/core/engine/primitives/kernel/box_blur.cpp:3 — quoted relative includes need the includer's-directory-first rule |
| `#define` | 1,113 / 99 | sparse: most are constants in gf_abi.h |
| Function-like macros | 29 / 24 | test `CHECK(expression)` stringizing `#expression` with `__LINE__` (gui_forms_tests/tests/drawing_core_tests.cpp:27); `GUI_FORMS_LOCALIZABLE(property)` stringizes into an attribute argument (gui_forms/include/gui_forms/text/localizable/localizable_property.hpp:14) |
| Variadic macros / `__VA_ARGS__` | 1 / 1 | gui_forms_tests/tests/text_store_tests.cpp:23 |
| `__VA_OPT__` | 0 | |
| Token pasting `##` | 0 | |
| Stringizing `#x` | 9 / 9 | as above |
| X-macro / table includes `.inc` | 38 / 19 (data tables and code fragments included textually: fonts, icons, themes, snapshots, Windows fixtures) | gui_forms/src/controls/specimen/stock_specimens/stock_specimens.cpp:5, :2050; gui_forms/src/core/resources/fonts/bundled_font_pack.cpp:13 (build-generated `bundled_font_pack.inc`, produced by stx_fontpack `embed`, gui_forms/cmake/FontPack.cmake:84-89); gui_forms/src/core/resources/stock_icons/stock_icon_records.hpp:30 (generated) |
| `#include_next`, `#embed`, `__has_embed`, computed includes, `#line` | 0 | |
| `#if`/`#elif` | 1,039 / 327; `#ifdef`/`#ifndef` 171 / 84 | |
| `#error` / `#warning` | 30 / 23; 6 / 6 (`-Wno-error=#warnings` keeps them warnings, gui_forms/CMakeLists.txt:3978) | gui_forms/src/plots/signal_program/signal_program.cpp:17 |
| `#undef` | 1,444, nearly all from the shield | gui_forms/include/gui_forms/c/gf_c_shield_begin.h:8 |
| `#pragma push_macro`/`pop_macro` | 1,440 each | §3.3; hostile-macro tests define e.g. `#define max(a, b) 7` before including (gui_forms_tests/tests/hostile_macros/shield_restore.cpp:6) |
| Include depth | **not determinable by reading.** The one documented figure: about 1,260 headers parsed per test source (gui_forms_tests/cmake/TestPrecompiledHeader.cmake:4-5). The umbrella gui_forms/include/gui_forms/gui_forms.hpp has 74 direct includes | |

Include search order as configured. C++: `-nostdinc++ -isystem <LLVM 23 runtime>/include/c++/v1` (libc++ 23) comes before Clang's resource headers and the sysroot (gui_forms/cmake/llvm.cmake:223, :312; gui_forms/cmake/llvm-windows-msvc.cmake:311). On Windows MSVC the order is Clang's resource headers first, then the VC tools and SDK directories (VC include, ucrt, shared, um, winrt, cppwinrt) as system headers, given through `-Xmicrosoft-visualc-tools-root`/`-Xmicrosoft-windows-sdk-root` (gui_forms/cmake/llvm-windows-msvc.cmake:30-37). In the OWN runtime it is `-nostdinc -isystem <resource>/include -isystem <STXlib CRT include> -isystem <STXlib Windows API include>`, then libc++ (gui_forms/cmake/llvm-windows-msvc-own.cmake:87, :106). Project directories: `include/` (PUBLIC), the build tree's `generated/bundled_fonts`, `generated/theme_packages` and `generated/stock_icons` (PRIVATE) (gui_forms/CMakeLists.txt:1274-1281), per-library `src/…` directories (e.g. gui_forms/CMakeLists.txt:2163-2165), and the stx package's include trees (an explicit example order is at gui_forms_tests/lab/kernel_lab/experiments/labexp.sh:40). Fact: the macOS SDK is pinned to 15.x with deployment target 14.0 (gui_forms/cmake/llvm.cmake:213-215).

## 7. Objective-C++

Facts. There are 76 `.mm` files (26,361 lines) and no `.m`. All gui_forms ObjC++ is under src/surface/macos and is compiled with `-fobjc-arc` (gui_forms/CMakeLists.txt:2392); the macOS tests are also ARC (gui_forms_tests/cmake/sections/main.cmake:399 and others). ObjC also appears in 7 headers guarded by `__OBJC__` or included only from `.mm` files: gui_forms/src/surface/macos/view/macos_view.hpp:73 (`@interface GUIFormsView : NSView <NSTextInputClient, NSDraggingDestination>`, with five categories declared at :376-610), gui_forms/src/surface/macos/application/macos_window_delegates.hpp:38-194, and gui_forms/src/surface/macos/accessibility/macos_accessibility_element.hpp:86. ObjC classes hold **C++ objects as instance variables** (`std::unique_ptr`, `std::vector`, gui_forms/src/surface/macos/view/macos_view.hpp:74-95), which needs `.cxx_construct` and `.cxx_destruct`. Construct usage across all files:

- **Blocks:** no block literals at all. Block pointer types appear only in method signatures (gui_forms/src/surface/macos/services/appkit_desktop_notifications.mm:24, :123). One completion block is hand-built per the Block ABI from `_NSConcreteGlobalBlock` and `BLOCK_IS_GLOBAL` (same file, :102-121 and :174).
- **GCD:** used only through the `_f` function-pointer forms (`dispatch_async_f`, `dispatch_source_set_event_handler_f`, `dispatch_set_finalizer_f`).
- **Other constructs:** ObjC `@try`/`@catch (NSException*)` in 3 files (gui_forms/src/surface/macos/application/macos_window_requests.mm:103; gui_forms_tests/tests/macos_damage_rectangles_tests.mm:706). `@available` in 2 files (gui_forms/src/surface/macos/services/appkit_host_services.mm:292; gui_forms/src/surface/macos/view/macos_view.mm:881). `@encode`, `NSSelectorFromString` and a cast `objc_msgSend` call in one place (appkit_host_services.mm:309-315). `__bridge` casts, `__weak`/`__unsafe_unretained`, `@selector` with `performSelectorOnMainThread`, ObjC literals `@"…"`, `@[…]` and `@{…}`, property dot syntax (gui_forms/src/surface/macos/application/macos_values.mm:13), and `NSNotificationCenter` observers.
- **Absent:** `@protocol` definitions, `@synchronized`, `@property` outside 5 files, and manual `retain`/`release` messages (only `CFRetain`/`CFRelease`).

Columns: I = `@interface` with a superclass; Im = `@implementation`; Cat = category declaration or implementation; P = `@property`; Pool = `@autoreleasepool`; Sends = lines with a message-send shape; Other = additional constructs. Tier: **T0** = no ObjC syntax (plain C++ in a `.mm`; it can be renamed `.cpp`, or kept with its AppKit include only for C enums and GCD); **T1** = message sends, literals, pools, bridges and `@try` only, no class definitions — expressible as C++ calling `objc_msgSend`, `sel_registerName`, `objc_getClass` and `objc_autoreleasePoolPush/Pop` by name, with ARC's retains and releases written explicitly; **T2** = defines classes, categories or adopted protocols — expressible by name only through runtime class construction (`objc_allocateClassPair`, `class_addIvar`, `class_addMethod`, `class_addProtocol`, `objc_registerClassPair`), plus explicit C++ ivar construction and destruction. The tiers are inference from the counted constructs.

| Tier | File | Lines | Constructs (counts) |
|---|---|---|---|
| T2 | gui_forms/src/surface/macos/services/appkit_host_services.mm | 2,019 | 5 classes (incl. `<NSAlertDelegate>`, `<NSDraggingSource>`), 10 @property, 159 sends, 43 literals, @available ×3, @encode, objc_msgSend cast, 2 pools, GCD |
| T2 | gui_forms/src/surface/macos/accessibility/macos_accessibility_element.mm | 1,820 | `GUIFormsAccessibilityElement : NSAccessibilityElement` impl, 1 class, 1 category, 173 sends, 15 @selector, 33 literals, diagnostic pragmas |
| T2 | gui_forms/src/surface/macos/view/macos_view_drawing.mm | 1,694 | 1 class + `GUIFormsView (Drawing)` category, 48 sends, `__bridge` ×3 |
| T2 | gui_forms/src/surface/macos/view/macos_view.mm | 1,394 | `GUIFormsView` impl, 163 sends, @available, 14 notification observers, GCD ×10 |
| T2 | gui_forms/src/surface/macos/view/macos_view_input.mm | 1,119 | `GUIFormsView (Input)` (NSTextInputClient), 124 sends |
| T2 | gui_forms/src/surface/macos/application/macos_window_delegates.mm | 661 | 4 impls (`<NSWindowDelegate>`, `<NSApplicationDelegate>`, NSPanel subclass), 82 sends |
| T2 | gui_forms/src/surface/macos/view/macos_view_scheduling.mm | 615 | 1 class + `(Scheduling)` category, 56 sends, display-link timer target |
| T2 | gui_forms/src/surface/macos/view/macos_view_diagnostics.mm | 474 | `(Diagnostics)` category, 4 sends |
| T2 | gui_forms/src/surface/macos/services/appkit_desktop_notifications.mm | 374 | `<UNUserNotificationCenterDelegate>` class, block types, hand-built global block |
| T2 | gui_forms/src/surface/macos/services/appkit_status_items.mm | 260 | 2 classes, 3 @property, target/action @selector |
| T2 | gui_forms/src/surface/macos/view/macos_view_accessibility.mm | 249 | `(Accessibility)` category, 33 sends |
| T2 | gui_forms/src/surface/macos/application/macos_splashscreen.mm | 203 | NSView subclass with ivar block |
| T2 | gui_forms/src/surface/macos/compositor/macos_compositor.mm | 184 | NSView subclass |
| T2 | gui_forms/src/surface/macos/services/appkit_printing.mm | 145 | NSView subclass, 1 @property |
| T2 | gui_forms/src/surface/macos/application/macos_main_work.mm | 90 | NSObject subclass, performSelectorOnMainThread |
| T1 | gui_forms/src/surface/macos/application/macos_application_run.mm | 1,128 | 95 sends, pool, GCD |
| T1 | gui_forms/src/surface/macos/view/macos_touch_source.mm | 701 | 6 sends, CFRetain/CFRelease, bridge |
| T1 | gui_forms/src/surface/macos/application/macos_host.mm | 350 | 35 sends, pool |
| T1 | gui_forms/src/surface/macos/application/macos_window_requests.mm | 185 | 18 sends, @try/@catch ×2 |
| T1 | gui_forms/src/surface/macos/accessibility/macos_accessibility_text.mm | 178 | 14 @selector |
| T1 | gui_forms/src/surface/macos/services/appkit_clipboard_image.mm | 114 | 11 sends, bridge |
| T1 | gui_forms/src/surface/macos/application/macos_host_start.mm | 92 | 6 sends, 2 pools, `__bridge` ×4 |
| T1 | gui_forms/src/surface/macos/application/application_menu.mm | 65 | 14 sends, pool |
| T1 | gui_forms/src/surface/macos/application/macos_identity_icon.mm | 60 | 10 sends, pool |
| T1 | gui_forms/src/surface/macos/application/macos_values.mm | 39 | 3 sends, dot syntax |
| T0 | gui_forms/src/surface/macos/application/macos_bundled_fonts.mm | 42 | none |
| T2 (category declarations only, no impl) | gui_forms_tests/tests/{macos_accessibility_tests 977, macos_damage_rectangles_tests 781, macos_live_resize_probe 633, macos_idle_visibility_tests 375, macos_prepared_text_host_tests 330, macos_display_link_tests 247, macos_exposure_tests 202}.mm | 3,545 | `@interface NSView (Probe)` declaring private AppKit methods; sends; @try ×2 (damage, prepared_text). Effectively T1 |
| T2 | gui_forms_tests/tests/macos_compositor_probe.mm, macos_drag_release_tests.mm, macos_take_back_alert_tests.mm | 725, 268, 274 | 2, 2, 1 classes; 3, 7, 0 @property |
| T1 | gui_forms_tests/tests/{macos_accessibility_client_tests 1237, macos_host_close_tests 738, macos_compositor_tests 568, macos_modal_wake_probe_tests 486, macos_message_dialog_key_tests 358, macos_termination_fixture 328, macos_composite_focus_probe_tests 251, macos_normative_trace 243, macos_text_composition_tests 237, macos_modal_probe_tests 226, guest/guest_embedder_macos 194, macos_recorded_draw_tests 191, macos_first_click_probe_tests 184, macos_window_chrome_probe_tests 169, macos_first_frame_show_tests 167, macos_text_input_caret_tests 142, macos_clipboard_image_tests 106, macos_application_menu_tests 101, macos_presentation_probe 43}.mm | ~6,000 | sends, literals, pools, bridges |
| T0 | gui_forms_tests/tests/macos_accessibility_fixture_app.mm (422), macos_multi_window_tests.mm (191), macos_open_files_probe_app.mm (127), macos_scroll_phase_tests.mm (106) | 846 | `#import <AppKit/AppKit.h>` with only C enums and GCD `_f` calls |
| T0 | gui_forms_devkit/programs/host/macos/*_main.mm (16 files, 20–44 lines), gui_forms_devkit/programs/file_manager_demoboard/src/macos_main.mm (60) | 479 | none: C++ `main` calling `gui_forms::host::run_macos` (e.g. gui_forms_devkit/programs/host/macos/gallery_main.mm:14-44) |

Tier totals: T0 22 files / 1,367 lines; T1 29 / 8,881; T2 25 / 16,113 (of which 7 test files declare categories only).

## 8. C sources

| Item | Fact | Citations |
|---|---|---|
| Standard | C11, `C_EXTENSIONS OFF` (strict `-std=c11`) | gui_forms/CMakeLists.txt:102-104; gui_forms/cmake/CAbi.cmake:395; gui_forms_tests/tests/sdk_consumer/CMakeLists.txt:72 |
| Shipped C | the C ABI conformance kit, 35 files / 12,967 lines in gui_forms/src/abi/conformance, built as `gui_forms_abi_conformance_kit` | gui_forms/cmake/CAbi.cmake:395 |
| C headers compiled as both C11 and C++20 | gf_abi.h (7,878 lines), gf_abi_classes.h, drawing_c_api.h, with `extern "C"` blocks and the push_macro shield | gui_forms/include/gui_forms/c/gf_abi.h:3, :49 |
| C11 features used | `<stdatomic.h>` with `atomic_*_explicit` and memory orders (181 / 7); `_Static_assert`/`static_assert` (gui_forms_tests/tests/abi/gf_abi_layout_probe.c:9-11); compound literals (gui_forms_tests/tests/drawing_c_api_c11_tests.c:292); `//` comments; pthreads | gui_forms/src/abi/conformance/gf_conformance_subsurfaces.c:17, :131 |
| GenMC proofs | 5 files with `_Atomic`, compiled by GenMC (a Clang-based model checker), not by CMake | gui_forms/proofs/genmc/gui_forms_wake_list.c:103 |
| Extensions | none: no `__attribute__`, `__declspec`, `__builtin_*`, `_Generic`, `_Noreturn`, `_Thread_local`, `_Alignas`, `_Bool` (stdbool absent), VLAs, `va_list` or designated initializers in `.c` files (0 matches each) | — |

## 9. What could not be determined by reading

- Include depth per translation unit and the exact header closure; the only figure is the ~1,260 headers per test source recorded in gui_forms_tests/cmake/TestPrecompiledHeader.cmake:4-5.
- The constant-evaluation step count of the heaviest `consteval` check.
- Template instantiation depth and count.
- Whether any cross-TU dynamic-initialization order dependency survives the globals gate.
- The exact form of build-generated `.inc` files (bundled_font_pack.inc, stock_icon_data.inc, theme_packages.inc, code_themes.inc, gallery_page_sources.inc). Inference: large integer or byte-array initializers of megabyte scale, so initializer parsing speed matters.
- **The surface MIR must accept because of headers these trees include but do not contain:**
  - libc++ 23. The std headers included include `<iostream>` (732 includes), `<filesystem>`, `<chrono>`, `<variant>`, `<functional>`, `<atomic>`, `<thread>`, `<charconv>`, `<locale>`, `<random>` and `<source_location>`. libc++ uses Clang builtins and trait intrinsics, `_LIBCPP_*` attribute macros, `__attribute__((__abi_tag__))`, inline namespaces, and virtual inheritance in iostreams.
  - The macOS SDK 15. AppKit/Foundation are ObjC headers with blocks syntax, nullability, `NS_ENUM`/`CF_ENUM`, `API_AVAILABLE`, `NS_SWIFT_*`, `objc_*` attributes and `__attribute__((availability))`.
  - GLib, GIO and ATK (`<glib.h>`, `<gio/gio.h>`, `<atk/atk.h>`: gui_forms/src/surface/linux/application/linux_event_wait.cpp:7; gui_forms/src/surface/linux/accessibility/linux_accessibility.cpp:7, :9). These use `__typeof__`, statement expressions and `G_GNUC_*` attributes in C++ mode.
  - X11/Xlib, glibc and musl.
  - On Windows, the Windows SDK and VC headers (Stage B) or STXlib's generated replacements (OWN). These bring `__declspec(uuid)`, SAL, `__int64`, `#pragma pack` and COM `STDMETHOD` macros, and the code uses `__uuidof`.
  - stx_skia and STXlib, which hold the SIMD work and almost certainly use wider intrinsics (AVX2 is named in gui_forms/stx.lock:24).

  Inventory these in follow-up studies of stx, STXlib and libc++.
- The written SIMD-width policy (not in these trees).

## What the front end must implement (most to least used)

1. **C++20 core with exceptions and RTTI** under `-std=c++20`, extensions off, for 1.3 M lines. Exceptions are pervasive: `noexcept` and `noexcept(expr)` (25,009 lines), `throw`/`try`/`catch` (~7,700), `catch (...)`, `std::exception_ptr`, function-try-blocks. There are many `[[nodiscard]]` functions (16,779). Use of `nullptr`, `shared_ptr`/`unique_ptr` ownership, virtual/override/final single-inheritance hierarchies (~18k lines) and hidden friends is heavy.
2. **`constexpr` evaluation.** It covers literal classes, `std::array` and `std::string_view` (13,044 lines), `static_assert` on function results, `consteval` functions and constructors (`const char(&)[N]` literal wrappers), `constinit`, `if constexpr`, and C++20 aggregate rules with **designated initializers** (5,084 lines, also inside 300 KB generated tables).
3. **C++20 aggregate and class rules:** `enum class` with fixed underlying types (≈1,400), nested namespaces, guarded function-local statics (thread-safe init, ~2,700), placement new, and user replacement of global `operator new/delete` (sized, aligned).
4. **Templates.** Class and function templates, explicit specialization (276), partial specialization including **constrained partial specialization**, variadic packs, folds, `sizeof...`, integral non-type parameters, and **pointer-to-member-function non-type template arguments** (432 uses: the delegate mechanism). Also alias templates (22), variable templates (14), `decltype(expr)` (3,643) and SFINAE through `<type_traits>`.
5. **Concepts:** `concept` definitions (76), `requires` clauses and expressions (474 / 95), constrained template parameters, `std::same_as`-style library concepts.
6. **Preprocessor:** `#pragma once` (1,691), `#pragma push_macro`/`pop_macro` (1,440 each), `#if defined`, `__has_feature`, `__has_include`, `__has_cpp_attribute`, `__has_attribute`, stringizing, textual `.inc` inclusion of large tables, `#warning`, `#pragma message`, and quoted relative includes with includer-directory-first search.
7. **Attributes and extensions that carry semantics:**
   - `visibility` and `__declspec(dllexport/dllimport)` (export macros on 3,649 declarations).
   - `[[clang::lifetimebound]]` and `[[gsl::Pointer]]` (160 uses, with the dangling analysis).
   - `[[clang::annotate(...)]]` with string and integer arguments (143 uses, consumed by the plugin passes).
   - `[[gnu::used]]`, `noinline`, `returns_nonnull`, `[[no_unique_address]]`, `[[noreturn]]`, `[[maybe_unused]]`, `[[fallthrough]]`, `alignas`.
   - `__restrict__` on parameters, lowered to noalias.
   - Thread-safety capability attributes, with `-Werror=thread-safety` analysis.
8. **`#pragma clang fp contract(off)`** (47 files) together with `-ffp-contract=off`. Floating-point semantics must be reproducible bit for bit: byte-identical outputs across hosts are an established gate.
9. **RTTI:** `dynamic_cast` (541, concentrated in generated code), `typeid` (159) and `std::type_info`/`type_index` as map keys.
10. **Objective-C++ with ARC** for 76 files (26 k lines). It needs classes, categories, protocol adoption, C++ ivars (cxx_construct/destruct), message sends, `@selector`, literals, `@autoreleasepool`, `__bridge`, `__weak`, `@try`/`@catch`, `@available`, `@encode`, block pointer types, `#import` and the Apple non-fragile ABI. If ObjC is moved to runtime calls, T0 files (22) need nothing and T1 files (29) need only C++ with by-name runtime calls. T2 files (25, 16 k lines) need class construction at run time.
11. **Windows/MSVC-ABI compatibility:** `__uuidof` (14), COM multiple inheritance, Microsoft C++ ABI mangling, vtables and EH for x86_64 and aarch64-pc-windows-msvc, and `wchar_t` as a distinct 16-bit type.
12. **Small builtin set:** `__builtin_isfinite`, `__builtin_isnan`, `__builtin_mul_overflow`, `__builtin_prefetch`, `__builtin_return_address`, `__builtin_frame_address`, `__builtin_trap`, `__is_nothrow_constructible`. To this add the full builtin and trait-intrinsic set libc++ 23 requires (not inventoried here).
13. **Literal forms:** digit separators (450), `u`/`U`/`L`/`u8` prefixes with `char8_t`, raw strings, binary literals, and correctly rounded float literals.
14. **C11 for the C ABI kit and consumers:** `<stdatomic.h>`, `_Static_assert` and compound literals. The C/C++ dual-language header gf_abi.h, with `extern "C"`, must compile in both modes.
15. **Thread-local storage** (`thread_local`, 92), `std::atomic` (513) and `std::bit_cast` (50, via `__builtin_bit_cast`).
16. **SIMD intrinsics at 128 bits only:** NEON (`arm_neon.h`, including the SHA-256 crypto intrinsics) and SSE2 (`emmintrin.h`), selected at compile time.
17. **One C++20 named module:** global module fragment, `export module`, `export namespace { using …; }`, `import gui_forms;`, and BMI export and import.
18. **Rare items:**
    - `operator<=>`, hand-written only (13).
    - `std::source_location` (via `__builtin_source_location`).
    - `explicit(bool)`, CTAD (2 uses).
    - `goto` (2 files), one C-variadic declaration, `long double` (2).
    - GNU extended inline asm with empty templates (12, tool only).

## What is absent and need not be implemented

Absent from GUI.Forms, its tests and its devkit, though system and library headers may still require some of these:

- coroutines;
- structured bindings;
- lambdas outside three benchmark files, and generic lambdas;
- `auto` in product code;
- template template parameters;
- user-written deduction guides;
- user-defined literals;
- defaulted comparisons;
- `if consteval`;
- `using enum`;
- module partitions, header units, `import std;` and module maps;
- virtual inheritance in product code (fixtures only);
- `__int128`, `_Float16`, `__fp16` and `__bf16`;
- `typeof`, statement expressions, computed goto, zero-length and flexible arrays, anonymous struct/union members, and bitfields;
- VLAs and `alloca`;
- `setjmp`/`longjmp`;
- `_Generic`, `_Complex`, `_Noreturn`, `_Thread_local` and `_Alignas`;
- `__VA_OPT__`, `##`, `#include_next`, `#embed`, `#line` and `__COUNTER__`;
- `#pragma pack`, `comment` and `omp`, and `_Pragma`;
- asm labels and standalone assembly;
- AVX/AVX2/AVX-512 and SVE intrinsics, runtime CPU dispatch, and GCC/Clang vector extensions;
- `__try`/`__except`;
- Objective-C (`.m`), Objective-C block literals, `@protocol` definitions and `@synchronized`;
- manual retain/release messages;
- `std::format`, `std::launder`, constexpr `std::string`/`std::vector`, and ranges pipelines.
