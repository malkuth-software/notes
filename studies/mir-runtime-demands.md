# MIR: what libc++, the C library and the compiler runtime demand of the compiler and linker

2026-12-23. Research only: text search and reading. Nothing was compiled, built, linked or run on
this machine, and nothing was changed except this file.

**Marking.** **[O]** = observed in a file read here, with its path and line. **[M]** = measured by
someone else and recorded in a file read here (the file is named). **[K]** = from my own knowledge of
LLVM, the platform ABIs or the tools, not checked against the pinned source. Every [K] needs checking
against the 23.1.7 tarball or a build machine before a coding brief relies on it.

## 0. Sources read

| What | Where | Version/commit |
|---|---|---|
| libc++ headers and sources, 23.1.7 | `~/Developer/work/own-libc-win/llvm-src/libcxx` (`include/__config:39` defines `_LIBCPP_VERSION 230107`) | 23.1.7 |
| llvm-libc, 23.1.7 | `~/Developer/work/own-libc-win/llvm-src/libc` | 23.1.7 (same tree) |
| libc++ 22.1.8 | `~/Developer/work/winapi_inputs/llvm-project-22.1.8.src/libcxx`; `/opt/homebrew/opt/llvm@22/include/c++/v1` (`__config:33` = `220108`) | 22.1.8, compared only |
| **Not available locally** | libc++abi, libunwind, compiler-rt, clang, lld sources of 23.1.7 | every claim about them is [K] or read through STXlib's notes |
| toolchain-cache | `gh api repos/malkuth-software/toolchain-cache` (read-only), main at `381e9f003` (2026-12-09); `llvm/23.1.7/{series.toml,TOOLCHAIN.md,recipe/*}`; releases `llvm-23.1.7-gf1`, `lld-23.1.7-gf1`, `llvm-runtimes-23.1.7-rt1` | gf1 |
| template_harness | `~/Developer/work/windows-stx/template_harness` at `b2c2c01` (2026-12-22): `harness/toolchain.lock`, `compiler_identity.py`, `runtime_recipe.py`, `cache_manifest.py`, `windows_toolchain.json`, `ci_build_steps.py` | |
| STXlib | `~/Developer/work/windows-stx/stxlib` at `1fdfc66d` (2026-12-22) | |
| GUI.Forms | `~/Developer/work/windows-stx/gui_forms` at `d89ec800f` (2026-12-21) | |
| Own-libc study and its stage-1 inventory | `~/Developer/work/own-libc/STUDY.md`, `INVENTORY.md` (measured on the NUC, 2026-12-13), `patches/0010-0024` | |

---

## 1. Which libraries are used, and from where

### 1.1 The owner's rule and how far it is implemented

The rule (owner, 2026-12-13, `work/refactor/DECISIONS.md:485`): "every platform shall use our own
libc++ and our own libc, behind the stxlib shim that replaces much of it. every one. the sanitizers
are the only part. their interceptors need porting. we port it." Later rulings (STUDY.md, "Owner
rulings" and "The whole of it") narrowed "our libc" to (1) llvm-libc's pure half, audited, as the
fallback and the math oracle, and (2) a thin C ABI shim in STXlib carrying only the names compilers
and runtimes require (startup/exit, errno, abort, atexit, malloc→stx_minmallocpp,
`__cxa_thread_atexit`, `dl_iterate_phdr`); OS services become STXlib services. "llvm-libc is the
audited fallback for gaps and the test oracle for math; it is not a base."

State per platform today [O unless marked]:

| Platform | C++ library | C++ ABI library | Unwinder | C library | Compiler builtins | Startup objects | State of the rule |
|---|---|---|---|---|---|---|---|
| **Linux x86-64/arm64 (glibc)** — the NUC, CI | libc++ 23.1.7, static PIC hermetic (`runtime_recipe.py:71-84,134-143`), built by `build_linux_runtimes.py` or the published `llvm-runtimes-23.1.7-rt1` assets (`toolchain.lock:59-73`) | libc++abi 23.1.7 static, **or STXlib's own exception runtime** standing in for its exception members (`stxlib/CMakeLists.txt:610-650`, `src/hosted/exceptions/selection.hpp:22`) | libunwind 23.1.7 static (`LIBCXXABI_USE_LLVM_UNWINDER=ON`), or STXlib's runtime; when neither, `libgcc_s.so.1` linked explicitly (`stxlib/CMakeLists.txt:1219-1224`) | **host glibc 2.39**, dynamic (`toolchain.lock:65`; INVENTORY §1: every program has `PT_INTERP` and `DT_NEEDED` on `libc.so.6`, `libm.so.6`, `libgcc_s.so.1`, `ld-linux-x86-64.so.2`) [M] | **libgcc / libgcc_s** (`__divti3@GCC_3.0`) [M, INVENTORY §2.1] — the official LLVM release's driver default on `*-linux-gnu` [K] | **gcc's** `crt1.o`/`crti.o`/`crtbegin.o` (`_ITM_*`, `__gmon_start__`) [M] | Not yet. Stage 1 (llvm-libc, static-pie, compiler-rt builtins/crt) is designed and patched (patches 0010-0024) but not built |
| **Linux (musl)** | as above with `-DLIBCXX_HAS_MUSL_LIBC=ON` (`runtime_recipe.py:140`) | same | same | host musl | compiler-rt (`-rtlib=compiler-rt -unwindlib=none`, `gui_forms/cmake/llvm.cmake:326-327`) | musl's | to be dropped (STUDY §2.4) |
| **macOS arm64 (native, M4)** | libc++ 23.1.7 static hermetic, `LIBCXX_ENABLE_VENDOR_AVAILABILITY_ANNOTATIONS=OFF` (`runtime_recipe.py:124-131`), asset `llvm-23.1.7-macos14-arm64.tar.xz` (`toolchain.lock:52-57`) | libc++abi static or STXlib's runtime | libunwind static or STXlib's runtime | **libSystem** (dynamic, permanent "guest" design, STUDY §2.3) | compiler-rt from the gf1 package (`recipe/macos.cmake:11-20`) | dyld; no crt1 (LC_MAIN) [K] | By design: libSystem stays; only the pure functions become ours (stage 5, not built) |
| **macOS from Linux/Windows ("Go method")** | libc++/libc++abi/libunwind 23.1.7 static, built against STXlib's generated declarations only (`stxlib/tools/macos_runtimes/build_runtimes.sh:52-68`) | same | same | libSystem, bound **by name** through per-link `.tbd` stubs written by `tools/macos_api/link_by_name.py` from `src/hosted/macos/api/install_names.json`; no Apple file read (`cmake/macos-from-linux.cmake:1-51`) | `libclang_rt.osx.a` built from compiler-rt sources by `tools/macos_runtimes/build_builtins.py` | — | Implemented; facts generated on SDK observed by "Homebrew clang version 23.1.7" (`src/hosted/macos/api/GENERATION.json`) |
| **Windows x64/arm64, own runtime** (`*-pc-windows-msvc`) | libc++ 23.1.7 static, `LIBCXX_CXX_ABI=vcruntime`, `LIBCXX_NO_VCRUNTIME=ON` (`stxlib/tools/windows_libcxx/build_libcxx.sh:59-71`, `__config_site:27-62`) | **none**: STXlib's `msvc_runtime` replaces vcruntime (`__CxxFrameHandler3`, `_CxxThrowException`, RTTI, `__ExceptionPtr*`) (`src/hosted/windows/msvc_runtime/README.md:31-53`) | Windows' own (RtlUnwindEx over `.pdata/.xdata`) [K] | **STXlib's `stxlib_libc.lib`**, kernel32 only; no ucrtbase (`src/hosted/windows/libc/README.md:1-10`; `cmake/windows-msvc-own.cmake:7-10`) | **none from compiler-rt**: STXlib's `windows/builtins/int128_division.c` (`__divti3`, `__modti3`, `__udivti3`, `__umodti3`) (`windows/builtins/README.md:1-12`) | STXlib's startup shim `src/hosted/windows_msvc_startup/` | **Done** for the C library (stage 4, 642 of 804 ucrtbase functions supplied, 162 proved unused, INVENTORY §6) |
| **Windows, stx target** (`<arch>-stx-windows-msvc`) | same | STXlib's own runtime (`src/hosted/exceptions`), entries `__stx_throw`, `__stx_rethrow`, `__stx_personality_v1`, `_Unwind_Resume`, `__cxa_*` (`msvc_runtime/stxlib_msvc_runtime_stx.def`) | STXlib's (`step_windows_x64.cpp`, `step_windows_arm64.cpp`) | STXlib's | STXlib's | STXlib's | **Needs a compiler with "our patch"** (`msvc_runtime/README.md:3-11`, `windows-msvc-own.cmake:107-119`); no pinned compiler has it |

### 1.2 The compilers and linkers actually pinned

| Host | Compiler | Linker | Source |
|---|---|---|---|
| macOS arm64 | gf1 clang 23.1.7 (own package, 238 MB unpacked) | patched `ld64.lld` gf1 (`lld-23.1.7-gf1`, sha256-pinned, `--ld-path`), never Homebrew's | `toolchain.lock:42-50,141-149`; `compiler_identity.py:16-19` |
| Linux x64/arm64 | **LLVM's official 23.1.7 release archive** (gf1 Linux packages are `PLACEHOLDER`, so the patch series is not in Linux CI) | `ld.lld` 23.1.7 from that archive | `toolchain.lock:81-93,151-189` |
| Windows x64/arm64 | **LLVM's official** `clang+llvm-23.1.7-<arch>-pc-windows-msvc` (no patch series, so patch 0009 is not in Windows CI either) | `lld-link` from the same archive | `windows_toolchain.json` "hosts" |
| FreeBSD, Haiku | cross from Linux with the same clang | ld.lld | `toolchain.lock:114-132`; `gui_forms/cmake/llvm.cmake:258-276` |
| WebAssembly | emsdk 7.0.3's own LLVM (out of MIR scope) | wasm-ld | `recipe/common.cmake:17-20` |

The identity a cache keys on today requires the literal string `clang version 23.1.7`
(`compiler_identity.py:82-84`; `runtime_recipe.py:241-248` refuses any other compiler for the
runtimes). MIR changes this file and the recipe digest; nothing else in the harness parses the
compiler's identity.

### 1.3 The gf1 patch series (`llvm/23.1.7/series.toml`)

| # | Upstream | Component | Changes codegen | Affects | Why (verbatim summary) |
|---|---|---|---|---|---|
| 0001 | #225055 (open) | lld-macho | no | macos-arm64 | a second no-unwind `__unwind_info` entry for an empty `__text` makes C++ exceptions abort |
| 0002 | #233911 | lld-macho | no | macos-arm64 | chained fixups straddling a page boundary: error |
| 0003 | #234006 | lld-macho | no | macos-arm64 | alignment of every chained fixup checked |
| 0004 | #233895 | lld-macho | no | macos-arm64 | too-large chained fixups: error |
| 0005 | #224466 | lld-macho | no | macos-arm64 | coincident alt entries kept with their atom |
| 0006 | #238485 | lld-macho | no | macos-arm64 | no chained-fixup writes through misaligned pointers (manual backport) |
| 0007 | #212297 | BasicAA | **yes** | all five | GVN/DSE deleted live stores in `setjmp` callers (libpng/libjpeg in Skia) |
| 0008 | #232823 | libunwind | no | linux x64/arm64, macos | clear signal-frame state after compact unwind steps (fail-fast traces out of signal handlers) |
| 0009 | #247844 | AArch64 Windows | **yes** | windows-arm64 | CATCHRET clobbers x0 before the payload store; "our `__CxxFrameHandler3` drives these funclets" |

Source tarball `llvm-project-23.1.7.src.tar.xz`, sha256 `dad1251b…6923c` (`series.toml:13-16`).
Own-libc patches 0010-0024 (`work/own-libc/patches/series-libc.toml`) are a separate llvm-libc
series, not in gf1.

Two of the nine patches are what MIR's design must carry as invariants rather than bugs to avoid:
`setjmp` return-twice semantics in alias analysis (0007) and the Windows arm64 catch-return register
contract (0009). Five are linker-side Mach-O invariants (chained fixups and compact unwind
uniqueness), which MIR's Mach-O writer must hold by construction.

### 1.4 How STXlib selects and overrides libc and libc++ per platform

| Mechanism | Where | What it decides |
|---|---|---|
| `GUI_FORMS_STATIC_CXX_RUNTIME` (set by the toolchain file only) → `STXLIB_STATIC_CXX_RUNTIME` | `gui_forms/cmake/llvm.cmake:245-256`; `stxlib/CMakeLists.txt:610-650` | On macOS arm64 and Linux x64/arm64, STXlib's exception runtime (`core.cpp`, `dwarf_frames.cpp`, `types_itanium.cpp`, `symbols_itanium.cpp`, `entries_<arch>.S`, `frames_elf.cpp` or `frames_macos.cpp`) is compiled into `stxlib_state` and its `__cxa_*`, `__gxx_personality_v0`, `_Unwind_Resume/Backtrace/GetIP` pre-empt libc++abi's and libunwind's archive members |
| `__is_target_vendor(stx)` | `src/hosted/exceptions/selection.hpp:16-24` | Windows: own exceptions only on the `stx` vendor triple |
| Version script `exports.map` (`STXLIB_EXCEPTIONS_1`) | `src/hosted/exceptions/exports.map`; `stxlib/CMakeLists.txt:770-775` | a shared `stxlib_state` exports the exception names under its own version, so another C++ runtime never binds them |
| `-nostdinc -isystem <crt/include> -isystem <api/include>`, `-nostdlib`, `/NODEFAULTLIB`, `-Xmicrosoft-*-root <empty dir>` | `cmake/windows-msvc-own.cmake:243-347` | Windows: only STXlib's C and Win32 headers and archives are seen |
| `--no-default-config -nostdinc -nostdinc++ -nostdlib`, link launcher | `cmake/macos-from-linux.cmake:159-238` | macOS cross: only generated declarations; libSystem bound by name |
| `c_library/include/math.h` with `#include_next` | `src/hosted/c_library/include/math.h` | STXlib's math over the host's `math.h` |
| Outline atomics in one hidden section | `src/hosted/elf/outline_atomics_aarch64.cpp:1-48`; gate `tools/check_outline_atomics.py` | Linux/FreeBSD aarch64: every `__aarch64_{cas,swp,ldadd,ldclr,ldeor,ldset}N_{relax,acq,rel,acq_rel}` is STXlib's; the toolchain's (`__aarch64_have_lse_atomics`, getauxval constructor) must never be pulled in |
| `STXLIB_ALLOCATOR=host` in sanitized trees; `STXLIB_LIBC_HEAP` on Windows | `cmake/msan-linux.cmake:31-35`; `windows/libc/README.md:58-81` | sanitizer allocator takes the C names; elsewhere stx_minmallocpp |
| llvm-libc header-only parts compiled into `stxlib_libc.lib` in namespace `__llvm_libc_stxlib` | `windows/libc/README.md:35-54` | Windows math, strto*, printf/scanf/strftime cores |

Not done anywhere yet: STXlib exporting standard C names on Linux. "Today's STXlib exports no
standard name on Linux" [M, INVENTORY Summary].

---

## 2. What libc++ 23.1.7's headers require of the compiler

### 2.1 Compiler identity: what libc++ branches on

| Macro | libc++ use | Citation |
|---|---|---|
| `__apple_build_version__` | `_LIBCPP_COMPILER_CLANG_BASED`, `_LIBCPP_APPLE_CLANG_VER` | `include/__configuration/compiler.h:19-22` |
| `__clang__`, `__clang_major__`, `__clang_minor__` | `_LIBCPP_COMPILER_CLANG_BASED`, `_LIBCPP_CLANG_VER`; warning below 2101 | `compiler.h:23-25,35-38` |
| `__GNUC__`, `__GNUC_MINOR__` (only when not Clang) | `_LIBCPP_COMPILER_GCC`; warning below 1500 | `compiler.h:26-28,43-46` |
| none of the three | no compiler macro; **only C++03 is refused** ("libc++ only supports C++03 with Clang-based compilers") | `compiler.h:70-72` |
| `_MSC_VER` with `_WIN32` | `_LIBCPP_ABI_MICROSOFT` (layout, mangling expectations, `_LIBCPP_MSVCRT`) | `__configuration/abi.h:34-35`; `__config:40-46` |
| `__ELF__` / `__MACH__` / `_WIN32` | object format (`_LIBCPP_OBJECT_FORMAT_*`): visibility vs dllimport model | `__configuration/platform.h:19-28`; `attributes.h:50-111` |
| `__BYTE_ORDER__`, `__ORDER_LITTLE_ENDIAN__` | `#error` if absent | `platform.h:49-57` |
| `__cpp_rtti`, `__cpp_exceptions`, `__cpp_char8_t`, `__cpp_aligned_new`, `__cpp_sized_deallocation`, `__cpp_impl_destroying_delete`, `__cpp_static_call_operator`, `__cpp_pack_indexing` | feature selection | `language.h:41-57`; census of `include/` |
| `__STDCPP_DEFAULT_NEW_ALIGNMENT__`, `__SIZEOF_INT128__`, `__CHAR_BIT__`, `__FLT_*__`, `__DBL_*__`, `__LDBL_*__`, `__FLT_RADIX__`, `__SIZEOF_LONG__`, `__BITINT_MAXWIDTH__` | allocation, `__int128`, `<limits>`, `abs(_BitInt)` | `__new/allocate.h:26-30`; `__config:143-147`; `__math/abs.h:70-76` |
| `__AVX__`, `__SSE__`, `__ARM_NEON`, `__MMX__`, `__OPTIMIZE_SIZE__` | vectorised `find`/`mismatch` width | `__algorithm/simd_utils.h:29-87` |
| `__linux__`, `__APPLE__`, `__GLIBC__` (via `<features.h>`), `__ENVIRONMENT_*_VERSION_MIN_REQUIRED__` | thread API, glibc feature gates, Apple availability | `__config:209-235`; `platform.h:38-47`; `availability.h` |

**The decisive fact: the `_LIBCPP_COMPILER_CLANG_BASED` branch changes ABI and object layout,
not only diagnostics.** [O]

| Branch | Effect if MIR is not "Clang-based" | Citation |
|---|---|---|
| `abi.h:115-127` | on `__APPLE__ && __aarch64__`, Clang gets `_LIBCPP_ABI_ALTERNATE_STRING_LAYOUT`; any other compiler gets the other `std::string` layout | **ABI break against every clang-built archive on macOS arm64** |
| `__memory/compressed_pair.h:89-95` | GCC gets a different `_LIBCPP_COMPRESSED_PAIR` (an `aligned` attribute on the first member) | layout of `unique_ptr`, `vector`, `string`, every container may differ (the comment cites GCC bug 121637) |
| `__atomic/support.h:105-109` | GCC gets `__atomic/support/gcc.h` (`__atomic_*` on plain `T`); every other compiler gets `support/c11.h`, which needs `_Atomic(T)` in C++ and the `__c11_atomic_*` builtins (`c11.h:38,41`) | atomics implementation |
| `__type_traits/{decay,remove_cv,remove_cvref,add_pointer,add_reference,remove_extent,remove_all_extents,remove_pointer,underlying_type}.h` | GCC takes library fallbacks for some intrinsics | none for layout |
| `__string/constexpr_c_functions.h:53,77,109` | Clang-only: `__builtin_strlen`/`__builtin_memcmp` evaluated in constant evaluation; others use loops | constexpr behaviour only |
| `__algorithm/simd_utils.h:29-35,91` | Clang-only: vectorised algorithms with `__attribute__((__ext_vector_type__(N)))`, `__builtin_convertvector`, `__builtin_bit_cast` of vectors | performance only |
| `__configuration/diagnostic_suppression.h:21-34` | `#pragma clang diagnostic` vs `#pragma GCC diagnostic` vs nothing | none |
| `__config:350-358` | CTAD guide `_LIBCPP_CTAD_SUPPORTED_FOR_TYPE` with `[[maybe_unused]]` on a deduction guide (Clang) | none |
| `bitset:880-884` | Clang-only `__builtin_popcountg` on `unsigned _BitInt(N)` | needs `_BitInt` |
| `stdatomic.h:234`, `__atomic/atomic.h:343`, `__atomic/floating_point_helper.h:33`, `__locale_dir/*`, `__string/char_traits.h:110`, `__tree:1526-1607`, `mutex:422`, `__numeric/saturation_arithmetic.h:33,55` (Clang ≥ 21.1), `__memory/valid_range.h:57` (Clang ≥ 23.0) | assorted | mostly none |

Conclusion [inference]: to share archives, caches and BMIs with the clang-built world (the
transition period, prebuilt `llvm-runtimes-23.1.7-rt1`, every published cache) MIR must take libc++'s
Clang branch: define `__clang__`, `__clang_major__ 23`, `__clang_minor__ 1`, `__clang_patchlevel__ 7`
(and `__GNUC__ 4`, `__GNUC_MINOR__ 2`, `__GNUC_PATCHLEVEL__ 1`, `__GNUG__`, as clang does [K]) and
honour everything that implies. Once MIR builds every archive itself, a native identity
(`__MIR__`) could be added beside `__clang__`, never instead of it, unless libc++'s `__config` is
patched to treat `__MIR__` as Clang-based. CMake also identifies the compiler by `__clang__` and
`__clang_major__` (`CMakeCXXCompilerId.cpp`) [K], and GUI.Forms gates hardening and warnings on
`CMAKE_CXX_COMPILER_ID MATCHES "Clang|GNU"` (`gui_forms/cmake/Hardening.cmake:68,101`) and module
scanning on "Clang 17+ (with clang-scan-deps beside it)" (`cmake/Module.cmake:8-10`).

What would admit a compiler that is neither Clang nor GCC [O, from the above]: nothing refuses it
in C++11 and later; the cost is (a) the two layout branches above, which make it ABI-incompatible
with clang-built libc++ objects on macOS arm64 and possibly everywhere for compressed pairs only if
it chose the GCC branch; (b) the `c11.h` atomics path, which needs `_Atomic` in C++; (c) every
unguarded intrinsic of §2.2, which it must provide regardless.

### 2.2 Type-trait intrinsics: required without fallback

Counted over `libcxx/include` excluding `__cxx03` ("guards" = occurrences of
`__has_builtin(<name>)`). All names below are used **unconditionally**: there is no library
fallback in 23.1.7, so a compiler without them cannot parse `<type_traits>`. [O]

| Intrinsic | First use |
|---|---|
| `__is_same` | `__type_traits/is_same.h:22` |
| `__is_base_of` | `is_base_of.h:22` |
| `__is_convertible`, `__is_nothrow_convertible` | `is_convertible.h:22,32` |
| `__is_constructible`, `__is_nothrow_constructible`, `__is_trivially_constructible` | `is_constructible.h:23`, `is_nothrow_constructible.h:24`, `is_trivially_constructible.h:24` |
| `__is_assignable`, `__is_nothrow_assignable`, `__is_trivially_assignable` | `is_assignable.h:23`, `is_nothrow_assignable.h:23`, `is_trivially_assignable.h:24` |
| `__is_trivially_copyable`, `__is_trivial`, `__is_pod`, `__is_standard_layout`, `__is_literal_type` | `is_trivially_copyable.h:23`, `is_trivial.h:24`, `is_pod.h:22`, `is_standard_layout.h:22`, `is_literal_type.h:25` |
| `__is_empty`, `__is_polymorphic`, `__is_abstract`, `__is_final`, `__is_aggregate` | `is_empty.h:22`, `is_polymorphic.h:22`, `is_abstract.h:22`, `is_final.h:22`, `is_aggregate.h:24` |
| `__is_union`, `__is_class`, `__is_enum`, `__is_scoped_enum`, `__is_function` | `is_union.h:22`, `is_class.h:22`, `is_enum.h:22,32`, `is_function.h:22` |
| `__is_bounded_array`, `__is_unbounded_array` | `is_array.h:30,43` |
| `__is_member_pointer`, `__is_member_object_pointer`, `__is_member_function_pointer`, `__is_reference`, `__is_object` | `is_member_pointer.h:22-28`, `is_reference.h:22`, `is_object.h:22` |
| `__has_virtual_destructor`, `__has_unique_object_representations` | `has_virtual_destructor.h:23`, `has_unique_object_representation.h:25` |
| `__reference_constructs_from_temporary`, `__reference_converts_from_temporary` | `reference_constructs_from_temporary.h:25`, `reference_converts_from_temporary.h:25` (C++23 traits; also used by `tuple`/`pair` constraints) |
| `__underlying_type(T)` | `underlying_type.h:29` |
| `__type_pack_element<I, Ts...>` | `__fwd/tuple.h:40`; `variant:358` |
| `__builtin_addressof` | `__memory/addressof.h:24` |
| `__builtin_is_constant_evaluated` | `__type_traits/is_constant_evaluated.h:22,27` |
| `__builtin_launder` | `__new/launder.h:23,29` |
| `__builtin_bit_cast` | `__bit/bit_cast.h:26` |
| `__builtin_source_location` (returns `const __impl*` with `_M_file_name`, `_M_function_name`, `_M_line`, `_M_column`) | `source_location:58,63` |
| `__builtin_operator_new`, `__builtin_operator_delete` (also in constant evaluation for `std::allocator`) | `__new/allocate.h:39,42` |
| `__builtin_clzg`, `__builtin_ctzg`, `__builtin_popcountg` (type-generic, any unsigned integer incl. `__int128`/`_BitInt`) | `__type_traits/aligned_storage.h:41`; `limits:192`; `__bit/popcount.h:26` |
| `__builtin_coro_done`, `_resume`, `_destroy`, `_promise` | `__coroutine/coroutine_handle.h:60,69,74,107` (only when `<coroutine>` is included) |
| `__builtin_offsetof` on non-standard-layout types (padding probe `__datasizeof_v`) | `__type_traits/datasizeof.h:44` |
| `__builtin_mul_overflow`, `__builtin_add_overflow`, `__builtin_sub_overflow` | `<charconv>`, `__numeric/saturation_arithmetic.h` |
| `__builtin_memcmp`, `__builtin_memcpy`, `__builtin_memmove`, `__builtin_memchr`, `__builtin_strlen`, `__builtin_strcmp`, `__builtin_wmemcmp`, `__builtin_wcslen` | `__string/constexpr_c_functions.h`, `char_traits.h` |
| the C99/C23 math builtins (`__builtin_isnan/isinf/isfinite/isnormal/signbit/fpclassify`, `__builtin_is{less,greater,…}`, `__builtin_{huge_val,nan,nans}[fl]`, the `<cmath>` function builtins) | `__math/*.h`, `limits`, `cmath` |
| `__builtin_unreachable`, `__builtin_trap`, `__builtin_expect`, `__builtin_constant_p`, `__builtin_assume_aligned` | throughout |

Guarded intrinsics (library fallback exists, selected by `__has_builtin(x)`) [O]: `__is_destructible`,
`__is_nothrow_destructible`, `__is_trivially_destructible` (fallback via `__has_trivial_destructor`),
`__is_array`, `__is_pointer`, `__is_lvalue_reference`, `__is_rvalue_reference`, `__is_scalar`,
`__is_fundamental`, `__is_compound`, `__is_integral`, `__is_const`, `__is_volatile`, `__is_signed`,
`__is_unsigned`, `__is_referenceable`, `__is_trivially_relocatable`,
`__is_trivially_equality_comparable`, `__make_integer_seq` (fallback `__integer_pack`, GCC's —
`__utility/integer_sequence.h:26-31`; **one of the two is required**), `__remove_cv`,
`__remove_const`, `__remove_volatile`, `__remove_cvref`, `__remove_reference_t`, `__remove_pointer`,
`__remove_extent`, `__remove_all_extents`, `__add_pointer`, `__add_lvalue_reference`,
`__add_rvalue_reference`, `__decay`, `__make_signed`, `__make_unsigned`, `__array_rank`,
`__array_extent`, `__builtin_common_type` (`common_type.h:28`), `__builtin_invoke`
(`invoke.h:71`), `__builtin_is_implicit_lifetime`, `__builtin_is_virtual_base_of`,
`__builtin_is_within_lifetime`, `__builtin_lt_synthesizes_from_spaceship`, `__builtin_clear_padding`
(`atomic_ref.h:68`), `__builtin_bswapg`, `__builtin_verbose_trap` (`__verbose_trap:19`, hardening),
`__builtin_assume` (`__assert:29`), `__builtin_char_memchr`, `__builtin_wmemchr`,
`__builtin_complex`, `__builtin_coro_noop` (fallback only for GCC, `noop_coroutine_handle.h:57-84`:
**a non-GCC compiler without it gets no `noop_coroutine` constructor**).

Preprocessor intrinsics libc++ assumes, each defaulted if absent except where noted
(`compiler.h:49-68`, `attributes.h:21-23`): `__has_builtin`, `__has_feature`
(`address_sanitizer`, `nullability`, `objc_arc`, `objc_arc_weak`, `experimental_library`,
`ptrauth_type_info_vtable_pointer_discrimination`), `__has_extension` (`blocks`, `datasizeof`),
`__has_attribute`, `__has_cpp_attribute`, `__has_declspec_attribute`, `__has_include`,
`__has_include_next` with `#include_next` (22 sites; every C wrapper header), `__has_warning`,
`__is_identifier`/`__has_keyword`, `__has_constexpr_builtin`, `__building_module`.

### 2.3 Attributes and pragmas

Unconditional (no `__has_attribute` guard) [O]:

| Attribute / pragma | Macro | Citation |
|---|---|---|
| `__attribute__((__visibility__("hidden"/"default")))`, `__type_visibility__` (guarded) | `_LIBCPP_HIDDEN`, `_LIBCPP_EXPORTED_FROM_ABI`, `_LIBCPP_NAMESPACE_VISIBILITY` | `attributes.h:86-109` (ELF/Mach-O); COFF uses `__declspec(dllimport/dllexport)` `attributes.h:50-82` unless `_LIBCPP_DISABLE_VISIBILITY_ANNOTATIONS` (set in the Windows build, `tools/windows_libcxx/__config_site:38`) |
| `__attribute__((__abi_tag__("<sig>")))` with signature `<hardening><semantic><exceptions><version>`, e.g. `ne230107` | `_LIBCPP_HIDE_FROM_ABI`, `_LIBCPP_HIDE_STRUCT_FROM_ABI` | `attributes.h:153-156,209-225` — **changes mangled names** (Itanium `B<n><tag>`) |
| `__attribute__((__exclude_from_explicit_instantiation__))` (guarded; fallback `always_inline`) | `_LIBCPP_EXCLUDE_FROM_EXPLICIT_INSTANTIATION` | `attributes.h:118-125` |
| **`#pragma clang attribute _LibcxxExplicitABIAnnotations.push(__attribute__((__exclude_from_explicit_instantiation__, __visibility__("hidden"), __abi_tag__(...))), apply_to = function)` and `.pop`**, emitted at every `namespace std` open/close | `_LIBCPP_END_EXPLICIT_ABI_ANNOTATIONS` / `_LIBCPP_BEGIN_...` | `__configuration/namespace.h:49-57,69-75` — **not guarded by compiler identity**: a compiler that ignores it gives every unannotated std function default visibility and no ABI tag, i.e. different symbols and different mangling from clang's objects |
| `inline namespace __1` (`_LIBCPP_ABI_NAMESPACE`), `inline namespace __fs`, `fundamentals_v1/_v2` | namespaces | `namespace.h:74,81-94` |
| `__attribute__((__always_inline__))`, `__packed__`, `__malloc__`, `__init_priority__(100)`, `__format__`, `__no_sanitize__` | `attributes.h:38,116,232-237` | `_LIBCPP_INIT_PRIORITY_MAX` is used by the library's own `src/iostream_init.h:2` and `src/chrono_system_time_init.h:2` |
| `[[__gnu__::__nodebug__]]` | `_LIBCPP_NODEBUG` | `attributes.h:233` |
| `[[__no_unique_address__]]`, or `[[msvc::no_unique_address]]` when available (Windows) | `_LIBCPP_NO_UNIQUE_ADDRESS` | `attributes.h:28-36` — layout-affecting |
| `#pragma GCC system_header` | every header | e.g. `__config:16` |
| `_Pragma("push_macro(\"min\")")` … `pop_macro` | `_LIBCPP_PUSH_MACROS` | `__config:316-317` |
| `#pragma comment(lib, "c++.lib")` under the Microsoft ABI (suppressed by `-D_LIBCPP_NO_AUTO_LINK`, which every Windows toolchain file passes: `windows-msvc-own.cmake:272-273`) | | `__config:320-327` |
| `#pragma clang diagnostic push/ignored/pop` | Clang branch only | `diagnostic_suppression.h:21-25` |

Guarded (absent = feature off, no break) [O]: `__enable_if__` (`_LIBCPP_PREFERRED_OVERLOAD`),
`using_if_exists` (C wrapper headers declare `using ::name _LIBCPP_USING_IF_EXISTS;` — **with it
absent, every C name missing from the C library is a hard error**), `_Clang::no_destroy`,
`diagnose_if`, `_Clang::lifetimebound`, `_Clang::noescape`, `_Clang::no_specializations`,
`_Clang::preferred_name`, the thread-safety capability attributes, `__declspec(empty_bases)`,
`no_sanitize("cfi")`, `_Nonnull`, `noinline`, `deprecated`, `_Clang::no_field_protection`
(`attributes.h:239-476`). Availability (`__attribute__((availability(macos, strict,
introduced=…)))`, `__attribute__((unavailable))`) is used only when
`_LIBCPP_HAS_VENDOR_AVAILABILITY_ANNOTATIONS` is 1 (`availability.h:40-90`); every build of ours sets
it 0 (`runtime_recipe.py:130`, `build_runtimes.sh:66`, `windows_libcxx/__config_site:39`).

### 2.4 Language features libc++ exercises beyond ordinary application code

[O for the citation; the semantic weight is K]

| Feature | Where libc++ leans on it | What MIR's front end must get exactly right |
|---|---|---|
| Constant evaluation depth and breadth | constexpr `vector`/`string` (C++20) through `__builtin_operator_new`/`delete` in constant evaluation (`__new/allocate.h:39-42`), `__builtin_is_constant_evaluated` branches, `std::bit_cast` | heap allocation in constant evaluation with transient-allocation checking; constexpr `__builtin_memcmp/strlen` (Clang branch); `__builtin_launder`; union active-member tracking (`optional`, `variant`) |
| Concepts and subsumption | `<ranges>`, `<iterator>`, `<concepts>`; constrained special members of `optional`/`variant`/`expected` (conditionally trivial, P0848) | normal-form subsumption by atomic-constraint identity (same expression, same template-parameter mapping); requires-expressions; abbreviated templates (`auto&&` parameters, `access.h:85`) |
| ADL corner cases and poison pills | `void begin() = delete;` (`__ranges/access.h:48,111`), `void iter_move() = delete;` (`__iterator/iter_move.h:39`), `void swap(_Tp&, _Tp&) = delete;` (`__concepts/swappable.h:43`) inside CPO namespaces | unqualified lookup finds the deleted poison pill and suppresses ordinary lookup; ADL then decides |
| Hidden friends | comparison operators of iterators, views, `reverse_iterator`, `__wrap_iter` | friend definitions found only by ADL; friend injection not visible to ordinary lookup |
| CTAD | deduction guides throughout, the `_LIBCPP_CTAD_SUPPORTED_FOR_TYPE` idiom (`__config:350-358`) | implicit and user guides, aggregate CTAD, `[[maybe_unused]]` on a guide (Clang branch) |
| Template lambdas, lambdas in unevaluated operands | `[]<size_t... _Indices>(index_sequence<_Indices...>)` (`__algorithm/simd_utils.h:97,115`) | |
| Inline namespaces and ABI tags | §2.3 | mangling of inline namespaces (`St3__1`) and `abi_tag`, including tag propagation to return types [K] |
| Explicit instantiation declarations | 83 `extern template` sites (`string`, `istream`, `ostream`, `sstream`, `fstream`, `locale`, `valarray`, `streambuf`, `ios`) whose definitions live in `libc++.a` | `extern template` suppresses implicit instantiation of non-inline members; `exclude_from_explicit_instantiation` members are instantiated locally anyway; the explicit-instantiation definitions in `libcxx/src/*.cpp` must emit exactly the non-excluded members |
| Modules | `include/module.modulemap.in` (Clang header modules, unused by us); `std.cppm` installed only when `LIBCXX_INSTALL_MODULES=ON` — OFF in the Windows and macOS-cross builds (`build_libcxx.sh:69`, `build_runtimes.sh:67`), unset (default) in the Linux recipe | GUI.Forms ships its own named module `gui_forms` (`cmake/Module.cmake:1-40`): **MIR needs C++20 named modules, BMIs that record and check `-fstack-protector`, `-fcf-protection`, `-mbranch-protection` and GNU-extension mode, and P1689 dependency scanning (clang-scan-deps role)**. No `import std;` in GUI.Forms, STXlib or tests (search) |
| `_BitInt(N)` | `bitset:884`, `__math/abs.h:74` (when `__BITINT_MAXWIDTH__`), `limits:190` | |
| `__int128` | `__config:143-147`, `<charconv>`, `abs`, STXlib `stx_btree` | |
| Vector extensions | `__ext_vector_type__` (`simd_utils.h:91`), `__vector_size__` (`experimental/__simd/vec_ext.h:40`), `__builtin_convertvector`, `__builtin_reduce_{and,or}` | Clang branch only |
| `_Atomic(T)` in C++, `__c11_atomic_*` | `__atomic/support/c11.h:38-41` (non-GCC branch) | including `__c11_atomic_is_lock_free`, `_thread_fence`, `_signal_fence` |
| Coroutines | `<coroutine>`; not used by GUI.Forms or STXlib public headers (search) | only if `<coroutine>` is included |
| C++03 tree | `include/__cxx03/` | irrelevant: everything we build is C++20 (`gui_forms/CMakeLists.txt:105-106`, `stxlib/CMakeLists.txt:10`) |

---

## 3. Runtime symbols that compiler-generated code calls

### 3.1 Who supplies what, per platform

Columns: what clang emits a call or reference to; who supplies it **today**; whether STXlib already
replaces it. "Measured" rows come from INVENTORY §2 (Linux x86-64 GUI.Forms full build, `llvm-nm`)
and `windows/builtins/README.md:14-28` (Windows x64 objects).

| Group | Symbols | Linux today | macOS today | Windows (own runtime) today | STXlib replacement |
|---|---|---|---|---|---|
| 128-bit integer | `__divti3`, `__modti3`, `__udivti3`, `__umodti3`, `__muloti4` (signed `__int128` overflow check), `__ashlti3`/`__lshrti3`/`__ashrti3` (rarely; inlined on 64-bit) [K] | **libgcc_s** (`__divti3@GCC_3.0`, imported by `stx_svg_pack`) [M] | compiler-rt `libclang_rt.osx.a` | STXlib `int128_division.c` | Windows only |
| Float ↔ int128 | `__floattidf`, `__floatuntidf`, `__fixdfti`, `__fixunsdfti` and `sf`/`tf` variants [K] | libgcc | compiler-rt | none needed: "leave no compiler-rt name" on x64 [M]; arm64 not measured | — |
| `long double` (binary128 on Linux aarch64, x87 on x86-64) | AArch64 Linux: `__addtf3`, `__multf3`, `__divtf3`, `__subtf3`, `__extenddftf2`, `__trunctfdf2`, `__fixtfsi`, `__floatsitf`, `__lttf2`, `__eqtf2`, `__unordtf2` [K]; x86-64: x87 inline; macOS/Windows: `long double` = `double` | libgcc | n/a | n/a | — |
| `_Float16`/`__bf16` | `__extendhfsf2`, `__truncsfhf2`, `__truncdfhf2` (x86-64 without F16C) [K] | if used; not measured | | | — |
| Outline atomics (Linux/FreeBSD aarch64, `-moutline-atomics` default on) | `__aarch64_{cas1..16,swp1..8,ldadd,ldclr,ldeor,ldset}_{relax,acq,rel,acq_rel}`, `__aarch64_have_lse_atomics` | **STXlib** (`src/hosted/elf/outline_atomics_aarch64.cpp`) | not emitted (arm64-apple has LSE baseline, `build_builtins.py:38-42`) | not emitted [K] | **yes, done** |
| Generic `__atomic_*` libcalls (oversized/unaligned atomics) | `__atomic_load`, `__atomic_store`, `__atomic_compare_exchange`, `__atomic_exchange`, `_N` forms [K] | libatomic/compiler-rt `atomic.c` if emitted; not seen in INVENTORY | | | — |
| Stack protector | x86-64 Linux: canary at `%fs:0x28` (TCB), `__stack_chk_fail`; aarch64 Linux: `__stack_chk_guard` global + `__stack_chk_fail` [K]; macOS: `___stack_chk_guard`, `___stack_chk_fail`; Windows: `__security_cookie`, `__security_check_cookie`, `__GSHandlerCheck*`, `__report_gsfailure` | glibc (`__stack_chk_fail@GLIBC_2.4`) [M] | libSystem | **STXlib startup shim** (`security_cookie.cpp`) | Windows; llvm-libc puts the canary at TCB+0x28 on x86-64 (`libc/startup/linux/x86_64/tls.cpp:37-60`) |
| Stack probes | Windows: `__chkstk` (x64: probe size in RAX; arm64: in x15, units of 16 bytes) [K]; Linux: none (no `-fstack-clash-protection` in our flags) | — | — | **STXlib startup shim** (`chkstk.cpp`) | Windows |
| Floating-point marker | `_fltused` (Windows) | — | — | STXlib (owner of the symbol "an open decision", `builtins/README.md:36-41`) | Windows |
| Control-flow guard (Windows, `-Xclang -cfguard`, `/guard:cf`) | `__guard_check_icall_fptr` (arm64: target in x15), `__guard_dispatch_icall_fptr` (x64), `__guard_fids_table/_count`, `__guard_flags`, `__guard_iat_*`, `__guard_longjmp_*`, `__guard_eh_cont_*`, `_load_config_used` | — | — | **STXlib startup shim** (`load_config.cpp`) | Windows |
| CET / BTI-PAC | `-fcf-protection=full` (x86-64): `endbr64`, `.note.gnu.property` X86 feature bits; `-mbranch-protection=standard` (Linux arm64): `bti`/`paciasp`, GNU property BTI/PAC [K] | no runtime symbol; linker must AND the property notes | | | — |
| Thread-safe statics | Itanium: `__cxa_guard_acquire`, `__cxa_guard_release`, `__cxa_guard_abort` (8-byte guard, first byte = initialised; aarch64 uses bit 0 of the 64-bit guard [K]); MSVC: `_Init_thread_header`, `_Init_thread_footer`, `_Init_thread_abort`, `_Init_thread_epoch` + `_tls_index` | libc++abi [M] | libc++abi | **STXlib startup shim** (`thread_safe_statics.cpp`) | Windows; TSan needs an instrumented guard, hence the `-tsan` runtime variant (`runtime_recipe.py:20-29`) |
| Static destructors, DSO identity | `__cxa_atexit(fn, obj, __dso_handle)`, `__dso_handle`, `__cxa_finalize`; Windows: `atexit`/`_onexit`, `.CRT$XCU` initialisers | glibc + gcc crtbegin [M] | libSystem (`__dso_handle` from ld64) | STXlib (`exit_table.cpp`, `.CRT$XCA..XCZ`, `.CRT$XIA..XIZ`, `_initterm`, `_initterm_e`) | Windows; Linux pending (STUDY §3.3: `__cxa_atexit`/`__cxa_finalize` as STXlib entries) |
| `thread_local` | ELF: `__tls_get_addr` (GD in PIC code — **imported by every executable** [M]), `_ZTW*` wrappers / `_ZTH*` init functions emitted by the compiler, `__cxa_thread_atexit` (libc++abi) → `__cxa_thread_atexit_impl` (glibc) [M]; AArch64 Linux: TLSDESC sequence and `_dl_tlsdesc_*` [K]; Mach-O: `__thread_vars`/`__thread_data`/`__thread_bss`, descriptor thunk `_tlv_bootstrap`, `__tlv_atexit` (libSystem) [K]; COFF: `_tls_index`, `_tls_used`, `.tls$`, `__dyn_tls_init`, `__dyn_tls_on_demand_init`, `__tls_guard`, `.CRT$XLA..XLZ` callbacks | glibc ld.so | libSystem/dyld | **STXlib startup shim** (`tls.cpp`, `_tls_used`, `__xl_a`, `__xl_z`) | Windows; Linux static-pie requires every GD/TLSDESC sequence relaxed to LE (INVENTORY Lifecycle notes) |
| Exceptions: throw/catch | Itanium: `__cxa_allocate_exception`, `__cxa_free_exception`, `__cxa_throw`, `__cxa_rethrow`, `__cxa_begin_catch`, `__cxa_end_catch`, `__cxa_get_exception_ptr`, `__cxa_call_terminate`, `__cxa_call_unexpected` [K], `_Unwind_Resume`, `__gxx_personality_v0`, `std::terminate`; ObjC++: `__objc_personality_v0`; MSVC: `_CxxThrowException`, `__CxxFrameHandler3` (funclets), `__C_specific_handler` (SEH `__try`), `__std_terminate`; stx target: `__stx_throw`, `__stx_rethrow`, `__stx_personality_v1` | libc++abi + libunwind, **or STXlib** where the C++ runtime is static | same, plus STXlib answers `__objc_personality_v0` (`exceptions/README.md:66-75`) | **STXlib** (`msvc_runtime/throw.cpp`, `frame_handler.cpp`, `structured_handler.cpp`) | yes on all three: STXlib's runtime (`symbols_itanium.cpp:119-269`, `exports.map`) |
| RTTI and dynamic_cast | Itanium: vtables `_ZTVN10__cxxabiv117__class_type_infoE`, `__si_class_type_info`, `__vmi_class_type_info`, `__pointer_type_info`, `__pointer_to_member_type_info`, `__fundamental_type_info`, `__function_type_info`, `__enum_type_info`, `__array_type_info`; `__dynamic_cast`; `__cxa_bad_cast`, `__cxa_bad_typeid`, `__cxa_pure_virtual`, `__cxa_deleted_virtual` [K]; MSVC: `??_7type_info@@6B@`, `__RTtypeid`, `__RTDynamicCast`, `__RTCastToVoid`, `_purecall` | libc++abi | libc++abi | STXlib (`rtti.cpp`, `module_static.cpp`, `terminate.cpp`) | Windows; Linux/macOS RTTI stays libc++abi's (STXlib's runtime matches by name, §4.3) |
| new/delete | the 10 forms used (plain, array, sized, nothrow, aligned) [M] | libc++abi over `malloc` | libc++abi over `malloc` | STXlib (`windows_msvc_startup/new_delete.cpp`, `msvc_runtime/new_delete.cpp`), `LIBCXX_ENABLE_NEW_DELETE_DEFINITIONS` OFF (`build_libcxx.sh:8-12`) | Windows |
| Implicit libc calls | `memcpy`, `memmove`, `memset`, `memcmp` (struct copies, zeroing, loop idioms), `bcmp` (clang's memcmp-==0 lowering on Linux/macOS [K]), `abort` | glibc | libSystem | STXlib (`msvc_runtime/strings.cpp`, one member per function) | Windows; elsewhere llvm-libc fallback (INVENTORY: "mem* and str* have no STXlib implementation at all") |
| Fortify | `__memcpy_chk`, `__snprintf_chk`, `__fprintf_chk`, `__vsnprintf_chk` | glibc [M] | — | — | gone: `_FORTIFY_SOURCE` removed by owner ruling 2026-12-20 (`Hardening.cmake:69-72`) |
| Apple availability | `__isPlatformVersionAtLeast`, `__isOSVersionAtLeast` (`@available`, `__builtin_available`) | — | compiler-rt `os_version_check.c` (`build_builtins.py:16-18`) | — | — |
| ObjC (macOS host, `.mm`, `-fobjc-arc`) | `objc_msgSend`, `objc_msgSend$<sel>` selector stubs (linker-synthesised), `objc_retain/release/autorelease*`, `objc_retainAutoreleasedReturnValue`, `objc_storeStrong`, `_objc_empty_cache`, class refs `_OBJC_CLASS_$_*` [K]; class-selector stubs disabled (`-fno-objc-msgsend-class-selector-stubs`, `llvm.cmake:225-234`) | — | libobjc | — | — |
| Function tracing (`-fstx-trace`, an out-of-tree clang flag probed with `check_cxx_compiler_flag`) | entries in `stxlib_boundary`, engine in `stxlib_state` (`stxlib/CMakeLists.txt:665-712`) | | | | STXlib (the instrumentation's own runtime) |
| ManagedThread safepoints (`-mllvm -managed-safepoints-enable`, an LLVM pass built into "the harness's own LLVM packages") | `cmake/StxlibManagedProfile.cmake:1-40` | | | | STXlib |

### 3.2 Sanitizer runtime entry points the instrumentation calls [K]

| Sanitizer | Compiler-emitted references |
|---|---|
| ASan | `__asan_init`, `__asan_version_mismatch_check_v8`; `__asan_{load,store}{1,2,4,8,16}` and `_N`, or inline shadow checks with `__asan_report_{load,store}{1..16,_n}` (and `_noabort`); `__asan_register_globals`/`__asan_unregister_globals` or on ELF `__asan_register_elf_globals` with `asan_globals` metadata sections and `__start_/__stop_` symbols, on Mach-O `__asan_register_image_globals` with `__DATA,__asan_liveness`; ODR indicators `__odr_asan_gen_*`; `__asan_option_detect_stack_use_after_return`, `__asan_stack_malloc_{0..10}`, `__asan_stack_free_*`, `__asan_set_shadow_*`; `__asan_handle_no_return`; `__asan_memcpy/memset/memmove`; `__asan_poison_cxx_array_cookie`; module constructor in `.init_array` (priority 1) / `__mod_init_func`. Shadow = (addr >> 3) + offset: x86-64 Linux 0x7fff8000, aarch64 Linux 1<<36, Darwin arm64 1<<36, Windows x64 dynamic (`__asan_shadow_memory_dynamic_address`) |
| UBSan (`-fsanitize=undefined`, `-fno-sanitize-recover=undefined` or `=all`) | `__ubsan_handle_<check>_abort` (and recoverable `__ubsan_handle_<check>`) for add/sub/mul/negate overflow, divrem overflow, shift out of bounds, out of bounds, type mismatch v1, alignment assumption, load invalid value, builtin unreachable, missing return, vla bound, float cast overflow, implicit conversion, pointer overflow, nonnull arg/return, invalid builtin, function type mismatch, dynamic type cache miss (`-fsanitize=vptr`, needs RTTI); static data records `{SourceLocation{const char* file; u32 line; u32 column}, TypeDescriptor*{u16 kind; u16 info; char name[]}}`; `-fsanitize=function` places a signature word and type hash before each function's entry. **macOS CI drops `function`**: "with AddressSanitizer and the pinned ld64.lld 23.1.7 it makes every C++ exception uncatchable" (`template_harness/harness/ci_build_steps.py:188-198`) [O]. Minimal runtime (`ubsan_minimal`, built in gf1): `__ubsan_handle_*_minimal(_abort)` |
| LSan | no instrumentation; comes with ASan; roots from TLS, stacks, globals, registers |
| TSan | `__tsan_init`, `__tsan_func_entry(void* ret_pc)`/`__tsan_func_exit`, `__tsan_{read,write}{1,2,4,8,16}`, `__tsan_unaligned_*`, `__tsan_read_range/write_range`, `__tsan_vptr_update`, `__tsan_vptr_read`, `__tsan_atomic{8,16,32,64,128}_{load,store,exchange,fetch_add,fetch_sub,fetch_and,fetch_or,fetch_xor,fetch_nand,compare_exchange_strong,compare_exchange_weak,compare_exchange_val}`, `__tsan_atomic_thread_fence`, `__tsan_atomic_signal_fence`, `__tsan_memcpy/memset/memmove`; module ctor. STXlib calls `__tsan_thread_start_func` once (search) |
| MSan (Linux only, `cmake/msan-linux.cmake`, instrumented libc++ from `tools/msan/build_instrumented_libcxx.sh`) | TLS shadow-passing ABI: `__msan_param_tls`, `__msan_retval_tls`, `__msan_va_arg_tls`, `__msan_va_arg_overflow_size_tls`, `__msan_param_origin_tls`, `__msan_origin_tls`; `__msan_warning_noreturn`, `__msan_warning_with_origin_noreturn`, `__msan_chain_origin`, `__msan_poison_alloca`, `__msan_unpoison`; shadow by XOR mapping |
| libFuzzer (`-fsanitize=fuzzer`, 8 sites) | SanitizerCoverage: `__sanitizer_cov_8bit_counters_init`, `__sanitizer_cov_pcs_init`, sections `__sancov_cntrs`, `__sancov_pcs` with `__start_/__stop_`, `__sanitizer_cov_trace_{cmp,const_cmp}{1,2,4,8}`, `__sanitizer_cov_trace_switch`, `__sanitizer_cov_trace_div{4,8}`, `__sanitizer_cov_trace_gep`; stack-depth TLS `__sancov_lowest_stack` |
| Coverage (`--coverage`, 19 sites) | gcov form: `.gcno` written by the compiler; `llvm_gcov_init`, `llvm_gcda_start_file`, `llvm_gcda_emit_function`, `llvm_gcda_emit_arcs`, `llvm_gcda_summary_info`, `llvm_gcda_end_file` from `libclang_rt.profile` |

STXlib's own sanitizer interface calls (search of `src`, `include`) [O]:
`__sanitizer_get_allocated_begin` (4), `__sanitizer_get_allocated_size` (3),
`__asan_poison_memory_region`, `__asan_unpoison_memory_region` (2 each),
`__asan_address_is_poisoned` (2), `__tsan_thread_start_func` (1).

### 3.3 What gf1 builds of compiler-rt

`recipe/common.cmake:76-91` [O]: builtins; sanitizers `asan;tsan;ubsan_minimal` (+ lsan implicitly,
+ ubsan_standalone inside ASan); libFuzzer; profile. Off: XRay, ORC, MemProf, ctx-profile,
GWP-ASan, scudo, rtsan, tysan, nsan. Windows packages build **no** compiler-rt
(`recipe/windows-mingw.cmake:17-19`: "products target `*-pc-windows-msvc` with `-rtlib=platform`, no
Windows CI row uses a sanitizer"). MSan is not in `COMPILER_RT_SANITIZERS_TO_BUILD`, yet
`cmake/msan-linux.cmake` exists: on Linux it must come from the official release archive [inference].

---

## 4. Exception handling and unwinding as configured

### 4.1 Per platform

| Platform | Tables the compiler emits | Unwinder | Personality | Notes |
|---|---|---|---|---|
| Linux x86-64/arm64 | Itanium: DWARF CFI in `.eh_frame` (`-fasynchronous-unwind-tables` forced on `stxlib_state` users, `stxlib/CMakeLists.txt:763-766`), `.eh_frame_hdr` via `--eh-frame-hdr` (lld), LSDA in `.gcc_except_table` | libunwind (static) or STXlib's walk (`dwarf_frames.cpp`, `frames_elf.cpp`) found through `dl_iterate_phdr`/`_dl_find_object` (`posix/trace_posix.cpp`, INVENTORY §3.1) | `__gxx_personality_v0` (libc++abi or STXlib) | static-pie on llvm-libc needs `dl_iterate_phdr` over `AT_PHDR` and a signal restorer with CFI (patch 0011) |
| macOS arm64 | Itanium LSDA in `__TEXT,__gcc_except_tab`; CFI in `__eh_frame`, which **ld64.lld converts to compact unwind** in `__TEXT,__unwind_info` (DWARF kept only where compact encoding cannot express the frame) [K]; gf1 patch 0001 fixes duplicate entries | libunwind or STXlib (`frames_macos.cpp` reads compact unwind and `__eh_frame`); ObjC exceptions through the system unwinder asking our `__gxx_personality_v0` | `__gxx_personality_v0`, `__objc_personality_v0` (STXlib defines both, `exceptions/README.md:66-75`) | |
| Windows `-pc-windows-msvc` | **MSVC C++ EH with funclets**: `.pdata`/`.xdata` (Win64 unwind codes; ARM64 packed/unpacked unwind data), FuncInfo magic 0x19930522, unwind map, try map, ip-to-state map, catch funclets, `STATUS_UNWIND_CONSOLIDATE` (`msvc_runtime/README.md:31-35`); SEH `__try/__except/__finally` → `__C_specific_handler` scope tables | Windows `RtlUnwindEx`/`RtlVirtualUnwind` [K] | `__CxxFrameHandler3` (STXlib), `__C_specific_handler` (STXlib) | gf1 patch 0009 for arm64 CATCHRET — **not in CI**, which uses LLVM's official Windows archive |
| Windows `-stx-windows-msvc` | **Itanium-style landing pads and LSDA under Windows `.pdata/.xdata` unwind**, `__stx_throw(object, ThrowInfo)` with MSVC ThrowInfo/RTTI (`symbols_microsoft.cpp:1-5`) | STXlib (`step_windows_x64.cpp`, `step_windows_arm64.cpp`; prologues/epilogues not interpreted — every walked address is a return address, `exceptions/README.md:86-90`) | `__stx_personality_v1` | requires `-fasynchronous-unwind-tables`: "a function without an unwind record stops an exception that reaches it" (`windows-msvc-own.cmake:351-356`). Limits: arm64 functions > 1 MB split into several unwind entries, only the last holds the catch table; no CET shadow-stack adjustment (`exceptions/README.md:80-91`) |

### 4.2 Policy constraints on what the compiler must produce

- STXlib is zero-throw; GUI.Forms throws only to declared edges (STXC-EXC; STUDY §5). 24 sites
  compile with `-fno-exceptions`, 9 with `-fexceptions` (flag census). Both modes link into one image.
- "A function declared noexcept is a handler to the compiler's tables, so an exception that reaches
  one unwinds to it before the program stops" (`exceptions/README.md:21-23`): the runtime relies on
  clang's encoding of `noexcept` as a catch-all filter that calls `__cxa_call_terminate` [K].
- `setjmp`/`longjmp` across frames of libpng/libjpeg (Skia), with return-twice semantics in alias
  analysis (patch 0007). On Windows `longjmp` unwinds (`msvc_runtime/jump.cpp`, `_setjmpex`).

### 4.3 RTTI expectations

- Itanium layout per the Itanium C++ ABI: a `type_info` is `{vptr, const char* name}`; derived
  classes as listed in §3.1 [K]. STXlib's runtime recognises the four kinds it handles by the
  **mangled name of the type_info's dynamic class** (`types_itanium.cpp:76-84`) and compares types
  by `strcmp` of names, with a leading `*` marking a name that must compare by address
  (`types_itanium.cpp:101`) — so it tolerates non-unique RTTI across modules [O]. libc++'s
  `_LIBCPP_TYPEINFO_COMPARISON_IMPLEMENTATION` is left at its default in every `__config_site` we
  write (`windows_libcxx/__config_site:41`); on Apple arm64 the default is the "non-unique with the
  high bit of the name pointer" scheme [K].
- Microsoft layout on Windows: `TypeDescriptor`, `RTTICompleteObjectLocator` (image-relative on
  x64/arm64), `ClassHierarchyDescriptor`, `BaseClassDescriptor`, `ThrowInfo`/`CatchableTypeArray`
  with image-relative fields (`types_microsoft.cpp`, `msvc_abi.hpp`) [O for files, K for layout].
- `__dynamic_cast` with the `src2dst` hint ABI (Itanium) [K].

---

## 5. Sanitizers as used

| Sanitizer | Where used [O] | Platforms |
|---|---|---|
| ASan + UBSan | STXlib CI leg `asan` (`.github/workflows/ci.yml:261`, `-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -g`), module-unload under LSan (`ci.yml:309`); template_harness sanitized trees (`ci_build_steps.py:188-192`, `-fno-sanitize-recover=undefined -fdebug-compilation-dir=.`) | Linux; macOS with `-fno-sanitize=function` |
| TSan | STXlib `tsan-1`, `tsan-2` (`ci.yml:267`); GUI.Forms `tools/abi_tsan.py` (`native.yml:402`); runtime variant `-tsan` with instrumented libc++/libc++abi (`runtime_recipe.py:20-29,67-68`) | Linux, macOS |
| LSan | inside ASan | Linux |
| MSan | `cmake/msan-linux.cmake` with instrumented libc++, host libc, host allocator | Linux |
| UBSan subsets | one site with `signed-integer-overflow,unsigned-integer-overflow,shift,implicit-integer-truncation,implicit-integer-sign-change,float-cast-overflow,pointer-overflow` | |
| fuzzer | 8 sites | Linux |
| Windows | none: "no Windows CI row uses a sanitizer" (`recipe/windows-mingw.cmake:17-19`); Windows libc has a `heap/sanitizer.cpp` backend for a future ASan build (`windows/libc/README.md:72-81`) | |

**State of the owner's interceptor port.** Not started in code [O, search]: no
`INTERCEPTION_STATIC`/static-`REAL()` work and no Fuchsia-style thread hooks in STXlib or in any
note besides STUDY.md §4 and INVENTORY §5, which are designs. INVENTORY §5 records the open
decision that blocks it: ruling 3 (stx_minmallocpp always) against ASan and TSan needing their own
allocators. The design (STUDY §4.1, all [K] there): bind `REAL(f)` at link time to llvm-libc's
namespaced definitions instead of `dlsym(RTLD_NEXT)`; a sanitizer flavour of `libc.a` without the
malloc entrypoints; `__sanitizer_{before_thread_create,thread_create,thread_start,thread_exit}_hook`
from STXlib's thread layer; `__tsan_mutex_*` and `__tsan_acquire/release` annotations on STXlib's
futex paths; libc startup and syscall layer built `no_sanitize`; `.preinit_array` ordering.

Compiler instrumentation each needs, in one line each [K]: ASan — shadow check before every load and
store, stack redzones with frame descriptors, global redzones and registration, `use-after-return`
fake stacks, `__asan_handle_no_return` before noreturn calls; UBSan — inline checks branching to
handler calls with static descriptors, plus `-fsanitize=function` prefix data; TSan — every memory
access and atomic replaced by runtime calls, function entry/exit; MSan — shadow propagation through
every instruction, TLS parameter shadow ABI, origins; LSan — none; SanitizerCoverage — per-edge
counters and comparison hooks.

---

## 6. Linker demands

### 6.1 Object formats and linkers

| Platform | Format | Linker today | Flavour flags |
|---|---|---|---|
| Linux, FreeBSD | ELF64 (x86-64 SysV psABI, AArch64 AAELF64) | `ld.lld` 23.1.7, `-fuse-ld=lld "--ld-path=<path>"` (`gui_forms/cmake/llvm.cmake:163`) | |
| macOS | Mach-O 64, arm64 (x86_64 in the cross toolchain), `LC_BUILD_VERSION` with SDK version from `SDKSettings.json` (`macos-from-linux.cmake:100-106`) | patched `ld64.lld` gf1, `--ld-path` | `-mlinker-version=1167` passed to the driver so codegen does not depend on the host's ld (`macos-from-linux.cmake:162-165`) |
| Windows | PE32+/COFF, x64 and ARM64 | `lld-link` (driver `-fuse-ld=lld`) | `-Xmicrosoft-visualc-tools-root`, `-Xmicrosoft-windows-sdk-root`, `-Xmicrosoft-windows-sdk-version 10.0.0.0` pointed at an empty directory (`windows-msvc-own.cmake:286-294`) |
| Archives | GNU/SysV `ar` on ELF, **Darwin format** on Mach-O (`llvm-ar --format=darwin`, `macos-from-linux-rules.cmake:5-8`), COFF archives via `llvm-ar`/`llvm-lib`; import libraries from `.def` by `llvm-lib` / `llvm-dlltool` (`windows-msvc-own.cmake:120-128,186-207`) | | |

### 6.2 Every linker flag passed (census of GUI.Forms, STXlib, stx CMake) [O]

| Platform | Flags |
|---|---|
| all | `-fuse-ld=lld`, `--ld-path=<pinned>`, `-B<lld dir>` when lld is not beside clang |
| Linux | `-stdlib=libc++ -nostdlib++` + archives `libc++.a libc++abi.a libunwind.a -lm` last (`llvm.cmake:313,329-330`); musl: `-rtlib=compiler-rt -unwindlib=none` (`:326-327`); `-z relro -z now` (`Hardening.cmake:95-96`); `--gc-sections` on Release linked modules (`gui_forms/CMakeLists.txt:298`); `--whole-archive … --no-whole-archive` (`CMakeLists.txt:468`, `ApplicationPackage.cmake:131,161`); `--version-script=gf_abi_exports.map` (`CAbi.cmake:294`), `--version-script=exports.map` (`stxlib/CMakeLists.txt:774`); `-z nodelete` (`:780`); `--push-state,--no-as-needed,-l:libgcc_s.so.1,--pop-state` (`:1224`); `-Map=<file>` (`llvm.cmake:48-50`); MSan: `-L… -rpath …` |
| macOS | `-Wl,-adhoc_codesign`, `-nostdlib++` (native) or `-nostdlib` (cross), `-headerpad_max_install_names` (cross), `-dead_strip` (Release), `-force_load,<archive>`, `-exported_symbols_list,<file>` (`CAbi.cmake:291`), `-map,<file>`, `-undefined dynamic_lookup` (plugins), `-rpath` (dylib runtime fallback, `llvm.cmake:254`); cross: no `-lSystem`/`-framework`, one generated `.tbd` per library instead |
| Windows | `-nostdlib`, `/NODEFAULTLIB`, `/LIBPATH:<own lib>`, every `.lib` of the prefix named by path (`windows-msvc-own.cmake:295-332`), `/noimplib` (`windows-msvc-own-rules.cmake:26-34`), `/lldmap` (`:333-335`), `/guard:cf` (`Hardening.cmake:94`), `/OPT:REF /OPT:NOICF` (Release, `CMakeLists.txt:295-296`), `/WHOLEARCHIVE:<lib>`, `/MANIFEST:NO`, tests: `/ENTRY:mainCRTStartup`, `/ENTRY:_DllMainCRTStartup`, `/SUBSYSTEM:CONSOLE`, `/DYNAMICBASE`, `/HIGHENTROPYVA`; MinGW plugin: `--no-insert-timestamp`, `--guard-cf` |
| toolchain itself (not products) | `--icf=all --gc-sections` (`recipe/linux.cmake:33-35`, `windows-mingw.cmake:31-33`) |

No linker script is used anywhere (search). No `-ffunction-sections`/`-fdata-sections` on products
(flag census), so `--gc-sections`/`-dead_strip`/`/OPT:REF` work at section, COMDAT and (Mach-O)
`.subsections_via_symbols` granularity [inference].

### 6.3 Semantics the linker must implement [K unless cited]

| Area | ELF | Mach-O | COFF |
|---|---|---|---|
| Inline/template dedup | COMDAT groups (`SHT_GROUP`, `GRP_COMDAT`) keyed by signature symbol; `STB_WEAK` | weak definitions (`N_WEAK_DEF`, `.weak_def_can_be_hidden`), coalescing; `.subsections_via_symbols` atoms; alt entries (patch 0005) | `IMAGE_SCN_LNK_COMDAT` with selection ANY, NODUPLICATES, SAME_SIZE, LARGEST, ASSOCIATIVE (static locals, `.pdata`/`.xdata` follow their function); `__declspec(selectany)` (3034 sites in STXlib's generated Win32 headers) |
| Weak | weak undefined resolves to 0 (`_ITM_*`, `__gmon_start__` in gcc's crt [M]); weak defs overridden by strong (STXlib pre-empting libc++abi archive members needs only archive-member selection order) | weak imports (`weak_import`, 4 sites; symbols introduced after 14.0, `macos_api/README.md`) | weak externals (`IMAGE_WEAK_EXTERN_SEARCH_ALIAS`), `/alternatename` [K] |
| TLS models | GD/LD in PIC, IE, LE; relaxations GD→IE→LE (x86-64 `TLSGD`/`TLSLD`/`GOTTPOFF`/`TPOFF32`; AArch64 TLSDESC `ADR_PAGE21/LD64_LO12/ADD_LO12/CALL` → LE). **Static-pie on llvm-libc has no `__tls_get_addr`, so every GD sequence must relax** (INVENTORY Lifecycle notes) | TLV descriptors (`__thread_vars`, `S_THREAD_LOCAL_*` sections), `ARM64_RELOC_TLVP_LOAD_PAGE21/PAGEOFF12` | `.tls$` merge into `.tls`, `_tls_used` (TLS directory), `_tls_index`, `SECREL`/`SECREL_LOW12A`/`HIGH12A` (arm64) |
| Init/fini | `.preinit_array`, `.init_array`, `.fini_array` with priority suffixes (`.init_array.00100` from `init_priority(100)`, `attributes.h:235`), `__{preinit,init,fini}_array_{start,end}` linker symbols read by llvm-libc (`libc/startup/linux/do_start.cpp:31-36,50-63`); `_DYNAMIC` (hidden) for the static-pie base (`do_start.cpp:41,126-127`); `__rela_iplt_{start,end}` for IRELATIVE (`do_start.cpp:135-139`) | `__mod_init_func` (or init offsets) [K], `__dso_handle` | `.CRT$XCA/XCU/XCZ`, `.CRT$XIA/XIZ`, `.CRT$XDA/XDU/XDZ`, `.CRT$XLA..XLZ` grouped by `$` suffix in lexical order (`windows_msvc_startup/sections.cpp`, `tls.cpp`) |
| Dynamic relocations | `R_*_RELATIVE`, `DT_RELR` (`--pack-dyn-relocs=relr`), `R_*_IRELATIVE`, `GLOB_DAT`, `JUMP_SLOT`; static-pie self-relocation (own-libc patch 0010) | chained fixups (`LC_DYLD_CHAINED_FIXUPS`, page starts, rebase/bind formats; patches 0002-0006), two-level namespace binds to install names | base relocations (`.reloc`, DIR64, ARM64 none needed for ADRP), import tables/IAT, delay-load not used [inference] |
| Unwind | `.eh_frame` + `.eh_frame_hdr` (binary search table), `PT_GNU_EH_FRAME` | `__eh_frame` → `__unwind_info` (compact), personality and LSDA tables in `__unwind_info` (patch 0001) | `.pdata` sorted, `.xdata` |
| Properties | `.note.gnu.property` AND-merge (IBT/SHSTK, BTI/PAC), `PT_GNU_PROPERTY`, `PT_GNU_STACK`, `-z relro -z now` | code signature (ad-hoc), `LC_BUILD_VERSION`, `LC_MAIN` | load config (CFG tables `__guard_*`), `IMAGE_DLLCHARACTERISTICS_GUARD_CF`, `DYNAMIC_BASE`, `HIGH_ENTROPY_VA`, `NX_COMPAT` |
| Exports | version scripts with versions (`STXLIB_EXCEPTIONS_1`) | `-exported_symbols_list` | `.def`, `__declspec(dllexport)`; every program exports `stxlib_libc_program_exit` (`windows-msvc-own-rules.cmake:5-15`) |

Relocation kinds actually present in our objects were **not measured**; the expected set [K]:
x86-64 ELF `R_X86_64_{64,PC32,PLT32,GOTPCREL,GOTPCRELX,REX_GOTPCRELX,TLSGD,TLSLD,DTPOFF32,GOTTPOFF,TPOFF32,32S}`;
AArch64 ELF `R_AARCH64_{ABS64,PREL32,PREL64,CALL26,JUMP26,CONDBR19,TSTBR14,ADR_PREL_PG_HI21,ADD_ABS_LO12_NC,LDST{8,16,32,64,128}_ABS_LO12_NC,ADR_GOT_PAGE,LD64_GOT_LO12_NC,TLSDESC_ADR_PAGE21,TLSDESC_LD64_LO12,TLSDESC_ADD_LO12,TLSDESC_CALL,TLSLE_ADD_TPREL_HI12,TLSLE_ADD_TPREL_LO12_NC}`;
Mach-O arm64 `ARM64_RELOC_{UNSIGNED,SUBTRACTOR,BRANCH26,PAGE21,PAGEOFF12,GOT_LOAD_PAGE21,GOT_LOAD_PAGEOFF12,POINTER_TO_GOT,TLVP_LOAD_PAGE21,TLVP_LOAD_PAGEOFF12,ADDEND}`;
COFF x64 `IMAGE_REL_AMD64_{ADDR64,ADDR32NB,REL32,REL32_1..5,SECREL,SECTION}`;
COFF arm64 `IMAGE_REL_ARM64_{ADDR64,ADDR32NB,BRANCH26,PAGEBASE_REL21,PAGEOFFSET_12A,PAGEOFFSET_12L,SECREL,SECREL_LOW12A,SECREL_HIGH12A,SECTION,REL32}`.

### 6.4 Static versus dynamic, as shipped today [M/O]

| Platform | Programs | Libraries |
|---|---|---|
| Linux | PIE, dynamic on glibc (`PT_INTERP`), C++ runtime static; target: static-pie, no `DT_NEEDED` (STUDY stage 1 proof) | `libgui_forms_abi.so.1` (C ABI, guest mode in foreign hosts), optional shared `stxlib_state` |
| macOS | dynamic on libSystem + frameworks, C++ runtime static | `libgui_forms_abi.dylib` |
| Windows | static C library and C++ runtime per image; imports kernel32 (+ GUI DLLs); `rand_s` loads `bcryptprimitives.dll` at run time | optional `stxlib_msvc_runtime.dll` (shared form, needed when exceptions cross DLLs, `msvc_runtime/README.md:45-49`) |

---

## 7. What it takes to compile the C library itself

### 7.1 llvm-libc (Linux fallback core, Windows header-only parts) [O]

- Compiled with `-fpie`, `-ffreestanding` (full build), `-nostdlibinc`/`-nostdinc`, `-fno-builtin`,
  `-fno-exceptions`, `-fno-unwind-tables`, `-fno-rtti`, `-ftrivial-auto-var-init=pattern`,
  `-fstack-protector-strong`, `-fvisibility=hidden` (`libc/cmake/modules/LLVMLibCCompileOptionRules.cmake:226-331`).
- Identifies Clang, GCC and MSVC only (`src/__support/macros/properties/compiler.h:27-44`); written
  in C++17+ with `[[gnu::always_inline]]`, `LIBC_INLINE_ASM` = `__asm__ __volatile__`
  (`src/__support/macros/attributes.h:27-29`).
- Builtins used by `src/__support` and `shared` (census, top): `__builtin_unreachable`,
  `__builtin_elementwise_fma`, `__builtin_elementwise_sqrt` and ~20 other `__builtin_elementwise_*`,
  `__builtin_assume_aligned`, `__builtin_trap`, **`__builtin_memcpy_inline`** (must never become a
  call: used where no `memcpy` exists), `__builtin_{clz,ctz,popcount}g`, `__builtin_frame_address`,
  `__builtin_bit_cast`, `__builtin_arm_isb`, `__builtin_ia32_pause`, `__builtin_{add,sub,mul}_overflow`,
  `__builtin_addc*`/`__builtin_subc*` (multiword arithmetic), `__builtin_shufflevector`,
  `__builtin_convertvector`, `__builtin_reduce_*`, `__builtin_masked_{load,store,gather,scatter,expand_load,compress_store}`,
  `__builtin_align_up/down`, `__builtin_is_aligned`, `__builtin_readcyclecounter`,
  `__builtin_aarch64_{get,set}_{fpcr,fpsr}`, `__builtin_arm_wsr64`/`__builtin_aarch64_wsr64("tpidr_el0", …)`
  (`startup/linux/aarch64/tls.cpp:77-81`), `_Float16` math builtins. The Windows libc compiles these
  headers today (`windows/libc/README.md:35-54`), so MIR needs them on Windows as well.
- System calls: GNU inline asm with **local register variables** (`register long r10 __asm__("r10")`,
  `x8`, `x0..x5`) and the `syscall` / `svc #0` instructions (`src/__support/OSUtil/linux/x86_64/syscall.h:24-67`,
  `aarch64/syscall.h:16-30`); vDSO lookup (`vdso.cpp`).
- Startup: `_start` aligns `%rsp`/`%rbp` with inline asm and finds `argc` at
  `__builtin_frame_address(0) + 1`, relying on "This TU is compiled with -fno-omit-frame-pointer"
  (`startup/linux/x86_64/start.cpp`) — a frame-layout contract MIR must reproduce or replace with its
  own `_start`; `do_start` reads `AT_PHDR`, `AT_PHNUM`, `AT_PAGESZ`, `AT_HWCAP(2)`, `PT_DYNAMIC`,
  `PT_TLS`, `PT_GNU_PROPERTY`, applies IRELATIVE (ifunc) relocations, calls `.preinit_array` and
  `.init_array`, registers `.fini_array` with `atexit` (`do_start.cpp:50-166`). It **does not apply
  `R_*_RELATIVE`/`DT_RELR`** (own-libc patch 0010 adds it). `crti.cpp`/`crtn.cpp` exist
  (`startup/linux/`), plus `gnu_property_section.cpp`.
- TLS: static TLS only, from `PT_TLS`; x86-64 TCB self-pointer and the canary at offset 0x28
  (`startup/linux/x86_64/tls.cpp:30-60`); aarch64 `tpidr_el0`. No `__tls_get_addr`, no dynamic loader,
  `dlfcn` stubs (STUDY §2.1 [K]).
- Own-libc audit patches against 23.1.7 (`work/own-libc/patches/0010-0024`): static-pie
  self-relocation, signal-restorer unwind info, vector `strchr` family, word string loads, `fma`
  signed zero, `logb(inf)` flag, printf narrow signed and `%.Ns`, `vasprintf` allocation failure,
  scanf scanset/EOF, strict UTF-8, C-locale fixes, `wmemcmp` overflow, `frexp` exponent config,
  aarch64 entrypoint parity.

### 7.2 STXlib's own C library (Windows) and startup shim [O]

- Built with `-nostdinc` against STXlib's own headers only (`msvc_runtime/README.md:41`,
  `system_interim.h`); assembly per architecture (`setjmp_x64.S`, `setjmp_arm64.S`, `thunks_*.S`,
  `funclet_arm64.S`, `entries_*.S`) — MIR needs an assembler for both architectures in GNU syntax
  with `.seh_*` (COFF) and `.cfi_*` (ELF/Mach-O) directives [K for the directive sets].
- Needs compiler support for: `__declspec(allocate("…"))` and `#pragma section` for `.CRT$X*` and
  `.tls$`, `__ImageBase`, `__fastfail` (intrinsic `int 0x29` / `brk #0xF003`), `__readgsqword`/x18
  TEB access, `/GS` cookie, CFG check emission, `__declspec(selectany/uuid/novtable/dllimport/align)`,
  `#pragma pack` (846 sites), `#pragma comment` (12), `__uuidof`, MSVC name mangling, the MSVC C++ ABI
  (vftables, member pointers, RTTI, `this`-adjusting thunks) and, for the stx target, landing pads
  under SEH unwind data.
- Entry points the shim defines: `mainCRTStartup`, `wmainCRTStartup`, `WinMainCRTStartup`,
  `wWinMainCRTStartup`, `_DllMainCRTStartup`; `_initterm`, `_initterm_e`, `_onexit`, `atexit`
  (`windows_msvc_startup/*.cpp`, symbol census).

### 7.3 macOS guest layer

No raw system calls ever (Go's precedent; STUDY §2.3). The compiler must emit calls bound by name to
`libSystem.B.dylib` through the generated install-name table; `errno` through `__error()`; the
environment through `_NSGetEnviron`. Nothing of libc is compiled for macOS today except STXlib's
pure functions.

### 7.4 Startup objects and loaders, summary

| Platform | Today | Target (STUDY) |
|---|---|---|
| Linux | gcc `crt1.o`, `crti.o`, `crtbegin.o`, `crtend.o`, `crtn.o`; glibc `ld-linux` | llvm-libc `crt1.o`, compiler-rt `crtbegin.o`/`crtend.o` (`COMPILER_RT_BUILD_CRT`), static-pie, no loader |
| macOS | dyld, `LC_MAIN` | unchanged |
| Windows | STXlib startup shim, no loader assumptions beyond the PE loader and TLS callbacks | unchanged |

---

## Minimum a compiler must provide before libc++ headers parse

For `#include <vector> <string> <memory> <atomic> <ranges> <format> <iostream>` in `-std=c++20`
against libc++ 23.1.7 configured as ours (`_LIBCPP_HAS_*` as in `tools/windows_libcxx/__config_site`):

1. **Identity:** `__clang__` with `__clang_major__ >= 21` (23 to match), `__clang_minor__`,
   `__GNUC__ 4`/`__GNUC_MINOR__ 2`, `__cplusplus 202002L`, `__BYTE_ORDER__` and
   `__ORDER_{LITTLE,BIG}_ENDIAN__`, `__ELF__`/`__MACH__`+`__APPLE__`/`_WIN32`+`_MSC_VER` per
   target, `__linux__`, `__x86_64__`/`__aarch64__`, `__SIZEOF_*__`, `__CHAR_BIT__`, the float-limit
   macros, `__STDCPP_DEFAULT_NEW_ALIGNMENT__`, `__SIZEOF_INT128__`, `__cpp_*` feature macros
   (`__cpp_rtti`, `__cpp_exceptions`, `__cpp_char8_t`, `__cpp_aligned_new`,
   `__cpp_sized_deallocation`, `__cpp_concepts`, `__cpp_impl_three_way_comparison`), the SSE/AVX/NEON
   feature macros of the target baseline. Without `__clang__`, the macOS arm64 `std::string`
   layout and the atomics implementation change (§2.1).
2. **Preprocessor:** `__has_builtin`, `__has_feature`, `__has_extension`, `__has_attribute`,
   `__has_cpp_attribute`, `__has_include`, `__has_include_next`, `#include_next`, `_Pragma`,
   `push_macro`/`pop_macro`, `#pragma GCC system_header`, `#pragma clang diagnostic`, and
   **`#pragma clang attribute <name>.push(__attribute__((…)), apply_to = function)` / `.pop`**.
3. **Every unguarded intrinsic of §2.2** (about 45 type traits plus `__type_pack_element`,
   `__underlying_type`, `__builtin_addressof`, `__builtin_is_constant_evaluated`,
   `__builtin_launder`, `__builtin_bit_cast`, `__builtin_source_location`,
   `__builtin_operator_new/delete`, `__builtin_{clz,ctz,popcount}g`, the overflow, memory, string and
   math builtins), plus `__make_integer_seq` or `__integer_pack`.
4. **Attributes:** `visibility`, `abi_tag` (with Itanium mangling of tags), `always_inline`,
   `exclude_from_explicit_instantiation`, `__nodebug__`, `no_unique_address` (layout-exact),
   `packed`, `aligned`, `malloc`, `init_priority`, `format`, `no_sanitize`, `using_if_exists`
   (else every missing C name is an error), `ext_vector_type` and `vector_size` (Clang branch),
   `__declspec(dllimport/dllexport)` and `msvc::no_unique_address` on Windows.
5. **Types and language:** `__int128`, `_BitInt(N)` (Clang branch of `<bitset>`), `_Atomic(T)` in
   C++ with `__c11_atomic_*`, `char8_t`, concepts with correct subsumption, constexpr heap
   allocation, consteval, CTAD, template lambdas, three-way comparison, conditionally trivial
   special members, inline namespaces, `extern template`, deleted poison-pill ADL, hidden friends.
6. **Freestanding headers of its own** in a resource directory: `stddef.h`, `stdarg.h`
   (`__builtin_va_*`), `stdint.h` fallthrough, `float.h`, `limits.h`, `stdatomic.h`, and the
   target intrinsic headers (`immintrin.h` family over `__builtin_ia32_*`, `arm_neon.h` over
   `__builtin_neon_*`) that STXlib, stx_skia and llvm-libc include; every toolchain file adds
   `-isystem <resource>/include` after `-nostdinc` (`windows-msvc-own.cmake:243-254`,
   `macos-from-linux.cmake:160-176`).

## Minimum before a C++ program links and runs on each platform

| | Linux x86-64 / arm64 (today's glibc route) | Linux (stage-1 static-pie route) | macOS arm64 | Windows x64 / arm64 (own runtime) |
|---|---|---|---|---|
| Object writer | ELF64 with COMDAT groups, `.eh_frame` CFI, `.gcc_except_table`, `.init_array`(.prio), TLS (GD in PIC), `.note.gnu.property`, `.note.GNU-stack` | same | Mach-O with `.subsections_via_symbols`, `__eh_frame`, `__gcc_except_tab`, TLV sections, `__mod_init_func`, weak defs | COFF with COMDAT selections, `.pdata/.xdata`, `.CRT$X*`, `.tls$`, `.drectve`, `.gfids`/`.giats`/`.gljmp`/`.gehcont` CFG tables |
| Codegen ABI | SysV x86-64 / AAPCS64; Itanium C++ ABI (mangling, vtables, RTTI, guard ABI, EH) | same | Apple arm64 ABI (Itanium with Apple differences: `_LIBCPP_ABI_ITANIUM_WITH_ARM_DIFFERENCES`, `abi.h:39-40`), ObjC/ObjC++ with ARC for the host | MS x64 / ARM64 calling conventions, **MSVC C++ ABI**, funclet EH (pc) or landing pads under SEH (stx), `/GS`, CFG checks |
| Runtime it links | libc++.a, libc++abi.a, libunwind.a (or STXlib's exception runtime), glibc, **libgcc/libgcc_s** (to be replaced by compiler-rt builtins), gcc crt objects | libc++, libc++abi (or STXlib), libunwind, llvm-libc `libc.a`/`libm.a`/`crt1.o` with patches 0010/0011, compiler-rt builtins and `crtbegin/crtend`, STXlib outline atomics (arm64) | libc++/libc++abi/libunwind static, `libclang_rt.osx.a`, libSystem/libobjc/frameworks bound by name | libc++.lib (NO_VCRUNTIME), `stx_msvc_startup.lib`, `stxlib_msvc_runtime_*.lib`, `stxlib_libc.lib`, `stxlib_windows_builtins.lib` (128-bit division), kernel32 and DLL import libraries |
| Compiler-emitted symbols that must resolve | `__cxa_*`, `__gxx_personality_v0`, `_Unwind_Resume`, `__cxa_guard_*`, `__cxa_atexit`, `__dso_handle`, `__tls_get_addr`, `__cxa_thread_atexit`, `__stack_chk_fail` (+ `%fs:0x28` canary), `__divti3` & co, `__aarch64_*` (STXlib), mem* | same, with GD TLS relaxed to LE, `__stack_chk_guard` (arm64), `dl_iterate_phdr` for unwinding | as Linux minus TLS GD; `_tlv_bootstrap`, `___stack_chk_*`, `__isPlatformVersionAtLeast`, `objc_*` | `__chkstk`, `_fltused`, `__security_cookie`/`__security_check_cookie`/`__GSHandlerCheck`, `__guard_*`, `_tls_index`/`_tls_used`, `_Init_thread_*`, `__CxxFrameHandler3`/`_CxxThrowException` (pc) or `__stx_throw`/`__stx_personality_v1` (stx), `__C_specific_handler`, `__RTDynamicCast`/`__RTtypeid`, `??_7type_info@@6B@`, `_purecall`, `__divti3` & co, mem* |
| Linker features | ld.lld-equivalent: archives, COMDAT, `--gc-sections`, `--whole-archive`, version scripts, `-z relro -z now`, `--eh-frame-hdr`, PIE, property-note merge, `-Map` | + static-pie (`-static-pie`, `_DYNAMIC`, RELR), `__init_array_*`/`__rela_iplt_*` symbols, TLS relaxation | ld64.lld-equivalent: chained fixups (correct by construction, patches 0002-0006), compact unwind with unique entries (0001), ad-hoc code signature, `-dead_strip`, `-force_load`, `-exported_symbols_list`, `.tbd` v4 stubs, two-level namespace, ObjC selector-stub synthesis | lld-link-equivalent: `/NODEFAULTLIB`, `/WHOLEARCHIVE`, `/OPT:REF`, `/guard:cf` (load config + tables), `.def` exports and import libraries, `$`-grouped sections, TLS directory, `/noimplib`, `/lldmap`, `/ENTRY`, `/SUBSYSTEM`, base relocations, `.pdata` sorting |
| Invariants to hold | setjmp return-twice (0007) | same | — | arm64 CATCHRET x0 (0009); stx target: every function gets an unwind record (`-fasynchronous-unwind-tables` behaviour) |
| Output determinism | `-ffp-contract=off` on first-party code (`gui_forms/CMakeLists.txt:3957`) and no fast-math: the byte-identity gate across linux-x86 and mac-arm64 (owner memory, "Equivalence by bytes") depends on it | | | |

## Open facts that need a build machine to settle

1. The relocation kinds, COMDAT selections and section names actually present in our objects per
   target (`llvm-readobj -r --sections` over one full build of each of the five targets); §6.3's list
   is [K].
2. The compiler-rt builtins actually referenced on **Linux arm64**, **macOS arm64** and **Windows
   arm64** (`llvm-nm -u` over every object, minus what any library defines). Measured only on Linux
   x86-64 (`__divti3`) and Windows x64 (none) [M].
3. Whether any of our code emits `__atomic_*` generic libcalls (oversized atomics), `_Float16`
   conversions or `long double` binary128 helpers on Linux arm64.
4. The full set of libc++abi, libunwind and compiler-rt 23.1.7 entry points and their exact ABIs:
   those sources are not on this laptop; unpack the pinned tarball (`dad1251b…`) on the M4 or NUC
   and confirm every [K] in §3 and §4.
5. Clang 23.1.7's default TLS dialect on x86-64 Linux (GD vs TLSDESC) and whether lld relaxes every
   sequence in our objects to LE in a static-pie link (stage-1 proof 1).
6. Which `long double`, `__int128` and `_BitInt` paths libc++'s compiled sources (`libcxx/src`)
   reference per target (a libc++ build log with `-v` and `llvm-nm -u` on `libc++.a`).
7. Whether `#pragma clang attribute` and `abi_tag` change the mangled names of anything that crosses
   an archive boundary in our build (compare `llvm-nm` of `libc++.a` with and without the pragma);
   this decides whether MIR may defer `#pragma clang attribute`.
8. The ASan shadow offsets and dynamic-shadow behaviour per target in compiler-rt 23.1.7
   (`asan_mapping.h`, `AddressSanitizer.cpp`), and the UBSan handler ABI version strings.
9. The macOS init-section form ld64.lld 23.1.7 writes for a macOS 14 target (`__mod_init_func`
   versus init offsets) and whether chained fixups are on by default at that deployment target.
10. Whether MSan in `cmake/msan-linux.cmake` takes its runtime from LLVM's official archive (gf1
    does not build it, `recipe/common.cmake:84`).
11. What the out-of-tree flags `-fstx-trace` and `-mllvm -managed-safepoints-enable` emit (calls,
    sections, symbols) and whether any pinned compiler has them today (`check_cxx_compiler_flag`
    probes; the gf1 series lists no such patch, so the "harness's own LLVM packages" claim in
    `StxlibManagedProfile.cmake:8-9` has no visible patch behind it).
12. The patch that gives a compiler the `<arch>-stx-windows-msvc` target (landing pads under SEH,
    `__stx_throw`, `__stx_personality_v1`): named in STXlib but not found in the gf1 series or on
    this laptop; its exact table formats are what MIR must emit natively.
