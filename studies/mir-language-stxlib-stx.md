# MIR study: the language surface of STXlib and stx, and what they offer a compiler

Date: 2026-12-23. Research agent, read-only. Not committed.

## Inputs and method

| Tree | Path | Branch | HEAD |
|---|---|---|---|
| STXlib | `~/Developer/work/windows-stx/stxlib` | `claude/fold-2026-12-22` | `1fdfc66d5d3b01d01729a2bd6c0aa619499af6b7` (2026-12-22, "Cross builds: the same choices on every build machine") |
| stx | `~/Developer/work/windows-stx/stx` | `claude/fold-2026-12-22` | `d90ba7fc161f68712e399af7c434c7774f38d15b` (2026-12-22, "stxlib.lock: STXlib's own builds take the LLVM #224802 switch") |
| notes | `~/Developer/notes` | `main` | `c06f70fd2e21744792652c8e734feb0a4a664315` (HOUSE_STYLE.md read in full, with its storage addendum) |

stx's `stxlib.lock` pins STXlib `f04c79db31221f17fff29d60d8fce6efc3e72498`, not the STXlib HEAD above. This study reads the STXlib HEAD.

**Method.** Text search (ripgrep through the Claude binary, PCRE2) and reading. Nothing was compiled, built, run, or changed. All counts are **text matches** over git-tracked files. Lines whose match comes after `//` on the same line are excluded. Block comments and string literals are not excluded. `src/algorithms/syntax/languages.cpp` is a syntax highlighter's keyword table: it contributes false hits for `co_return`, `goto`, `typeof`, `thread_local`, `throw`, `virtual`, `_Noreturn` and similar words. Where that file is the only hit, the row says so.

**Partitions used in the counts.**

| Key | Contents | Files | Lines |
|---|---|---|---|
| L | STXlib library code: `include/`, `src/` (without `src/hosted/{windows,macos}/api/`), `runtime/`, `appliance/`, with no `tests`/`test` directories | 839 | 253,214 (220,279 without `runtime/`) |
| A | STXlib's generated OS-API headers: `src/hosted/windows/api/`, `src/hosted/macos/api/` | 294 | 161,582 |
| T | STXlib tests, tools, proofs, fuzz, bench | 404 | 141,901 |
| xL | stx first-party library code: `stx_*/{include,src}`, including `stx_skia/{include,src}` | 128 | 50,683 |
| xS | `stx_skia/skia/`: the converted Skia upstream (chrome/m152) | 512 | 124,875 |
| xT | stx tests, tools, bench, fuzz | 193 | 55,951 |

The counted extensions are `.c .cc .cpp .h .hpp .inc .ipp .mm`. Assembly is counted separately.

---

## 0. House-style rules that bind this study

These are taken from `notes/HOUSE_STYLE.md` §11 (C++ spelling) and the other sections. They decide what first-party code may contain, and so what the front end must accept.

- **Forbidden in first-party code (the default subset):**
  - `auto`, `decltype(auto)` and trailing return types;
  - lambdas, including captureless ones;
  - structured bindings, coroutines, and ranges/views pipelines;
  - defaulted comparisons and a defaulted spaceship;
  - a general `std::any` architecture;
  - `->` for member access. Write `(*pointer).member`.
- **Admitted:**
  - templates, `constexpr`, `consteval`, `if constexpr`, packs and folds;
  - `std::span`, `std::optional`, `std::variant`, read with `holds_alternative` and `get_if`, with no `std::visit` through a lambda;
  - `std::unique_ptr`, `std::shared_ptr`, `std::weak_ptr` and `std::function`;
  - designated initializers;
  - exceptions and RTTI, at failure, adapter and dispatch boundaries.
- **§1: no recursion over runtime-shaped data** unless an enforced maximum depth and stack budget exist. The rule names "control trees, document trees, parsers, dependency graphs, and nested event dispatch". **Inference:** a MIR written in house style must parse, walk ASTs and IR, and traverse dependency graphs with explicit bounded work stacks.
- **§8 (kernels):**
  - no decisions inside a loop;
  - `restrict` where the no-overlap fact holds;
  - stated floating-point freedoms, and never blanket fast-math.
- **STXlib's appendix** (`docs/CODE_STYLE_APPENDIX.md:40-100`): `-ffp-contract=off` everywhere, no FMA except where it is written by hand, no subnormals, no x87 and no extended precision (`FLT_EVAL_METHOD == 0`), and a fixed reduction order.
- **STXlib's AGENTS.md hard boundaries:**
  - no `std::`, platform or kernel type in a public header (`include/stxlib/` includes no standard header at all; checked: zero `#include <...>` lines there);
  - its own code is built `-fno-exceptions`;
  - every `thread_local` is trivially destructible;
  - mutable process state lives in `stxlib_state`.

---

# Part A: the language surface a from-scratch compiler must accept

## A.1 Language standards requested

| Tree | Standard | Extensions | Citations |
|---|---|---|---|
| STXlib | C++20 (`CMAKE_CXX_STANDARD 20`, `REQUIRED ON`); `cxx_std_20` on all 30+ targets | OFF (`CMAKE_CXX_EXTENSIONS OFF`); GNU extensions are still used as builtins and attributes | `CMakeLists.txt:10-12`, `:743`, `:1125`; `src/hosted/windows_msvc_startup/CMakeLists.txt:25-27` |
| STXlib | Clang only | refuses any other compiler | `CMakeLists.txt:24-26`: "STXlib builds with Clang only (Unique, Shared and Weak are [[clang::trivial_abi]]; include/stxlib/types.hpp uses its predefined type macros)" |
| STXlib | Separate `-std=c++20 -fsyntax-only` gate compiles (thread safety, lifetime, bounded XML, prefer) | — | `CMakeLists.txt:2098`, `:2110`, `:2163`, `:2184` |
| STXlib C | C files compile at the compiler's default C standard; none sets `-std=c..` | — | `src/hosted/windows/builtins/int128_division.c:1`, `appliance/shim/stxshim.c:1`, `proofs/genmc/stxlib_batch_queue.c` |
| stx | C++20 at top level, and `cxx_std_20` per package | — | `stx/CMakeLists.txt:15-16`; `stx_skia/CMakeLists.txt:132` |
| stx | `project(... LANGUAGES C CXX)` for stx, stx_skia and stx_vorbis | — | `stx/CMakeLists.txt:7`, `stx_skia/CMakeLists.txt:7`, `stx_vorbis/CMakeLists.txt:5` |
| stx_skia | Windows Clang adds `-fms-extensions` (PUBLIC) | MS extensions | `stx_skia/CMakeLists.txt:150-152` |

No file uses C++23 language features. `__cpp_lib_start_lifetime_as` is tested 5 times in L (a library feature, guarded).

## A.2 Source languages and line counts

| Language | STXlib files / lines | stx files / lines | Notes |
|---|---|---|---|
| C++ (`.cpp`) | 720 / 264,725 | 434 / ~145,000 (stx_skia 316 / 106,734) | |
| C/C++ headers (`.h`) | 396 / 144,235 | 315 / 57,621 (stx_skia 314 / 57,558) | STXlib `.h` is mostly the generated Windows/macOS API headers and the own CRT headers |
| C++ headers (`.hpp`) | 335 / 67,939 | 77 / ~9,700 | |
| `.inc` (generated tables, kernel variants) | 67 / 65,261 | 3 / 4,511 | |
| C (`.c`) | 15 / 5,465 | 3 / 171 | STXlib: kernel shim, GenMC and CBMC harnesses, `int128_division.c`, `uuid.c`. stx: test oracles only |
| Objective-C++ (`.mm`) | 3 / 8,998 | 0 | macOS API checks and one exception test only; no production `.mm` |
| Assembly (`.S`, preprocessed) | 9 / 935 | 0 compiled (7 `.s`/`.asm` result dumps) | exception entries, trace entries, MSVC runtime thunks and setjmp |
| LLVM IR (`.ll`) | 24 (managed-safepoint plugin tests) | 0 | test inputs to an LLVM pass |
| Module-definition (`.def`) | 27 | 0 | Windows import-library definitions (kernel32, user32, ...) |
| Python | 118 / 46,760 | 59 / 12,486 | checkers and generators only. Not needed by the build (`find_package(Python3)` is optional everywhere) |
| CMake | 12 `CMakeLists.txt` + 7 `.cmake` (5,031 lines) | 7 `.cmake` + per-package lists | |
| Totals | 2,187 files, 870,836 lines tracked; 557,632 lines of C/C++/ObjC++/asm | 2,035 files, 532,296 lines tracked; 230,840 lines of C/C++/asm | |

## A.3 Feature census

Format: matches/files. Comment-tail hits are removed, as described in Method. Citations are file:line.

| Feature | L | A | T | xL | xS | xT | Citations (L first) |
|---|---|---|---|---|---|---|---|
| `template <` | 728/122 | 1/1 | 234/66 | 46/15 | 694/86 | 206/65 | `include/stxlib/buffer.hpp:32`, `include/stxlib/hash_map.hpp:93`, `stx_zlib/include/stx_zlib/deflate.hpp:80` |
| explicit/partial specialization `template <>` | 56/16 | 0 | 8/5 | 2/1 | 257/7 | 3/2 | `include/stxlib/gate.hpp:119`, `src/core/float_exact.hpp:131`, `stx_skia/skia/include/core/SkColor.h:450` |
| template template parameters | 0 | 0 | 0 | 0 | 0 | 0 | — |
| variadic packs | 95/12 | 0 | 2/2 | 0 | 37/12 | 1/1 | `include/stxlib/callback.hpp:25`, `include/stxlib/threads.hpp:506`, `stx_skia/skia/src/core/SkTBlockList.h:108` |
| fold expressions | 89/13 | 33/4 | 2/2 | 0 | 31/12 | 0 | `include/stxlib/detail/construct.hpp:48`, `src/hosted/windows/crt/include/stdio.h:203`, `stx_skia/skia/src/core/SkDebug.cpp:23` |
| `concept X =` | 5/3 | 0 | 9/3 | 0 | 0 | 109/40 | `include/stxlib/numeric_text.hpp:242`, `include/stxlib/random.hpp:118`, `include/stxlib/unique_callback.hpp:145` |
| `requires` (clauses and expressions) | 46/10 | 0 | 12/4 | 0 | 7/7 | 110/40 | `include/stxlib/optional.hpp:126` (constrained special member `requires(copies)`), `include/stxlib/casts.hpp:108`, `include/stxlib/unique_callback.hpp:145` |
| `constexpr` | 4,062/521 | 2/1 | 844/180 | 331/66 | 889/153 | 364/77 | `include/stxlib/crc32c.hpp:36`, `include/stxlib/clocks.hpp:253`, `stx_png/src/encoder.cpp:19` |
| `consteval` | 28/7 (20 in languages.cpp) | 0 | 0 | 0 | 2/1 | 0 | `include/stxlib/text_view.hpp:81`, `include/stxlib/detail/early_exit.hpp:22`, `src/algorithms/syntax/grammar.hpp:64` |
| `constinit` | 180/50 | 0 | 6/4 | 0 | 16/13 | 0 | `src/state/state.cpp:99`, `src/state/stx_minmallocpp/heap.cpp:50-62`, `src/hosted/exceptions/core.cpp:31` |
| `if constexpr` | 104/33 | 0 | 14/7 | 34/6 | 89/13 | 96/8 | `include/stxlib/gate.hpp:187`, `include/stxlib/unique_callback.hpp:226`, `stx_png/src/decoder.cpp:193` |
| `inline constexpr` variables (incl. callable-constant objects such as `read_file_t read_file{}`) | 1,555/194 | 1/1 | 114/47 | 59/19 | 30/8 | 5/1 | `include/stxlib/ascii.hpp:26`, `include/stxlib/files.hpp:284`, `include/stxlib/clocks.hpp:253` |
| `is_constant_evaluated` | 1/1 | 0 | 0 | 0 | 0 | 0 | `include/stxlib/text_view.hpp:95` (`__builtin_is_constant_evaluated`) |
| lambdas | **0** | 0 | 40/12 | 2/2 (fuzz) | **0** | 13/4 | tests only: `tests/stream_lock_tests.cpp:50`, `fuzz/audio_resampler_stream_fuzz.cpp:120`, `stx_json/fuzz/json_read_fuzz.cpp:172` |
| coroutines | 0 (1 false hit, languages.cpp) | 0 | 0 | 0 | 0 | 0 | — |
| modules (`import`/`module`) | 0 | 0 | 0 | 0 | 0 | 0 | — |
| structured bindings | 0 | 0 | 0 | 0 | 0 | 0 | — |
| `auto` (as a type) | 0 code (3 hits: languages.cpp) | 0 | 17/10 | 8/2 | 0 | 2/1 | `tests/files_tests.cpp:443`; xL hits are comments in `stx_svg/src/reader.cpp:2331` |
| `decltype(` | 15/12 | 0 | 7/2 | 0 | 24/5 | 8/8 | `include/stxlib/gate.hpp:112`, `src/hosted/windows/libc/files.cpp:193` (foreign entry type), `stx_skia/skia/include/core/SkSpan.h:64` |
| designated initializers | 479/121 | 0 | 240/41 | 6/5 | 6/5 | 47/13 | `include/stxlib/buffer.hpp:56`, `src/state/stx_minmallocpp/heap.cpp:56` (in `constinit`), `stx_png/src/decoder.cpp:922` |
| `<=>` / defaulted `==` | 0 | 0 | 1/1 | 0 | 0 | 0 | `tests/markdown_tests.cpp:444` |
| `char8_t` | 2/2 | 0 | 1/1 | 0 | 0 | 0 | `include/stxlib/numeric_text.hpp:218` |
| `throw` | 19/7 (7 false, languages.cpp) | 0 | 191/39 | 13/5 | 2/2 | 42/13 | `src/hosted/windows/msvc_runtime/cxx_hooks.cpp`, `src/hosted/windows_msvc_startup/new_delete.cpp`, `stx_vorbis/src/c_adapter.cpp:122` |
| `try {` | 32/9 | 0 | 202/34 | 21/11 | 0 | 36/14 | `include/stxlib/gate.hpp:261`, `src/core/exception_shadow.cpp`, `stx_json/src/writer.cpp:122` |
| `catch (` | 42/9 | 0 | 237/34 | 28/11 | 0 | 36/14 | `include/stxlib/gate.hpp:266`, `src/hosted/exceptions/copied_microsoft.cpp:28`, `stx_vorbis/src/c_adapter.cpp:297` |
| `noexcept` | 13,937/735 | 0 | 2,016/156 | 1,827/106 | 30/9 | 73/23 | `include/stxlib/crc32c.hpp:34`, `include/stxlib/ascii.hpp:24`, `stx_png/include/stx_png/decoder.hpp:64` |
| `typeid` | 0 | 0 | 6/1 | 0 | 0 | 0 | `tests/msvc_runtime/cases/rtti.cpp:74` |
| `dynamic_cast` | 1/1 (+ runtime impl) | 0 | 17/2 | 0 | 0 | 1/1 | `include/stxlib/shared.hpp:337` (cast functor in a public header); `src/hosted/windows/msvc_runtime/rtti.cpp` implements `__RTDynamicCast` |
| `virtual` | 89/10 | 2,443/2 (COM vtables) | 68/19 | 7/2 | 318/39 | 28/11 | `src/audio/backend.hpp`, `src/hosted/windows/audio_wasapi_windows.cpp` (38, COM), `runtime/supervisor/control/control_server.h:156`, `stx_svg/include/stx_svg/reader.hpp:179` |
| `override`/`final` | 1,847/393 | 1/1 | 843/208 | 438/72 | 630/102 | 302/66 | `include/stxlib/ascii.hpp:23` (`struct ... final`), `stx_map/src/index.cpp:20`, `stx_skia/skia/include/core/SkBitmap.h:62` |
| virtual base classes | 0 | 0 | 12/6 | 0 | 0 | 4/2 | `tests/msvc_runtime/cases/objects.cpp:39` (runtime conformance), `tools/stxc_passes/fixtures/conversions/virtual_base.fail.cpp:13` |
| multiple inheritance (two listed bases) | 0 | 0 | 1/1 | 0 | 0 | 1/1 | `tools/stxc_passes/rewrite/stxc_rewrite.cpp:558` (LibTooling tool) |
| `thread_local` | 42/20 | 0 | 14/7 | 0 | 0 | 0 | `src/state/state.cpp:99`, `src/state/stx_minmallocpp/heap.cpp:52`, `src/hosted/windows/libc/errors.cpp:26` |
| `__thread` | 0 | 0 | 0 | 0 | 0 | 0 | — |
| `std::atomic` / `std::atomic_ref` | 238/47 | 0 | 188/30 | 8/2 | 22/19 | 21/7 | `src/algorithms/crc32c.cpp:148`, `src/core/stop_token.cpp:57`, `stx_fontpack/src/loader.cpp:225` |
| `__atomic_*` builtins | 235/29 | 0 | 13/1 | 0 | 0 | 0 | `include/stxlib/atomic_word.hpp:112`, `src/core/channels.cpp:51`, `src/hosted/linux/io_epoll.cpp:204` |
| `__c11_atomic_*`, `__sync_*` | 0 | 0 | 0 | 0 | 0 | 0 | — |
| `memory_order_*` | 669/59 | 0 | 340/30 | 7/2 | 52/15 | 12/4 | `src/algorithms/crc32c.cpp:151`, `src/core/exception_shadow.cpp:223`, `stx_skia/skia/include/core/SkRefCnt.h:43` |
| `alignas` | 62/43 | 0 | 24/15 | 11/4 | 17/13 | 27/13 | `include/stxlib/atomic_word.hpp:176`, `include/stxlib/xml.hpp:826`, `src/hosted/trace/engine.hpp` (`alignas(64)`) |
| `reinterpret_cast` | 463/105 | 1/1 | 134/52 | 42/17 | 279/49 | 108/40 | `include/stxlib/casts.hpp:110`, `src/core/managed_arena.cpp:42`, `stx_svg/src/drawing.cpp:123` |
| `std::bit_cast` / `__builtin_bit_cast` | 101/22 | 0 | 147/19 | 2/1 | 154/7 | 10/4 | `src/algorithms/math/pow.cpp:93`, `src/algorithms/fft/checked_lanes.hpp:87`, `stx_skia/skia/src/core/SkBlitter_ARGB32.cpp:1887` |
| placement `new (` | 87/45 | 0 | 12/10 | 13/5 | 42/18 | 5/3 | `include/stxlib/detail/construct.hpp:28` (own tag-typed placement form), `src/algorithms/frozen_map.cpp:156`, `stx_json/src/reader.cpp:91` |
| `std::launder` / `__builtin_launder` | 20/8 | 0 | 3/2 | 0 | 0 | 1/1 | `src/algorithms/stx_btree/detail/node.hpp:136`, `runtime/supervisor/config/service_registry.cpp:193` |
| `offsetof` | 37/10 | 0 (2,268 `__builtin_offsetof` in `.mm` checks) | 0 | 2/1 | 4/3 | 0 | `src/algorithms/fft/complex_reals.hpp:45`, `src/hosted/windows/file_windows.cpp:552`, `stx_svg/include/stx_svg/drawing.hpp:360` |
| `union` | 15/9 | 505/6 | 0 | 1/1 | 10/7 | 1/1 | `include/stxlib/optional.hpp`, `include/stxlib/result.hpp`, `src/state/state.hpp:198` |
| bit-fields | 0 | 115/3 | 0 | 0 | 6/1 | 0 | `src/hosted/windows/api/include/stxwin_types.h:12908`, `src/hosted/macos/api/include/stxmac/system.h:1417`, `stx_skia/skia/include/core/SkPaint.h:646` |
| `restrict` / `__restrict` | 132/6 | 0 | 0 | 25/10 | 6/5 | 3/2 | `src/algorithms/conv/canon.inc:32`, `src/hosted/exceptions/types_itanium.cpp:48`, `stx_vorbis/src/restrict.hpp:31` |
| `goto` | 0 code (5 hits: languages.cpp) | 0 | 2/1 | 0 | 0 | 0 | `tests/msvc_runtime/cases/states.cpp` |
| `setjmp`/`longjmp` | 14/3 | 6/3 | 12/3 | 0 | 0 | 6/2 | `src/hosted/posix/managed_thread_posix.cpp:54`, `src/hosted/windows/crt/include/setjmp.h`, `src/hosted/windows/msvc_runtime/jump.cpp` |
| `va_start`/`va_arg` / `__builtin_va_*` | 187/6 | 1/1 | 4/1 | 0 | 18/4 | 0 | `src/hosted/windows/crt/include/stdio.h:88`, `src/hosted/windows/libc/process.cpp`, `stx_skia/skia/src/core/SkDebug.cpp:25` |
| `extern "C"` | 102/78 | 104/103 | 167/34 | 14/10 | 6/6 | 5/5 | `src/hosted/exceptions/core.cpp:455`, `include/stxlib/detail/poison.hpp:46`, `src/hosted/trace/module.cpp` |
| `std::source_location` | 0 | 0 | 8/4 | 0 | 0 | 2/1 | `proofs/b1/rows/10-append-signed/treatment.cpp:23` |
| `_Float16`/`__fp16`/`__bf16`/`_BitInt` | 0 | 0 | 0 | 0 | 0 | 0 | — (half floats convert in software or through `vcvt_f16_f32` and `_mm256_cvtph_ps`) |

## A.4 C++ features in detail

**Templates.**
- Class and function templates are used freely in public headers: 276 `template <` in `include/`.
- Partial and explicit specialization is used.
- Variadic packs and folds: `callback.hpp:25`, `threads.hpp:506`, `detail/construct.hpp:48`.
- Templates take reference-to-array non-type deduction (`const char (&)[Count]`) throughout: `text_view.hpp:81`, `error.hpp:111`, `path.hpp:112`, `early_exit.hpp:22`.
- No template template parameters. No class-type non-type template parameters were found (Inference: none that the regexes would catch).
- Callable-constant objects are pervasive. Each is `struct read_file_t final { ... operator()(...) }` plus `inline constexpr read_file_t read_file{}` (`files.hpp:284`, `random.hpp:146`, `hash.hpp:56-59`). Name lookup, overload resolution on `operator()`, and constant initialization of these must be ordinary and cheap.

**Concepts and requires.**
- Concepts are rare in library code: three definitions (`numeric_text.hpp:242`, `random.hpp:118`, `unique_callback.hpp:145-162`).
- Constrained special members are used (P0848, conditionally trivial special members): `optional.hpp:126` `requires(copies)`, `:153` `requires(trivial)` and `:156` `requires(copies && !trivial)`. This is the one C++20 feature with deep semantic reach. Triviality of the class, and so its ABI, depends on which constrained destructor or copy constructor is eligible.
- stx tests use concepts and `requires` heavily (109 and 110 matches), mostly to test that misuse does not compile.

**constexpr and consteval depth.**
- `constexpr` is everywhere (4,062 in L). `docs/modules/algorithms.md:47` says of rounding: "Everything is `constexpr`".
- `consteval` builds real compile-time data structures. `src/algorithms/syntax/grammar.hpp:64` `make_word_index` hashes the keyword strings (FNV-1a) into power-of-two open-addressed tables. It loops over string-literal bytes held in `View`s, with nested `while` loops. A table that is too small fails by calling an undefined non-constexpr function (`word_index_too_small()`, grammar.hpp:55). That is the "a smaller one does not compile" mechanism (`languages.cpp:5-7`).
- `src/core/zones.cpp:94` `consteval bool tables_agree()` checks generated tables against each other at compile time.
- `consteval` literal constructors validate UTF-8 at compile time: `text_view.hpp:8`, ":81 consteval TextView(const char (&literal)[Count])".
- No `-fconstexpr-steps`/`-fconstexpr-depth` flag is set anywhere (searched). The front end's default evaluation limits must cover these tables. The syntax tables are the heaviest; the zone tables are next.
- Generated tables (math, case folding, Unicode, hinter, textlayout) are committed `.inc` files (65,261 lines). The generator executables are opt-in (`STXLIB_BUILD_TOOLS`, `CMakeLists.txt:1703-1720`). The build does not run host programs to make sources.

**Lambdas, coroutines, modules.**
- No lambdas in any library code of either tree, Skia's upstream included. stx_skia's `house_style_allowance.txt` is empty: the conversion is complete.
- No coroutines and no modules anywhere.

**Exceptions.**
- STXlib's own targets are all `-fno-exceptions` (`CMakeLists.txt:755`, `:1131`, `:1528`, `:1580`, `:1606`, `:1685`).
- Exceptions appear only in these places:
  - gate templates instantiated in consumer translation units (`include/stxlib/gate.hpp:261-266`);
  - the exception recorder (`src/core/exception_shadow.cpp`);
  - the own exception runtime (`src/hosted/exceptions/guarded.cpp`, `copied_microsoft.cpp`);
  - the MSVC runtime's `new_delete.cpp` and `cxx_hooks.cpp`.
- Consumers may be built with exceptions (`STXLIB_EXCEPTIONS` ON by default, `CMakeLists.txt:378-394`). Mixed-mode programs are normal: frames without landing pads lie between frames with them, and an unwind through a `-fno-exceptions` frame runs no destructors (AGENTS.md, "Early exits").
- stx's first-party packages use exceptions internally (stx_rtf2md, stx_svg, stx_vorbis, stx_json: 21 `try` in 11 files).
- stx_skia is built `-fno-exceptions -fno-rtti` (`stx_skia/CMakeLists.txt:149`).
- Functions on the allocation path carry `STXLIB_NO_UNWIND` (an annotate attribute) and `noexcept`.
- `-fasynchronous-unwind-tables` goes on `stxlib_state` when the own runtime is used, and `-funwind-tables` on Apple (`CMakeLists.txt:757-768`).

**RTTI.**
- Library code uses one `dynamic_cast`, in a public cast functor (`shared.hpp:337`), so consumers need RTTI there.
- `typeid` appears only in the runtime's conformance tests.
- On Windows, STXlib itself implements `__RTtypeid`, `__RTDynamicCast` and `__RTCastToVoid` (`src/hosted/windows/msvc_runtime/rtti.cpp`). The Itanium `type_info` matching is in `src/hosted/exceptions/types_itanium.cpp`.

**Virtual and multiple inheritance.**
- Virtual dispatch sits at runtime-variation boundaries: audio backends, COM interfaces (WASAPI, UIA in the API headers: 2,443 `virtual` in the generated COM declarations), and the appliance runtime's servers (`runtime/supervisor/...`).
- Library code has no virtual bases and no multiple inheritance.
- stx_skia's upstream has single-inheritance `SkRefCnt` hierarchies (318 `virtual`).
- The COM headers need MSVC vtable layout and `__declspec(novtable)` (521) and `__declspec(uuid(...))`.

**thread_local.**
- There are 20 library files. Every TLS object is `constinit` and trivially destructible, which AGENTS.md requires and `static_assert`s enforce (`state.cpp:94`, `fft/checked_lanes.hpp:64` via `__is_trivially_destructible`).
- So no TLS dynamic initializer or TLS destructor registration (`__cxa_thread_atexit`, `__tlv_atexit`) is needed for STXlib's own TLS. The own runtimes mention those names; libc++ may still need them.
- Cross-module TLS: `src/state/state.cpp:117` exports `__attribute__((visibility("default"))) constinit thread_local stxlib::managed_poll::Words stxlib_managed_poll_words` from the shared `stxlib_state` on non-Windows hosts. This needs the general-dynamic (ELF) and TLV (Mach-O) access models. On Windows no `thread_local` is exported from a DLL (comment at `state.cpp:105-111`).
- Windows implicit TLS is supplied by STXlib's own startup code: `_tls_used`, `__tls_guard`, and the `.CRT$XLY` callbacks (`src/hosted/windows_msvc_startup/tls.cpp:60-177`, `src/hosted/windows/thread_exit_windows.cpp:104-113`).
- No `tls_model` attribute is used anywhere.

**Atomics and memory orders.**
- Orders used in L: `relaxed` 335, `acquire` 116, `release` 103, `seq_cst` 79, `acq_rel` 43. The builtin forms are `__ATOMIC_RELAXED` 76, `ACQUIRE` 56, `SEQ_CST` 50, `ACQ_REL` 33, `RELEASE` 29.
- No `consume`.
- Operations: `fetch_add/sub/or/and`, `compare_exchange_strong` (30) and `_weak` (6), `exchange`, C++20 `wait`/`notify_one`/`notify_all` (19/4/43), one `__atomic_thread_fence` and one `__atomic_signal_fence`.
- Atomic types: `std::atomic<u32/u64/bool/i64/uptr/u8/i32/void*/DWORD>`, and `std::atomic_ref<u64/u32/u8/u16/Value>`.
- Public headers avoid `<atomic>`. `atomic_word.hpp` uses the GCC/Clang `__atomic_*_n` builtins directly. The trace engine also uses the builtins, because "the C++ library's header needs vector registers" (`src/hosted/trace/engine.hpp`).
- AArch64 16-byte CAS exists only as the outline-atomics helper `__aarch64_cas16_*`.
- Model checks: the GenMC harnesses (`proofs/genmc/*.c`: batch queue, context wake, io cancel, io lanes, managed thread, pool wake, and minmalloc growth and ownership) are C11 `_Atomic` models of the C++ algorithms. ESBMC harnesses are in `proofs/esbmc/`, and `esbmc_atomic_ref.hpp` models `atomic_ref`.

**Static initialization.**
- `constinit` is the norm (180 uses).
- Namespace-scope objects with dynamic initialization still exist and must work. For example, `src/hosted/trace/module.cpp`: `const ModuleWord module_word{}` has a constructor that registers the module and a destructor that runs at unload.
- On ELF and Mach-O this needs `.init_array` and `__mod_init_func` emission plus `__cxa_atexit`/`__dso_handle` registration.
- On Windows it needs `.CRT$XCU` entries. STXlib's startup provides the sentinels `.CRT$XCA/XCZ` and `.CRT$XIA/XIZ` (`src/hosted/windows_msvc_startup/sections.cpp`).
- Thread-safe local statics on the MSVC ABI use `_Init_thread_header` and `_Init_thread_epoch`, supplied by `src/hosted/windows_msvc_startup/thread_safe_statics.cpp:60`.
- `tools/check_globals.py` gates every mutable global into one of five kinds: atomic, sync, thread, guarded, or before-threads constinit. Its allowance list has 135 lines (`tools/globals_allowance.txt`).

## A.5 Every attribute spelling

**Standard and namespaced `[[...]]` in library code (L).**
- `nodiscard` 5,242
- `noreturn` 73
- `maybe_unused` 20
- `gnu::noinline` 9
- `clang::trivial_abi` 6 (ABI-affecting: `unique.hpp:28`, `shared.hpp:171`, `:348`)
- `no_unique_address` 5
- `clang::annotate` 5 (`"early_exit.<name>"`, `"stx.untraced"`, `"stx.kernel"`, `"stxlib.managed.boundary"`)
- `gnu::always_inline` 4
- `gsl::Pointer` 2
- `gnu::cold` 2
- `gnu::returns_nonnull` 1
- `clang::lifetimebound` 1 (macro `STXLIB_LIFETIMEBOUND`, `types.hpp:18`)
- the thread-safety set: `clang::capability`, `clang::scoped_lockable`, `clang::acquire_capability`, `clang::release_capability`, `clang::try_acquire_capability`, `clang::no_thread_safety_analysis` (`thread_safety.hpp:43-65`)
- **`clang::stx_untraced` and `clang::stx_kernel`**: attributes of the owner's patched Clang (`tracing_marks.hpp:20-22`), with `clang::annotate` as the fallback.

Tests add `clang::musttail` (5), and `exception` (4) as a test identifier. stx first-party adds `fallthrough`. stx_skia upstream adds `fallthrough`, `clang::reinitializes`, `likely`, `unlikely`, `deprecated`, `clang::no_sanitize`, `clang::musttail` (macro defined, never used), `assume`, `clang::trivial_abi` and `clang::lifetimebound`.

**GNU `__attribute__((...))` in L.**
- `used` (21)
- `visibility("hidden")` (9) and `visibility("default")` (5)
- `no_stack_protector` (7)
- `target("avx2")`, `target("sse4.2")`, `target("crc")`
- `always_inline`, `noinline`, `cold`, `noreturn`
- `vector_size(16)` (3)
- `__format__(__printf__, n, m)` and `__format__(__scanf__, n, m)` in the own CRT headers (15 forms)
- `section("...")` with `retain` (`src/state/state.cpp:205-210`, `windows_msvc_startup/sections.cpp`, MinGW `.CRT$XLY` in `minmallocpp_os_windows.cpp:198-200`)
- `no_sanitize("unsigned-integer-overflow", "unsigned-shift-base", "implicit-integer-truncation")` (`src/core/checked.hpp:10-12`)
- the GNU thread-safety spellings: `guarded_by`, `pt_guarded_by`, `requires_capability`, `acquire_capability`, `release_capability`, `try_acquire_capability`, `locks_excluded`, `lock_returned`, `assert_capability`, `no_thread_safety_analysis`

The A (generated API header) set:
- Objective-C ARC and retain-count attributes: `ns_returns_retained` 68, `ns_consumes_self` 60, `objc_returns_inner_pointer`, `objc_root_class`, `objc_precise_lifetime`, `objc_boxable`;
- `nothrow` 36, `noreturn` 9, `weak_import` 4 (`os_sync_wait_on_address`, `stxmac/system.h:3810-3814`).

stx first-party has only `target("avx2")` (stx_vorbis synthesis).

stx_skia upstream:
- `always_inline`, `vector_size(N*sizeof(T))`;
- **`ext_vector_type(N)` on a template alias with dependent N** (`SkVx.h:264`, `SkRasterPipeline_opts.h:45`);
- `weak`, `visibility("default")`, `aligned(1)` (unaligned typedefs, 36 hits in `SkRasterPipeline_opts.h`);
- the multi-feature `target("sse2,ssse3,sse4.1,sse4.2,avx,avx2,bmi,bmi2,f16c,fma")` strings and `target("lasx")`;
- `sysv_abi`, `pcs("aapcs-vfp")`, `no_sanitize`, `assume`.

**`__declspec(...)`.**
- L: `dllexport` and `dllimport` (`src/state/api.hpp:9-11`), `allocate(".stxshdw")` (`state.cpp:198`), `noreturn`, `align(16)`.
- A: `dllimport` 5,427, `selectany` 3,034, `novtable` 521, `align(16)`/`align(8)`, and `uuid("...")` on hundreds of COM interfaces. `__uuidof` is used once (`stxwin_supplement.h:262`).
- stx_skia: `dllexport`/`dllimport`.

**Calling conventions.**
- `__stdcall`/`WINAPI`: 7,931 in A and 70 in L.
- `__cdecl`: 1,674 in L (own CRT headers) and 499 in A.
- `__vectorcall`: stx_skia. Under `_MSC_VER` the raster pipeline's stage ABI is `__vectorcall` (`SkRasterPipeline_opts.h:1805-1809`), on the MSVC target as well. **Inference:** clang with an `*-windows-msvc` triple defines `_MSC_VER`, so GUI.Forms' Windows builds compile Skia stages as `__vectorcall`.
- `sysv_abi`: Skia on MinGW-style Windows. `pcs("aapcs-vfp")`: arm32 only, never built.
- `__fastcall` is absent.

## A.6 Every compiler builtin and type-trait intrinsic

**Builtins in L (complete list; counts in parentheses).**
- `__builtin_va_list` (64), `_va_start` (25), `_va_end` (25)
- `__builtin_memcpy` (43), `_memcmp` (10), `_memmove` (6), `_memset` (5), `_strcmp` (7), `_strlen` (2), `_strstr` (1)
- `__builtin_isnan` (11), `_isinf` (7), `_isfinite` (6), `_isnormal` (4), `_isunordered`, `_islessgreater`, `_islessequal`, `_isless`, `_isgreaterequal`, `_isgreater` (2 each), `_signbit`, `_fpclassify`
- `__builtin_offsetof` (8)
- `__builtin_mul_overflow` (6), `_add_overflow` (5), `_sub_overflow` (1)
- `__builtin_bit_cast` (6), `_launder` (3), `_addressof` (2), `_is_constant_evaluated` (1)
- `__builtin_convertvector` (4), `_shufflevector` (3)
- `__builtin_trap` (3), `_prefetch` (3)
- `__builtin_fma` (3), `_fmaf`
- `__builtin_frame_address` (2), `_alloca` (2), `_alloca_with_align` (1)
- `__builtin_ctzll` (2), `_clzll` (2), `_clz`, `_popcountll`
- `__builtin_nan`, `_nanf`, `_inff`, `_huge_val`, `_huge_valf`, `_huge_vall`
- target-specific: `__builtin_ia32_pause`, `_ia32_crc32qi`, `_ia32_crc32di`, `__builtin_arm_yield`, `_arm_crc32cb`, `_arm_crc32cd`

**Additional in A.** `__builtin_arm_dmb`, `__builtin___CFStringMakeConstantString`, `__builtin_inf`.

**Additional in T.**
- `__builtin_setjmp`/`__builtin_longjmp`
- `__builtin_operator_delete`
- `__builtin_is_cpp_trivially_relocatable`
- `__builtin_popcount`, `__builtin_va_arg`

**stx_skia upstream.** `__builtin_convertvector` (9), `_trap`, `_prefetch`, `_expect`, `_unreachable`, `_shufflevector`, `_inff`, `_bswap32`, `_bit_cast`, `_assume`.

**MSVC intrinsics in L.** `__fastfail` (12). STXlib's Windows API headers "declare every MSVC intrinsic" (stx.lock comment, d4e3b31).

**Type-trait intrinsics in L.** These replace `<type_traits>` in the std-free public headers.
- `__is_nothrow_constructible` (18), `__is_same` (11), `__is_function` (8), `__is_trivially_copyable` (6), `__is_nothrow_assignable` (6), `__remove_cv` (3), `__is_trivially_destructible` (3), `__is_const` (3), `__is_volatile` (2), `__is_convertible` (2)
- `__underlying_type`, `__is_standard_layout`, `__is_reference`, `__is_enum`, `__is_constructible`, `__is_base_of`
- T adds `__is_trivially_relocatable` (6) and `__is_assignable`.

**Feature queries used as functions.** `__has_cpp_attribute`, `__has_attribute`, `__has_feature` (`address_sanitizer`, `memory_sanitizer`, `thread_sanitizer`, `objc_arc`), `__has_include` (L: `local_time_windows.cpp:47`; stx tests: 69), `__has_builtin` (tests only), and **`__is_target_vendor(stx)`** (`src/hosted/exceptions/selection.hpp:17-18`), which tests a custom vendor triple.

**Predefined type macros, as types.** `__UINT64_TYPE__` 1,301, `__INT64_TYPE__` 885, `__UINTPTR_TYPE__` 41, `__SIZE_TYPE__` 16, `__INTPTR_TYPE__`, `__CHAR_BIT__`, `__SIZEOF_LONG__`, `__SIZEOF_INT128__`. `include/stxlib/types.hpp:51-58` defines `usize = __SIZE_TYPE__` and `uptr = __UINTPTR_TYPE__`.

## A.7 Every `#pragma`

| Pragma | Where | Count (L/A/T/xL/xS/xT) | Citation |
|---|---|---|---|
| `once` | all | 282/108/67/61/3/15 | everywhere |
| `comment(linker, "/INCLUDE:..." \| "/alternatename:...")` | Windows TLS, startup and debugger anchor | 12 L, 2 T | `src/state/state.cpp:200-202`, `src/hosted/windows_msvc_startup/entry_dll.cpp:24-25`, `src/hosted/windows/minmallocpp_os_windows.cpp:208-212` |
| `const_seg(".CRT$XLY")` / `const_seg()` | Windows TLS callbacks | 4 L, 2 T | `src/hosted/windows/thread_exit_windows.cpp:110-113`, `minmallocpp_os_windows.cpp:215-218` |
| `section(".stxshdw", read, write)` | debugger anchor | 1 | `src/state/state.cpp:197` |
| `STDC FP_CONTRACT OFF` | floating-point discipline | 2 | `src/core/float_discipline.hpp:22`, `src/algorithms/math/kernel_support.hpp:10` |
| `clang attribute push(__attribute__((target("avx2,fma"\|"fma"\|"avx2"))), apply_to = function)` / `pop` | per-function ISA tiers, directly and via `_Pragma` in macros | 2 direct + 10 `_Pragma` (5 L files) | `src/audio/resampler_kernels_avx2.cpp:18`, `src/algorithms/math/variant.hpp:38`, `src/algorithms/fft/variant.inc:53` |
| `CPROVER check push/disable "unsigned-overflow"/pop` | CBMC proof hooks in production headers | 3 | `src/audio/resampler_control.h:73-78` |
| `pack(push, n)` / `pack(pop)` | Windows API headers | 423/423 A | `src/hosted/windows/api/include/*.h` |
| `clang diagnostic push/ignored/pop` | tests | 3 T | — |
| `function(memset)` | test | 1 T | — |
| `clang loop ...` | stx tests | 2 xT | — |
| `GCC target`, `GCC push_options`/`pop_options`, `GCC diagnostic`, `warning(push/disable/pop)` (MSVC), `_Pragma("unroll")`, `_Pragma("GCC diagnostic ...")` | stx_skia upstream | 3/3/3/2-4 xS | `stx_skia/skia/src/opts/SkRasterPipeline_opts.h:33`, `stx_skia/skia/include/private/SkMacros.h:44` |

## A.8 Predefined and feature-test macros tested in conditionals

- **L, in `#if`/`#ifdef`/`#elif`, by count:**
  - `__APPLE__` 52, `_M_ARM64` 49, `__x86_64__` 45, `__aarch64__` 45, `_WIN32` 37, `__clang__` 31, `__EMSCRIPTEN__` 29, `__linux__` 28, `_M_X64` 26, `__FreeBSD__` 25, `_MSC_VER` 17, `__GNUC__` 16
  - `_CRT_DECLARE_NONSTDC_NAMES` 13, `__HAIKU__` 12, `__cplusplus` 11, `__cpp_exceptions` 10, `__wasm_simd128__` 9, `__GLIBC__` 8, `__cpp_lib_start_lifetime_as` 5, `__MINGW32__` 4, `_GNU_SOURCE` 4, `_WIN64` 3
  - `__arm64e__`, `__SSE2__`, `__SIZEOF_LONG__`, `__GLIBCXX__`, `__ELF__`, `__CPROVER__`, `__CPROVER`, `__ARM_NEON`, `__ARM_FEATURE_CRC32`, `_WIN32_WINNT` (2 each)
  - one each: `__wasm__`, `__wasm32__`, `__STRICT_ANSI__`, `__SSE4_2__`, `__SIZEOF_INT128__`, `__SANITIZE_ADDRESS__`, `__OpenBSD__`, `__NetBSD__`, `__GLIBC_MINOR__`, `__FMA__`, `__FAST_MATH__` (refused: `src/core/float_discipline.hpp`), `__ENVIRONMENT_MAC_OS_X_VERSION_MIN_REQUIRED__`, `__AVX__`, `__ARM_FEATURE_FMA`, `__ARM_FEATURE_BTI_DEFAULT`, `__ARM_FEATURE_ATOMICS`, `__ANDROID__`, `_LIBCPP_VERSION`, `_DEFAULT_SOURCE`, `_BSD_SOURCE`
- **A:** `__OBJC__` 682 (the macOS headers carry both ARC and C declarations), `__cplusplus` 366, the architecture macros, and the full `_WIN32_WINNT_*` and `_WIN32_IE_*` version ladders.
- **T adds:** `__cpp_lib_to_chars`, `__unix__`, `__SANITIZE_THREAD__`, `__BYTE_ORDER__`, `__ORDER_LITTLE_ENDIAN__`, `__cpp_sized_deallocation`, `_LIBCPP_HARDENING_MODE(_NONE)`.
- **xS adds:**
  - Skia's own `SK_CPU_*` ladder, derived from `__SSE*__`, `__AVX*__`, `__AVX512F/DQ/CD__`, `_M_IX86_FP`, `__loongarch*`, `__ARM_NEON`, `__BYTE_ORDER__`, `TARGET_OS_IPHONE`;
  - dead targets: `__sparc__`, `__powerpc*__`, `__arm__`, `__i386`, `__SYMBIAN32__`.
- **Required semantic guarantee.** Line 16 of `include/stxlib/types.hpp` and its static asserts fix `char` at 8 bits, LP64/LLP64 widths and `sizeof(usize) == sizeof(void*)`. 32-bit is admitted only for wasm32.

## A.9 Compiler-specific keywords and extensions

| Extension | Present? | Where |
|---|---|---|
| `__int128` / `unsigned __int128` | yes: 6/4 L, 28/10 T | `src/algorithms/json/number.cpp:125` (with `__extension__`), `src/algorithms/stx_btree/search_weights.hpp`, `src/audio/resampler.hpp`; `src/hosted/windows/builtins/int128_division.c` *defines* `__divti3`/`__modti3`/`__udivti3`/`__umodti3` for the Windows own runtime. Skia upstream: `SkSafeMath.h:176`, `SkChecksum.cpp:18` |
| statement expressions `({ ... })` | **no** in library code (all hits are brace-init arguments, or Emscripten's `EM_ASM` JavaScript in `src/hosted/emscripten/audio_web_emscripten.cpp:149`) | — |
| computed goto / labels as values | no | — |
| asm labels (`decl __asm__("name")`) | A only: 19 in `src/hosted/macos/api/include/stxmac/system.h` (e.g. `:3072` `dispatch_once_f ... __asm__("__ZL16_dispatch_once_fPlPvPFvS0_E")`) | macOS headers |
| local register variables | yes | `src/hosted/exceptions/signed_return.hpp:14` `register u64 link __asm__("x30") = address;` then `__asm__("hint #7" : "+r"(link))` (pointer-authentication strip) |
| naked functions | no (assembly is in `.S` files or module-level `__asm__`) | — |
| module-level `__asm__(...)` with sections, macros and symbol definitions | yes | `src/hosted/elf/outline_atomics_aarch64.cpp:68-220` (`.pushsection`, `.macro`/`.endm`, generated `__aarch64_cas*` helpers); `src/hosted/windows_msvc_startup/load_config.cpp:53` (`.00cfg`, `_load_config_used`, CFG guard pointers); `tls.cpp:75`; `chkstk.cpp:34,56`; `msvc_runtime/module_static.cpp:21` (`.rdata`); `entry_main.cpp:14` |
| section placement | yes | `__attribute__((used, retain, section(".stxshdw")))` and Mach-O `"__DATA,.stxshdw"` (`state.cpp:205-210`); `.CRT$XIA/XIZ/XCA/XCZ`, `.stxmod` (`windows_msvc_startup/sections.cpp`); `.CRT$XLY` (const_seg and attribute); managed-profile text sections ELF `stxlib_managed_text`, Mach-O `__TEXT,__stxmanaged`, COFF `.text$stxmanaged_m`, which the LLVM plugin assigns (`tools/managed_safepoints/README.md`) |
| visibility | yes | `STXLIB_STATE_API` (`src/state/api.hpp:9-23`), `STXLIB_EXCEPTION_API` (`src/hosted/exceptions/runtime.hpp:32-34`), hidden `stx_trace_word` (`src/hosted/trace/module.cpp`); stx_skia `-fvisibility=hidden -fvisibility-inlines-hidden` |
| weak symbols | `weak_import` (Mach-O) only, in A; `/alternatename` (COFF) in L; `weak` in stx_skia's `SkThreadAnnotations.h` | `stxmac/system.h:3810`; `windows_msvc_startup/entry_dll.cpp:25` |
| ifunc | no | Dispatch is a write-once memo plus a function table (`src/algorithms/math/dispatch.cpp`) |
| `constructor`/`destructor` attributes, `init_priority` | no | Dynamic initialization is ordinary C++ (A.4) |
| TLS models | no `tls_model` | A.4 |
| `__declspec(allocate)`, `#pragma section`, `#pragma comment(linker)` | yes | A.7 |
| MS SEH `__try/__except/__finally/__leave` | *implemented* (`__C_specific_handler`, `structured_handler.cpp`); only the runtime's conformance tests use the keywords (22/2 T) | `src/hosted/windows/msvc_runtime/README.md` |
| Objective-C / ObjC++ syntax (`@class`, `@protocol`, `__strong`, `__bridge`, blocks `^`) | only under `#if defined(__OBJC__)` in A, and in 3 `.mm` files; never in STXlib production code | `stxmac/frameworks.h:21-40`, `:426` |
| Clang vector extensions | `vector_size(16)` 3 L (`src/algorithms/random.cpp:82`, `stx_btree/detail/vector_count.hpp:57`, `sequence_tree.hpp:297`); stx_skia's skvx is built on `ext_vector_type(N)` with element-wise operators, `__builtin_convertvector` and `__builtin_shufflevector` | `stx_skia/skia/src/core/SkVx.h:264` |
| `#include_next`, `__COUNTER__`, `#import` | `__COUNTER__` 1 xS (`SkMacros.h:29`); `#import` 1 xS (ObjC only) and 1 T | — |
| `_Pragma` | yes (A.7) | — |
| `typeof`/`__typeof__` | A only (`stxmac/supplement.h:56`); L hits are languages.cpp | — |
| `__extension__` | 3 L | `src/algorithms/json/number.cpp:125` |
| custom vendor triple `<arch>-stx-windows-msvc` | yes | `cmake/windows-msvc-own.cmake:107-118`, `src/hosted/exceptions/selection.hpp:17-21` |

## A.10 Inline and standalone assembly

**Inline asm statements in L (35 in 14 files):**
- x86-64: `xorps/cvtss2sd` with `"=&x"` constraints (`src/algorithms/math/kernel_support.hpp:118-124`) and `xgetbv` (`src/algorithms/simd.cpp:52`);
- AArch64 system registers: `mrs ID_AA64ISAR0_EL1` (`simd.cpp:103`), `ctr_el0` (`src/hosted/freebsd/cache_freebsd.cpp:105`), `cntvct_el0`/`cntfrq_el0` (`src/hosted/trace/engine.hpp:96`, `runtime/common/console_line.h:139-140`);
- timers: `rdtsc` and `lfence; rdtsc` (`engine.hpp:100`, `console_line.h:150`);
- string copies: `rep movsb` and `rep stosb` with `+D/+S/+c` constraints (`src/hosted/windows/msvc_runtime/strings.cpp:70-112`);
- floating-point state: `stmxcsr/ldmxcsr/fnstcw/fldcw/fnstsw/fnclex` and `mrs/msr fpcr/fpsr` (`src/hosted/windows/libc/float_control.cpp:76-201`);
- PAC: `hint #7` (`exceptions/signed_return.hpp:15`).

**Constraint letters needed.** x86: `=a =d c =r =&x x +D +S +c a =m m`, with a `"memory"` clobber. AArch64: `=r r +r`, plus register variables.

**Standalone `.S` (935 lines, 9 files):**

| File | Purpose |
|---|---|
| `src/hosted/exceptions/entries_{x64,arm64}.S` | throw entry and landing-pad jump |
| `src/hosted/trace/entries_{x64,arm64}.S` | entries that the `-fstx-trace` pass branches to; all GPRs preserved |
| `src/hosted/windows/msvc_runtime/{thunks_x64,thunks_arm64,setjmp_x64,setjmp_arm64,funclet_arm64}.S` | MSVC EH funclet thunks and setjmp |

- The files are C-preprocessed (`#if` 35, `#define` 10, `#include` 4).
- Directives used:
  - `.macro/.endm` (16), `.intel_syntax noprefix` (x86-64);
  - ELF: `.type`, `.size`, `.hidden`, `.globl`, `.p2align`, `.text`, `.section`;
  - COFF: `.def/.scl/.type/.endef`;
  - Mach-O: `.private_extern`;
  - CFI: `.cfi_startproc/endproc/def_cfa_offset/offset/restore/def_cfa_register/adjust_cfa_offset`;
  - Windows SEH: `.seh_proc/endproc/endprologue/stackalloc/save_regp/save_regp_x/save_fplr/save_fplr_x/pushreg/handler/startepilogue/endepilogue`.

The integrated assembler must accept all of this, for three object formats.

## A.11 SIMD

**Headers included in library code.** All of these are Clang resource-directory headers.
- L: `emmintrin.h` (7), `arm_neon.h` (6), `immintrin.h` (5), `wasm_simd128.h` (3), `cpuid.h` (2), `intrin.h` (1).
- xL: `immintrin.h`, `arm_neon.h`.
- xS adds `tmmintrin`, `smmintrin`, `pmmintrin`, `xmmintrin`, `avxintrin`, `avx2intrin`, `fmaintrin`, `f16cintrin`, `bmi2intrin`, and the LoongArch `lsxintrin`/`lasxintrin`, which are never built.
- Files including them directly: `src/algorithms/{conv,drape,fft}/variant.inc`, `fft/walk_variant.inc`, `json/scan.hpp`, `src/audio/resampler_kernels_{avx2,v128}.cpp`. Kernels are factored as per-ISA lane structs with static member operations: `src/audio/resampler_lanes_sse2.inc:11-50` and `resampler_lanes_neon.inc:10` define `V` with `load`, `add`, `multiply`, `splat`, .... The kernel bodies are then written once over the lane type.

**Families, distinct intrinsics, widest width.**

| | SSE/SSE2-4.2 `_mm_` | AVX/AVX2/FMA/F16C `_mm256_` | AVX-512 `_mm512_` | NEON | wasm SIMD128 | Widest |
|---|---|---|---|---|---|---|
| STXlib L | 66 | 49 | **0** | 108 | 36 | x86-64 256-bit (AVX2+FMA); AArch64 128-bit; wasm 128-bit |
| stx first-party | 5 | 8 | 0 | 5 | 0 | 256 / 128 |
| stx_skia upstream | 87 | 87 | 48 (in `SkRasterPipeline_opts.h`, ML4 tier) | 124 | 3 | compiled: 256 (ml3 units); the ML4 (AVX-512) blocks are never compiled, because no profile sets `SK_CPU_X64_LEVEL` to ML4 (`stx_skia/cmake/isa.cmake`: baseline, scalar, x86-64-v2, x86-64-v3 only) |

- No SVE and no `arm_sve.h`.
- No AMX.
- Scalar crc instructions: `__builtin_ia32_crc32*` (SSE4.2) and `__builtin_arm_crc32c*`, under `target("sse4.2")` and `target("crc")` with run-time detection (`src/algorithms/crc32c.cpp`).
- The union of intrinsic names is listed in the Appendix: 255 x86 including AVX-512VL names from ML4 code, and 226 NEON.

**Runtime dispatch mechanisms.**
1. One process-wide selection (`include/stxlib/simd.hpp`, `ProcessState::simd_selection`). It is read from cpuid, `xgetbv` (XCR0 bits 1 and 2) and the AArch64 ID registers, and can be overridden by `STX_SIMD_LEVEL`.
2. Per-function ISA through `#pragma clang attribute push(__attribute__((target("avx2,fma"))), apply_to = function)` around a re-included kernel source in its own namespace (`src/algorithms/math/variant.hpp:38-39`; `CMakeLists.txt:1541-1556`: "variant.hpp applies the avx2,fma target to its definitions only, so no command-line -mavx2 reaches shared inline code").
3. Write-once function tables (`src/algorithms/math/dispatch.cpp`).
4. stx_skia: separately compiled `*_ml3.cpp` units with `target(...)` regions in namespace `ml3`, selected in `SkGraphics::Init()` (`stx_skia/docs/ISA_PROFILES.md:41-49`).

**The written SIMD width policy.** Quoted by path.
- `include/stxlib/simd.hpp:11-17` (STXlib, the library rule): "The tiers are BFFT's (bruun_simd_backend.hpp, BRUUN_LEVEL): a scalar reference, one 128-bit tier (SSE2 on x86-64, NEON on arm64, both the architecture's baseline, and wasm's SIMD128 in an Emscripten build compiled with it), and AVX2 with FMA at 256 bits. There is no AVX without AVX2, no SSE4 tier and no AVX-512 tier (owner, 2026-11-01). A library compiles one kernel variant per tier it offers and calls the selected one, so one binary runs at the best tier of each machine."
- `stx/stx_skia/docs/ISA_PROFILES.md:39-42`: "`include/stx_skia/simd.hpp` names three levels, after STXlib's (and BFFT's): `scalar`, `vector128` (SSE2 or NEON, the baseline) and `avx2_fma` (AVX2 and FMA at 256 bits). There is no AVX-only, SSSE3, SSE4 or AVX-512 tier."
- The owner's ruling as recorded: `~/Developer/projects/desks/coordinator/archive/STATE_LOG_2026-11.md:1482` "**OWNER on SIMD: no AVX-512.** Abilities similar to BFFT's SIMD approach …"; `:1708` "AVX2 dispatch for stx_skia APPROVED (hot paths; BFFT-style tiers, no AVX-512)".
- **Not found:** a written rule saying "generic factorization preferred". No sentence in STXlib, stx, notes `main` or the GUI.Forms docs states it. The nearest written forms are the lane-struct factoring above, and `docs/CODE_STYLE_APPENDIX.md`'s rule that every tier reproduces the scalar reference's bits. **Inference:** the owner's "generic factorization" rule is unwritten in these trees.
- Floating-point rule binding every tier: `CMakeLists.txt:309`. `-ffp-contract=off -fno-fast-math -fno-math-errno` is on every target, and a configure-time check refuses any target lacking it or carrying `-ffast-math`, `-Ofast`, `-funsafe-math-optimizations`, `-freciprocal-math`, `-ffinite-math-only`, `-fno-signed-zeros`, `-ffp-contract=fast|on`, `-ffp-model=fast|aggressive`, `-fdenormal-fp-math*`, `-mdaz-ftz` or `-fcx-limited-range` (`CMakeLists.txt:3855-3890`). FMA is allowed only as an explicit intrinsic (`vfmaq`, `_mm_fmadd`), in stx_fft's fused build (`CODE_STYLE_APPENDIX.md:43-56`).

## A.12 Freestanding code, startup, own libc and runtimes, syscalls, allocator

| Piece | Path | Lines | What it needs from the compiler and linker |
|---|---|---|---|
| Own Windows C library (imports `kernel32.dll` only; no ucrtbase or api-ms-win-crt) | `src/hosted/windows/libc/` | 11,975 | `__cdecl`, varargs, `constinit thread_local` errno and locale state, `__fastfail`, the MXCSR/x87/FPCR inline asm |
| Own CRT headers (`stdio.h`, `setjmp.h`, `math.h`, `corecrt_startup.h`, ...) | `src/hosted/windows/crt/include/` | 3,694 | built with `-nostdinc` (`msvc_runtime/README.md`, `system_interim.h`) |
| Own Windows SDK headers and `.def` import libraries | `src/hosted/windows/api/` | ~150,000 generated | MS C/C++: `__declspec(dllimport/selectany/novtable/uuid/align)`, `__stdcall`, `#pragma pack`, COM vtables, bit-fields, unions, `__uuidof` |
| Own macOS SDK headers (system, frameworks, libc headers) and install names | `src/hosted/macos/api/` | ~64,000 | `__OBJC__` dual declarations, asm labels, `weak_import`, `ns_*` attributes; cross-building macOS from Linux with `-nostdlib` and ld64.lld (`cmake/macos-from-linux.cmake:48`, `:218`) |
| MSVC startup (vcstartup replacement) | `src/hosted/windows_msvc_startup/` | 1,400 | entry points; `__chkstk` (module asm); `_fltused`; `__security_init_cookie` (that file is `-fno-stack-protector`); `.CRT$X*` sections; `_tls_used`; `_load_config_used` and CFG pointers in `.00cfg`; `_Init_thread_*`; `/alternatename` |
| MSVC C++ runtime (vcruntime replacement) | `src/hosted/windows/msvc_runtime/` | 4,035 | consumes Clang's `__CxxFrameHandler3` FuncInfo tables (magic `0x19930522`), catch funclets, `_CxxThrowException`, `__C_specific_handler`, RTTI ABI, `__ExceptionPtr*`; libc++ 23 built with `LIBCXX_NO_VCRUNTIME=ON` |
| Own exception runtime, every platform | `src/hosted/exceptions/` | 4,476 | **one catch-table format everywhere: the Itanium LSDA**. Reads `.eh_frame`/DWARF CFI (ELF), compact unwind (Mach-O), and `.pdata`/`.xdata` (Windows). `__stx_throw`/`__stx_personality_v1` on the stx Windows target; `__gxx_personality_v0`, `_Unwind_*` and `__cxa_*` on POSIX. Needs complete unwind tables in `-fno-exceptions` code too |
| compiler-rt pieces | `src/hosted/windows/builtins/int128_division.c` (`__divti3` family); `src/hosted/elf/outline_atomics_aarch64.cpp` (all `__aarch64_{cas,swp,ldadd,ldclr,ldeor,ldset}{1,2,4,8,16}_{relax,acq,rel,acq_rel}`) | 140 / ~400 | the compiler must call these exact libcall names and register contracts (cas helpers clobber only x0/x1, x15-x17 and flags) |
| Own `math.h` on every target | `src/hosted/c_library/include/math.h` | — | — |
| Syscall wrappers | `syscall(SYS_futex[_time64])` (`src/hosted/linux/atomic_wait_linux.cpp:43-68`), `SYS_gettid`, `SYS_pidfd_open` (`posix/io_posix.cpp:339`); macOS `__ulock_wait/__ulock_wake` (`macos/atomic_wait_macos.cpp`); Windows `WaitOnAddress` | — | through libc's `syscall()`; **no raw `svc`/`syscall` instructions** in any tree |
| Appliance runtime (FreeBSD supervisor, init, net, web, package) | `runtime/` | ~42,000 | hosted on FreeBSD libc and base OpenSSL (`runtime/package/stxpkg.cpp:67`); built `-static -s -Wl,--gc-sections` (`runtime/build_programs.sh:86`); uses std types heavily (`std::optional` 869, `std::span` 1,135) |
| FreeBSD kernel shim | `appliance/shim/stxshim.c` | 350 | kernel C, compiled into the FreeBSD kernel by its own build |

**The allocator `stx_minmallocpp`** (`src/state/stx_minmallocpp/`, 3,829 lines). It derives its architecture from mimalloc v3 and copies no mimalloc source (`NOTICE`). It needs:

- Constant-initialized TLS: `constinit thread_local Heap* current_heap = &unbound_heap;` (`heap.cpp:52`). This is an address constant in a TLS initializer.
- `constinit` globals with designated initializers and `std::atomic` members (`heap.cpp:50-62`).
- No dynamic initializer anywhere on the allocation path; start-up is lazy (`structure.started` state machine, `heap.cpp:546-564`).
- Thread-exit hooks:
  - POSIX: `pthread_key_create` with a destructor (`posix/minmallocpp_os_posix.cpp:108-118`);
  - Windows: a PE TLS callback in `.CRT$XLY`, kept by `/INCLUDE:_tls_used` (`windows/minmallocpp_os_windows.cpp:190-218`).
- Host interfaces: mmap, mprotect, munmap, sched_yield and sysconf on POSIX; VirtualAlloc, VirtualFree and `RtlDllShutdownInProgress` on Windows (`os.hpp:13-25`).
- 1 GiB region alignment (64 MiB on wasm32). The tag constant is drawn by a constinit atomic, not a magic static (stx.lock, 0597e1f).
- No section placement or `init_priority` of its own. Initialization order is irrelevant by construction.
- "Allocators must not unwind": every allocation path is `noexcept` plus `STXLIB_NO_UNWIND` (AGENTS.md).

## A.13 Ported third-party code that uses forms the house style forbids

Upstream Skia (`stx_skia/skia/`, 124,875 lines) is the only ported third-party C++. STXlib's `PROVENANCE.md` and stx's statement say "STXlib carries no third-party code (its third_party holds data only)". In STXlib, `third_party/` is data only: tzdata, Unicode 18.0.0, CommonMark spec, WHATWG entities. In stx, it holds Noto fonts and Unicode data. The derived code that remains (minmallocpp, glyphs after Skrifa/FreeType, markdown after MD4C, stx_zlib after zlib/puff, stx_vorbis after stb_vorbis) is rewritten in house style.

stx_skia's checker allowance (`stx_skia/house_style_allowance.txt`) has **no entries**. Lambdas, `auto` and structured bindings are gone (0/0/0 in xS). What remains in xS that first-party code would not do:

- `->` member access: 76 in 33 files, e.g. `stx_skia/skia/include/core/SkCanvas.h:1622`. Note that STXlib L itself still has 128 in 27 files, e.g. `include/stxlib/audio.hpp:400`.
- Function-like macros: 316 in 41 files (e.g. `SkUserConfig.h:41`, `SkAPI.h:49`).
- `friend` 171, `mutable` 143, `typedef` 25 (`SkCPUTypes.h:18`).
- Raw `new`/`delete` 101.
- `std::function` 5 (`SkRasterPipeline.cpp:952`).
- `ext_vector_type` template aliases and GNU `vector_size`.
- `__builtin_assume`, `[[assume]]`, `__builtin_expect`, `[[likely]]`/`[[unlikely]]`.
- `aligned(1)` unaligned typedefs.
- `__vectorcall` / `sysv_abi` stage ABIs.
- `#pragma GCC target/push_options` and MSVC `#pragma warning`.
- The never-built AVX-512 (`_mm512_*` 142 uses) and LoongArch LSX/LASX code.
- `__COUNTER__`, `#import` (ObjC `SkCFObject.h`).

None of these is a coroutine, module, lambda or structured binding.

## A.14 Clang features the trees rely on beyond language acceptance

These are the capabilities that the commission says MIR must provide natively.

- **The `-fstx-trace` pass (patched Clang).**
  - It inserts, at each traced function's entry and exits, a test of the module-private `stx_trace_word` (hidden, `src/hosted/trace/module.cpp`) and a branch to `src/hosted/trace/entries_*.S`. It omits small loop-free functions.
  - It honours `[[clang::stx_untraced]]` and `[[clang::stx_kernel]]`, with `-fno-stx-trace` per file.
  - The engine file is compiled `-mgeneral-regs-only` (`CMakeLists.txt:667-707`). The build probes the flag with `check_cxx_compiler_flag(-fstx-trace ...)`.
- **The custom vendor triple `<arch>-stx-windows-msvc`** (`__is_target_vendor(stx)`): the MSVC object ABI with Itanium-style landing pads and `__stx_throw`.
- **The ManagedThread safe-point LLVM pass plugin** (`tools/managed_safepoints/`; `-fpass-plugin=` or built in with `-mllvm -managed-safepoints-enable`).
  - It polls at loop latches and function entries, strip-mines counted loops and brackets foreign calls.
  - It redirects `linkonce_odr` calls to internal instrumented copies and puts instrumented code in its own section.
  - It refuses invokes and bracketed musttail. It runs in the LTO backends too.
- **Static analyses used as build gates:**
  - `-Wthread-safety` with the capability attributes (`CMakeLists.txt:2098`);
  - `-Werror=dangling` with `lifetimebound` and `gsl::Pointer` (`:2110`, `:291-299`);
  - `-Wshadow-all`, `-Wconversion`, `-Wsign-conversion` and `-Wdouble-promotion` (`tools/stxc_passes/README.md`).
- **clang-tidy checks and a Clang LibTooling rewriter** (`tools/stxc_passes/rewrite/stxc_rewrite.cpp`) for the STXC passes: cctype, macro, c-style-cast, implicit-bool, narrowing, special-members, cond-init (definite assignment), array-decay, dangerous-conversion, virtual-base.
- **Sanitizers:**
  - ASan, UBSan, TSan, MSan (`cmake/msan-linux.cmake`, with an instrumented libc++);
  - the integer sanitizers, with `no_sanitize` carve-outs (`CMakeLists.txt:78-90`);
  - `-fsanitize=fuzzer` (libFuzzer).
- **Hardening and codegen flags:**
  - `-fstack-protector-strong` on every target, and `__security_check_cookie` on the MSVC target;
  - `-fno-omit-frame-pointer` in shadow builds (stack traces walk frame-pointer chains);
  - Windows arm64 frame records;
  - `-fasynchronous-unwind-tables`, `-fno-semantic-interposition`;
  - `-mllvm -disable-postra-machine-sink`, a workaround for LLVM #224802 (`CMakeLists.txt:97-110`).
- **The Objective-C++ ARC flags** for one test (`-fobjc-arc -fobjc-arc-exceptions -fno-objc-msgsend-class-selector-stubs`, `CMakeLists.txt:3520`). GUI.Forms' macOS host (not in these trees) needs ObjC++.
- **Cross-linking:** lld (`-fuse-ld=lld`), ld64.lld with `-adhoc_codesign`, lld-link with `/noimplib`, llvm-dlltool and llvm-lib (`cmake/windows-msvc-own.cmake`, `cmake/macos-from-linux.cmake`).

---

# Part B: STXlib and stx facilities a house-style compiler could build on

## B.1 Size and build-system requirements

**Size.**
- STXlib: 2,187 tracked files and 870,836 lines. 557,632 of those lines are C/C++/ObjC++/asm.
- STXlib's public headers: `include/stxlib/`, 115 headers, 27,638 lines.
- STXlib library code without `runtime/`: 220,279 lines, of which ~150,000 are generated OS-API headers and ~65,000 generated tables.
- stx: 2,035 files and 532,296 lines, of which 230,840 are C/C++. The first-party packages are 50,683 lines; Skia upstream is 124,875.

**STXlib build.**
- CMake 3.24 or later and Ninja.
- Clang only, pinned LLVM 23.1.7. The `gf1`/`gf2` patched packages are preferred, and the `-mllvm` workaround applies otherwise.
- Threads.
- libc++ 23. On Linux CI it is `-stdlib=libc++` (`docs/building.md:10-17`). On Windows it is a static libc++ built against the own CRT. On macOS-from-Linux it is libc++, libc++abi, libunwind and compiler-rt archives.
- Python 3 is optional: checks only.
- The toolchain pin is `harness.lock` → template_harness `a778bdf`.

**Build products.**
- Libraries:
  - `stxlib_state`, STATIC or SHARED; one per process when shared;
  - `stxlib_boundary`, on state;
  - `stxlib_algorithms`, on boundary;
  - `stxlib_mcp`, `stxlib_dbus` and `stxlib_audio`, each on algorithms and boundary;
  - `stxlib_outline_atomics` (an object library).
- Optional own Windows runtimes: `STXLIB_MSVC_RUNTIME`, and the own-runtime toolchain file.
- Host families: macOS, glibc, musl, FreeBSD, Haiku, Windows and Emscripten (`CMakeLists.txt:39-70`).

**stx build.**
- CMake 3.24, C and C++.
- It fetches STXlib at `stxlib.lock` through FetchContent (`cmake/Stxlib.cmake`).
- Each package is configurable alone.

## B.2 Facilities

Legend for the last column, "weight under an immature compiler":
- **light**: no templates beyond simple class templates, needs `types.hpp` only;
- **medium**: class templates, concept-free, needs `noexcept`/`constexpr`/designated initializers;
- **heavy**: constrained special members, many templates, type-trait intrinsics, or SIMD intrinsics.

All public headers are std-free and use only `__`-intrinsics and builtins. The platform columns come from the per-family backend files that exist under `src/hosted/`.

| Facility | Public header | Depends on (STXlib) | Linux | macOS | Windows | Weight | Notes (fact) |
|---|---|---|---|---|---|---|---|
| Integer and byte vocabulary | `types.hpp` (93 lines) | — | ✓ | ✓ | ✓ | light | `__SIZE_TYPE__`/`__UINTPTR_TYPE__`, `lifetimebound`, `gsl::Pointer` |
| Allocator (stx_minmallocpp behind `memory::allocate/release`) | `memory.hpp` (163) | `stxlib_state` | ✓ | ✓ | ✓ | light header, heavy implementation | process-wide, cross-module; named `out_of_memory`; optional 16-byte ownership tags (`STXLIB_ALLOCATION_TAGS`); fixed-region backend (`fixed_region.hpp`) |
| Whole pages, sealable read-only | `pages.hpp` (86) | result, view | ✓ | ✓ | ✓ | light | `PageBlock`: mmap(MAP_ANON) or VirtualAlloc, `seal` via mprotect; anonymous only, **no file mapping** |
| Arenas | none public | — | | | | | `src/core/managed_arena.cpp` (ManagedThread only); `stx_btree/pooled_page_allocator.hpp`; `stx_hash/log_segments.hpp` (grow without moving, floor(log2) segments). **No general arena type**. Inference: one would be written on `memory.hpp`, as LogSegments is |
| Owned fixed array | `buffer.hpp` (203) | memory, result, view, fail_fast | ✓ | ✓ | ✓ | medium | zero-filled, trivially-copyable elements, explicit copy |
| Growable array | `vector.hpp` (851) | construct, growth, poison, result, fallible_copy, trivial_relocation, view | ✓ | ✓ | ✓ | heavy (12 trait intrinsics) | growth: max(current, 4), doubled until it fits, exact at the limit (`detail/growth.hpp`); every allocating call returns `OperationStatus`; model-checked growth (`proofs/esbmc/vocabulary_growth.cpp`) |
| Inline bounded vector | `inline_vector.hpp` (126) | view | ✓ | ✓ | ✓ | light | push refuses when full |
| Views | `view.hpp`, `text_view.hpp` | types | ✓ | ✓ | ✓ | light/medium | `View<T>`, `MutableView<T>`, `TextView` with consteval UTF-8 literal check |
| Optional / Result | `optional.hpp` (356), `result.hpp` (162), `error.hpp` (224) | require, view | ✓ | ✓ | ✓ | **heavy** (constrained special members, P0848) | `OperationResult<T>`, `OperationStatus`, error record with foreign code |
| Unique and shared owners | `unique.hpp`, `shared.hpp` (480) | memory, construct | ✓ | ✓ | ✓ | heavy (`trivial_abi`, 29 templates, `dynamic_cast` cast functor) | `Unique`, `Shared`, `Weak`, `SharedFromThis` |
| Callables | `callback.hpp` (51), `unique_callback.hpp` (520) | — | ✓ | ✓ | ✓ | light / heavy (concepts, 42 templates) | non-owning delegate; owning callback without lambdas |
| Hash maps | `hash_map.hpp` (447) | casts, construct, memory, optional, text_view | ✓ | ✓ | ✓ | medium (facades; templates private in `src/algorithms/stx_hash/`) | `HashIndex` (u64), `HashTextIndex` (UTF-8); bounded worst case: two-level segments, overflow into the ordered map; slots, not values |
| Ordered maps | `ordered_map.hpp` (240), `frozen_map.hpp` (180), `row_height_index.hpp` | hash_map, vector | ✓ | ✓ | ✓ | light facades over heavy private B-tree templates (`sequence_tree.hpp` 2,544 lines) | B-tree map; frozen optimal BST in 128-byte multiway nodes |
| Deterministic heap / priority queue | `heap.hpp` (285) | vector | ✓ | ✓ | ✓ | medium | insertion-sequence tie-break: replayable scheduling |
| UTF-8 text | `text.hpp` (183), `transcode.hpp`, `case_folding.hpp`, `unicode_properties.hpp`, `ascii.hpp`, `search.hpp`, `numeric_text.hpp` (468) | buffer, result | ✓ | ✓ | ✓ | medium (numeric_text: concepts, 24 templates) | `Utf8String`; UTF-8/16/32/WTF-8; locale-free number formatting and parsing (replacing snprintf and strtod) |
| Paths | `path.hpp` (269) | buffer, result | ✓ | ✓ | ✓ | light | WTF-8 with `/` separators, normalized; host form only inside `src/hosted` |
| Files and directories | `files.hpp` (626) | buffer, clocks, path, result | ✓ | ✓ | ✓ | light (no templates) | open/read/write with **durability levels and atomic replace**; `FileIdentity` (device and inode); `FileInformation` (WallTime mtime); `FileLock`; sorted `list_directory`; `remove_tree` with limits; `copy_file`, links, known directories; every call returns a result |
| Directory watching | **absent** | | | | | | no inotify, FSEvents, ReadDirectoryChangesW or EVFILT_VNODE anywhere in `src/` |
| File mapping | **absent** | | | | | | only anonymous `PageBlock` |
| Threads, mutex, condvar, once | `threads.hpp` (749), `thread_safety.hpp` | casts, clocks, identity, result | ✓ | ✓ | ✓ | medium | fixed 4 MiB stacks with guard page on every host (D11); lock checks; thread-safety marks |
| Thread pool | `thread_pool.hpp` (147) | result, view | ✓ | ✓ | ✓ | light | the owner's `threadpool_atomic_fast`: ticket blocks, fork-join `run` or `begin`/`wait` |
| Tasks, channels, contexts | `channels.hpp` (537) | threads, construct | ✓ | ✓ | ✓ | medium | Go-like bounded channels, select, cancellation and deadlines; no coroutines or lambdas |
| Queues | `detail/batch_queue.hpp` (217), `detail/batch_list.hpp` | — | ✓ | ✓ | ✓ | light | lock-free MPSC Treiber batch queue, GenMC-checked (`proofs/genmc/stxlib_batch_queue.c`) |
| Waitable atomic word, wake channel, stop tokens | `atomic_word.hpp` (181), `wake.hpp`, `stop_token.hpp` | clocks, threads | ✓ (futex) | ✓ (`__ulock`) | ✓ (WaitOnAddress) | light (`__atomic` builtins) | |
| Per-thread records | `thread_records.hpp` (188) | state | ✓ | ✓ | ✓ | light | released by STXlib's own thread-exit hook |
| I/O loop (pipes, sockets) | `io.hpp` (724), `pipes.hpp` | threads, result | ✓ (epoll, poll) | ✓ (kqueue) | ✓ (IOCP) | light | fixed tables allocated at create; ticketed lanes; backpressure; same-user local endpoints |
| Child processes | `children.hpp` (206) | buffer, clocks, path, result | ✓ | ✓ | ✓ | light | program plus argv, never a shell; Windows quoting rules; `wait(timeout)`, `kill`, `read_output(limit)` |
| Clocks and time | `clocks.hpp` (327), `calendar.hpp`, `local_time.hpp` | types | ✓ | ✓ | ✓ | light | monotonic `IntervalTime` and `ElapsedTime`, `WallTime`; ISO 8601; tzdata 2026f compiled in |
| Hashing | `hash.hpp` (107), `crc32c.hpp` (90) | view | ✓ | ✓ | ✓ | light | see B.3 |
| Randomness | `random.hpp` (255) | result, view | ✓ | ✓ | ✓ | medium | ChaCha12, xoshiro256++, frozen outputs; `entropy.hpp` for the host CSPRNG |
| JSON | `json_tape.hpp` (399; depends on `types.hpp` only), `json.hpp` (357); stx `stx_json` (std-typed) | tape: none | ✓ | ✓ | ✓ | light | one flat state-machine reader into caller-supplied blocks (no allocation, no recursion); writer appends to `Utf8String`; exact or correctly rounded numbers |
| XML | `xml.hpp` (1,074) | optional, text, vector | ✓ | ✓ | ✓ | medium | bounded reader and streaming writer; fixed-memory mode |
| Markdown | `markdown.hpp` | — | ✓ | ✓ | ✓ | medium | after MD4C 0.6.0 |
| TOML | **absent in C++** | | | | | | TOML is read only by Python tools (`*.ic.toml`, `tools/ic/model_checks.toml`); the settings store uses its own line format (`settings.hpp`: `stxlib.settings 1`, `key=value`, last-good copy, damaged set-aside, conflict copies, `.lock`) |
| Settings store | `settings.hpp` (458) | files, path, result, text, unique, vector | ✓ | ✓ | ✓ | medium | |
| Errors, fail-fast, gates, shadow | `error.hpp`, `fail_fast.hpp`, `gate.hpp` (500, 32 templates, try/catch), `shadow.hpp` (488) | — | ✓ | ✓ | ✓ | heavy (gate) | the one error record; exception containment at boundaries |
| Logging | **no general logger** | | | | | | console (`console.hpp`), error records, report writer (`src/core/report.cpp`) |
| Function tracing | `tracing.hpp`, `tracing_marks.hpp` | — | ✓ | ✓ | ✓ (x64 and arm64 entries) | light | **requires the `-fstx-trace` compiler pass**; per-thread rings of 65,536 events, 16 bytes each |
| Stack traces, debugger anchor, images | `stack_trace.hpp`, `debugger_anchor.hpp`, `images.hpp` | — | ✓ | ✓ | ✓ | light | frame-pointer walks; loaded-image enumeration (dl_iterate_phdr, dyld, PE) |
| Shared libraries | `library.hpp` | — | ✓ | ✓ | ✓ | light | load and find symbols |
| SIMD level | `simd.hpp` (149) | text_view | ✓ | ✓ | ✓ | light | one process-wide selection |
| MCP server | `mcp.hpp` (740), target `stxlib::mcp` | algorithms (json), channels, io, pipes | ✓ | ✓ | ✓ | medium | JSON-RPC 2.0 over stdio pipes; `bind_tool(ToolSpec, handler, binding)` with schema validation of inputs and outputs; resources, prompts, progress, cancellation, skills (SEP-2640, `sha256:` digests); MCP revision 2026-07-28 and legacy |
| D-Bus | `dbus.hpp`, `dbus_connection.hpp` | io | ✓ | — | — | medium | Linux only |
| FFT, conv, math | `fft.hpp`, `conv.hpp`, `math.hpp` | simd | ✓ | ✓ | ✓ | heavy (intrinsics, target pragmas) | not compiler-relevant except as SIMD workloads |
| Compression | stx `stx_zlib` (`checksum.hpp`, `deflate.hpp`, `inflate.hpp`; 4,487 lines); `stx_fontpack`'s rANS codec (`stx_fontpack/src/codec_{encode,decode}.cpp`) | stx_zlib: none (std only); fontpack: stxlib::algorithms | ✓ | ✓ | ✓ | light (std headers, exceptions on) | DEFLATE/zlib bounded streaming with caller spans and explicit input, output and work limits; levels 0-9; CRC-32 (slicing by 8) and Adler-32. **No zstd** in either tree (searched: hits only in FreeBSD kernel config files) |

## B.3 Every hash function present

| Function | Width | Speed class | Where defined | Where used |
|---|---|---|---|---|
| BLAKE2s-256, keyed or unkeyed (MAC) | 256 | cryptographic, portable scalar ("fast in portable scalar code", `hash.hpp:6`) | `include/stxlib/hash.hpp`, `src/algorithms/hash.cpp` | precedence chain (`precedence.hpp`); "the library's own choice" |
| SHA-256 | 256 | cryptographic, portable | `hash.hpp:32-59` (`Sha256`, `sha256`) | MCP skills' file digests (`src/mcp/skills.cpp:189`); appliance packages use OpenSSL's instead (`runtime/package/stxpkg.cpp:290-295`) |
| Ed25519, SHA-512 | — | cryptographic | **not implemented**: OpenSSL EVP in `runtime/package` (FreeBSD appliance only) | release seal and package signatures |
| CRC-32C (Castagnoli) | 32 | very fast: SSE4.2 `crc32` / ARMv8 `crc32c` with slicing-by-8 fallback, runtime-selected | `include/stxlib/crc32c.hpp`, `src/algorithms/crc32c.cpp` | font pack (stx_fontpack FPK3), stored-data damage detection |
| CRC-32 IEEE | 32 | fast, slicing-by-8 portable | `stx_zlib/include/stx_zlib/checksum.hpp` | zlib, PNG |
| Adler-32 | 32 | very fast | `stx_zlib/checksum.hpp` | zlib streams |
| SplitMix64 finalizer `mix64` | 64 → 64 bijection | very fast | `src/algorithms/stx_hash/linear_table.hpp:95-99` (private) | hash maps' u64 keys; allocator tags (`src/state/allocator.cpp:141`) |
| `hash_bytes` (mix64 over 8-byte words plus length; unkeyed) | 64 | very fast | `src/algorithms/stx_hash/text_order.hpp:30-44` (private) | `HashTextIndex` |
| FNV-1a | 32 | fast | `src/algorithms/syntax/grammar.hpp:50`, `engine.cpp:49` (private, consteval-capable) | syntax word tables |
| SkChecksum (wyhash-derived Hash32, and a mix) | 32 | fast | `stx_skia/skia/src/core/SkChecksum.{h,cpp}` | Skia caches |

**Inference:** a 128-bit or 64-bit content-address hash for a build database has two options. BLAKE2s-256 is usable today: portable and scalar, with output identical on every host. A fast non-cryptographic 64-bit hash over byte streams (xxHash/wyhash class) does not exist publicly; `hash_bytes` is private and is not a streaming hash.

## B.4 Notes on suitability for a compiler

- **Recursion:** none. The house style forbids recursion over runtime-shaped data, and STXlib's parsers (JSON tape, XML, Markdown) are flat state machines over caller-supplied bounded storage. A compiler front end in house style has a direct template in `json_tape.hpp` and `src/algorithms/json/DESIGN.md`.
- **Failure:** every STXlib allocation and host call reports through `OperationResult`/`OperationStatus`, and nothing throws (`-fno-exceptions` throughout).
- **Identity:** typed identities (`identity.hpp`) that refuse exhaustion fit interned symbols, IR node identities and cache keys.
- **Determinism:**
  - sorted directory listings;
  - insertion-sequence heaps;
  - frozen random algorithms;
  - fixed-order floating-point reductions;
  - byte-identical builds already proved across hosts for GUI.Forms Galleries (memory "Equivalence by bytes", 2026-12-22).

---

## What the front end must implement for these trees beyond ordinary C++20

1. **GNU and Clang builtins as listed in A.6:**
   - the `__atomic_*_n` family with all five orders;
   - overflow builtins;
   - `__builtin_bit_cast`, `launder`, `addressof`, `is_constant_evaluated`, `offsetof`;
   - the floating-point classification set;
   - `alloca` and `alloca_with_align`, `frame_address`, `prefetch`, `trap`;
   - `convertvector` and `shufflevector`;
   - `__builtin_ia32_pause`, `crc32qi`, `crc32di`;
   - `__builtin_arm_yield`, `crc32cb`, `crc32cd`, `dmb`;
   - `__builtin_va_*`.

   The type-trait intrinsics (A.6) are what the std-free public headers stand on, alongside the predefined type macros (`__SIZE_TYPE__`, `__UINTPTR_TYPE__`, `__INT64_TYPE__`, `__UINT64_TYPE__`, `__CHAR_BIT__`).
2. **libc++ 23 compatibility.** Every non-public STXlib source and every stx package includes standard headers (`<atomic>`, `<span>`, `<optional>`, `<variant>`, `<bit>`, `<new>`, `<limits>`, `<cstring>`, `<array>`, `<algorithm>`, `<vector>`, `<string>`, `<memory>`, `<memory_resource>`, `<functional>`, `<charconv>`, `<chrono>`, ...). The front end must therefore also accept whatever libc++ 23's headers demand. That builtin set is larger than the trees' own and **was not inventoried here**. It is the next study.
3. **Clang's intrinsic headers.**
   - Re-implement `immintrin.h`, `emmintrin.h`, `arm_neon.h`, `cpuid.h`, `intrin.h` and `wasm_simd128.h` natively for the 481 intrinsics actually used (Appendix). The widest required is AVX2/FMA/F16C at 256 bits; NEON is 128-bit; no AVX-512, SVE or AMX.
   - Implement per-function target features (`__attribute__((target("avx2,fma"|"sse4.2"|"crc")))`), including `#pragma clang attribute push(..., apply_to = function)`, with Clang's inlining rules across target sets.
4. **Clang vector extensions.** These cover `vector_size(N)` and `ext_vector_type(N)` on template aliases with dependent N, element-wise operators, subscripting and comparisons yielding masks, plus `__builtin_convertvector` and `__builtin_shufflevector`. stx_skia's skvx and raster pipeline cannot compile without them.
5. **C++20 semantic depth that an immature compiler gets wrong:**
   - constrained special members, whose triviality the eligible special member decides (`optional.hpp:126-156`);
   - consteval evaluation of loops over string-literal bytes, building tables;
   - `constinit thread_local` with address-constant initializers;
   - designated initializers in `constinit`;
   - reference-to-array template deduction;
   - callable-constant objects (`inline constexpr X_t x{}`);
   - `if constexpr`, folds and packs;
   - `noexcept` as a type-system property (13,937 uses);
   - `[[no_unique_address]]`.
6. **ABI attributes:**
   - `[[clang::trivial_abi]]` (Unique, Shared, Weak), passed in registers;
   - `__vectorcall` on the Windows MSVC ABI (Skia stages), and `sysv_abi`;
   - MSVC `__stdcall`/`__cdecl` and `#pragma pack`;
   - COM vtable layout with `__declspec(novtable)`, `uuid` and `__uuidof`;
   - `selectany`, `dllimport`/`dllexport`, `allocate`;
   - `#pragma section`, `const_seg` and `comment(linker, "/INCLUDE:" | "/alternatename:")`.
7. **Object-level features:**
   - `__attribute__((used, retain, section(...)))` on ELF, Mach-O and COFF;
   - visibility, including default-visibility TLS exported from a shared library (general-dynamic and TLV models);
   - `.init_array`, `__mod_init_func` and `.CRT$XCU` dynamic initializers;
   - Windows implicit TLS (`_tls_index`, `.tls`, `.CRT$XL*`);
   - asm labels and `weak_import` in the macOS headers.
8. **Inline assembly:**
   - GCC extended asm with the constraint letters of A.10, local register variables (`register ... __asm__("x30")`), and module-level `__asm__` blocks;
   - an integrated assembler for preprocessed `.S` accepting `.macro`, `.intel_syntax noprefix`, CFI, COFF `.def/.scl` and the Windows `.seh_*` directives on x64 and arm64.
9. **Exceptions.**
   - Two coexisting modes: `-fno-exceptions` frames that still carry complete asynchronous unwind tables, and exception frames in consumer-instantiated gate templates.
   - One catch-table format: the Itanium LSDA, consumed by STXlib's own runtime on every OS, through `__gxx_personality_v0`/`__stx_personality_v1`. Unwinding comes from `.eh_frame`, compact unwind, or `.pdata`/`.xdata`.
   - The `<arch>-stx-windows-msvc` vendor target (`__is_target_vendor(stx)`). Funclet EH (`__CxxFrameHandler3`, FuncInfo `0x19930522`) is needed only if MIR must also serve the transitional `-pc-` target. **Inference:** MIR can drop funclets by adopting the stx target.
   - RTTI in the Itanium form, and the MSVC form for Windows (`__RTDynamicCast`).
10. **Libcall contract.** The compiler must call these names with their exact register contracts, because STXlib, not compiler-rt, supplies them on the own runtimes:
    - `__divti3`, `__modti3`, `__udivti3`, `__umodti3`;
    - the AArch64 outline-atomics helpers `__aarch64_{cas,swp,ldadd,ldclr,ldeor,ldset}{1,2,4,8,16}_{relax,acq,rel,acq_rel}`;
    - `__chkstk`, `_fltused`, `__security_cookie`/`__security_check_cookie`, `_Init_thread_*`.
11. **Native equivalents of patched-Clang and plugin features:**
    - the `-fstx-trace` instrumentation with `[[clang::stx_untraced]]` and `[[clang::stx_kernel]]`;
    - the ManagedThread safe-point instrumentation, the `STXLIB_MANAGED_BOUNDARY` annotate, and instrumented-section placement;
    - `-mgeneral-regs-only` per file;
    - `clang::annotate` that survives to IR (`early_exit.*`).
12. **Analyses used as gates:**
    - thread-safety capability analysis (the full attribute set);
    - lifetime analysis (`lifetimebound`, `gsl::Pointer`, `-Wdangling`);
    - shadowing, conversion and sign-conversion warnings;
    - definite-assignment analysis ("cond-init");
    - the STXC tidy rules.
13. **Floating point:** strict `-ffp-contract=off` semantics as the only mode, `#pragma STDC FP_CONTRACT OFF`, no x87 and no excess precision. `__FAST_MATH__` must stay undefined.
14. **Generated OS headers.** These are needed only if MIR replaces the Windows SDK and macOS SDK with STXlib's own headers:
    - a C front end with MS extensions (bit-fields, unions, pack, COM);
    - an Objective-C-aware path for `#if defined(__OBJC__)` blocks. Skipping them is enough for C++, because those blocks compile only under ObjC.

    GUI.Forms' macOS host needs Objective-C++ (outside these trees).

## Which STXlib facilities a self-hosting compiler could depend on, and what each costs the bootstrap

The base cost for any dependency on STXlib is the same. The stage-0 compiler that first compiles MIR must compile `include/stxlib/types.hpp` and the headers below. Point 1 of the previous section is then mandatory. It brings libc++ 23 only for the `.cpp` side of STXlib, not for public headers. **Inference:** a MIR stage 0 that compiles only STXlib's public headers, plus the needed `src/` sources, still needs a libc++, because `src/` includes `<atomic>`, `<span>`, `<new>` and `<cstring>`. Removing that requires porting those sources to the `__atomic` builtins and STXlib's own types, as `atomic_word.hpp` already is.

| Facility | Value to MIR | Bootstrap cost |
|---|---|---|
| `types.hpp`, `view.hpp`, `text_view.hpp`, `result.hpp`, `error.hpp`, `identity.hpp` | the vocabulary | low: predefined type macros, `__is_same`/`__remove_cv`, consteval literal constructors, reference-to-array deduction |
| `memory.hpp` with stx_minmallocpp (`stxlib_state`) | the one allocator for AST, IR, symbol tables and the database | medium: `constinit thread_local` with address initializers, `std::atomic` (libc++ `<atomic>`), the thread-exit hook (pthread key or PE TLS callback), designated initializers in constinit. The host-backend alternative (`src/state/allocator.cpp`, malloc) is cheaper for stage 0 |
| `buffer.hpp`, `inline_vector.hpp` | fixed storage | low |
| `vector.hpp`, `optional.hpp`, `unique.hpp`, `shared.hpp` | growable storage and owners | **high**: constrained special members, `trivial_abi`, 12+ trait intrinsics, `__builtin_launder`, own placement-new form. These are the hardest C++20 parts for a young front end. Recommendation: stage 0 uses `buffer.hpp` plus an explicit grow-by-replace owner, and adopts `vector.hpp` once stage 1 compiles itself |
| `hash_map.hpp`, `ordered_map.hpp`, `frozen_map.hpp` | symbol tables, interning, dependency indexes | medium: the public facades are light, and the private templates (`stx_hash`, `stx_btree`, 2,544-line sequence tree) compile as library `.cpp`. A stage-0 compiler must instantiate them once, inside STXlib's build |
| `text.hpp`, `transcode.hpp`, `numeric_text.hpp`, `ascii.hpp`, `search.hpp` | source text, UTF-8 validation, exact number parsing for literals | medium: `numeric_text.hpp` has concepts and 24 templates. Exact `from_chars`-class parsing is already proved here |
| `path.hpp`, `files.hpp` | source reading, cache files, atomic replace and durability, file identity for invalidation | low (no templates); per-OS backends are ordinary C++ over the host C library |
| `threads.hpp`, `thread_pool.hpp`, `channels.hpp`, `batch_queue.hpp`, `atomic_word.hpp`, `stop_token.hpp` | work-order scheduling and parallel compilation | medium: atomics with all orders, wait/notify through futex, `__ulock` or WaitOnAddress; GenMC models already exist for the pool, queue, context and io |
| `children.hpp`, `pipes.hpp`, `io.hpp` | spawning the linker and assembler (until replaced), compiler servers, distributed workers | low to medium: fixed-table event loop on epoll, kqueue or IOCP |
| `clocks.hpp` | timing, cache LRU ("touched records") | low |
| `hash.hpp` (BLAKE2s-256, SHA-256), `crc32c.hpp` | content addressing and damage detection for the feature-addressed cache | low: scalar C++. The CRC-32C hardware path needs `target("sse4.2"/"crc")` and the crc builtins, with a slicing fallback. A fast 64/128-bit streaming non-cryptographic hash would have to be added |
| `json_tape.hpp`, `json.hpp` | the database's interchange and manifests, MCP | low: the tape depends on `types.hpp` only, with no allocation and no recursion |
| `xml.hpp`, `settings.hpp` | optional | medium |
| `mcp.hpp` (`stxlib::mcp`) | forensics and instrumentation hooks: expose compiler state, IR dumps and misoptimization clues as MCP tools | medium: pulls in algorithms (json), channels, io and pipes |
| `tracing.hpp` | function tracing of MIR itself | **circular**: needs the `-fstx-trace` pass that MIR must first implement. Until then use `untraced.cpp` (`CMakeLists.txt:709-712`) |
| `stack_trace.hpp`, `fail_fast.hpp`, `shadow.hpp`, `gate.hpp` | crash reports | low (shadow and gate are heavy only if exceptions are used; MIR in house style would not use them) |
| `simd.hpp` | lexer and hash kernels | low; the kernels themselves bring the intrinsic headers |
| stx `stx_zlib` | compression of cache artifacts | low language cost (std, exceptions on). DEFLATE only: a zstd-class codec does not exist; the fontpack rANS coder is the nearest in-house entropy-coding base |
| own runtimes (Windows libc, MSVC startup, own exception runtime, outline atomics, int128 division) | independence from the toolchain MIR replaces | high but needed: they fix MIR's ABI contract (A.12, item 10 above), so MIR's codegen must match them exactly, not the other way round |

---

## Appendix: the intrinsic names used

**x86, union of L, xL and xS** (255 names). The names include AVX-512VL `_mm256_permutexvar_epi32` and `_mm256_permutex_epi64` from never-compiled ML4 code. `_mm_compneq`, `_mm_movemask`, `_mm_testc` and `_mm_testz` are prefixes of macro-built names.

_mm256_abs_epi32 _mm256_add_epi16 _mm256_add_pd _mm256_add_ps _mm256_adds_epu8 _mm256_and_pd _mm256_and_ps _mm256_and_si256 _mm256_andnot_si256 _mm256_blend_epi32 _mm256_blendv_epi8 _mm256_blendv_pd _mm256_blendv_ps _mm256_castpd128_pd256 _mm256_castpd256_pd128 _mm256_castpd_ps _mm256_castps128_ps256 _mm256_castps256_ps128 _mm256_castps_pd _mm256_castps_si256 _mm256_castsi128_si256 _mm256_castsi256_pd _mm256_castsi256_ps _mm256_castsi256_si128 _mm256_ceil_ps _mm256_cmp_pd _mm256_cmp_ps _mm256_cmpeq_epi32 _mm256_cmpgt_epi32 _mm256_cvtepi32_pd _mm256_cvtepu32_pd _mm256_cvtph_ps _mm256_cvtps_epi32 _mm256_cvtps_ph _mm256_cvttpd_epi32 _mm256_cvttpd_epu32 _mm256_div_pd _mm256_div_ps _mm256_extractf128_pd _mm256_extractf128_ps _mm256_extractf128_si256 _mm256_extracti128_si256 _mm256_floor_ps _mm256_fmadd_pd _mm256_fmadd_ps _mm256_fmsub_pd _mm256_fnmadd_pd _mm256_fnmadd_ps _mm256_i32gather_epi32 _mm256_i32gather_epi64 _mm256_i32gather_ps _mm256_insertf128_ps _mm256_insertf128_si256 _mm256_loadu_pd _mm256_loadu_ps _mm256_loadu_si256 _mm256_max_epi32 _mm256_max_epu16 _mm256_max_epu32 _mm256_max_ps _mm256_min_epi32 _mm256_min_epu16 _mm256_min_epu32 _mm256_min_ps _mm256_movemask_pd _mm256_mul_pd _mm256_mul_ps _mm256_mulhi_epu16 _mm256_mulhrs_epi16 _mm256_mullo_epi16 _mm256_or_pd _mm256_or_si256 _mm256_packs_epi32 _mm256_packus_epi16 _mm256_packus_epi32 _mm256_permute2f128_pd _mm256_permute2f128_ps _mm256_permute2x128_si256 _mm256_permute4x64_epi64 _mm256_permute4x64_pd _mm256_permute_pd _mm256_permutevar8x32_ps _mm256_permutex_epi64 _mm256_permutexvar_epi32 _mm256_set1_epi16 _mm256_set1_epi32 _mm256_set1_epi8 _mm256_set1_pd _mm256_set1_ps _mm256_setr_epi32 _mm256_setr_epi8 _mm256_setzero_ps _mm256_setzero_si256 _mm256_shuffle_epi8 _mm256_shuffle_ps _mm256_slli_epi16 _mm256_slli_epi32 _mm256_sqrt_ps _mm256_srai_epi32 _mm256_srli_epi16 _mm256_storeu_pd _mm256_storeu_ps _mm256_storeu_si256 _mm256_sub_epi16 _mm256_sub_pd _mm256_sub_ps _mm256_testc_si256 _mm256_testz_si256 _mm256_unpackhi_epi16 _mm256_unpackhi_epi32 _mm256_unpackhi_epi64 _mm256_unpackhi_epi8 _mm256_unpackhi_pd _mm256_unpackhi_ps _mm256_unpacklo_epi16 _mm256_unpacklo_epi32 _mm256_unpacklo_epi64 _mm256_unpacklo_epi8 _mm256_unpacklo_pd _mm256_unpacklo_ps _mm256_xor_pd _mm_abs_epi32 _mm_add_epi16 _mm_add_epi32 _mm_add_epi8 _mm_add_pd _mm_add_ps _mm_adds_epu8 _mm_and_pd _mm_and_ps _mm_and_si128 _mm_andnot_pd _mm_andnot_ps _mm_andnot_si128 _mm_blendv_epi8 _mm_castpd_ps _mm_castps_si128 _mm_castsi128_pd _mm_castsi128_ps _mm_ceil_ps _mm_cmpeq_epi16 _mm_cmpeq_epi32 _mm_cmpeq_epi8 _mm_cmpeq_pd _mm_cmplt_epi32 _mm_cmplt_epi8 _mm_cmplt_pd _mm_cmplt_ps _mm_cmpneq_ps _mm_compneq _mm_cvtepi32_pd _mm_cvtepi32_ps _mm_cvtps_epi32 _mm_cvtsd_f64 _mm_cvtss_f32 _mm_cvttpd_epi32 _mm_cvttps_epi32 _mm_div_pd _mm_div_ps _mm_floor_ps _mm_fmadd_pd _mm_fmadd_ps _mm_fnmadd_pd _mm_fnmadd_ps _mm_hadd_ps _mm_load_sd _mm_load_si128 _mm_loadl_epi64 _mm_loadu_pd _mm_loadu_ps _mm_loadu_si128 _mm_max_epi32 _mm_max_epu16 _mm_max_epu32 _mm_max_epu8 _mm_max_ps _mm_min_epi32 _mm_min_epu16 _mm_min_epu32 _mm_min_epu8 _mm_min_ps _mm_movehl_ps _mm_movelh_ps _mm_movemask _mm_movemask_epi8 _mm_movemask_pd _mm_movemask_ps _mm_mul_pd _mm_mul_ps _mm_mulhi_epu16 _mm_mulhrs_epi16 _mm_mullo_epi16 _mm_or_pd _mm_or_ps _mm_or_si128 _mm_packs_epi32 _mm_packus_epi16 _mm_packus_epi32 _mm_set1_epi16 _mm_set1_epi32 _mm_set1_epi64x _mm_set1_epi8 _mm_set1_pd _mm_set1_ps _mm_set_pd _mm_set_ps _mm_setr_epi8 _mm_setr_ps _mm_setzero_ps _mm_setzero_si128 _mm_shuffle_epi32 _mm_shuffle_epi8 _mm_shuffle_pd _mm_shuffle_ps _mm_shufflehi_epi16 _mm_shufflelo_epi16 _mm_slli_epi16 _mm_slli_epi32 _mm_sqrt_pd _mm_sqrt_ps _mm_srai_epi16 _mm_srai_epi32 _mm_srli_epi16 _mm_srli_epi32 _mm_srli_si128 _mm_store_si128 _mm_store_ss _mm_storeh_pd _mm_storeh_pi _mm_storel_pd _mm_storel_pi _mm_storeu_pd _mm_storeu_ps _mm_storeu_si128 _mm_sub_epi16 _mm_sub_epi32 _mm_sub_pd _mm_sub_ps _mm_testc _mm_testz _mm_testz_si128 _mm_unpackhi_epi16 _mm_unpackhi_epi32 _mm_unpackhi_epi64 _mm_unpackhi_epi8 _mm_unpackhi_pd _mm_unpackhi_ps _mm_unpacklo_epi16 _mm_unpacklo_epi32 _mm_unpacklo_epi64 _mm_unpacklo_epi8 _mm_unpacklo_pd _mm_unpacklo_ps _mm_xor_pd _mm_xor_ps

**NEON, union** (226 names):

vabsq_f32 vabsq_s32 vadd_f32 vaddq_f32 vaddq_f64 vaddvq_f32 vaddw_u8 vand_u32 vandq_u32 vandq_u64 vbic_u32 vbicq_u32 vbicq_u64 vbslq_f32 vbslq_f64 vbslq_s32 vbslq_u16 vbslq_u32 vbslq_u8 vcagt_f32 vcagtq_f32 vcagtq_f64 vceqq_f64 vceqq_u32 vceqq_u8 vcleq_u16 vcltq_f32 vcltq_f64 vcltq_s8 vcltq_u32 vcombine_f32 vcombine_f64 vcombine_u16 vcombine_u32 vcombine_u64 vcombine_u8 vcreate_u8 vcvt_f16_f32 vcvt_f32_f16 vcvtnq_s32_f32 vcvtnq_u32_f32 vcvtq_f32_s32 vcvtq_f32_u32 vcvtq_s32_f32 vcvtq_u32_f32 vdivq_f64 vdup_n_f32 vdup_n_f64 vdup_n_u32 vdup_n_u64 vdup_n_u8 vdupq_laneq_f64 vdupq_n_f32 vdupq_n_f64 vdupq_n_s8 vdupq_n_u16 vdupq_n_u32 vdupq_n_u64 vdupq_n_u8 veorq_u64 vextq_f32 vextq_f64 vfma_f32 vfmaq_f32 vfmaq_f64 vfms_f32 vfmsq_f32 vfmsq_f64 vget_high_f32 vget_high_u16 vget_high_u32 vget_high_u8 vget_lane_u64 vget_lane_u8 vget_low_f32 vget_low_u16 vget_low_u32 vget_low_u8 vgetq_lane_f64 vgetq_lane_u64 vld1_f32 vld1_f64 vld1_lane_u32 vld1_u32 vld1_u8 vld1q_f32 vld1q_f64 vld1q_u16 vld1q_u8 vld2_f32 vld2_s16 vld2_s32 vld2_s8 vld2_u16 vld2_u32 vld2_u8 vld2q_f32 vld2q_s16 vld2q_s32 vld2q_s8 vld2q_u16 vld2q_u32 vld2q_u8 vld3_u8 vld3q_u8 vld4_f32 vld4_s16 vld4_s32 vld4_s8 vld4_u16 vld4_u32 vld4_u8 vld4q_f32 vld4q_s16 vld4q_s32 vld4q_s8 vld4q_u16 vld4q_u32 vld4q_u8 vmaxq_f32 vmaxq_s32 vmaxq_u16 vmaxq_u32 vmaxv_u8 vmaxvq_u32 vmaxvq_u8 vminq_f32 vminq_s32 vminq_u16 vminq_u32 vminv_u16 vminv_u32 vminv_u8 vminvq_u16 vminvq_u32 vminvq_u8 vmlaq_f32 vmlsq_f32 vmlsq_u16 vmovl_u16 vmovl_u8 vmovn_u16 vmul_f32 vmull_u16 vmull_u8 vmulq_f32 vmulq_f64 vmulq_u16 vmvn_u8 vmvnq_u32 vmvnq_u8 vneg_f32 vnegq_f32 vnegq_f64 vorrq_u64 vorrq_u8 vqadd_u8 vqaddq_u8 vqmovn_u16 vqmovn_u32 vqrdmulhq_s16 vraddhn_u16 vrecpeq_f32 vrecpsq_f32 vreinterpret_f32_u32 vreinterpret_u32_f32 vreinterpret_u32_u8 vreinterpret_u64_u8 vreinterpret_u8_u32 vreinterpretq_f32_f64 vreinterpretq_f32_u32 vreinterpretq_f64_f32 vreinterpretq_f64_u64 vreinterpretq_s16_u16 vreinterpretq_s8_u8 vreinterpretq_u16_s16 vreinterpretq_u16_u8 vreinterpretq_u32_f32 vreinterpretq_u32_u64 vreinterpretq_u64_f64 vreinterpretq_u64_u32 vrev64_f32 vrev64q_f32 vrndmq_f32 vrndns_f32 vrndpq_f32 vrsqrteq_f32 vrsqrtsq_f32 vsqrt_f32 vsqrtq_f32 vsqrtq_f64 vst1_f32 vst1_lane_f32 vst1_lane_u32 vst1_u32 vst1_u8 vst1q_f32 vst1q_f64 vst1q_lane_f32 vst1q_lane_f64 vst1q_u8 vst2_u16 vst2_u8 vst4_u16 vst4_u8 vst4q_f32 vst4q_u8 vsub_f32 vsubq_f32 vsubq_f64 vsubw_u8 vtbl1_u8 vtrn1q_f32 vtrn1q_f64 vtrn2q_f32 vtrn2q_f64 vuzp1q_f32 vuzp1q_f64 vuzp2q_f32 vuzp2q_f64 vzip1_f32 vzip1q_f32 vzip1q_f64 vzip2_f32 vzip2q_f32 vzip2q_f64

wasm SIMD128 (Emscripten only, outside MIR's x86-64/AArch64 scope): 36 names in L, 3 in xS.

## Open items for a follow-up

- libc++ 23's header-level builtin and intrinsic demand (what MIR must accept to compile `<atomic>`, `<variant>`, `<optional>`, `<span>`, `<bit>`, `<algorithm>`, `<vector>`, `<string>`, `<memory_resource>`, `<charconv>`).
- GUI.Forms itself, and its macOS Objective-C++ host, which these trees do not cover.
- The exact `-fstx-trace` and stx-target patch set in template_harness's LLVM recipe (not read here).
