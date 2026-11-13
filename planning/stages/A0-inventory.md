# A0: GUI.Forms' outward calls and `std::` surface

Inventory of 2026-11-13 by seat sb1 (boundary): what GUI.Forms calls
outside itself (the platform, the C library, the C++ library's host
services), inside and outside its hosts, and every `std::` name in its
public headers and C ABI surfaces. It is the input to the platform layer
(what STXlib must supply) and to the type boundary (what crosses GUI.Forms'
public surface today). It is written to stand alone for the GUI.Forms
coordinator.

## 1. Snapshot and method

- **Commit:** GUI.Forms `b1313f3896f407cba7dd31e867901fc6d9301aa0`, origin/main
  as fetched in `~/Developer/gui_forms` (2026-11-11). Read only through git
  (`ls-tree`, `cat-file`); no working tree was read or changed.
- **The commit first named, `2fe87fd9b`** (2026-10-29), is that clone's local
  `main`, 893 commits behind. It lacks the sealed C ABI (`gf_abi.h`), the C#
  bindings, shadow frames and the fail-fast boundary, and has 1,046 product
  files against 1,598. It was inventoried too, for comparison only (section
  5).
- **Scope:** product code, `src/` and `include/` (1,598 C, C++ and
  Objective-C++ files). Tests, tools, demos, examples, benchmarks, fuzzers,
  bindings and the stx package are outside it; stx's own outward calls belong
  to an inventory of stx at its pin (`1f5c6f54`).
- **Tool:** `sb1/dev/tools/gf_inventory.py --repo <clone> --commit <rev>
  --out <dir>` (Python, no compiler). Raw tables: `sb1/dev/logs/inventory-b1313f389/`
  (`outward.tsv`, `includes.tsv`, `std_types.tsv`, `std_by_header.tsv`,
  `summary.txt`) and `inventory-2fe87fd9b/`.
- **What the method is.** A lexical scan: comments and literals removed,
  names matched. Unqualified C and POSIX names count only in files that
  include the declaring header, and only in call position (not after `.`,
  `->` or a type). It does not see calls hidden in macros it does not expand,
  calls through function pointers, or `std::` names reached through `using`
  declarations. Counts are occurrences in source, not call frequencies. It is
  an inventory, not a proof of completeness; the A2 swap-in re-reads the
  files it touches.
- **Window-system calls inside the hosts** (Win32, AppKit, X11) are listed
  by header and link library, not call by call: they stay GUI.Forms' (A0
  migration note, section 5).

## 2. Outward calls outside the hosts

Everything here would move onto STXlib's platform layer or owned
algorithms. "Files" counts files, the second number occurrences.

| Family | Files | Occ. | Names (occurrences) | Main files |
|---|---|---|---|---|
| C++ threads and synchronisation | 68 | 372 | `std::mutex` 178, `std::this_thread::get_id` 126, `std::thread` 57, `std::condition_variable` 7, `std::recursive_mutex` 2, `std::this_thread::sleep_for` 2 | render `prepared_window_session.cpp`, `prepared_service.cpp`, `worker_probe.cpp`; core `sub_surface.cpp`, `text_mask_service.cpp`, `cursor_interaction.cpp`; abi `drawing_c_api.cpp`, `abi_registry.cpp` |
| POSIX threads | 2 | 51 | `pthread_mutex_*`, `pthread_cond_*`, `pthread_create`, `pthread_join`, `pthread_self`, `pthread_equal` (49, the C thread pool); `pthread_main_np` 2 | core `threading/atomic_pool/atomic_pool.c` (shared library `gui_forms_threading`); runtime `application/application.cpp` |
| C++ clocks | 17 | 37 | `std::chrono::steady_clock` 35, `system_clock` 2 | core `familiar_themes.cpp`, `gui_forms_theme.cpp`; render `text_layout_diagnostics.hpp`; several controls |
| C++ files | 11 | 107 | `std::filesystem` 94, `std::ifstream` 9, `std::ofstream` 2, `std::istreambuf_iterator` 2 | runtime `user_themes/theme_files.cpp` (39); render `skia_raster_smoke.cpp`, `bundled_font_memory_report.cpp`; core `bundled_font_set.cpp`; audio `audio.cpp`; abi `drawing_skia_c_api.cpp`; public header `audio/audio.hpp` |
| C stdio | 32 | 85 | `snprintf` 25, `fputs` 25, `fprintf` 17, `remove` 5, `fflush` 4, `printf` 3, `fputc` 2, `fopen`/`_wfopen`/`fclose`/`fwrite` 1 each | render `skia_raster_smoke.cpp`; core `fail_fast.cpp`, `theme_diagnostics.cpp`, `frame_capture.cpp`; runtime `theme_files.cpp`; controls `gallery_controls.cpp` |
| C++ console and streams | 25 | 77 | `std::ostringstream` 51, `std::setprecision` 9, `std::fixed` 5, `std::setw` 5, `std::hex` 3, `std::istringstream` 2, `std::setfill` 2 | core `visual_inspection_snapshot.cpp`, `binding_value.cpp`, `semantic_snapshot.cpp`; controls `visual_inspector_view.cpp`, `numeric_up_down.cpp` |
| C++ numeric text | 108 | 431 | `std::to_string` 386, `std::from_chars` 25, `std::to_chars` 20 | core `theme_compiler.cpp`, `binding_value.cpp`, `graphics_recorder.cpp`, `dock_layout_persistence.cpp`, `form_generator.cpp` |
| C++ locale and C ctype | 11 | 15 | `std::locale` 8, `isspace`/`std::isspace` 6, `isalpha` 1 | controls `label.cpp`, `basic_control_rendering.cpp`, `typography_specimen.cpp`, `date_time_utilities.cpp`, `gauge_base.cpp`; core `binding_value.cpp` |
| Transcendental math | 24 | 103 | `std::sin` 18, `std::cos` 18, `std::hypot` 17, `std::pow` 8, `std::cbrt` 6, `std::atan2` 5, `std::exp2` 4, `std::log2` 3, `std::acos` 3, `std::tan`, `std::exp` | core `color.cpp`, `dark_variant.cpp`, `graphics_path.cpp`, `effect_canvas.cpp`; render `skia_executor.cpp`; controls `raster_canvas.cpp`, `dial.cpp` |
| C stdlib: environment and process | 9 | 17 | `abort` 10, `getenv` 6, `_wgetenv` 1 | render `prepared_skia_frame.cpp`; core `restrict.hpp`, `fail_fast.cpp`, `window.cpp`, `invalidation_overlay.cpp`; abi `drawing_platform_windows.cpp`, `drawing_skia_c_api.cpp`; runtime `theme_files.cpp` |
| C stdlib: allocation | 1 | 9 | `calloc` 2, `free` 7 | core `atomic_pool.c` |
| C stdlib: numeric text | 1 | 2 | `strtoull`, `atoi` | render `bundled_font_memory_report.cpp` |
| Library-variable ordering (not calls; determinism) | 107 | 289 | `std::unordered_map` 139, `std::unordered_set` 77, `std::sort` 65, `std::hash` 8 | abi `abi_overlays.cpp`, `abi_windows_paint_endpoint.cpp`; render `skia_raster.cpp`; core `theme_compiler.cpp`, `window.cpp` |

**Platform calls outside the hosts**, file by file (the platform headers
outside `src/host/` are included by exactly these files):

| File | Platform | Calls |
|---|---|---|
| `src/core/failure/fail_fast.cpp` | Windows; POSIX | `RtlCaptureStackBackTrace`, `GetModuleHandleExA`, `GetModuleFileNameA`; `backtrace`, `backtrace_symbols_fd` (`<execinfo.h>`) |
| `src/core/text/localizable/localizable.cpp` | Windows; macOS; ELF | `GetModuleHandleExW`, `GetCurrentProcess` (`<psapi.h>`); `_dyld_image_count`, `_dyld_get_image_header`, `getsectiondata`; `ElfW` section reading |
| `src/runtime/user_themes/theme_files.cpp` | Windows; macOS | `GetModuleFileNameW`, `GetCommandLineW`, `_wgetenv`; `_NSGetExecutablePath`, `_NSGetArgc`, `_NSGetArgv`; plus `std::filesystem`, `getenv`, `fopen` |
| `src/runtime/application/application.cpp` | macOS | `pthread_main_np` |
| `src/abi/drawing_platform_windows.cpp` | Windows GDI | `CreateDIBSection`, `CreateCompatibleDC`, `SelectObject`, `DeleteObject`, `DeleteDC`, `BitBlt`, `StretchDIBits`, `GetDIBits`, `GetPixel`, `GdiFlush`, `GetDeviceCaps`, `GetClipBox`, `GetObjectW`, `GetObjectType`, `GetCurrentObject`, `GetDC`, `ReleaseDC`, `WindowFromDC`, `LoadLibraryW`, `GetModuleHandleW`, `GetProcAddress`, `GetLastError`; `getenv` |
| `src/abi/drawing_skia_c_api.cpp` | Windows; POSIX | `CreateFontW`, `GetFontData`, `GetTextFaceW`, `CreateCompatibleDC`, `SelectObject`, `DeleteObject`, `DeleteDC`, `RegOpenKeyExW`, `RegQueryValueExW`, `RegCloseKey`, `GetWindowsDirectoryW`, `GetModuleHandleExW`, `GetModuleFileNameW`, `CompareStringOrdinal`, `MultiByteToWideChar`, `WideCharToMultiByte`; `dladdr` |
| `src/render/skia/executor/core_text_font_bytes.cpp` | macOS CoreText | `CTFontDescriptorCreateWithAttributes`, `CTFontDescriptorCreateMatchingFontDescriptor`, `CTFontCreateWithFontDescriptor`, `CTFontCopyTable`, `CTFontCopyAvailableTables`, `CFDictionary*`, `CFData*`, `CFArray*`, `CFSetCreate`, `CFNumberCreate`, `CFStringCreateWithBytes`, `CFRelease` |
| `src/render/skia/bundled_font_memory_report.cpp` | macOS Mach | `mach_task_self`, `task_info`; `strtoull`, `atoi`, `std::filesystem` |
| `src/core/threading/atomic_pool/atomic_pool.c` | POSIX threads | the pthread calls above, `calloc`, `free` |

**Grouped for the platform layer** (what STXlib's interface modules must
supply, against stx_auxlib's existing modules):

| Service | GUI.Forms uses today (outside hosts) | stx_auxlib 08c8132 module |
|---|---|---|
| threads, locks, condition variables, thread identity, sleep | `std::thread`, `std::mutex`, `std::condition_variable`, `std::this_thread`, pthreads | `threads.hpp`, `thread_pool.hpp` (a port of the same C pool) |
| main-thread test | `pthread_main_np` | none |
| clocks | `steady_clock`, `system_clock` | `clocks.hpp` |
| files and directories | `std::filesystem`, streams, `fopen`, `remove` | `files.hpp`, `paths.hpp` |
| environment | `getenv`, `_wgetenv` | `environment.hpp` |
| executable path and arguments | `_NSGetExecutablePath`, `_NSGetArgv`, `GetModuleFileNameW`, `GetCommandLineW` | `capabilities.hpp` (`current_executable`); arguments: none |
| own-image sections and module lookup | `getsectiondata`, `_dyld_*`, ELF sections, `GetModuleHandleExW`, `dladdr` | none |
| process exit and fault report | `abort`, stack capture (`backtrace`, `RtlCaptureStackBackTrace`) | `process.hpp` (fault handler, exit); stack capture: none |
| console and diagnostics output | `fprintf`/`fputs` to stderr, `printf` | `console.hpp` |
| numeric and diagnostic text | `std::to_string`, streams with manipulators, `snprintf`, `to_chars`, `from_chars`, `strtoull`, `atoi` | `text.hpp` |
| character classes | `std::locale`, `isspace`, `isalpha` | `text.hpp` (locale-free tests) |
| transcendental math | `std::sin` ... `std::pow` | `math.hpp` |
| font bytes from the system | GDI (`CreateFontW`, `GetFontData`), the registry, CoreText | none (a platform capability, or GUI.Forms host work: to agree) |
| GDI drawing for the compatibility paint path | `drawing_platform_windows.cpp` | none (window-system work: stays GUI.Forms') |
| task memory report | `task_info` | none (diagnostic) |

## 3. Outward calls inside the hosts

**Operating-system and library services the hosts use** (would move onto
the platform layer with the rest):

| Family | Files | Occ. | Names (occurrences) | Main files |
|---|---|---|---|---|
| C++ clocks | 7 | 94 | `std::chrono::steady_clock` 94 | `macos_host.mm` 33, `windows_host.cpp` 28, `linux_host.cpp` 18 |
| C stdio | 13 | 79 | `fprintf` 46, `fflush` 29, `snprintf` 3, `remove` 1 | `windows_host.cpp` 51, `*_application_run.inc`, `gallery_main.*` |
| C++ files | 6 | 50 | `std::filesystem` 50 | `linux_dialogs.cpp` 19, `windows_host.cpp` 12, `linux_host.cpp` 10, `macos_host.mm` 7 |
| C++ numeric text | 13 | 40 | `std::to_string` 39, `std::to_chars` 1 | `macos_host.mm` 15, `windows_host.cpp` 11 |
| C++ console and streams | 8 | 32 | `std::ostringstream` 24, `std::istringstream` 5, `std::cout`, `std::cerr`, `std::hex` | headless host 20, `windows_host.cpp` 5 |
| POSIX and Unix | 6 | 27 | `sigaction` 4, `close` 4, `fcntl` 3, `poll` 2, `write` 2, `shutdown` 2, `dladdr` 2, `pipe`, `read`, `getpid`, `sigemptyset`, `clock_gettime`, `mmap`, `mprotect` | `linux_host.cpp` 18 (self-pipe wake and signals), `posix/fonts/sealed_pages_posix.cpp` 3 (`mmap`, `mprotect`) |
| C++ threads and synchronisation | 7 | 25 | `std::mutex` 9, `std::this_thread::get_id` 8, `std::thread` 6, `std::condition_variable` 2 | `linux_host.cpp`, `windows_compatibility_paint_endpoint.cpp`, `dib_frame_store.cpp` |
| C string conversion | 4 | 13 | `WideCharToMultiByte` 7, `MultiByteToWideChar` 6 | `windows_semantic_source.cpp`, `windows_host.cpp`, `windows_notify_icons.cpp` |
| C stdlib | 6 | 10 | `getenv` 5, `_wgetenv`, `abort`, `strtod`, `malloc`, `free` | `windows_host.cpp`, `linux_host.cpp`, `x11_tray_icons.cpp` |
| C locale and ctype | 2 | 3 | `toupper` 2, `setlocale` 1 | `linux_dialogs.cpp`, `linux_host.cpp` |
| Apple and Mach | 3 | 5 | `dispatch_get_main_queue` 3, `CFRelease`, `pthread_main_np` | `appkit_host_services.mm`, `macos_splashscreen.inc` |
| Library-variable ordering | 6 | 9 | `std::unordered_set` 5, `std::sort` 4 | `win32_compat_shim.cpp`, `windows_automation.cpp` |

**Window-system families** (stay GUI.Forms' host adapters):

| Host | Headers (files including) | Link libraries |
|---|---|---|
| Windows | `windows.h` (15), `dwmapi.h` (2), `shellapi.h` (2), `uiautomation.h` (2), `windowsx.h`, `commdlg.h`, `imm.h`, `oleacc.h`, `oleauto.h`, `shlobj.h`, `shobjidl.h`, `versionhelpers.h` | user32, gdi32, imm32, ole32, oleaut32, oleacc, uiautomationcore, uuid, comdlg32, shell32 |
| macOS | `AppKit/AppKit.h` (6), `CoreGraphics` (2), `UniformTypeIdentifiers` (2), `CoreVideo`, `QuartzCore/CADisplayLink.h`, `QuartzCore/CABase.h` | AppKit, QuartzCore, CoreGraphics, UniformTypeIdentifiers (CoreFoundation and CoreText for the Skia text path) |
| Linux | `X11/Xlib.h` (7), `X11/Xatom.h` (6), `X11/Xutil.h` (6), `Xfixes` (2), `Xrandr` (2), `XShm`, `Xrender`, `Xcursor`, `XKBlib`, `atk/atk.h`, `atk-bridge.h`, `gio/gio.h`, `sys/shm.h`, `sys/ipc.h` | X11, Xfixes, Xrender, Xcursor, Xrandr and Xext when present, ATK through pkg-config |

## 4. `std::` names in the public headers and C ABI surfaces

**C ABI surfaces carry none.** `include/gui_forms/c/gf_abi.h`,
`include/gui_forms/c/gf_abi.hpp`, `include/gui_forms/drawing_c_api.h` and the
thread pool's `atomic_pool.h` contain no `std::` name. The C# bindings sit
on `gf_abi.h` alone.

**The C++ public headers are the `std::` surface.** 562 of the 652 public
headers under `include/gui_forms/` name something in `std::`; 447 name a
`std::` type whose layout or behaviour the C++ library sets. That surface
crosses a shared-library boundary: `gui_forms_application` exports the C++
API (macOS force-loads the archives; MinGW links with
`--export-all-symbols`), and the C ABI library links it.

By category (distinct names; occurrences; headers using any):

| Category | Names | Occ. | Headers | Names and occurrences (headers) |
|---|---|---|---|---|
| owning text and containers | 7 | 3,108 | 352 | `std::string` 1,641 (253), `std::vector` 1,199 (218), `std::array` 209 (101), `std::unordered_map` 42 (25), `std::map` 8 (5), `std::unordered_set` 6 (5), `std::deque` 3 (2) |
| views | 2 | 1,386 | 275 | `std::string_view` 738 (173), `std::span` 648 (213) |
| ownership and callables | 5 | 1,052 | 192 | `std::shared_ptr` 705 (162), `std::function` 132 (22), `std::unique_ptr` 125 (63), `std::weak_ptr` 86 (41), `std::enable_shared_from_this` 4 (4) |
| states and alternatives | 7 | 966 | 174 | `std::optional` 904 (167), `std::any` 24 (7), `std::variant` 19 (10), `std::nullopt` 10, `std::tuple` 4, `std::pair` 3, `std::monostate` 2 |
| time | 5 | 97 | 41 | `std::chrono::milliseconds` 85 (33), `nanoseconds` 5, `steady_clock::time_point` 4 (4), `steady_clock` 2, `microseconds` 1 |
| numbers | 3 | 40 | 20 | `std::numeric_limits` 24, `std::strong_ordering` 15, `std::partial_ordering` 1 |
| exceptions | 6 | 38 | 15 | `std::invalid_argument` 12 (7), `std::logic_error` 11 (5), `std::out_of_range` 6 (2), `std::exception_ptr` 4 (4), `std::length_error` 3 (2), `std::runtime_error` 2 (1) |
| threads and atomics | 7 | 32 | 16 | `std::atomic` 15 (8), `std::thread::id` 7 (6), `std::stop_token` 4 (3), `std::memory_order_*` 4, `std::mutex` 1, `std::thread` 1 |
| files | 1 | 4 | 1 | `std::filesystem::path` 4 (`audio/audio.hpp`) |
| integer and size aliases | 11 | 5,376 | 392 | `std::uint32_t`, `std::size_t` and the like: fixed by the platform ABI, no layout risk |
| type machinery | 33 | 119 | 28 | traits and concepts, compile time only |
| functions and algorithms | 26 | 1,954 | 170 | `std::move`, `std::as_const`, `std::make_shared`, `std::isfinite`... (not types) |

Notable single placements, which the type boundary decides first:

- `std::any` in `control/control/control.hpp`,
  `control/control_capabilities`, `image_list/image_list`, and the error and
  help providers (7 headers). House style admits no general `std::any`
  architecture beyond existing inert-metadata fields.
- `std::thread` in `surface_root/sub_surface/sub_surface.hpp`; `std::mutex`
  in `control/control/control.hpp`; `std::filesystem::path` in
  `audio/audio.hpp`: host types in public headers.
- `std::exception_ptr` in `application/application.hpp`,
  `background_worker`, `dispatcher/operation/dispatch_operation.hpp` and
  `thread_exception_dialog`: exceptions as part of the C++ API (the A1
  shadowing note, boundary B5).
- `std::function` in 22 headers, among them `event/event/event.hpp`,
  `control/control/control.hpp` and `application/application.hpp`: the
  callback surface the type boundary replaces with named targets and
  context.

The full per-header list is `std_by_header.tsv` (one row per header and
name).

## 5. Comparison with `2fe87fd9b`

| Measure | `2fe87fd9b` (2026-10-29) | `b1313f389` (2026-11-11) |
|---|---|---|
| product files scanned | 1,046 | 1,598 |
| public headers | 366 | 652 (plus the C surfaces) |
| `gf_abi.h`, C# bindings, shadow frames, fail-fast boundary | absent | present |
| C++ threads outside hosts | 58 files, 293 | 68 files, 372 |
| `std::to_string` and friends outside hosts | 90 files, 379 | 108 files, 431 |
| transcendental math outside hosts | 11 files, 46 | 24 files, 103 |
| headers carrying `std::string` | (in `std_types.tsv`) | 253 |

The older snapshot understates every family and has no C ABI to inventory.

## 6. What this means for STXlib

- **Platform layer, first slice:** threads and locks (the largest family by
  far), clocks, files and paths, environment, executable path and
  arguments, process exit with stack capture, stderr output, numeric text,
  character classes. All but the main-thread test, image sections and stack
  capture have an stx_auxlib module to port.
- **Owned algorithms already cover** the transcendental math and numeric
  text GUI.Forms uses; the swap-in replaces 103 math and 431 text
  occurrences outside the hosts.
- **Determinism:** 289 uses of unordered containers and `std::sort` outside
  the hosts depend on the C++ library's hash and sort; where iteration order
  or tie order reaches output, they need owned ordering (not part of the
  pre-1.0 scope; listed for the record).
- **Type boundary:** the C ABI is already `std::`-free; the work is the C++
  public surface across `gui_forms_application`, led by `std::string`,
  `std::vector`, `std::span`/`std::string_view`, `std::shared_ptr`,
  `std::optional` and `std::function`. Which of these GUI.Forms replaces
  before 1.0, and how, is the A2 proposal's to stage with its coordinator.
