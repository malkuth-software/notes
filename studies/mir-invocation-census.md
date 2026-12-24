# MIR invocation census: how the GUI.Forms ecosystem drives Clang/LLVM today

Study date 2026-12-23. Method: text search and reading only. Nothing was compiled, built or run, and no tree was changed. The toolchain-cache repository was cloned read-only into a scratch folder and read there. **[F]** marks an observed fact with its citation. **[I]** marks an inference.

## 0. Trees read

| Abbrev | Tree | Branch | HEAD |
|---|---|---|---|
| GF | ~/Developer/work/windows-stx/gui_forms | claude/callback-failed | d89ec800fb36b97483fcf30fb131765bd6f6f059 (2026-12-21) |
| GT | …/windows-stx/gui_forms_tests | claude/fold-2026-12-22 | be0df9e5e1435659546b47e12739f0a6f0a21ccb |
| SL | …/windows-stx/stxlib | claude/fold-2026-12-22 | 1fdfc66d5d3b01d01729a2bd6c0aa619499af6b7 |
| SX | …/windows-stx/stx | claude/fold-2026-12-22 | d90ba7fc161f68712e399af7c434c7774f38d15b |
| TH | …/windows-stx/template_harness | claude/fold-2026-12-22 | b2c2c01a8a2e8773b6090a202583c20888c29ab4 |
| PR | …/windows-stx/pocket_reference | claude/fold-2026-12-22 | df121ed23933ef21a2425d9da3bec2b8452fe0c6 |
| DK | ~/Developer/work/checkpoint/gui_forms_devkit | claude/fold-2026-12-22 | a6a2dc31516e2961036bb8da64ef87f6e4d30f2f |
| PP | ~/Developer/work/checkpoint/plan-paint | claude/fold-2026-12-22 | 197f2c3a5e184db81c9e9444cc9602d48f6cfa40 |
| TC | malkuth-software/toolchain-cache (gh, read-only) | main 381e9f0; fold branch `claude/fold-2026-12-22` 7f3338a | — |

[F] GF is on `claude/callback-failed`, not on the fold branch. Unlike SL and TH, its `cmake/llvm.cmake` does not add `-mllvm -disable-postra-machine-sink` (§5). [I] A GF fold tree may differ.

---

## 1. Targets, platform profiles, CPU baselines, sysroots, cross routes

### 1.1 Target triples built

| Target (profile name) | Triple given to clang | Host(s) that build it | Toolchain file | Citation |
|---|---|---|---|---|
| linux-x64 (glibc) | host default `x86_64-unknown-linux-gnu`; cross: `CMAKE_<LANG>_COMPILER_TARGET` | NUC (self-hosted `gf-nuc`), ubuntu-24.04 | GF cmake/llvm.cmake; TH harness/cmake/llvm-linux-target.cmake for cross | GF cmake/llvm.cmake:276-336; TH llvm-linux-target.cmake:1-62 |
| linux-arm64 (glibc) | `aarch64-unknown-linux-gnu` | ubuntu-24.04-arm | same | same |
| linux-x64 musl | Alpine clang default (`x86_64-alpine-linux-musl`) | SL ci.yml linux-musl (alpine:edge container) | none (flags only) | SL .github/workflows/ci.yml:467-530; GF cmake/llvm.cmake:324-328 (musl detected through `/lib/ld-musl-*.so.1`) |
| macos-arm64 | `arm64-apple-macos14.0` (`CMAKE_OSX_ARCHITECTURES arm64`, `CMAKE_OSX_DEPLOYMENT_TARGET 14.0`) | macos-15 runner, M4 | GF cmake/llvm.cmake | GF cmake/llvm.cmake:214-215 |
| macos-arm64 / macos-x86_64 from Linux or Windows ("Go method") | `${STXMAC_ARCH}-apple-macos14.0` | NUC / Windows | SL cmake/macos-from-linux.cmake (GF presets `macos-*-from-linux`) | SL cmake/macos-from-linux.cmake:91-97; GF CMakePresets.json:37-63 |
| windows-x64 | `x86_64-pc-windows-msvc` (`--target` via `CMAKE_<LANG>_COMPILER_TARGET`) | windows-2022/2025 | GF cmake/llvm-windows-msvc.cmake + -own.cmake (`GUI_FORMS_MSVC_RUNTIME=OWN`) | GF cmake/llvm-windows-msvc.cmake:72,159-160 |
| windows-arm64 | `aarch64-pc-windows-msvc`, `CMAKE_SYSTEM_PROCESSOR ARM64` | windows-11-arm natively; windows-2022 cross (x64→arm64) | same with `GUI_FORMS_WINDOWS_ARCH=arm64`; TH llvm-windows-arm64.cmake | GF llvm-windows-msvc.cmake:74-76; GF native.yml:1352-1460 (native-cross job) |
| windows-stx (planned) | `<arch>-stx-windows-msvc` | none yet (needs gf2) | SL cmake/windows-msvc-own.cmake reads env `GUI_FORMS_WINDOWS_TARGET` | SL cmake/windows-msvc-own.cmake:107-118, 351-355; SL src/hosted/windows/windows_arch.cmake:41-51 |
| freebsd-arm64 / freebsd-x64 | `aarch64-unknown-freebsd15.2` / `x86_64-unknown-freebsd15.2` | NUC (cross); tested on stx-pi4 and stx-amd64-vm over ssh | TH llvm-freebsd-target.cmake; GF cmake/llvm-freebsd.cmake | TH llvm-freebsd-target.cmake:80-86; GF native.yml:1494-1592 |
| haiku-x64 | `x86_64-unknown-haiku`, libstdc++ shared, everything `-fPIC` | NUC (cross) | TH llvm-haiku-target.cmake, GF cmake/llvm-haiku.cmake | TH llvm-haiku-target.cmake:29-49; GF cmake/llvm.cmake:260-275 |
| wasm32-emscripten | emsdk 7.0.3 clang (its own snapshot, not ours) | NUC | GF cmake/emscripten.cmake | GF cmake/emscripten.cmake:10-28 |
| MinGW-w64 (`*-w64-windows-gnu`) | supported in CMake branches only; no CI job builds products with it | — | GF CMakeLists.txt:89-99,268-270; Hardening.cmake:85-87; CAbi.cmake:301-322 | [F] TC's recipe builds only the *compiler* for a MinGW host; products target `*-pc-windows-msvc -rtlib=platform` (TC recipe/windows-mingw.cmake) |

Host versus target [F]:
- Every Linux and macOS CI build is native. The exceptions are FreeBSD, Haiku and macOS-from-Linux, all of which run on the NUC.
- Windows arm64 builds either natively or cross from x64 Windows. A cross build takes its code generators from a native tree through `--host-tools` (GF native.yml:1460; GF cmake/HostTools.cmake:1-17).
- A Mac can cross-build to Windows x64 through `tools/own_runtime.py`'s wrapper, which writes a cross toolchain file (GF cmake/HostTools.cmake:5-6; GF tools/own_runtime.py:45-49, 236-310).
- Neither Xcode nor MSVC is ever the compiler. On Windows nothing reads MSVC or the Windows SDK, because the OWN runtime points `-Xmicrosoft-*-root` at an empty directory (GF cmake/llvm-windows-msvc-own.cmake:116-120).

### 1.2 CPU baseline, ABI, deployment floors

| Item | Value | Citation |
|---|---|---|
| `-march`/`-mcpu`/`-mtune` on shipped code | **None, anywhere.** x86-64 uses clang's default baseline (SSE2), and arm64 uses the default armv8-a ("No -march", owner 2026-12-05, D3) | TH harness/cmake/llvm-windows-target.cmake:6-7; GF cmake/llvm-windows-msvc.cmake:47; git-grep of all eight trees found no `-march` in shipped configurations |
| Wider SIMD | Per-function target attributes only, never a command-line `-mavx2`. Examples: stx_fft's avx2_fma kernels, and kernels compiled once per tier | SL CMakeLists.txt:1440-1446, 1545, 1628 |
| Measured-only ISA profiles | stx_skia `STX_SKIA_ISA` = baseline (shipped) \| scalar \| x86-64-v2 \| x86-64-v3; scalar on arm64 uses `-march=armv8.5-a+nosimd` | SX stx_skia/CMakeLists.txt:26-36; SX stx_skia/cmake/isa.cmake:24-40 |
| Web SIMD | `-msimd128`; stx_skia's web baseline adds `-msse4.1` (emulated); `-pthread -fwasm-exceptions -sSUPPORT_LONGJMP=wasm` | GF cmake/emscripten.cmake:15-22 |
| aarch64 atomics | Outline atomics stay on: STXlib supplies its own hidden `__aarch64_*` helpers on Linux and FreeBSD arm64 and uses no compiler-rt/getauxval | SL CMakeLists.txt:421-448 |
| Frame pointers | `-fno-omit-frame-pointer` on Windows arm64, for every consumer of the toolchain | GF llvm-windows-msvc.cmake:270-271; SL CMakeLists.txt:401-419; TH llvm-windows-arm64.cmake:10-17 |
| Windows API level | `_WIN32_WINNT=0x0A00 WINVER=0x0A00 NOMINMAX` | GF CMakeLists.txt:83-88 |
| macOS floor and SDK | Deployment 14.0. SDK pinned to 15.x: the newest MacOSX15.x.sdk from CLT or Xcode via TH llvm-macos-sdk.cmake, overridable with `HARNESS_MACOS_SDK`. CI uses Xcode 16.4 (SDK 15.5) | GF cmake/llvm.cmake:168-215; GF native-platform.yml:94 |
| macOS SDK with no Apple files (Go method) | Sysroot is a build directory holding only `SDKSettings.json` (SDK version from GENERATION.json). Headers are STXlib's generated declarations. Libraries are linked by name through generated TAPI v4 stubs. `CMAKE_SYSTEM_VERSION 23.0.0` | SL cmake/macos-from-linux.cmake:1-52, 95-106; SL tools/macos_api/link_by_name.py:1-20 |
| Linux sysroot (cross) | `HARNESS_LINUX_SYSROOT`, copied by TH harness/linux_sysroot.py | TH llvm-linux-target.cmake:10-14, 62 |
| FreeBSD sysroot | FreeBSD 15.2 base pinned in TH toolchain.lock `[freebsd_sysroot]`, unpacked by freebsd_sysroot.py; on the NUC `$GF_TOOLCHAIN/targets/freebsd-<t>/sysroot` | TH llvm-freebsd-target.cmake:13-16; GF native.yml:1537-1544 |
| Linux C library floor | Ubuntu 24.04 glibc 2.39 (rt1 runtimes built there) | TC release llvm-runtimes-23.1.7-rt1 body |
| C++ runtime, every target but Haiku | LLVM libc++ 23.1.7, libc++abi, libunwind; static, PIC, hermetic | GF cmake/llvm.cmake:235-256, 276-336 |

### 1.3 Cross-compilation routes

| Route | Mechanism | Citation |
|---|---|---|
| Linux → macOS ("Go method", CrossCompileOSX policy rev 4) | SL macos-from-linux.cmake. Compile: `--no-default-config -mlinker-version=1167 -nostdinc[-nostdinc++] -isystem libc++ -isystem <resource>/include -isystem <generated API>`. Link: `--no-default-config -fuse-ld=lld --ld-path=ld64.lld -nostdlib -Wl,-adhoc_codesign -Wl,-headerpad_max_install_names` plus static libc++/abi/unwind/`libclang_rt.osx.a`. The link launcher `link_by_name.py` runs `llvm-nm` over the inputs, writes one `.tbd` per install name, and strips `-framework/-F/-lSystem/-lobjc`. Archives are created with `llvm-ar --format=darwin`. Driver script: GF tools/build_macos_from_linux.sh | SL cmake/macos-from-linux.cmake:113-238; SL macos-from-linux-rules.cmake:1-9; GF tools/build_macos_from_linux.sh:1-30 |
| macOS or Linux → Windows | GF tools/own_runtime.py writes a cross toolchain file (`cross_toolchain`), naming the Windows system and this host's clang, clang++ and lld-link. It builds static libc++ for the target, then STXlib's own_runtime project | GF tools/own_runtime.py:45-49, 203-310 |
| Windows x64 → Windows arm64 | Pinned x64 LLVM (all targets) with `HARNESS_WINDOWS_ARCH=arm64`, `--compile-only`, and host tools from the x64 test cache | GF native.yml:1352-1460; TH llvm-windows-arm64.cmake:1-9 |
| Linux → FreeBSD / Haiku | Pinned x64 clang plus a target sysroot and a target-built runtime (`llvm-23.1.7-freebsd-<proc>`). The FreeBSD runtime manifest must say "freebsd" | GF cmake/llvm.cmake:314-323; GF native.yml:1537-1584 |
| MinGW | No product route exercised. TC's `bootstrap-mingw.sh` (stage1 → mingw-w64 v13 sysroot → stage2) has never been run | TC recipe/bootstrap-mingw.sh (subagent read) |

---

## 2. Compiler flags in use

### 2.1 Language

| Flag | Where | Citation |
|---|---|---|
| `-std=c++20`, C11 via `CMAKE_CXX_STANDARD 20` / `CMAKE_C_STANDARD 11`, `EXTENSIONS OFF`, so no `gnu++20` | GF; module consumers must match | GF CMakeLists.txt:102-107; GF cmake/Module.cmake:30-36 |
| `cxx_std_20` compile features | many targets | GF CMakeLists.txt:359,408,1282… |
| `-std=c++17` | analysis tools built against LLVM (exception_facts, plugin header closure) | GF tools/exception_graph/build.sh:26; GF tools/localizable_plugin/header_closure.py:63 |
| `-fno-exceptions` | All of STXlib's runtime libraries (state, boundary, algorithms, mcp, dbus, audio, allocators). All code when `STXLIB_EXCEPTIONS=OFF`. Required by the managed safe-point profile | SL CMakeLists.txt:385-394, 443, 755, 1131, 1528, 1556, 1580, 1606, 1685, 1914-1951 |
| `-fno-rtti` | stx_skia and its tests; LLVM-linked tools (localizable plugin, stxc_rewrite, d15_rewrite) | SX stx_skia/CMakeLists.txt:62-365; GF tools/localizable_plugin/CMakeLists.txt:61; GF tools/stxc_passes/rewrite/CMakeLists.txt:28 |
| GUI.Forms itself | Exceptions and RTTI on; exceptions end at declared edges (STXC-EXC) | GF tools/check_exception_edges.py:5 |
| `-fvisibility=hidden` / `CXX_VISIBILITY_PRESET hidden`, `VISIBILITY_INLINES_HIDDEN` | GF C ABI, threading, memory, drawing objects; every STXlib library; stx_skia | GF CMakeLists.txt:368,404,424,1500-1527,2305; GF cmake/CAbi.cmake:218-219,283-284; SL CMakeLists.txt:783,1161,…; SX stx_skia/CMakeLists.txt:149-150 |
| `-fPIC` / `CMAKE_POSITION_INDEPENDENT_CODE ON` | Preset default; runtimes built PIC so that `gui_forms_abi.so` can carry them; Haiku forces `-fPIC` everywhere | GF CMakePresets.json:11; GF cmake/llvm.cmake:285-288, 266-271 |
| `-fobjc-arc` | macOS host (Objective-C++) | GF CMakeLists.txt:2333, 2392 |
| `-fno-objc-msgsend-class-selector-stubs` | ObjC/ObjC++ on macOS, because ld64.lld 23.1.7 cannot synthesize class stubs | GF cmake/llvm.cmake:225-234; SL macos-from-linux.cmake:180-182 |
| `-nostdinc++ -isystem <rt>/include/c++/v1` | every C++ compile on Linux and macOS | GF cmake/llvm.cmake:223, 312 |
| `-nostdinc -isystem <resource>/include -isystem <own crt> -isystem <own api>` | Windows OWN runtime, and macOS-from-Linux | GF llvm-windows-msvc-own.cmake:84-104; SL macos-from-linux.cmake:165-182 |
| `-stdlib=libstdc++` | Haiku | GF cmake/llvm.cmake:271 |
| `-D_LIBCPP_NO_AUTO_LINK`, `-D_CRT_STDIO_ISO_WIDE_SPECIFIERS`; libc++ configured with `_LIBCPP_NO_VCRUNTIME` | Windows | GF llvm-windows-msvc-own.cmake:89-101; llvm-windows-msvc.cmake:315-318 |
| `-Xmicrosoft-visualc-tools-root`, `-Xmicrosoft-windows-sdk-root`, `-Xmicrosoft-windows-sdk-version` | Windows driver; OWN points them at an empty directory with version 10.0.0.0 | GF llvm-windows-msvc.cmake:260-262; llvm-windows-msvc-own.cmake:116-120 |
| `-fasynchronous-unwind-tables` | `-stx-` Windows target only | SL cmake/windows-msvc-own.cmake:351-355 |
| `-mgeneral-regs-only` | STXlib trace engine source | SL CMakeLists.txt:693-694 |
| `--no-default-config` | Go-method macOS | SL macos-from-linux.cmake:165, 218 |
| `.S` assembly (ASM language, `CMAKE_ASM_COMPILER_TARGET` copied from CXX), with `-Wno-unused-command-line-argument` | STXlib exception and trace entries | SL CMakeLists.txt:640-698 |

### 2.2 Optimization and floating point

| Configuration | Flags | Citation |
|---|---|---|
| Release (every CI and deployment build) | CMake default `-O3 -DNDEBUG`, overridden only in the rows below | GF tools/ci_build.py and toolkit_configure.py:114-135 (`CMAKE_BUILD_TYPE=Release`); GF tools/profile_cache.py:43-63 |
| Debug (STXlib CI) | `-g -O1` | SL ci.yml:247-272 |
| Sanitize | RelWithDebInfo as `-O2 -gline-tables-only` (or `-g`) `-DNDEBUG` | TH harness/ci_build_steps.py:188-270 |
| TSan | `-O1 -gline-tables-only -DNDEBUG` | GF tools/abi_tsan.py:71-77 |
| Profile | `-O3 -DNDEBUG -fno-omit-frame-pointer -mno-omit-leaf-frame-pointer -gline-tables-only` | GF tools/profile_cache.py:43; GT tools/profile_hot_paths.py:52 |
| Analysis trees (exception graph, state machines) | `-O0 -DNDEBUG` | GF exception-graph.yml:256-265 |
| SDK | Release flags plus `-ffile-prefix-map=<src>=gui_forms -ffile-prefix-map=<work>=gui_forms_build` | GF tools/build_sdk.py:150-175 |
| `-ffunction-sections -fdata-sections` | Release, all targets except Apple (subsections) and MSVC-style | GF CMakeLists.txt:272-284 |
| LTO | ThinLTO via `CMAKE_INTERPROCEDURAL_OPTIMIZATION_RELEASE` with `GUI_FORMS_LTO=ON`; off by default and off for the SDK; on in the high-integrity preset and with `GUI_FORMS_CI_LTO=1` | GF CMakeLists.txt:300-317 |
| PGO, coverage | **None.** No `-fprofile-*` or `-fcoverage-mapping` in any tree; llvm-profdata and llvm-cov are never invoked | git-grep, no hits; CI subagent §K |
| `-ffp-contract=off` | Every first-party GF target under `GUI_FORMS_REFERENCE_ARITHMETIC` (CI on, deployment off); every STXlib target always; stx_skia and stx codecs always | GF CMakeLists.txt:150-160, 3918-3957, 4041; SL CMakeLists.txt:300-310; SX stx_skia/CMakeLists.txt:85,149 |
| `-fno-fast-math -fno-math-errno` | every STXlib target | SL CMakeLists.txt:309-310 |
| Forbidden (a configure check fails the build if any appears) | `-ffast-math -Ofast -funsafe-math-optimizations -fassociative-math -freciprocal-math -ffinite-math-only -fno-signed-zeros -ffp-contract=fast/on/fast-honor-pragmas -ffp-model=fast/aggressive -fdenormal-fp-math[-f32] -mdaz-ftz -fcx-limited-range` | SL CMakeLists.txt:3855-3890 |
| `-fno-strict-aliasing` | **Not used.** The plugin's cast pass enforces aliasing rules instead | GF cmake/LocalizablePlugin.cmake:41-46 |
| `-mllvm -disable-postra-machine-sink` | C++ on non-Windows, non-web targets when clang is 23.x and its banner is not `gf2+` (the workaround for LLVM #224802) | SL CMakeLists.txt:95-108; TH harness/cmake/llvm.cmake:227-243 |

### 2.3 Diagnostics

| Flag | Scope | Citation |
|---|---|---|
| `-Wall -Wextra` | GF first-party targets (`GUI_FORMS_WARNINGS`), `$<BUILD_INTERFACE>` only | GF cmake/Hardening.cmake:100-103, 116-121 |
| `-Werror` with `-Wno-error=#warnings` | `GUI_FORMS_WARNINGS_AS_ERRORS` (CI turns it on) | GF CMakeLists.txt:3969-3978 |
| `-Werror=dangling -Werror=self-assign -Werror=self-assign-field -Werror=unreachable-code -Werror=unreachable-code-return -Werror=vla -Werror=unused-result` | GF first-party | GF CMakeLists.txt:3987-4019 |
| `-Werror=thread-safety` | gui_forms_core; STXlib | GF CMakeLists.txt:1147-1148; SL CMakeLists.txt:289 |
| `-Werror=switch` | selected sources | GF CMakeLists.txt:1287 |
| `-Werror=unguarded-availability[-new]` | Apple | GF CMakeLists.txt:79-82 |
| STXlib: `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wthread-safety -Werror=thread-safety -Werror=dangling` | every STXlib target | SL CMakeLists.txt:274-298 |
| `-Wno-attributes` | stx_skia | SX stx_skia/CMakeLists.txt:150 |
| Syntax-only probes: `clang++ -std=c++20 -fsyntax-only -Wthread-safety -Werror=thread-safety` / `-Werror=dangling` | STXlib tests | SL CMakeLists.txt:2098-2110 |
| `#warning` | effect sources without the verifier print one | GF cmake/LocalizablePlugin.cmake:27-32 |
| Diagnostic format | **No `-fdiagnostics-format` or `-fcolor-diagnostics` in any build.** Tools read `compile_commands.json`, `ninja -t deps`, `ninja -t commands`, `ninja -t compdb` and `.ninja_log`, not compiler stderr | GF tools/check_cert_tidy.py:36,175; GT tools/ci_tests.py:47,397-418; TH harness/check_state_machines.py:1167; DK harness/harness/build_guard.py:83-191 |

### 2.4 Debug information

| Form | Where | Citation |
|---|---|---|
| None | Release, every shipped build | as above |
| `-gline-tables-only` / `-g` | sanitizer, TSan and profile trees; STXlib Debug | TH ci_build_steps.py:209 |
| `-fdebug-compilation-dir=.` | sanitizer and TSan trees, so that checkouts share objects | TH ci_build_steps.py:184-189; GF abi_tsan.py:71 |
| `-ffile-prefix-map` | SDK | GF tools/build_sdk.py:168 |
| Split DWARF, CodeView/PDB, dSYM | **None configured.** dsymutil is tolerated only as a driver job under `-g` | GF cmake/llvm-check-linker.cmake:70-77 |
| `/Brepro` | localizable plugin on Windows | GF tools/localizable_plugin/CMakeLists.txt:91 |

### 2.5 Hardening

| Flag | Target | Citation |
|---|---|---|
| `-fstack-protector-strong` | GF first-party; every STXlib C and C++ target. The Windows startup shim keeps `-fno-stack-protector` | GF Hardening.cmake:68-69; SL CMakeLists.txt:311-322 |
| `-fcf-protection=full` | x86-64 | GF Hardening.cmake:74-75 |
| `-mbranch-protection=standard` | Linux and FreeBSD aarch64 | GF Hardening.cmake:76-77 |
| `-Xclang -cfguard` + `/guard:cf` | Windows MSVC target | GF Hardening.cmake:88-94 |
| `-mguard=cf` + `--guard-cf` | MinGW | GF Hardening.cmake:85-87 |
| `-z relro -z now` | Linux and FreeBSD links | GF Hardening.cmake:95-96 |
| `_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_{FAST,EXTENSIVE,DEBUG}`, `_GLIBCXX_ASSERTIONS` | AUTO: EXTENSIVE in Debug, sanitized and checked-borrow builds | GF Hardening.cmake:44-64, 125-133 |
| Recorded in BMI | Stack protector and CF protection mismatches make clang refuse a module import, so hardening is `$<BUILD_INTERFACE>` only | GF cmake/Module.cmake:15-28 |

### 2.6 Sanitizers, fuzzing, profiling

| Mode | Flags | Citation |
|---|---|---|
| ASan + UBSan | `-fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer`; macOS also `-fno-sanitize=function`; LSan suppressions | TH ci_build_steps.py:188-270; GF tools/sanitizer/lsan.supp |
| STXlib ASan | `-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -g`; `stxlib_algorithms` PUBLIC `-fsanitize=address` | SL ci.yml:247-272; SL CMakeLists.txt:1518 |
| TSan | `-fsanitize=thread -fno-omit-frame-pointer`, with a TSan-built libc++ | GF abi_tsan.py:71-77; SL ci.yml |
| MSan | `-fsanitize=memory -fsanitize-memory-track-origins=2 -fno-omit-frame-pointer -g -fsanitize-ignorelist=…` | SL cmake/msan-linux.cmake:73-89 |
| libFuzzer | `clang++ -std=c++20 -stdlib=libc++ -O1 -g -fsanitize=fuzzer,address,undefined -fno-sanitize-recover=undefined` | GT fuzz-smoke.yml:117-139 |
| Runtime need | compiler-rt `asan;tsan;ubsan_minimal` + lsan + libFuzzer + profile, built in TC's recipe | TC recipe/common.cmake:80-91 |
| perf | `perf record` on frame-pointer builds | GT profile-linux.yml:266-342 |

### 2.7 Dependency output, PCH, modules, response files

| Item | Observation | Citation |
|---|---|---|
| Depfiles | CMake's Ninja generator default: `-MD -MT <obj> -MF <obj>.d` (gcc format, `deps = gcc`), stored in `.ninja_deps`. No custom-command DEPFILE anywhere | count table §6 (DEPFILE = 0 in all repos) |
| Consumers of the dependency record | `ninja -t deps`: tidy sharding, STXC gate shards, devkit build guard, devkit cache. `.ninja_deps` must exist for gates | GF tools/ci_build.py:376; SL tools/stxc_passes/gate_shards.py:19,100; DK harness/harness/build_guard.py:83 |
| Precompiled headers | GT only: `target_precompile_headers` + `REUSE_FROM` per test group; `cmake_pch.*` objects filtered when renaming mains | GT cmake/TestPrecompiledHeader.cmake:7-187; GT cmake/TestRunners.cmake:252-262 |
| C++20 named module | `import gui_forms;` via `FILE_SET CXX_MODULES`, `CXX_SCAN_FOR_MODULES ON`; needs CMake 3.28+, Ninja 1.11+ and clang-scan-deps beside clang (P1689 dyndep). Installed with `CXX_MODULES_DIRECTORY`; the BMI is never installed | GF cmake/Module.cmake:1-75; on in CI for mac/linux (`-DGUI_FORMS_BUILD_MODULE=ON`) |
| Response files | None configured explicitly. [I] CMake's Ninja generator uses `@rsp` for long link and archive lines on Windows by default | — |
| `compile_commands.json` | `CMAKE_EXPORT_COMPILE_COMMANDS=ON` on linux-x64, on Windows CI, and on analysis trees | CI subagent B1 |
| Clang plugins | `-fplugin=<gui_forms_localizable>` with `-fplugin-arg-gui_forms_localizable-root=…`, `-effects=off`, `-fplugin-arg-gui_forms_casts-root/dir/skip=…`; clang-cl spelling `/clang:-fplugin=`. Probed by building and compiling a probe unit; skipped on Windows and on cross builds | GF cmake/LocalizablePlugin.cmake:1-60, 113-118, 170-175, 352-355 |
| Pass plugins / built-in passes | `-fpass-plugin=<stxlib_managed_safepoints>` or the built-in `-mllvm -managed-safepoints-enable` (probed with check_cxx_source_compiles); `-fstx-trace`/`-fno-stx-trace` (probed with check_cxx_compiler_flag) | SL cmake/StxlibManagedProfile.cmake:1-60; SL CMakeLists.txt:666-708 |
| `-###` | The linker check runs `clang <link flags> -### -x c++ /dev/null` and parses the quoted job lines | GF cmake/llvm-check-linker.cmake:37-52 |
| Driver queries tools parse | `clang --version` (regex `clang version X.Y.Z`; vendor prefix `^gf<N> `); `ld.lld/ld64.lld --version` (regex `LLD X.Y.Z`); `-print-resource-dir`; `-dumpmachine` | GF cmake/llvm.cmake:135-147; SL CMakeLists.txt:104-106; GF llvm-windows-msvc-own.cmake:76; SX stx-windows-arm64.yml:58-60 |
| CMake compiler identity | Must identify as `Clang`. On Windows `CMAKE_CXX_SIMULATE_ID=MSVC` with `FRONTEND_VARIANT=GNU` (the Windows MSVC target is recognised this way) | GF CMakeLists.txt:89-99 |

---

## 3. Linker invocations

### 3.1 Linker flavour per platform

| Platform | Linker | How chosen | Citation |
|---|---|---|---|
| Linux / FreeBSD / Haiku | `ld.lld` from clang's own release (`/usr/lib/llvm-23/bin`), version-checked | `-fuse-ld=lld "--ld-path=<abs>"`, `CMAKE_LINKER_TYPE LLD` (CMake ≥3.29), `CMAKE_PROJECT_INCLUDE` = llvm-check-linker.cmake | GF cmake/llvm.cmake:9-27, 115-166 |
| macOS | patched `ld64.lld` (lld-23.1.7-gf1, `--version` prints "gf1 LLD 23.1.7"), fetched by TH `pinned_lld.py` with a SHA-256 check; env overrides refused | same flags | GF cmake/llvm.cmake:29-46, 56-109 |
| Windows | `lld-link` (beside clang or in Homebrew lld@23), driven through clang (`-fuse-ld=lld`, `-B<dir>`) | `CMAKE_LINKER`, `CMAKE_LINKER_TYPE LLD` | GF llvm-windows-msvc.cmake:120-162 |
| Web | emcc / wasm-ld (emsdk) | — | GF cmake/emscripten.cmake |
| Stale path repair | A cached `--ld-path` naming a missing program is replaced; the test cache records the linker by identity only | GF cmake/llvm.cmake:372-409; GF tools/test_cache.py:43-49 |

### 3.2 Link flags and libraries

| Platform | Flags / libraries (in order) | Citation |
|---|---|---|
| Linux glibc | `-fuse-ld=lld --ld-path=… -stdlib=libc++ -nostdlib++` … objects … `libc++.a libc++abi.a libunwind.a -lm` (through `CMAKE_CXX_STANDARD_LIBRARIES`, so they come last) | GF cmake/llvm.cmake:313, 329-335 |
| Linux musl | + `-rtlib=compiler-rt -unwindlib=none` | GF cmake/llvm.cmake:326-328 |
| macOS (static runtime) | `-fuse-ld=lld --ld-path=… -Wl,-adhoc_codesign -nostdlib++` + `libc++.a libc++abi.a libunwind.a` | GF cmake/llvm.cmake:246-252 |
| macOS (dylib runtime fallback) | `-L<rt>/lib -Wl,-rpath,<rt>/lib -lunwind` | GF cmake/llvm.cmake:253-256 |
| macOS Go method | `--no-default-config -fuse-ld=lld --ld-path=ld64.lld -nostdlib -Wl,-adhoc_codesign -Wl,-headerpad_max_install_names`, the runtime archives + `libclang_rt.osx.a`, and the generated `.tbd` stubs (launcher) | SL macos-from-linux.cmake:218-238 |
| Windows OWN | `-fuse-ld=lld -nostdlib -B<lld dir> -Xmicrosoft-…-root <empty> -Xlinker /NODEFAULTLIB -Xlinker /LIBPATH:<own>/lib` + every `*.lib` of libc++ (sorted) + every own-runtime `*.lib` (sorted: `stx_msvc_startup.lib`, `stxlib_msvc_runtime_static.lib`, `stxlib_msvc_runtime_module.lib`, `stxlib_libc.lib`, STXlib-generated `kernel32.lib` …) [+ `-Xlinker /lldmap`] | GF llvm-windows-msvc-own.cmake:114-173 |
| Windows MICROSOFT (legacy mode, not in CI) | `-rtlib=platform`, `/NODEFAULTLIB:` and `/DEFAULTLIB:` juggling of ucrt, vcruntime, msvcprt and libcpmt; `-lkernel32 -luser32 -lgdi32 -lwinspool -lshell32 -lole32 -loleaut32 -luuid -lcomdlg32 -ladvapi32 -loldnames` | GF llvm-windows-msvc.cmake:283-406 |
| MinGW | `-static` on every link | GF CMakeLists.txt:268-270 |
| Haiku | `-fuse-ld=lld`; shared libstdc++ | GF cmake/llvm.cmake:260-275 |
| Dead stripping (Release, linked modules only via genex on TYPE) | ELF `--gc-sections`; Mach-O `-dead_strip`; COFF `/OPT:REF` | GF CMakeLists.txt:285-299 |
| ICF | **Off, deliberately** (`/OPT:NOICF`; ELF and Mach-O pass no `--icf`). Functions whose addresses are compared must not merge | GF CMakeLists.txt:276-279, 293-296 |
| Whole-archive (the Application library pulls its archives whole into the consumer) | ELF `SHELL:-Wl,--whole-archive a.a b.a -Wl,--no-whole-archive` (SHELL: keeps groups unmerged); Mach-O `-force_load,<a>`; COFF `/WHOLEARCHIVE:<a>` | GF CMakeLists.txt:446-472; GF cmake/ApplicationPackage.cmake:120-161 |
| Static versus shared | Every library is a static archive. **Exactly one shared library ships, `gui_forms_abi`** (the C ABI, for C and C#). "A program is one module" | GF CMakeLists.txt:255-267; GF cmake/CAbi.cmake:224 |
| Export control | C ABI: Mach-O `-exported_symbols_list gf_abi_exports_macos.txt`; ELF `--version-script=gf_abi_exports.map`; COFF a `.def` source (`<name>-link.def`) and `PREFIX ""`. All generated at configure time, with `LINK_DEPENDS` set | GF cmake/CAbi.cmake:95, 268-298 |
| cmake/exports/*.map / *.exports | Generated by tools/export_annotations.py from the `GUI_FORMS_API` / `GUI_FORMS_THREADING_API` marks: glob version scripts (`_ZGVZN…*`) and Mach-O export globs. **Observed: no CMake file references them**, so no link in this tree consumes them. [I] They describe a future shared Application/Threading | GF cmake/exports/*; GF tools/export_annotations.py:15-40 |
| Versioning | `VERSION <major>.<minor>.0 SOVERSION <major>` on gui_forms_abi, giving `libgui_forms_abi.so.1` and `@rpath/libgui_forms_abi.1.dylib` | GF cmake/CAbi.cmake:286-287; GF cmake/CheckSystemImports.cmake:57 |
| Import libraries | MinGW: `llvm-dlltool -m <i386:x86-64\|arm64> -d <def> -D <dll> -l <lib>`, twice (MSVC- and GNU-named). MSVC target: `llvm-lib /nologo /machine:<x64\|arm64> …`. Executables get `/noimplib` (rules override strips `/implib:<TARGET_IMPLIB>`) | GF cmake/CAbi.cmake:301-345; GF llvm-windows-msvc-rules.cmake; SL windows-msvc-own-rules.cmake |
| Manifests | CMake's `/MANIFEST:EMBED` moved before `<LINK_FLAGS>` so that a target's `/MANIFEST:NO` wins; `gui_forms_application_identity` writes `<target>.manifest`; `CMAKE_MT=llvm-mt` | GF llvm-windows-msvc-rules.cmake:27-36; GF cmake/GUIFormsApplicationIdentity.cmake:189, 290-293 |
| Subsystem | No `/SUBSYSTEM` or `WIN32_EXECUTABLE` in the CMake text. [I] Entry and subsystem come from the STXlib startup shim (`stx_msvc_startup.lib`) | grep, no hits |
| Resources | `.rc` through `CMAKE_RC_COMPILER=llvm-rc`, with `-I` to the own API and CRT headers | GF llvm-windows-msvc.cmake:169, 277; llvm-windows-msvc-own.cmake:105 |
| Bundles | `MACOSX_BUNDLE` + `MACOSX_BUNDLE_*` + `GUIFormsApplicationInfo.plist.in` | GF cmake/GUIFormsApplicationIdentity.cmake:27-30, 306-317 |
| rpath / install names | Only the dylib-runtime fallback sets `-rpath`. Packaging rewrites install names (`install_name_tool`) and Linux packaging removes rpaths (`patchelf --remove-rpath`) | GF cmake/llvm.cmake:254; PP scripts/package-linux.py:51-52; DK package_programs.py:795-953 |
| Code signature | ld64.lld ad hoc (`-adhoc_codesign`); packagers re-sign with `codesign --force --sign -` and verify `--deep --strict` | GF cmake/llvm.cmake:243-248; PR tools/package.py:105-122 |
| Link maps | Windows `/lldmap` with `GUI_FORMS_LINK_MAP=ON` (on under Actions); ELF `-Map=` and Mach-O `-map,` named as the equivalents. Consumed by `audit_link_map.py --forbid-foreign` (no foreign zlib or libpng) | GF llvm-windows-msvc-own.cmake:34-38,64,166-168; GF native-platform.yml:651-660 |
| Symbol renaming before link | GT: `llvm-objcopy --redefine-sym=<pfx>main=<pfx>gf_test_main_<prog>` on each test's main object, so many tests link into one runner | GT cmake/TestRunners.cmake:139, 252-262 |
| Merged archives (SDK) | `libgui_forms_application.a` and `_deps.a`: Apple `libtool -static -no_warning_for_no_symbols`; elsewhere `llvm-ar -M` (MRI script `CREATE/ADDLIB/SAVE`), `--format=darwin` on Apple LTO | GF cmake/ApplicationPackage.cmake:60-110; GF cmake/MergeArchives.cmake:2-36 |
| Link order | Runtime archives last (`CMAKE_CXX_STANDARD_LIBRARIES`). STXlib's outline-atomics object precedes compiler-rt in each module. CMake repeats static libraries for cycles | GF cmake/llvm.cmake:290-293; SL CMakeLists.txt:421-446, 1222 |

---

## 4. Other LLVM and binary utilities

| Tool | Invoked by | Purpose | Citation |
|---|---|---|---|
| llvm-ar / llvm-ranlib | `CMAKE_AR/RANLIB` (Windows, Go method); MergeArchives MRI; `--format=darwin qc/q` | archives | GF llvm-windows-msvc.cmake:152-168; SL macos-from-linux-rules.cmake |
| Apple `/usr/bin/libtool` | macOS archive merge | merge | GF ApplicationPackage.cmake:77 |
| llvm-lib | C ABI import library (MSVC target) | implib | GF CAbi.cmake:335-345 |
| llvm-dlltool | MinGW C ABI implibs; STXlib generated import libraries (`kernel32.lib`…) | implib from .def | GF CAbi.cmake:306-322; SL (STXLIB_LLVM_DLLTOOL, find_program at line 144 of its Windows module) |
| llvm-rc / llvm-mt | Windows resources and manifests | RC/manifest | GF llvm-windows-msvc.cmake:155-171 |
| llvm-objcopy | GT runners (`--redefine-sym`); localizable-literal table checks (`--objcopy … --require …`) | rename/extract | GT TestRunners.cmake:139-262; GT cmake/sections/main.cmake:3444-3448 |
| llvm-nm | link_by_name.py (undefined symbols); audit_link_map.py | symbols | SL link_by_name.py; GF native-platform.yml:651 |
| llvm-objdump | opt_lint (spills, reloads, unwind), stack_frames (prologue sizes), Windows DLL import check `-p`, PP packaging, test_compare_codegen | disassembly/imports | GF native-platform.yml:620-650; GF tools/ci_build.py:46-72; GF stack_frames.py:749 |
| llvm-cxxfilt | opt_lint | demangle | GF native-platform.yml:620 |
| llvm-readobj | Windows application-identity check; CheckCAbiExports (PE export table) | headers/exports | GF tools/ci_build.py:99; GF cmake/CheckCAbiExports.cmake:39; GF find_program GUI_FORMS_LLVM_READOBJ |
| llvm-otool / llvm-install-name-tool (aliases of llvm-objdump / llvm-objcopy) | Go-method `CMAKE_OTOOL` / `CMAKE_INSTALL_NAME_TOOL` | Mach-O edits on install | SL macos-from-linux.cmake:117-153 |
| llvm-strip | `CMAKE_STRIP` (Go method); `cmake --install --strip` on Windows; PP Windows packaging | strip | SL macos-from-linux.cmake:150; GF ci_build.py:509-568 |
| GNU strip, `strip -S -x`, patchelf | PP Linux/macOS packaging | strip, rpath removal | PP scripts/package-linux.py:51-52; package-macos.py:57-174 |
| otool, install_name_tool, codesign, ditto, pkgbuild, makensis | macOS/Windows packaging, runtime proofs | bundles/installers | GF tools/prove_macos_runtime_restore.py:47-56; DK package_programs.py:17-19 |
| llvm-symbolizer | ASan/TSan jobs (checked on PATH) | stack symbolization | GT tests.yml:1142; SL ci.yml:232 |
| clang-tidy / run-clang-tidy / clang-apply-replacements | CERT gate (`cert-err58-cpp, cert-err33-c, bugprone-exception-escape`), analyzer gate (clang-analyzer-*), STXC passes; SL advisory run | static analysis | GF tools/check_cert_tidy.py:120-131; check_analyzer.py:58-63; stxc_passes.py:1205-1212 |
| libclang-cpp / libLLVM / static LLVM archives / `llvm-config` | stxc_rewrite, exception_facts, gui_forms_localizable plugin, managed_safepoints plugin, d15_rewrite; clang AST JSON readers | tools built against the compiler | GF tools/exception_graph/build.sh:9-33; GF cmake/LocalizablePlugin.cmake:304; SL CMakeLists.txt:4040-4130 |
| clang-scan-deps | CMake module scanning (GUI_FORMS_BUILD_MODULE) | P1689 | GF cmake/Module.cmake:7-9 |
| clang-format | kept in the toolchain, **never invoked** | — | CI subagent §K |
| llvm-cov / llvm-profdata | kept, **never invoked** | — | same |
| dsymutil / lipo / signtool / windres / xwin / MSVC link | **never invoked** | — | same |
| ccache | `CMAKE_<LANG>_COMPILER_LAUNCHER`, `CCACHE_COMPILERCHECK=content`, `CCACHE_SLOPPINESS=pch_defines,time_macros,locale`, remote `file:/gf-cache/ccache` on the NUC | compile cache | GF native-platform.yml:342-370; TH runner/nuc/image/Containerfile.runner-cache:25-35 |
| perf | profile-linux | sampling | GT profile-linux.yml:337-342 |

---

## 5. Our patches to LLVM (toolchain-cache)

[F] One llvm cut is published, `llvm-23.1.7-gf1`. It has a single asset, macos-arm64 (`llvm-23.1.7-gf1-macos-arm64.tar.zst`, 45,705,769 B, sha256 1f451cec…, patch-set digest 23ab740c…). gf2 exists only on TC branches and has never been built. TC has no workflows: every cut is a manual `recipe/build.sh`. Linux CI compiles with LLVM's **official** `LLVM-23.1.7-Linux-{X64,ARM64}.tar.zst`, and Windows with the official `clang+llvm-23.1.7-*-pc-windows-msvc`. The `[toolchain."linux-*"/"windows-*"]` gf1 entries in TH harness/toolchain.lock:119-222 are `PLACEHOLDER`. The macOS linker is a separate pin, `lld-23.1.7-gf1` (ld64.lld only, five lld-macho patches; TH toolchain.lock:41-49).

| # | Cut | Origin | Effect | Tool | Invocation that depends on it |
|---|---|---|---|---|---|
| 0001 | gf1 + lld-gf1 | PR #225055 (open) | `UnwindInfoSection::addSymbol` skips symbols in empty sections. Without it a duplicate encoding-0 `__unwind_info` entry made C++ exceptions abort | ld64.lld | every macOS link (GF cmake/llvm.cmake:29-46); `check_unwind_unique.py` gate |
| 0002-0004 | gf1 + lld-gf1 | #233911, #234006, #233895 | chained-fixup page-straddle, stride-4 alignment and page-index-overflow errors | ld64.lld | macOS links |
| 0005 | gf1 + lld-gf1 | #224466 | an alt-entry symbol at the same address stays with its atom (fixes reordering and ICF) | ld64.lld | macOS links |
| 0006 | gf1 | #238485 backport | chained-fixup writes through memcpy (removes UB) | ld64.lld in the gf1 package | not in lld-gf1 |
| 0007 | gf1 | #212297 | EarliestEscapeAnalysis treats objects as captured in functions that call returns-twice (setjmp/longjmp) | LLVM Analysis (GVN/DSE/MemCpyOpt) | libpng/libjpeg setjmp in stx/Skia (codegen change) |
| 0008 | gf1 | #232823 | libunwind clears `_isSignalFrame` before a compact step | libunwind | static libunwind in every program |
| 0009 | gf1 | #247844 backport | AArch64 CATCHRET continuation materialized before PEI, so x0 is not clobbered | AArch64 backend | windows-arm64 funclets driven by STXlib's `__CxxFrameHandler3` |
| 0010 | gf2 only | PR #224812 (issue #224802) | post-RA machine sinking no longer sinks into EH pads | CodeGen | replaces `-mllvm -disable-postra-machine-sink` (SL CMakeLists.txt:95-108; TH llvm.cmake:227-243, keyed on the banner `^gf([2-9]…) `) |
| 0011 | gf2 only, ours | "`<arch>-stx-windows-msvc` target" | When the vendor is `stx` in an MSVC environment, the MS C++ ABI uses Itanium-style landing pads instead of funclets: personality `__stx_personality_v1`, throw = `__cxa_allocate_exception` + `__stx_throw(obj, ThrowInfo)`, rethrow `__stx_rethrow`, catch via `__cxa_begin_catch/__cxa_end_catch`, catch clauses as comdat `__stx_catch.<flags>.<TypeDescriptor>` `{i32 flags, imagerel TD}` in `.xdata` | clang CodeGen | SL cmake/windows-msvc-own.cmake:107-118 (env `GUI_FORMS_WINDOWS_TARGET`), :351-355 (`-fasynchronous-unwind-tables`); SL src/hosted/exceptions (runtime); SL windows_arch.cmake:41-51 |
| 0012 | gf2 only, ours | `-fstx-trace` | Driver flag `-f[no-]stx-trace`; attributes `[[clang::stx_untraced]]` and `[[clang::stx_kernel]]`; IR attributes `"stx-trace"` and `"stx-kernel"`; late MachineFunction passes X86StxTrace and AArch64StxTrace. In functions of ≥32 instructions (or loops), entry and every exit test `stx_trace_word` and branch cold to `stx_trace_enter/leave/leave_to/leave_frame` (scratch r11/x17). Kernel functions are never traced and are diagnosed if they call non-kernels | clang driver + backends | SL CMakeLists.txt:666-708 (`check_cxx_compiler_flag(-fstx-trace)`), 1155, 3362-3367; `.S` entries_{x64,arm64} |
| 0013 | gf2 only, ours | SLP reorder tie-break | `TreeEntryCompare` falls back to `Idx` so that output does not depend on the host STL's heap order (macOS-built and Linux-built clang emitted different code) | SLPVectorizer | cross-host byte identity (memory "Equivalence by bytes") |
| ext | gf2 only, ours (static extension, not a patch) | managed_safepoints (`LLVM_EXTERNAL_PROJECTS`, `Extension.def`) | `BoundariesPass` at PipelineStart; `SafepointsPass` at OptimizerLast/FullLTO-last. Polls loops (costed, strip-mined, interval 16384), function entry and foreign-call brackets; clones linkonce callees to `.stxlib_managed`; marks section `stxlib_managed_text` / `__TEXT,__stxmanaged` / `.text$stxmanaged_m`; requires `-fno-exceptions` | clang, opt, lld LTO | SL cmake/StxlibManagedProfile.cmake:1-60 (`-mllvm -managed-safepoints-enable` probe, else `-fpass-plugin=`); `STXLIB_MANAGED_PROFILE_LTO_BACKEND`; SL CMakeLists.txt:4040-4130 builds the plugin as an ExternalProject |

TC build recipe (gf1) [F]:
- `LLVM_ENABLE_PROJECTS=clang;lld;clang-tools-extra`, targets AArch64 and X86.
- Shared libLLVM and libclang-cpp, with plugins on; assertions off.
- zlib, zstd, libxml2 and the other optional dependencies are off.
- Vendor `gf1`.
- Distribution components: clang, lld, clang-tidy, clang-format, clang-scan-deps, clang-apply-replacements, and the llvm-{ar,ranlib,lib,dlltool,nm,objdump,objcopy,strip,readobj,readelf,size,symbolizer,profdata,cov,dwarfdump,cxxfilt,link,rc,config} tools; dsymutil on macOS.
- compiler-rt: builtins, asan, tsan, ubsan_minimal, libFuzzer and profile.
- Packaging is deterministic (tar.zst, 350 MB gate) with a `toolchain.json`.

Citation: TC llvm/23.1.7/recipe/common.cmake:14-91, macos.cmake, package.py.

---

## 6. Build generators and executors

### 6.1 CMake files and constructs per repository

Counts are of git-tracked `CMakeLists.txt`, `*.cmake` and `*.cmake.in` files. Construct columns count occurrences in those files.

| Repo | files | lines | add_custom_command | add_custom_target | add_executable | add_library | add_test | file(GENERATE) | configure_file | FetchContent | ExternalProject | try_compile | check_*_compiles/flag | PCH | CXX_MODULES | install(EXPORT) | install(TARGETS) | `$<` genex | execute_process | min CMake |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GF | 59 | 12,245 | 23 | 6 | 36 | 82 | 14 | 7 | 6 | 3 | 5 | 14 | 1 | 0 | 8 | 12 | 20 | 230 | 26 | 3.25 (Module 3.28; LINKER_TYPE 3.29) |
| GT | 67 | 10,040 | 7 | 7 | 752 | 16 | 833 | 2 | 0 | 0 | 0 | 0 | 1 | 2 | 5 | 0 | 0 | 166 | 27 | 3.24–3.28 |
| SL | 26 | 6,274 | 2 | 2 | 114 | 49 | 149 | 0 | 0 | 1 | 2 | 5 | 7 | 1 | 0 | 3 | 2 | 129 | 13 | 3.24 |
| SX | 38 | 3,037 | 0 | 0 | 157 | 32 | 160 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 11 | 15 | 49 | 6 | 3.24 |
| TH | 16 | 1,115 | 4 | 0 | 5 | 1 | 5 | 0 | 0 | 0 | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 13 | 7 | 3.25 |
| PR | 1 | 192 | 4 | 1 | 6 | 2 | 2 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 3.25 |
| DK | 17 | 2,009 | 11 | 3 | 19 | 7 | 19 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 15 | 9 | 3.25 |
| PP | 10 | 1,703 | 6 | 6 | 49 | 8 | 84 | 0 | 2 | 14 | 0 | 0 | 1 | 0 | 0 | 0 | 3 | 30 | 2 | 3.25 (vendored 2.8–3.24) |

The GF top level alone is `CMakeLists.txt` at 4,083 lines. Its largest modules are GUIFormsForms 532, GUIFormsThemeBakes 460, CAbi 450, LocalizablePlugin 439, llvm-windows-msvc 418, GUIFormsApplicationIdentity 410, llvm 409 and Stx 375. Python is the second build language: GF has 282 `.py` files, SL 118, TH 168 and DK 96. Python is used for wrappers, gates, packers and generators.

### 6.2 Constructs that carry real logic

| Construct | What it does | Citation |
|---|---|---|
| Host tools built during the build and run as generators | gui_forms_form_compiler, form_compiler_lab, stock_icon_generator, theme_check, icon_tool, helpbook_compiler, lamp_keys, stx_fontpack_tool. In a cross build they are IMPORTED from `GUI_FORMS_HOST_TOOLS_DIR` (a native tree recorded in `gui_forms_host_tools.cmake`) | GF cmake/HostTools.cmake:1-195 |
| Form/control documents → C++ headers | `gui_forms_add_form/_add_control/_add_form_schema`: custom commands run the form compiler with `OUTPUT` headers and `USED_BY` sources | GF cmake/GUIFormsForms.cmake:303-524; CMakeLists.txt:3266-3457 |
| Theme packages | theme_check stamps; packages embedded through `cmake -P` scripts; theme bakes generated from a header | GF cmake/GUIFormsThemes.cmake:112,158; GUIFormsThemeBakes.cmake:206; embed_theme_packages.cmake, embed_theme_bakes.cmake |
| Font pack | `stx_fontpack_tool pack` then `embed` produce records compiled into Core | GF cmake/FontPack.cmake:72-90 |
| Generated record sources via `cmake -P` | bundled font manifest, font substitution, Gallery page sources, snapshot PNG embedding, help books | GF CMakeLists.txt:566,675,715,1409,2887,3105,3223 |
| Application identity | the icon tool writes .ico/.icns/.rc/.manifest and plist values per target | GF cmake/GUIFormsApplicationIdentity.cmake:189-410 |
| Consumer shield | generated headers that guard against consumer macros | GF cmake/ConsumerShield.cmake:37 |
| Nested configure-time build | the stx package is configured, built and installed by `execute_process(cmake -S/-B/--build/--install)` during GF's configure, with a build-time re-run target. FetchContent of the stx source pinned in stx.lock | GF cmake/Stx.cmake:128-133, 268-314 |
| ExternalProjects | the localizable Clang plugin (built against the compiler's LLVM, outside the project's flags); the STXlib managed_safepoints plugin | GF cmake/LocalizablePlugin.cmake:304; SL CMakeLists.txt:4106 |
| Configure-time probes | plugin build and probe compile; `-fstx-trace`; managed-safepoints built in; Windows arm64 detection; `-###` linker check; clang/lld `--version` | above |
| Configure-time policy checks | STXlib float discipline over every target's `COMPILE_OPTIONS`; exception flags; libc++ identity; linker identity | SL CMakeLists.txt:3855-3890; GF cmake/llvm-check-linker.cmake |
| Toolchain rule overrides | `CMAKE_USER_MAKE_RULES_OVERRIDE` rewrites link and archive rule strings (Windows `/noimplib`, manifest order; darwin-format archives) | GF llvm-windows-msvc-rules.cmake; SL macos-from-linux-rules.cmake |
| Link launcher | `CMAKE_<LANG>_LINKER_LAUNCHER` = link_by_name.py (rewrites the link command) | SL macos-from-linux.cmake:231-236 |
| `CMAKE_TRY_COMPILE_PLATFORM_VARIABLES` propagation | GUI_FORMS_LLD, HARNESS_MACOS_SDK, GUI_FORMS_WINDOWS_ARCH, STXMAC_* | GF cmake/llvm.cmake:162,213; llvm-windows-msvc.cmake:95; SL macos-from-linux.cmake:66 |
| Test cache description | at configure time writes `description.cmake` (each target's raw usage requirements, genexes intact); at generate time writes `locations.cmake` via file(GENERATE). The consumer rebuilds IMPORTED targets from these | GF cmake/TestCache.cmake:1-30 |
| Test runners | GT: up to 752 test programs, mains renamed by llvm-objcopy and linked into runners; PCH REUSE_FROM groups | GT cmake/TestRunners.cmake; TestPrecompiledHeader.cmake |
| Install/export | GUIFormsTargets + Module export with CXX_MODULES_DIRECTORY; GUIFormsConfig.cmake.in (264 lines) re-includes HostTools, LocalizablePlugin and the llvm toolchain with `pinned_lld/` and `harness/` copied into lib/cmake/GUIForms | GF cmake/GUIFormsConfig.cmake.in; install destinations lib/cmake/GUIForms/{pinned_lld,harness} |
| Presets | version 6: base (Ninja, llvm.cmake, Release, PIC), high-integrity[-without-c-abi], macos-{arm64,x86_64}-from-linux; test presets filter on label `high_integrity` | GF CMakePresets.json |
| CTest | labels (`reference_arithmetic`, `high_integrity`), `-LE`, `--timeout 60`, `--output-junit`, `-R` filters | GT tools/ci_tests.py:78, 688-696 |
| External build systems | PP builds codecs with Meson 1.12.1 and NASM 3.02 from CMake (ImportFormats.cmake reads `CMAKE_C_FLAGS(_RELEASE)`) | PP cmake/ImportFormats.cmake:20; PP scripts/windows_build_tools.json |

### 6.3 Ninja features relied on

| Feature | Use | Citation |
|---|---|---|
| gcc depfiles / `.ninja_deps` | every compile; queried by `ninja -t deps` | §2.7 |
| dyndep | C++20 module scanning (CMake ≥3.28 with Ninja ≥1.11) | GF cmake/Module.cmake:7 |
| `-k 0` | keep going (`cmake --build … -- -k 0`); GT compile shards use `ninja -C … -k 0` batches | GF tools/ci_build.py:509; GT tools/ci_tests.py:520,673 |
| `ninja -t commands`, `-t compdb` | shard object lists; Windows own-runtime link audit; state-machine checks | GT ci_tests.py:397-418; SL windows_own_runtime.py:30,445; TH check_state_machines.py:1167 |
| `.ninja_log` | phase timing (ninja_phases.py), evidence artifacts | GF tools/ci_build.py:172 |
| Pools, restat | none configured (JOB_POOL = 0) | count table |
| `CMAKE_ADD_CUSTOM_COMMAND_DEPENDS_EXPLICIT_ONLY=ON` | analysis checked trees | GF exception-graph.yml:524-540 |

### 6.4 Wrapper scripts

| Script | Role | Citation |
|---|---|---|
| GF tools/ci_build.py (+ toolkit_configure.py, TH ci_build_steps.py) | configure (the full -D set in the CI report §B1), build, gates, install, installed-prefix checks, reference examples, test-cache pack; flags `--sanitize`, `--compile-shard k/n`, `--defer-gates`, `--gates-only`, `--host-tools`, `--compile-only`, `--install-only` | GF tools/ci_build.py:256-568; toolkit_configure.py:114-226 |
| GF tools/configure_deployment.sh | deployment configure (reference arithmetic OFF) | GF tools/configure_deployment.sh:37-47 |
| GF tools/test_cache.py | pack/publish the test cache (§7) | GF tools/test_cache.py:1-60 |
| GF tools/own_runtime.py; SL tools/windows_own_runtime.py | build static libc++ plus STXlib's CRT/API/import libraries; cross toolchain files; audits link commands | GF own_runtime.py:66-310 |
| TH harness/linux_llvm.py, pinned_toolchain.py, pinned_lld.py, windows_toolchain.py, build_{linux,macos,freebsd}_runtimes.py, compiler_identity.py | toolchain acquisition, runtime builds, cache identity | TH harness/* |
| GF tools/abi_tsan.py, profile_cache.py, build_sdk.py, package_sdk.py, build_macos_from_linux.sh, web_ci.sh | specialised trees | as cited |
| GT tools/ci_tests.py, fetch_test_cache.py | consumer build of the tests | GT tools/ci_tests.py:643-696 |
| DK resolve_gui_forms.py, devkit_cache.py, build_guard.py, package_programs.py | SDK consumption and a guard that refuses any GUI.Forms recompilation | DK harness/harness/build_guard.py |

---

## 7. Output inventory of one full GUI.Forms build per platform

### 7.1 Libraries and programs (GF tree, CI configuration)

[F] Static archives defined, from the add_library census: gui_forms_core, gui_forms_controls, gui_forms_application (several variants), gui_forms_memory, gui_forms_threading, gui_forms_text_engine, gui_forms_prepared_text_impl, gui_forms_text_masks_impl, gui_forms_theme_bakes_all, gui_forms_touch_rules, gui_forms_plot_primitives, gui_forms_automation, gui_forms_audio, gui_forms_a661, gui_forms_skia, gui_drawing_core, gui_drawing_skia, gui_drawing_c_api, gui_drawing_raster_c_api, gui_drawing_raster_absent, gui_forms_hosted_client, gui_forms_module, gui_forms_lab, gui_forms_gallery_model, gui_forms_demo_controls, the lab models (compositor, custom_chrome, layered_material), gui_forms_abi_conformance_kit and gui_forms_application_identity_none. Host libraries: gui_forms_host_{macos,windows,linux,framebuffer,web,haiku,headless,hosted,surface}. Object libraries: gui_forms_abi_objects, gui_drawing_c_api_objects, gui_drawing_raster_c_api_objects, gui_forms_dib_frame_store_objects, gui_forms_sealed_pages_objects and gui_forms_windows_host_objects. One SHARED library, gui_forms_abi. Source: GF CMakeLists.txt and cmake/*.cmake.

[F] Executables: gui_forms_form_compiler, gui_forms_form_compiler_lab, gui_forms_stock_icon_generator, gui_forms_theme_check, gui_forms_icon_tool, gui_forms_helpbook_compiler, gui_forms_lamp_keys, gui_forms_attach, gui_forms_preview_capture, gui_forms_framebuffer_panel, gui_forms_menu_probe_windows, gui_forms_house_policy_check, gui_forms_allocation_sites_probe, gui_forms_internal_allocation_trace, gui_forms_d15_rewrite, stxc_rewrite and subdirectory_consumer_probe. GF tests add 14 tests; reference examples are built after install. GT builds 752 programs and 833 tests against the cache.

Per platform [I, from the host options and CAbi]:

| Platform | Host library | C ABI image | Extra |
|---|---|---|---|
| linux-x64/arm64 | gui_forms_host_linux (X11) [+ framebuffer] | `libgui_forms_abi.so.1` (version script) | outline-atomics object on arm64 |
| macos-arm64 | gui_forms_host_macos (ObjC++ ARC) | `libgui_forms_abi.1.dylib` (exported_symbols_list, ad hoc signed) | `.app` bundles for programs; merged `libgui_forms_application.a` through libtool |
| windows-x64/arm64 | gui_forms_host_windows (+ windows_host_objects) | `gui_forms_abi.dll` + `gui_forms_abi.lib` (llvm-lib) | `.rc`/manifest per program; `/lldmap` maps |
| web | gui_forms_host_web | none | `--js-library` link (GF CMakeLists.txt:2725-2730) |

The stx package ships as a nested build, installed under `<build>/stx-package/{stx,build}`. It contains stx_zlib, stx_png, stx_rtf2md, stx_vorbis, stx_skia and STXlib (GF cmake/Stx.cmake:268-314).

### 7.2 Generated sources

[F] Headers from forms and controls, stock icon records, the font pack and its records, theme package records, theme bakes, bundled font manifest, font substitution records, Gallery page source include, help-book `.inc`, snapshot PNG `.inc`, the consumer shield, the C ABI's `gf_abi_exports.map`, `gf_abi_exports_macos.txt` and `<name>-link.def`, the application identity `.rc`, `.manifest`, `.ico`, `.icns` and plist, and `gui_forms_host_tools.cmake`. Sources: §6.2 citations.

### 7.3 Installed SDK layout (cmake --install prefix)

| Path | Content | Citation |
|---|---|---|
| `lib/` | the static archives, merged `libgui_forms_application.a` and `libgui_forms_application_deps.a`, the C ABI library | GF ApplicationPackage.cmake:93-110 |
| `lib/cmake/GUIForms/` | Config, Targets, ModuleTargets, HostTools, LocalizablePlugin, toolchain files, `pinned_lld/`, `harness/` (llvm-macos-sdk.cmake and pinned_lld.py, so that consumers get the same SDK and linker pins) | GF install-destination census; GF cmake/llvm.cmake:34-37,176-178 |
| `lib/cxx/gui_forms/` | module interface unit `gui_forms.cppm` | GF cmake/Module.cmake:67-74 |
| `lib/gui_forms/` | the localizable plugin [I] | install census |
| `lib/pkgconfig/`, `lib/fonts/`, `bin/`, `bin/fonts/` | pkg-config file, fonts, host tools (form compiler etc.) | install census |
| `include/gui_forms/…`, `include/gui_forms/c`, `include/gui_forms_gallery` | headers | same |
| `share/licenses/GUIForms/` (39 install rules), `share/GUIForms/{abi,ledgers,program_allocator,docs/api,reference/link_page}` | notices and data | same |

Source SDK: `gui-forms-sdk-<version>-source.tar.gz`, holding the release tree, `stx/` at stx.lock and `SDK_MANIFEST.json` (pins, network and prebuilt inputs, compiler-cache release). It is reproducible: entries in name order, one fixed time, no owner. Compiler caches: `build-<rev>` pre-release assets `gui-forms-cache-{macos-arm64,windows-x64,linux-x64,linux-arm64}.tar.gz` (ccache plus cache manifest). Citation: GF tools/package_sdk.py:1-48.

### 7.4 Test cache archive

`gui_forms_test_cache-<platform>[-<kind>].tar.gz` (+ `.sha256`). Kinds: normal, sanitize, high-integrity, programs, tsan, profile. It contains `gui_forms_test_cache/`:
- `manifest.json`: commit, tree, platform, kind, compiler, settings, counts and `linker_identity`.
- `GUIFormsTestCache.cmake`: the loader, with one IMPORTED target per target.
- `settings.cmake`: a `cmake -C` initial cache holding the toolchain file, build type and flags, with lld path flags removed.
- `toolchain/`: a cross wrapper, when there is one.
- `source/`: the tree without .github.
- `build/`: each target's file, generated headers and the stx package.
- `prefix/`: the installed SDK.

It is published to the pre-release `test-cache-<commit>`. Citation: GF tools/test_cache.py:1-60; GF cmake/TestCache.cmake:1-30.

---

## The command-line surface a drop-in driver must accept

**Identity and queries.**
- `--version` must print `clang version X.Y.Z` with an optional vendor prefix (`gf<N> `). The vendor prefix is parsed as a feature gate.
- Also required: `-dumpmachine`, `-print-resource-dir` (and `--target=… -print-resource-dir`), and `-###` with job lines in the form `"…"`.
- CMake must identify the compiler as `Clang`. For the Windows MSVC target that means `SIMULATE_ID MSVC` with `FRONTEND_VARIANT GNU`, a GNU-style command line producing MSVC-ABI code.
- `-x c++ /dev/null`, `-fsyntax-only`.

**Targets.**
- `--target=` (from `CMAKE_<LANG>_COMPILER_TARGET`) for `x86_64/aarch64-unknown-linux-gnu`, `*-alpine-linux-musl`, `arm64/x86_64-apple-macos14.0`, `x86_64/aarch64-pc-windows-msvc`, `<arch>-stx-windows-msvc`, `*-unknown-freebsd15.2` and `x86_64-unknown-haiku`.
- `-arch`, `-mmacosx-version-min=` / `CMAKE_OSX_DEPLOYMENT_TARGET`, `-isysroot` (SDK or an SDKSettings.json-only directory, read for `LC_BUILD_VERSION`), `--sysroot`.
- `-mlinker-version=1167`, `--no-default-config`.
- `-Xmicrosoft-visualc-tools-root`, `-Xmicrosoft-windows-sdk-root`, `-Xmicrosoft-windows-sdk-version`.
- No `-march`/`-mcpu` in shipped builds. The surface must still accept `-march=armv8.5-a+nosimd`, `x86-64-v2/v3`, `-msimd128`, `-msse4.1`, `-mgeneral-regs-only` and per-function `target("avx2,fma")` attributes.

**Languages.**
- C11, C++20 (ISO, no GNU extensions), C++17 (tools), Objective-C/Objective-C++ with `-fobjc-arc`, `-fno-objc-msgsend-class-selector-stubs`, and assembler `.S` through the driver.
- `-std=`, `-fno-exceptions`, `-fno-rtti`, `-fvisibility=hidden`, `-fvisibility-inlines-hidden`, `-fPIC/-fPIE`, `-pthread`, `-fasynchronous-unwind-tables`.

**Include control.** `-nostdinc`, `-nostdinc++`, `-isystem` (ordered: libc++ headers, then resource headers, then generated OS headers), `-I`, `-D/-U`.

**Optimization.** `-O0/-O1/-O2/-O3`, `-DNDEBUG`, `-ffunction-sections`, `-fdata-sections`, `-flto=thin` (through CMake IPO), `-ffp-contract=off`, `-fno-fast-math`, `-fno-math-errno`, `-fno-omit-frame-pointer`, `-mno-omit-leaf-frame-pointer`.

**Hardening.** `-fstack-protector-strong`, `-fno-stack-protector`, `-fcf-protection=full`, `-mbranch-protection=standard`, `-Xclang -cfguard`, `-mguard=cf`.

**Debug.** `-g`, `-gline-tables-only`, `-fdebug-compilation-dir=.`, `-ffile-prefix-map=`.

**Diagnostics.**
- `-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wthread-safety`.
- `-Werror` and `-Werror=` for {dangling, self-assign, self-assign-field, unreachable-code, unreachable-code-return, vla, unused-result, thread-safety, switch, unguarded-availability[-new]}.
- `-Wno-error=#warnings`, `-Wno-attributes`, `-Wno-unused-command-line-argument`, `-Wno-deprecated-declarations`.
- Clang's thread-safety analysis and lifetime/dangling analysis must exist with the same semantics.

**Sanitizers.**
- `-fsanitize=address,undefined,thread,memory,fuzzer`, `-fno-sanitize-recover=…`, `-fno-sanitize=function`, `-fsanitize-memory-track-origins=2`, `-fsanitize-ignorelist=`.
- The runtimes and symbolizer that go with them.

**Dependencies and caching.**
- `-MD -MT -MF` in gcc depfile format.
- Output that ccache in `content` mode can key on: a deterministic `-E`, plus `-c -o`.

**Modules and PCH.**
- C++20 module scanning in P1689 form (clang-scan-deps), BMI build and import.
- `-include`/PCH with CMake's `cmake_pch` flags and REUSE_FROM.
- The BMI must record and compare stack-protector, CF-protection and GNU-extension state.

**Plugins and extensions** (these must become native capabilities):
- `-fplugin=` with `-fplugin-arg-<name>-<k>=<v>`: the localizable-literal table (`.gfloc`), the effect verifier and the cast pass.
- `-fpass-plugin=`.
- `-mllvm -managed-safepoints-enable`, `-mllvm -managed-safepoints-{interval,lto,aware}`, `-mllvm -disable-postra-machine-sink`.
- `-f[no-]stx-trace`, `[[clang::stx_untraced]]`, `[[clang::stx_kernel]]`.
- The `-stx-` vendor exception ABI.

**Web.** Emscripten stays emsdk's own compiler (`-fwasm-exceptions`, `-sSUPPORT_LONGJMP=wasm`, `--js-library`) unless MIR takes wasm too.

## The linker and utility surface

**Linker selection.**
- `-fuse-ld=lld` together with `--ld-path=<abs>`. The linker must report `LLD X.Y.Z` equal to the compiler's release.
- Three flavours chosen by program name: `ld.lld` (ELF), `ld64.lld` (Mach-O) and `lld-link` (COFF, reached through the driver with `-B<dir>` and `-Xlinker`).
- `-Wl,` and `LINKER:` spellings of all flags below.

**ELF.**
- `--gc-sections`, `--whole-archive/--no-whole-archive`, `--version-script=` (glob patterns over mangled names), `-z relro -z now`, `-Map=`, `-static` (MinGW), `-rpath`, `-soname` (via SOVERSION), `--guard-cf` (MinGW).
- Driver link flags: `-stdlib=libc++ -nostdlib++ -nostdlib -rtlib=compiler-rt -unwindlib=none -lm`.
- Archive order: runtime archives last.
- ThinLTO bitcode inputs.

**Mach-O.**
- `-dead_strip`, `-force_load,<a>`, `-exported_symbols_list`, `-adhoc_codesign`, `-headerpad_max_install_names`, `-map,`, `-platform_version` (from the driver), `-rpath`, install names `@rpath/libX.N.dylib`.
- TAPI v4 `.tbd` stubs as link inputs, and objc_msgSend selector-stub synthesis.
- Duplicate-free `__unwind_info`; chained fixups (patches 0001-0006 are requirements, not options).
- ICF must not be performed.

**COFF.**
- `/NODEFAULTLIB`, `/LIBPATH:`, `/WHOLEARCHIVE:`, `/OPT:REF`, `/OPT:NOICF`, `/guard:cf`, `/MANIFEST:EMBED` and `/MANIFEST:NO` (last one wins), `/noimplib`, `/implib:`, `/lldmap`, `.def` inputs, resource `.res` inputs.
- Entry and subsystem come from STXlib's startup objects.
- The image must import no CRT DLL.

**Archiver.**
- `ar qc/q` with `--format=darwin`, ranlib, and MRI scripts (`-M`: CREATE, ADDLIB, SAVE).
- Apple-libtool-equivalent `-static` merge.
- `llvm-lib /nologo /machine:`.
- `llvm-dlltool -m {i386:x86-64,arm64} -d -D -l`.

**Object utilities.**
- `objcopy --redefine-sym` (ELF, Mach-O and COFF objects).
- `nm` (undefined symbols of objects and archives, parsed text).
- `objdump` (disassembly parsed by opt_lint and stack_frames; `-p` imports).
- `readobj` (PE exports and identity).
- `cxxfilt`, `strip` / `install --strip`, `otool` and `install_name_tool` (llvm aliases).
- `symbolizer`.
- `rc` and `mt`.
- Ad hoc codesign.

**Analysis.**
- clang-tidy (CERT, bugprone-exception-escape, clang-analyzer families) over `compile_commands.json`, and clang-apply-replacements.
- A libclang-cpp/libLLVM C++ API, plus `llvm-config --cxxflags`, for stxc_rewrite, exception_facts and the plugins.
- Clang AST JSON dumps for the state-machine checks.

**Not needed today:** clang-format, llvm-cov, llvm-profdata, dsymutil, lipo, windres and MSVC tools are never invoked.

## Build-description constructs a replacement build engine must express

1. **Toolchain description as code.** The engine must express everything §1–§3 cites from the toolchain files: identity and version checks, pinned-artifact fetch with a SHA-256 check (pinned_lld), SDK selection, runtime presence checks and repair of stale cached flags. It must also carry the same settings into every probe (`CMAKE_TRY_COMPILE_PLATFORM_VARIABLES`).
2. **Configure-time probes.** check_cxx_source_compiles and check_cxx_compiler_flag (`-fstx-trace`, `-mllvm` options), `-###` link-plan inspection, and a build-and-load probe of a compiler plugin. A probe's result is a cached feature value that later rules read.
3. **Usage requirements with generator expressions.** Language-, config-, compiler- and TYPE-conditional options (`$<COMPILE_LANGUAGE:…>`, `$<CONFIG:Release>`, `$<TARGET_PROPERTY:TYPE>`, `$<BUILD_INTERFACE>` versus `$<INSTALL_INTERFACE>`, `$<TARGET_FILE>`, `$<FILTER:$<TARGET_OBJECTS>…>`). GF has 230 genex uses, GT 166 and SL 129. There are also `SHELL:` grouping, LINKER: translation, per-source `COMPILE_OPTIONS`, and directory-scope options that apply to targets defined below them only.
4. **Policy checks over the graph.** Every target's options are scanned for forbidden float flags and exception flags, and the configure fails on a hit.
5. **Host tools.** Build a tool, run it to generate sources, and re-run when its inputs change. A cross build instead imports the tool from another (native) build tree found by a recorded manifest, and the engine must express the "host tree of the same commit" relation.
6. **Custom commands** with OUTPUT, BYPRODUCTS, DEPENDS, POST_BUILD and LINK_DEPENDS, and script steps (`cmake -P`) for embedding, records and stamps. There is no DEPFILE today. A replacement should give generators real dependency output.
7. **Nested builds.** A configure-time sub-build (the stx package, built and installed during configure, then refreshed at build time) and ExternalProjects for plugins built with *different* flags and standard library than the product, sometimes against the compiler's own LLVM.
8. **Static-library-centric linking.** Whole-archive groups, archive merging (MRI or libtool), one shared library with generated export lists, implib generation, link launchers that rewrite the command (link-by-name), and rule overrides that edit the link command template (implib and manifest order).
9. **Variants of one tree.** Release, deployment (reference arithmetic off), sanitize, tsan, profile, high-integrity, LTO and analysis builds, each with distinct flags but shared sources and shared cache identity rules (`-fdebug-compilation-dir=.`, prefix maps, compiler identity by content hash).
10. **C++20 modules** (scan → dyndep → BMI → import) and PCH reuse across many targets.
11. **Export and import of built trees.**
    - Install/export of targets, with module file sets.
    - A package config that re-imports the toolchain rules.
    - The test cache: a serialized description of every target's raw usage requirements, re-materialized as IMPORTED targets in another repository, plus a `-C` settings file with machine paths removed and the linker recorded by identity.
12. **Executor queries tools depend on.** The dependency database (`-t deps`), the command list (`-t commands`), the compilation database (`-t compdb`, `compile_commands.json`), the build log with timings (`.ninja_log`) and keep-going (`-k 0`). Sharding runs over object lists (`--compile-shard k/n`), and gate sharding uses per-object dependency counts.
13. **Test description.** 833 tests in GT, with labels, timeouts and filters; JUnit output; xvfb wrapping on Linux; runner programs assembled from many mains.
14. **Foreign build systems invoked from the graph.** Meson and NASM (Plan Paint codecs) and emsdk, which read the active C flags.

[I] What constrains MIR most:
- One driver must present Clang's identity to CMake, including MSVC-simulating GNU mode on Windows.
- It must provide three linkers bit-compatible with lld's flags and with the six lld-macho fixes.
- It must turn four Clang-plugin or pass mechanisms into native capabilities: localizable literals and the effect and cast passes, managed safe-points, stx-trace and the stx Windows EH ABI.
- It must keep floating point uncontracted and output deterministic across hosts (patch 0013).
- The build engine must model host-tool imports, nested configure-time builds and the serialized test-cache target description, since these carry most of the non-flag logic.
