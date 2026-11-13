# A0: GUI.Forms' outward calls and `std::` surface

Inventory by seat sb1 (boundary), first written 2026-11-13 at cp28 and
refreshed the same day at cp31. It lists what GUI.Forms calls outside
itself (the platform, the C library, the C++ library's host services),
inside and outside its hosts, and every `std::` name in its public headers
and C ABI surfaces. It is the input to the platform layer (what STXlib must
supply) and to the type boundary (what crosses GUI.Forms' public surface
today). It is written to stand alone for the GUI.Forms coordinator.

## 1. Snapshot and method

- **Commit:** GUI.Forms `491156eac71497fab7c0577187034ce010474eba`, the head
  of PR #482 (cp29, cp30 and cp31), 2026-11-13, read through git only
  (`ls-tree`, `cat-file`, `grep`, `show`, `log`) in the integrator's clone
  `~/Developer/gui_forms_workers/integration/gui_forms`. Nothing was fetched,
  checked out or changed there.
- **Earlier snapshots,** kept for comparison (section 5): `b1313f389`
  (origin/main, cp28, 2026-11-11), 352 commits before the head and its
  ancestor; and `2fe87fd9b` (2026-10-29), which predates the sealed C ABI and
  is not used for any conclusion.
- **Scope:** product code, `src/` and `include/` (1,702 C, C++ and
  Objective-C++ files). Tests, tools, demos, examples, benchmarks, fuzzers,
  bindings and the stx package are outside it; stx's own outward calls belong
  to an inventory of stx at its pin (`1f5c6f54`).
- **Tool:** `sb1/dev/tools/gf_inventory.py --repo <clone> --commit <rev>
  --out <dir>` (Python, no compiler). Raw tables:
  `sb1/dev/logs/inventory-491156eac/` (`outward.tsv`, `includes.tsv`,
  `std_types.tsv`, `std_by_header.tsv`, `summary.txt`), and the same for
  `b1313f389` and `2fe87fd9b`.
- **What the method is.** A lexical scan: comments and literals removed,
  names matched. Unqualified C and POSIX names count only in files that
  include the declaring header, and only in call position (not after `.`,
  `->` or a type). It does not see calls hidden in macros it does not expand,
  calls through function pointers, or `std::` names reached through `using`
  declarations or aliases (section 4 counts the borrowed-view aliases
  separately). Counts are occurrences in source, not call frequencies. It is
  an inventory, not a proof of completeness; the A2 swap-in re-reads the
  files it touches.
- **Window-system calls inside the hosts** (Win32, AppKit, X11) are listed
  by header and link library, not call by call: they stay GUI.Forms' (A0
  migration note, section 5).

## 2. Outward calls outside the hosts

Everything here would move onto STXlib's platform layer or owned
algorithms. "Files" counts files; "Occ." occurrences; "cp28" the same
measure at `b1313f389`.

| Family | Files | Occ. | cp28 | Names (occurrences) | Main files |
|---|---|---|---|---|---|
| C++ threads and synchronisation | 72 | 381 | 68 / 372 | `std::mutex` 179, `std::this_thread::get_id` 131, `std::thread` 60, `std::condition_variable` 7, `std::recursive_mutex` 2, `std::this_thread::sleep_for` 2 | render `prepared_window_session.cpp`, `prepared_service.cpp`, `worker_probe.cpp`; core `sub_surface.cpp`, `text_mask_service.cpp`, `cursor_interaction.cpp`, `prepared_window_batch.cpp`; abi `drawing_c_api.cpp`, `abi_registry.cpp` |
| POSIX threads | 2 | 51 | 2 / 51 | `pthread_mutex_*`, `pthread_cond_*`, `pthread_create`, `pthread_join`, `pthread_self`, `pthread_equal` (49, the C thread pool); `pthread_main_np` 2 | core `threading/atomic_pool/atomic_pool.c` (shared library `gui_forms_threading`); runtime `application/application.cpp` |
| C++ clocks | 17 | 37 | 17 / 37 | `std::chrono::steady_clock` 35, `system_clock` 2 | core `familiar_themes.cpp`, `gui_forms_theme.cpp`; render `text_layout_diagnostics.hpp`; several controls |
| C++ files | 20 | 134 | 11 / 107 | `std::filesystem` 118, `std::ifstream` 10, `std::istreambuf_iterator` 4, `std::ofstream` 2 | runtime `user_themes/theme_files.cpp` (39); core `bundled_font_set.cpp`, `light_planes.cpp`; render `skia_raster_smoke.cpp`, `bundled_font_memory_report.cpp`; audio `audio.cpp`; abi `drawing_skia_c_api.cpp`; controls `industrial-surfaces.cpp`; four public headers (section 4) |
| C stdio | 33 | 106 | 32 / 85 | `fputs` 33, `fprintf` 28, `snprintf` 24, `fflush` 7, `remove` 5, `printf` 3, `fputc` 2, `fopen`/`_wfopen`/`fclose`/`fwrite` 1 each | render `skia_raster_smoke.cpp`; core `fail_fast.cpp`, `borrowed_view.cpp` (the checked-borrow report), `metrics.cpp`, `theme_diagnostics.cpp`, `frame_capture.cpp`; runtime `theme_files.cpp`; controls `gallery_controls.cpp` |
| C++ console and streams | 24 | 64 | 25 / 77 | `std::ostringstream` 47, `std::setw` 5, `std::setprecision` 3, `std::hex` 3, `std::fixed` 2, `std::istringstream` 2, `std::setfill` 2 | core `visual_inspection_snapshot.cpp`, `binding_value.cpp`, `semantic_snapshot.cpp`, `allocation_statistics.cpp`; controls `numeric_up_down.cpp`, `gauge_base.cpp` |
| C++ numeric text | 119 | 456 | 108 / 431 | `std::to_string` 400, `std::from_chars` 30, `std::to_chars` 26 | core `theme_compiler.cpp`, `binding_value.cpp`, `graphics_recorder.cpp`, `dock_layout_persistence.cpp`, `form_generator.cpp` |
| C++ locale and C ctype | 10 | 18 | 11 / 22 | `std::locale` 8, `isspace`/`std::isspace` 8, `isalpha`/`std::isalpha` 2 | controls `label.cpp`, `basic_control_rendering.cpp`, `date_time_utilities.cpp`, `gauge_base.cpp`, `step_indicator.cpp`; core `binding_value.cpp`, `dock_layout_persistence.cpp` |
| Transcendental math | 28 | 90 | 23 / 84 | `std::hypot` 20, `std::cos` 19, `std::sin` 18, `std::pow` 9, `std::cbrt` 6, `std::atan2` 5, `std::exp2` 4, `std::log2` 3, `std::acos` 3, `std::tan` 2, `std::exp` 1 | core `color.cpp`, `dark_variant.cpp`, `graphics_path.cpp`, `effect_canvas.cpp`; render `skia_executor.cpp`; controls `raster_canvas.cpp`, `dial.cpp`, `link_router.cpp` |
| C stdlib: environment and process | 11 | 20 | 9 / 17 | `abort` 11, `getenv` 8, `_wgetenv` 1 | render `prepared_skia_frame.cpp`; core `restrict.hpp`, `borrowed_view.cpp`, `invalidation_overlay.cpp`, `primitive_registry.cpp`; abi `drawing_platform_windows.cpp`, `drawing_skia_c_api.cpp`; runtime `theme_files.cpp`; controls `industrial-surfaces.cpp` |
| C stdlib: allocation | 2 | 12 | 1 / 9 | `free` 8, `calloc` 2, `malloc` 1, `realloc` 1 | core `atomic_pool.c`; render `harfbuzz_font_engine.cpp` (the text stack's allocation hooks, `stx_text_allocation.h`) |
| C stdlib: numeric text | 1 | 2 | 1 / 2 | `strtoull`, `atoi` | render `bundled_font_memory_report.cpp` |
| Library-variable ordering (not calls; determinism) | 109 | 292 | 107 / 289 | `std::unordered_map` 139, `std::unordered_set` 74, `std::sort` 71, `std::hash` 8 | abi `abi_overlays.cpp`, `abi_windows_paint_endpoint.cpp`; render `skia_raster.cpp`; core `theme_compiler.cpp`, `window.cpp`; controls `link_router.cpp` |

(The cp28 math figure here, 84, counts `std::` calls only; the first draft's
103 also counted unqualified forms twice.)

**Platform calls outside the hosts,** file by file. The platform headers
outside `src/host/` are included by exactly these files:

| File | Platform | Calls |
|---|---|---|
| `src/core/failure/fail_fast.cpp` | Windows; POSIX | `RtlCaptureStackBackTrace`, `GetModuleHandleExA`, `GetModuleFileNameA`; `backtrace`, `backtrace_symbols_fd` (`<execinfo.h>`), and since cp28 `dladdr` (`<dlfcn.h>`) |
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

| Service | GUI.Forms uses today (outside hosts) | stx_auxlib module (08c8132) |
|---|---|---|
| threads, locks, condition variables, thread identity, sleep | `std::thread`, `std::mutex`, `std::condition_variable`, `std::this_thread`, pthreads | `threads.hpp`, `thread_pool.hpp` (a port of the same C pool) |
| main-thread test | `pthread_main_np` | none |
| clocks | `steady_clock`, `system_clock` | `clocks.hpp` |
| files and directories | `std::filesystem`, streams, `fopen`, `remove` | `files.hpp`, `paths.hpp` |
| environment | `getenv`, `_wgetenv` | `environment.hpp` |
| executable path and arguments | `_NSGetExecutablePath`, `_NSGetArgv`, `GetModuleFileNameW`, `GetCommandLineW` | `capabilities.hpp` (`current_executable`); arguments: none |
| own-image sections and module lookup | `getsectiondata`, `_dyld_*`, ELF sections, `GetModuleHandleExW`, `dladdr` | none |
| process exit and fault report | `abort`, stack capture (`backtrace`, `RtlCaptureStackBackTrace`, `dladdr`) | `process.hpp` (fault handler, exit); stack capture: none |
| console and diagnostics output | `fprintf`/`fputs` to stderr, `printf` | `console.hpp` |
| numeric and diagnostic text | `std::to_string`, streams with manipulators, `snprintf`, `to_chars`, `from_chars`, `strtoull`, `atoi` | `text.hpp` |
| character classes | `std::locale`, `isspace`, `isalpha` | `text.hpp` (locale-free tests) |
| transcendental math | `std::sin` ... `std::pow` | `math.hpp` |
| ordered sequences with sums | `stx_btree` sequence tree and `RowHeightIndex` (section 2.1) | `stx_btree`, at stx_auxlib `3d9bed2` only |
| font bytes from the system | GDI (`CreateFontW`, `GetFontData`), the registry, CoreText | none (a platform capability, or GUI.Forms host work: to agree) |
| GDI drawing for the compatibility paint path | `drawing_platform_windows.cpp` | none (window-system work: stays GUI.Forms') |
| task memory report | `task_info` | none (diagnostic) |

### 2.1 stx_auxlib code inside GUI.Forms (new at cp31)

`src/controls/collections/row_height_index.hpp` includes
`<stx_btree/row_height_index.hpp>` from stx_auxlib `3d9bed2` (GUI.Forms'
`stx_auxlib.lock`, fetched by `cmake/StxAuxlib.cmake`; header-only, a
private system include directory of `gui_forms_controls` only). The adapter
is used by `src/controls/panel/tree_list_view/tree_list_view.cpp` and
`src/controls/virtual_rows_view/virtual_rows_view.cpp`. The stx_btree
headers it pulls in (`row_height_index.hpp`, `sequence_tree.hpp`,
`page_allocator.hpp`) call no host service beyond the global aligned
`operator new` and `std::abort`. The A0 migration note, section 2.2, has the
pin details.

## 3. Outward calls inside the hosts

**Operating-system and library services the hosts use** (would move onto
the platform layer with the rest). cp31 split the macOS host into more files
(`macos_view_drawing.mm`, `macos_view_scheduling.mm`,
`macos_view_diagnostics.mm`, `macos_bundled_fonts.mm`, `.mm` forms of the
former `.inc` files) and added `src/host/offscreen_font_lookup.hpp`.

| Family | Files | Occ. | cp28 | Names (occurrences) | Main files |
|---|---|---|---|---|---|
| C++ clocks | 11 | 98 | 7 / 94 | `std::chrono::steady_clock` 98 | `windows_host.cpp` 28, `macos_view_drawing.mm` 27, `linux_host.cpp` 18 |
| C stdio | 13 | 74 | 13 / 79 | `fprintf` 41, `fflush` 29, `snprintf` 3, `remove` 1 | `windows_host.cpp` 51, `macos_application_run.mm`, `windows_application_run.inc` |
| C++ files | 7 | 57 | 6 / 50 | `std::filesystem` 57 | `linux_dialogs.cpp` 19, `windows_host.cpp` 14, `linux_host.cpp` 12, `macos_bundled_fonts.mm` 9 |
| C++ numeric text | 14 | 40 | 13 / 40 | `std::to_string` 39, `std::to_chars` 1 | `macos_view_diagnostics.mm` 14, `windows_host.cpp` 11 |
| C++ console and streams | 8 | 32 | 8 / 32 | `std::ostringstream` 24, `std::istringstream` 5, `std::cout`, `std::cerr`, `std::hex` | headless host 20, `windows_host.cpp` 5 |
| POSIX and Unix | 5 | 25 | 6 / 27 | `sigaction` 4, `close` 4, `fcntl` 3, `poll` 2, `write` 2, `shutdown` 2, `dladdr`, `pipe`, `read`, `getpid`, `sigemptyset`, `mmap`, `mprotect`, `munmap` | `linux_host.cpp` 18 (self-pipe wake and signals), `posix/fonts/sealed_pages_posix.cpp` 3 |
| C++ threads and synchronisation | 7 | 25 | 7 / 25 | `std::mutex` 9, `std::this_thread::get_id` 8, `std::thread` 6, `std::condition_variable` 2 | `linux_host.cpp`, `windows_compatibility_paint_endpoint.cpp`, `dib_frame_store.cpp` |
| C string conversion | 4 | 13 | 4 / 13 | `WideCharToMultiByte` 7, `MultiByteToWideChar` 6 | `windows_semantic_source.cpp`, `windows_host.cpp`, `windows_notify_icons.cpp` |
| C stdlib | 6 | 10 | 6 / 10 | `getenv` 5, `_wgetenv`, `abort`, `strtod`, `malloc`, `free` | `windows_host.cpp`, `linux_host.cpp`, `x11_tray_icons.cpp`, `macos_bundled_fonts.mm` |
| C++ locale and C ctype | 3 | 6 | 3 / 6 | `toupper` 4, `setlocale` 1, `std::locale` 1 | `linux_dialogs.cpp`, `linux_host.cpp` |
| Apple and Mach | 3 | 4 | 4 / 5 | `dispatch_get_main_queue` 2, `CFRelease`, `pthread_main_np` | `appkit_host_services.mm`, `macos_splashscreen.mm` |
| Library-variable ordering | 6 | 9 | 6 / 9 | `std::unordered_set` 5, `std::sort` 4 | `win32_compat_shim.cpp`, `windows_automation.cpp` |

**Window-system families** (stay GUI.Forms' host adapters; unchanged from
cp28):

| Host | Headers (files including) | Link libraries |
|---|---|---|
| Windows | `windows.h` (15), `dwmapi.h` (2), `shellapi.h` (2), `uiautomation.h` (2), `windowsx.h`, `commdlg.h`, `imm.h`, `oleacc.h`, `oleauto.h`, `shlobj.h`, `shobjidl.h`, `versionhelpers.h` | user32, gdi32, imm32, ole32, oleaut32, oleacc, uiautomationcore, uuid, comdlg32, shell32 |
| macOS | `AppKit/AppKit.h` (6), `CoreGraphics` (2), `UniformTypeIdentifiers` (2), `CoreVideo`, `QuartzCore/CADisplayLink.h`, `QuartzCore/CABase.h` | AppKit, QuartzCore, CoreGraphics, UniformTypeIdentifiers (CoreFoundation and CoreText for the Skia text path) |
| Linux | `X11/Xlib.h` (7), `X11/Xatom.h` (6), `X11/Xutil.h` (6), `Xfixes` (2), `Xrandr` (2), `XShm`, `Xrender`, `Xcursor`, `XKBlib`, `atk/atk.h`, `atk-bridge.h`, `gio/gio.h`, `sys/shm.h`, `sys/ipc.h` | X11, Xfixes, Xrender, Xcursor, Xrandr and Xext when present, ATK through pkg-config |

## 4. `std::` names in the public headers and C ABI surfaces

**C ABI surfaces carry none.** `include/gui_forms/c/gf_abi.h`, the new
`include/gui_forms/c/gf_abi_classes.h` (ABI 1.3), `gf_abi.hpp`,
`include/gui_forms/drawing_c_api.h` and the thread pool's `atomic_pool.h`
contain no `std::` name. The C# bindings sit on `gf_abi.h` alone.

**The C++ public headers are the `std::` surface.** 577 of the 673 public
headers under `include/gui_forms/` name something in `std::`; 459 name a
`std::` type whose layout or behaviour the C++ library sets. That surface
crosses shared-library boundaries: `gui_forms_application` holds the core,
controls and host archives and, since cp29, exports only the declarations
marked `GUI_FORMS_API` (429 headers, 2,467 marks) through generated export
lists (`cmake/exports/gui_forms_application.map` and `.exports`; dllexport
on Windows) instead of every symbol; `gui_forms_threading` exports what
`GUI_FORMS_THREADING_API` marks, and its CMake records that exceptions cross
it (a worker entry's failure rethrown by `join`, and `std::logic_error`).
The C ABI library links `gui_forms_application`.

By category (distinct names; occurrences; headers using any):

| Category | Names | Occ. | Headers | Names and occurrences (headers) |
|---|---|---|---|---|
| owning text and containers | 7 | 3,226 | 356 | `std::string` 1,687 (254), `std::vector` 1,249 (221), `std::array` 230 (104), `std::unordered_map` 42 (25), `std::map` 8 (5), `std::unordered_set` 6 (5), `std::deque` 4 (2) |
| views | 3 | 1,604 | 284 | `std::string_view` 826 (187), `std::span` 776 (214), `std::initializer_list` 2 (1) |
| ownership and callables | 5 | 1,081 | 200 | `std::shared_ptr` 719 (166), `std::unique_ptr` 136 (67), `std::function` 132 (22), `std::weak_ptr` 90 (43), `std::enable_shared_from_this` 4 (4) |
| states and alternatives | 7 | 1,042 | 181 | `std::optional` 977 (174), `std::any` 24 (7), `std::variant` 23 (12), `std::nullopt` 10, `std::tuple` 4, `std::pair` 2, `std::monostate` 2 |
| time | 5 | 95 | 40 | `std::chrono::milliseconds` 83 (32), `nanoseconds` 5, `steady_clock::time_point` 4 (4), `steady_clock` 2, `microseconds` 1 |
| numbers | 3 | 41 | 21 | `std::numeric_limits` 25, `std::strong_ordering` 15, `std::partial_ordering` 1 |
| exceptions | 6 | 40 | 15 | `std::invalid_argument` 12 (7), `std::logic_error` 11 (5), `std::out_of_range` 6 (2), `std::length_error` 5 (3), `std::exception_ptr` 4 (4), `std::runtime_error` 2 (1) |
| threads and atomics | 7 | 40 | 18 | `std::atomic` 18 (9), `std::thread::id` 10 (8), `std::stop_token` 4 (3), `std::memory_order_*` 6, `std::mutex` 1, `std::thread` 1 |
| files | 1 | 9 | 4 | `std::filesystem::path` 9 (4) |
| integer and size aliases | 12 | 5,974 | 413 | `std::uint32_t`, `std::size_t` and the like: fixed by the platform ABI, no layout risk |
| type machinery | 36 | 136 | 30 | traits and concepts, compile time only |
| functions and algorithms | 31 | 1,953 | 167 | `std::move`, `std::as_const`, `std::make_shared`, `std::isfinite`... (not types) |

**Borrowed-view aliases** (borrow sanitizer, stage 3 at cp31;
`include/gui_forms/borrow/borrowed_view/borrowed_view.hpp`): in an ordinary
build `BorrowedSpan<T>` is `std::span<const T>`, `BorrowedMutableSpan<T>`
`std::span<T>`, `BorrowedText` `std::string_view`, `BorrowedPointer<T>` a
raw pointer, `LendingVector<T>` `std::vector<T>`; in the checked build each
carries a stamp. The scan above does not count them: `BorrowedSpan` 77
occurrences in 27 headers, `LendingVector` 51 in 14, `BorrowedText` 25 in 4,
`BorrowedMutableSpan` 20 in 4, `BorrowedPointer` 17 in 3, `LendingPointer`
16 in 3. They are GUI.Forms' first owned names at the C++ surface, with a
`std::` layout underneath; the type boundary can build on them.

Notable single placements, which the type boundary decides first (paths
under `include/gui_forms/`; cp31 moved every control header to
`controls/<name>.hpp`):

- `std::any` in `control/control/control.hpp`,
  `control/control_capabilities/control_capabilities.hpp`,
  `image_list/image_list/image_list.hpp`, and the error and help providers
  (7 headers). House style admits no general `std::any` architecture beyond
  existing inert-metadata fields.
- Host types in public headers: `std::thread` in
  `surface_root/sub_surface/sub_surface.hpp`; `std::mutex` in
  `control/control/control.hpp`; `std::filesystem::path` in
  `audio/audio.hpp` and, new since cp28,
  `capture/offscreen_raster/offscreen_raster.hpp`,
  `engine/light_planes/light_planes.hpp` and
  `resources/application_resources/application_resources.hpp`.
- `std::exception_ptr` in `application/application.hpp`,
  `background_worker/background_worker.hpp`,
  `dispatcher/operation/dispatch_operation.hpp` and
  `components/thread_exception_dialog/thread_exception_dialog.hpp`:
  exceptions as part of the C++ API (the A1 shadowing note, boundary B5).
- `std::function` in 22 headers, among them `event/event/event.hpp`,
  `control/control/control.hpp` and `application/application.hpp`: the
  callback surface the type boundary replaces with named targets and
  context.
- `std::chrono::steady_clock::time_point` in `controls/list_view.hpp`,
  `controls/object_view.hpp`, `controls/tree_list_view.hpp`,
  `controls/tree_view.hpp`.

The full per-header list is `std_by_header.tsv` (one row per header and
name).

## 5. What moved since the first draft (cp28 `b1313f389` to cp31 `491156eac`)

| Measure | cp28 | cp31 |
|---|---|---|
| product files scanned | 1,598 | 1,702 |
| public headers (`.hpp`) | 652 | 673, control headers now `include/gui_forms/controls/<name>.hpp` (282 files there) |
| C ABI | 1.2 | 1.3: the class tables (`gf_abi_classes.h`, `GF_TABLE_CLASSES`); still no `std::` |
| C++ exports of `gui_forms_application` | MinGW `--export-all-symbols`, macOS force-load | export lists generated from `GUI_FORMS_API` marks (ELF, Mach-O), dllexport on Windows |
| stx_auxlib code in GUI.Forms | none | `stx_btree` sequence tree and `RowHeightIndex` headers, stx_auxlib `3d9bed2` |
| headers naming any `std::` / a layout-bearing `std::` type | 562 / 447 | 577 / 459 |
| C++ threads outside hosts | 68 files, 372 | 72 files, 381 |
| C++ files outside hosts | 11 files, 107 | 20 files, 134 |
| C stdio outside hosts | 32 files, 85 | 33 files, 106 |
| numeric text outside hosts | 108 files, 431 | 119 files, 456 |
| transcendental math outside hosts | 23 files, 84 | 28 files, 90 |
| `std::filesystem::path` in public headers | 1 header | 4 headers |
| borrowed-view aliases | stage 2 | stage 3, 28 headers |

The `2fe87fd9b` tables (1,046 files, 366 headers, no C ABI) remain in
`sb1/dev/logs/inventory-2fe87fd9b/` for the record only.

## 6. What this means for STXlib

- **Platform layer, first slice:** threads and locks (the largest family by
  far), clocks, files and paths (grown most since cp28), environment,
  executable path and arguments, process exit with stack capture, stderr
  output, numeric text, character classes. All but the main-thread test,
  image sections and stack capture have an stx_auxlib module to port.
- **Owned algorithms already cover** the transcendental math, numeric text
  and, since cp31, the row index's sequence tree (stx_btree at `3d9bed2`);
  the swap-in replaces 90 math and 456 text occurrences outside the hosts.
- **Determinism:** 292 uses of unordered containers and `std::sort` outside
  the hosts depend on the C++ library's hash and sort; where iteration order
  or tie order reaches output, they need owned ordering (not part of the
  pre-1.0 scope; listed for the record).
- **Type boundary:** the C ABI is already `std::`-free; the work is the C++
  public surface across `gui_forms_application`, led by `std::string`,
  `std::vector`, `std::span`/`std::string_view` (partly behind the
  borrowed-view aliases now), `std::shared_ptr`, `std::optional` and
  `std::function`. Which of these GUI.Forms replaces before 1.0, and how, is
  the A2 proposal's to stage with its coordinator.
