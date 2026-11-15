# A2 swap-in: the GUI.Forms patch list

sb1, 2026-11-15. For the GUI.Forms coordinator, passed on by the stxlib
coordinator.

**Sources:**
- notes `planning/stages/A2-swap-in.md` (section 0 is the final API);
- STXlib's integration round, the integrator's main at `9d1eb59` (unpushed);
- GUI.Forms `claude/batch-cp33` at `034145306`. It reaches STXlib through stx:
  stx.lock names stx `d225bdf`, whose stxlib.lock names STXlib `cda6fb1`.

**Method:** everything below was read in the trees, read-only, with git grep.
Nothing was built and nothing was run. Every file:line is GUI.Forms at
`034145306` unless another tree is named.

## 1. What A2 has already landed in GUI.Forms

| A2 fold (stage section 4) | GUI.Forms commit | State |
|---|---|---|
| F0: the stx switch and the row index | cp33 | done |
| F1/F2: `call_slot`, the classifier, the slot conversion | `04c110973` (276 catches replaced by 238 `call_slot` sites), `72c3dc4d0` | done |
| F3: frames onto STXlib, park and restore | `04c110973`, `740efc589` (`call_client`; no `ShadowFrameScope` outside the frame module) | done |
| F4: fail fast (`Operation` sites, the reporter, the S2 gates) | `46c4b059b` | done, **except P0** (patch G2) |
| B8: the class bridge parks an exception and rethrows it later | `d845ecca5` (`ParkedFailure`, src/abi/stable/failure/abi_failure.hpp:62) | done against 4 records; **S3 changes it** (patch G3) |
| F5: the S4 slot | `gf_failure_detail`, include gf_abi.h:2192 | done |
| F6: the T1 aliases | none | open (patch G6) |
| T0: the private bridge | none: no `src/platform/` directory and no adapter header; conversions are written inline at each site | open (patch G5) |

What remains therefore comes from four places: P0, the pin move to the
round, owner rule 2 for thread_locals, and T0/T1. P2 and P3 stay after 1.0
(A2-4 = narrow).

## 2. What the pin move brings (STXlib `cda6fb1` to `9d1eb59`, 113 commits)

These are only the changes that touch GUI.Forms' code. Everything else in
the round is additive.

| Change in STXlib | Where | Effect in GUI.Forms |
|---|---|---|
| The default allocator is now stx_minmallocpp (`Backend::stx_minmallocpp`) | STXlib CMakeLists.txt:243-264. stx's cmake/Stxlib.cmake does not set `STXLIB_ALLOCATOR`, so the default applies | mimalloc is no longer compiled in. Its notice now travels as part of stx_minmallocpp's NOTICE (src/state/stx_minmallocpp/NOTICE, by the owner's decision). See patch G1 |
| stx_minmallocpp refuses a foreign release in every build. `allocate` and `release` are `STXLIB_NO_UNWIND`. Heap corruption fails fast | include/stxlib/memory.hpp:9-35, :68-78 | The only caller is src/runtime/stxlib_state_probe.cpp:23. It releases a block from stxlib_state's own allocator, shared by every module, so the block is not foreign. No change, but the sharing test must still pass (G1 gate) |
| A release build keeps **1** shadow record, frames only (S3). `shadow_record_capacity` (4) is now the development figure | include/stxlib/shadow.hpp:74-77, :345-350 | B8 can lose its frames in Release. Two comments are no longer true (patch G3) |
| Layout 10: thread state is a per-thread block plus a 2,056-byte static anchor, released by STXlib's thread-exit hook | src/state/state.hpp:27-54, :92 | Release and Debug modules cannot be mixed (the layout key refuses it). stx already passes `CMAKE_BUILD_TYPE` through (cmake/Stx.cmake:139-146). Each thread costs about 2 KiB of static TLS |
| thread_records.hpp: `register_thread_record`, `ThreadRecord<Record>`, `end_thread_records` | include/stxlib/thread_records.hpp | This is the mechanism for owner rule 2 (patch G4b/c) |
| stack_trace.hpp and images.hpp: `capture_stack_trace`, `write_stack_trace`, `describe_address` | include/stxlib/stack_trace.hpp:2-4 states that it replaces fail_fast.cpp | P0 (patch G2) |
| gate.hpp: a gate that catches a forced unwind (glibc cancellation, `pthread_exit`) fails fast. `call_as_result` and `call_as_result_classified` are new. An `#error` fires when a translation unit compiled with exceptions meets an STXlib built with `STXLIB_EXCEPTIONS=OFF`. A classifier must not longjmp | include/stxlib/gate.hpp:6-9, :24-25, :73-75 | GUI.Forms builds with exceptions, and stx leaves `STXLIB_EXCEPTIONS` at ON (the default; STXlib CMakeLists.txt:211), so the `#error` does not fire. Its classifiers rethrow inside `try`; neither longjmps. GUI.Forms calls neither `pthread_cancel` nor `pthread_exit` (git grep finds none). No change |
| fail_fast.hpp: the reporter runs once per process and must not longjmp. `check_or_fail_fast` and `take_or_fail_fast` are new | include/stxlib/fail_fast.hpp:47-49 | `report_fail_fast` (src/core/failure/fail_fast.cpp:326-352) already returns normally. No change |
| error.hpp: `ForeignFamily::mach` | | additive |

## 3. The patches, in order

```
G0 (stx) ──> G1 (pin move) ──┬──> G2 (P0)         [needs M2, doc-only]
                             ├──> G3 (B8 under S3) [needs the M1 decision]
                             └──> G4b, G4c (thread records)
G4a (rule 2, no STXlib) ─── any time, before or after G1
G5 (T0 bridge) ──────────── any time; G2 and G4 use it if it lands first
G6 (T1 aliases) ─────────── any time (only std:: types are renamed)
G7 (P2/P3) ──────────────── after 1.0
```

**What can go in parallel:**
- G4a, G5 and G6 do not depend on the pin. They can be written and folded
  now, by different seats.
- G2, G3, G4b and G4c each need G1, and touch disjoint files, so they can
  go in parallel after it.
- G1 waits for GUI.Forms' need 1: the STXlib round pushed with CI green,
  then the stx pin.

### G0. stx: the STXlib pin and the notices (repository stx, not GUI.Forms)

**What changes:**
- stxlib.lock moves to the pushed round, `9d1eb59` or later.
- Add the stx_minmallocpp notice to cmake/Stxlib.cmake beside the others
  (integration-stx cmake/Stxlib.cmake:101-110):
  `install(FILES "${_stx_stxlib_source}/src/state/stx_minmallocpp/NOTICE" ... RENAME stx_minmallocpp-NOTICE)`.
- Keep the `third_party/mimalloc/LICENSE` install at :107-108 while STXlib
  still ships that directory. At `9d1eb59` it is still present, as the
  `STXLIB_ALLOCATOR=mimalloc` option. It is dropped when the C mimalloc is
  removed, and that removal deletes the file, so the install must go in the
  same pin move.
- Update the comments at :14-16 and :24-27 ("mimalloc's LICENSE (its
  allocator backend)").

**Gate:**
- stx's own package build on all three hosts;
- `share/licenses/stxlib/stx_minmallocpp-NOTICE` is present in the
  installed tree.

### G1. GUI.Forms: the pin move and the allocator notices

**What changes:**
- stx.lock points at G0's stx commit.
- Licences: CMakeLists.txt:6482 installs `stxlib/mimalloc-LICENSE`. Replace
  it with `stxlib/stx_minmallocpp-NOTICE` (RENAME
  `stx_minmallocpp-NOTICE.txt`). The comment at :6476-6478 changes with it.
- THIRD_PARTY_NOTICES.md:45: the "mimalloc (STXlib's allocator, in its
  shared state library) 3.5.3" row becomes stx_minmallocpp. It is STXlib's
  own code under STXlib's licence and carries mimalloc's MIT notice.
- tools/package_programs.py:385-388: the notice list in the comment.
- Comments that name mimalloc as the allocator:
  - cmake/Stx.cmake:285;
  - src/runtime/stxlib_state_probe.hpp:5;
  - tests/stxlib_state_sharing_tests.cpp:7 and :42. The size classes named
    at :42 still exist in stx_minmallocpp (small, medium and large pages),
    so the test's sizes stay as they are.

**Gate:**
- the whole suite in Debug and in Release on all three hosts;
- `stxlib_state` sharing (tests/stxlib_state_sharing_tests.cpp);
- `verify_install.py` and the package build, which check that the licence
  set is complete;
- the B8 test in **Release** (tests/abi/callbacks/gf_abi_callback_gate.cpp:181-210).
  It passes with one record, because only one capture happens between the
  park and the rethrow. G3 adds the case that does not pass.

**Risk:** this is the first time GUI.Forms runs on stx_minmallocpp.
stx_minmallocpp's gate is STXlib's (sb3's workspace). GUI.Forms' allocation
statistics (src/core/allocation/statistics) count through GUI.Forms' own
hooks and do not depend on the backend.

### G2. P0: the fail-fast stack through STXlib

**What is replaced** (all in src/core/failure/fail_fast.cpp):

| Lines | Now | Becomes |
|---|---|---|
| :24-39 | `<windows.h>`, `<execinfo.h>` and `<dlfcn.h>`, and the macros `GUI_FORMS_FAIL_FAST_EXECINFO`/`_DLADDR` | `#include <stxlib/stack_trace.hpp>` and `<stxlib/images.hpp>`. Nothing else |
| :48 | `maximum_stack_frames = 48` | kept, or `stxlib::maximum_stack_trace_addresses` (128). Windows' walk takes 32 (stack_trace.hpp:24-26) |
| :167-202 `append_code_address` | `GetModuleHandleExA` + `GetModuleFileNameA` (:176-177); `dladdr` (:188) | `stxlib::describe_address(address - 1, image_room, symbol_room)` (images.hpp:56). It writes the same fields: image, offset from `image_base`, symbol (`symbol_name`, `symbol_address`). The `- 1` is for return addresses only: it is right for the stack, but not for the borrow report's single code address (:386-390), which must pass the address unchanged |
| :205-226 `write_stack` | `RtlCaptureStackBackTrace(2, ...)` (:209); `backtrace` (:211) | `stxlib::capture_stack_trace(MutableView<uptr>)` (stack_trace.hpp:35), then either `write_stack_trace(View<uptr>)` (:42) or GUI.Forms' own `ReportLine` loop over `describe_address`. **Recommended: the own loop.** The report then keeps one writer, `write_console_line` through `ReportLine`. `write_stack_trace` writes straight to standard error (src/core/stack_trace.cpp:60, `host::write_standard_error`). Both reach the same descriptor, but through two paths |
| :319 | `append_code_address` for the throw trace from `read_shadow` | unchanged in shape: it calls the new `append_code_address` |
| CMakeLists.txt:754-758 | `target_link_libraries(gui_forms_core PRIVATE ${CMAKE_DL_LIBS})`, for `dladdr` | remove it once fail_fast.cpp is the only user. git grep finds `<dlfcn.h>` also in src/host/macos/application/macos_host_private.hpp:47. On macOS `dladdr` is in libSystem, so `CMAKE_DL_LIBS` is empty there, and removing the line does not affect that file |

**The output format changes:**
- STXlib's line is `#<i> 0x<address> <image>+0x<offset>[ <symbol>+0x<offset>]`
  (stack_trace.hpp:37-40).
- GUI.Forms' line is `#<i> <module>+<hex>( (<symbol>))`.
- No test matches the stack lines. The death tests match only the heading
  and the shadow frames (CMakeLists.txt:5297-5322), so either format passes.
  With the own loop, GUI.Forms keeps its format.

**Needs M2 first (section 5).** fail_fast.hpp:22-27 lists what a reporter
may call, and the stack and image functions are not on that list.

**Gate:**
- the fail-fast death tests (CMakeLists.txt:5294-5322) on all three hosts;
- a new check that the report's stack section has at least one line naming
  the test executable's image, on the hosts where
  `Capability::stack_trace` holds;
- `tools/check_native_boundaries.py` with `native_boundary_baseline.txt`
  lowered by the three host calls.

**Risk:**
- `describe_address` takes the loader's lock (dladdr, GetModuleHandleExW),
  exactly as the code it replaces does. A fail-fast reached under the
  loader lock (a static constructor during `dlopen`, `DllMain`) could
  deadlock, as it can today. The risk is unchanged, not new.
- On Linux, frames built without frame pointers end the walk early
  (stack_trace.hpp:11-12). GUI.Forms' `backtrace` used the unwinder, which
  does not stop there. STXlib falls back to `_Unwind_Backtrace`, so the
  depth should match. This is not measured.

### G3. B8 under S3: the parked failure in Release

**The problem:**
- `ParkedFailure` (src/abi/stable/failure/abi_failure.hpp:62-76,
  abi_failure.cpp:59-79) keeps a `ShadowReference` across the return of the
  C entry, and rethrows later. The carrier is `HookFrame::failure`
  (src/abi/stable/classes/abi_class_bridge.hpp:145).
- In a release build the thread keeps one record (shadow.hpp:74-77). Any
  capture between the park and the rethrow overwrites it: another failure
  filed on that thread, for example by client code the entry returns to,
  or an inner `HookFrame` parking its own failure.
- `restore_shadow` then makes a stale sequence pending
  (src/core/shadow_frames.cpp:135-137). `read_shadow` answers `not_found`
  for it (shadow.hpp:345-350), so the outer gate files **no frames** for
  the rethrown failure.
- The loss is detected, never wrong: no other failure's frames appear.
- In a development build four records are kept, so the window is larger
  but still bounded.

**What changes in GUI.Forms, whichever M1 option is chosen:**
- abi_failure.hpp:58-61 and src/core/failure/failure_snapshot.hpp:92 say
  "the thread's last stxlib::shadow_record_capacity". The text should say:
  "the last 4 in a development build, the last 1 in a release build".
- src/core/diagnostics/shadow_frames/shadow_frames.cpp:190 and
  failure_snapshot.cpp:94 park and read at once, so they are not affected.

**The rest depends on M1 (section 5):**
- With option 1 (STXlib pins the parked record), `ParkedFailure` is
  unchanged apart from a call to unpin.
- With option 3 (accept the loss), GUI.Forms documents in the C ABI
  contract that a B8 rethrow carries frames only when no other failure is
  filed on its thread in between.

**Gate:** a new case in gf_abi_callback_gate.cpp beside
`test_parked_failure` (:181). Between `parking_slot` and `rethrowing_slot`,
a second slot fails and is filed, then the test checks
`holds_original_throw(rethrown)`. Run it in Release and Debug, and add a
nested park: an inner `HookFrame` parks while an outer one holds a
failure.
- Under option 1, the case must pass.
- Under option 3, it checks for zero frames and the unchanged message.

### G4. Owner rule 2: every thread_local trivially destructible

The full list is from git grep over src, without comments. There are 33
definitions.

**Already trivially destructible** (plain data, pointers or flags; no
change):
- failure path:
  - src/abi/stable/failure/abi_failure.cpp:12 `FailureRecord` (abi_failure.hpp:30-35);
  - src/abi/stable/registry/abi_registry.cpp:1025 `SlotMessage` (:1019-1023);
  - src/core/failure/fail_fast.cpp:61 `FailFastMessage` (:55-59);
  - src/core/failure/failure_snapshot.cpp:24 `FailureSnapshot` (failure_snapshot.hpp:61-77, with `ShadowFrame` at include shadow_frames.hpp:78-88);
  - src/abi/stable/classes/abi_class_bridge.cpp:23 `HookFrame*`.
- elsewhere:
  - drawing_c_api.cpp:27;
  - drawing_platform_windows.cpp:286 `Remembered` (a handle, a pointer and a flag; its handle is never released by it);
  - drawing_skia_c_api.cpp:365;
  - abi_content.cpp:360-361;
  - abi_subsurfaces.cpp:37;
  - audio.cpp:73-76;
  - allocation_statistics.cpp:25;
  - part_painting.cpp:1769;
  - window_command_route.cpp:14;
  - x11_shm_present.cpp:19;
  - linux_services.cpp:23;
  - windows_accessibility.cpp:816;
  - windows_host.cpp:139;
  - harfbuzz_font_engine.cpp:114.

**The failure-path records stay thread_local.** They are written on the
failure path, which must not allocate. A `ThreadRecord` allocates on first
touch, and its `get()` can fail (thread_records.hpp). Plain-data
thread_locals meet rule 2 already.

**Not trivially destructible.** Seven definitions need a patch:

| Site | Type | Patch | Needs |
|---|---|---|---|
| src/abi/drawing_c_api.cpp:28 | `std::string last_error_message` | **G4a:** a fixed `char[N]` plus a size, like `FailureRecord` (`utf8_prefix_length` already exists, abi_failure.hpp:51) | nothing |
| src/abi/stable/events/abi_event_fields.cpp:44 | `std::vector<EventFields*>` (the frames stack, N9) | **G4a:** `thread_local EventFields* top` and an `EventFields* previous` link in each frame, as `HookFrame` already does (abi_class_bridge.hpp:133). Uses: :298, :328, :426. No allocation, and the frames are already stack objects | nothing |
| src/core/dispatcher/state/post_dispatch.cpp:17 | `std::shared_ptr<RevocableInvokes>` | **G4a:** `thread_local RevocableInvokes*`. The sub-surface loop already sets it and clears it around the thread's life (src/core/surface_root/sub_surface/sub_surface.cpp:312 and :326), and its channel holds the `shared_ptr` for that time. `set_thread_revocable_invokes` (dispatcher_state.hpp:85, post_dispatch.cpp:50) then takes a raw pointer. This also satisfies rule 1: today the move-assignment at :51 destroys the old value | nothing |
| src/abi/drawing_skia_c_api.cpp:47 | `SkiaExecutor` | **G4b:** `stxlib::ThreadRecord<SkiaExecutor>`. The release is the destructor. `executor()` returns a `Result` or fails the C call with `GD_OUT_OF_MEMORY` | G1 |
| src/abi/drawing_skia_c_api.cpp:93, :328 | `std::unordered_map<std::string, bool>`, `<std::string, FontRequest>` | **G4b:** one `ThreadRecord` holding both, or one process-wide map under a mutex if the per-thread split is not load-bearing (the code does not say why it is per-thread) | G1 |
| src/abi/drawing_platform_windows.cpp:135 | `CaptureStaging` (:84-100: a DC, a DIB and the selected object, released with `SelectObject`, `DeleteObject` and `DeleteDC`) | **G4c**, see below | G1 |

**G4c, the GDI case:**
- On Windows a thread record's release runs at `DLL_THREAD_DETACH`, under
  the loader lock, and may not call Gdi32 (thread_records.hpp:46-49).
  `CaptureStaging`'s release is all Gdi32.
- Options:
  1. **(recommended)** Hold the staging in the drawing object that captures
     (src/abi/drawing_platform_windows.cpp:484-500 uses it per capture
     call), not per thread. The thread_local goes away.
  2. A `ThreadRecord` whose release does nothing. Threads that GUI.Forms
     starts call `stxlib::end_thread_records()` at the end of their thread
     function (sub_surface.hpp:482 `thread_`, and the content operation
     worker, content_operation.hpp:137), after an explicit
     `release_capture_staging()`. Foreign threads leak their staging DC
     until process exit.
  3. Keep the thread_local. This breaks rule 2.

**Gate:**
- G4a: the drawing C API error tests, the event fields tests (N9: a
  sub-surface thread raising events), and the sub-surface dispatch tests.
  All run unchanged in Debug and Release.
- G4b: a new test that starts and joins 64 threads, each making one Skia
  draw. The allocation statistics must return to the baseline after the
  joins (the records are released at normal thread exit).
- G4c (Windows): a capture from a sub-surface thread, then the thread
  joins. Check with `GetGuiResources(GR_GDIOBJECTS)` that the GDI object
  count returns to its value before the thread started.
- All of G4: the shared early-exit check, need 7, which flags
  non-trivially destructible thread_locals, once it exists. Until then, a
  git grep line in CI.

### G5. T0/V0: one private bridge header

The A2 stage (section 3, T0) names it `src/platform/stxlib_bridge.hpp`.
sb1's D15 migration plan (V0) names it `stxlib_adapt.hpp`. **These are one
header; one name should be picked.**

**Contents:**
- `TextView` ⇄ `std::string_view` (validated, or carried losslessly);
- `View`/`MutableView` ⇄ `std::span`;
- `Status`/`Result` to exceptions where the C++ API throws today;
- the path and duration conversions, when G7 needs them.

**Sites it replaces:**
- the inline `std::string_view(x.data(), x.count())` conversions, for
  example src/core/failure/failure_snapshot.cpp:89 and fail_fast.cpp:97,
  :268, :290 and :329;
- the `MutableView` constructions at failure_snapshot.cpp:87 and
  fail_fast.cpp:285.

It uses only API present at `cda6fb1`, so it can land before G1.

**Gate:**
- no behaviour change, so the existing suite;
- the bridge's own unit test (round trips; invalid UTF-8 refused);
- the surface census (V0 adds it to CI).

### G6. T1: owned aliases in the public headers

The A2 stage (section 3) lists 4 headers for path, the 4 control headers,
`sub_surface.hpp` and `control.hpp`. The tree has more:

| Type | Sites (include/gui_forms/…) |
|---|---|
| `std::filesystem::path` | audio/audio.hpp:33, :42, :45, :51; capture/offscreen_raster/offscreen_raster.hpp:57, :116; engine/light_planes/light_planes.hpp:284, :301; resources/application_resources/application_resources.hpp:227; **content/hosted/hosted_content.hpp:65 (not in the stage's list)** |
| `std::chrono::steady_clock::time_point` | controls/list_view.hpp:792; controls/object_view.hpp:366; controls/tree_list_view.hpp:661; controls/tree_view.hpp:186 |
| `std::thread` | surface_root/sub_surface/sub_surface.hpp:482 |
| `std::mutex` | control/control/control.hpp:2072 |
| **`std::thread::id` (not in the stage's list)** | allocation/statistics/allocation_statistics.hpp:135; borrow/borrowed_view/borrowed_view.hpp:163, :180; drawing/object/drawing_object.hpp:21, :32; host/services/host_services.hpp:237; host/session/host_session.hpp:54; host/windowing/host_windowing.hpp:507; resources/application_resources/application_resources.hpp:296; surface_root/surface_root.hpp:1552 |

**What changes:**
- One alias header, for example `gui_forms/platform_types.hpp`, defining
  `gui_forms::FilePath`, `IntervalPoint`, `Thread`, `Mutex` and `ThreadId`
  as aliases of the same `std::` types, as `BorrowedSpan` is.
- Each site above names the alias.
- At T2, after 1.0, the aliases move to `stxlib::Path`, `IntervalTime`,
  `Thread`, `Mutex` and `ThreadIdentity`.

**Recommendation:** add `ThreadId` to T1. Otherwise T2 changes 11 sites in
10 headers by hand.

**How T1 relates to D15:** the D15 plan, V1-V6, covers text, optional,
containers and ownership. These five types are outside it, so T1 still
stands on its own.

**Gate:**
- an installed-consumer build (`verify_install.py`);
- the public header check, unchanged;
- the C# binding build (types only; the ABI is unchanged).

### G7. P2 and P3: prepared work after 1.0 (A2-4 = narrow)

The STXlib modules at `9d1eb59`, and what each replaces in GUI.Forms. Each
header names its sites at GUI.Forms `491156eac`, the A0 inventory.

| Area | STXlib | Replaces |
|---|---|---|
| clocks (P2) | clocks.hpp `IntervalTime` (:44-50; :180-190 explains why frames and animations belong here) | `steady_clock` in the run loops and the theme clock |
| files and paths (P2) | files.hpp `write_file`, `KnownDirectory` (:358-361) | theme_files.cpp's HOME/APPDATA/XDG_CONFIG_HOME reading, user themes, bundled fonts |
| main thread (P3) | threads.hpp:99-102 | `pthread_main_np` |
| self-pipe wake (P3) | wake.hpp:6-8 | the self-pipe in linux_host.cpp |
| dynamic loading (P3) | library.hpp:4-7 | `LoadLibraryW`/`GetProcAddress` in drawing_platform_windows.cpp; `dlopen` |
| sealed pages (P3) | pages.hpp:4-6 | src/host/posix/fonts/sealed_pages_posix.cpp |
| memory report (P3) | process.hpp:47-48 | the task memory rows in theme_files.cpp, linux_host.cpp and bundled_font_memory_report.cpp |
| image regions (P3) | images.hpp `visit_image_regions` (:103-110) | localizable.cpp's image walks |
| web (cp34) | web.hpp | the emscripten persistence calls (claude/cp34-web-host) |

**Behaviour that changes:** `stxlib::Mutex` traps recursive locking and
foreign unlocks in check builds (D11). Each P3 fold gates on GUI.Forms'
own tests for the area, in a check build.

## 4. What depends on what

**Thread records** (layout 10; include/stxlib/thread_records.hpp is
unchanged since `277f14f`):
- G4b and G4c use the API. G1 brings the layout and the per-thread cost
  (2,056-byte anchor plus a block on first touch).
- Nothing else in A2 depends on thread records. The failure path stays
  on plain thread_locals (G4).
- Limits: 16 record types per process, records up to 1 MiB, alignment up
  to 64. GUI.Forms would use 1-2 types.

**The default allocator switch to stx_minmallocpp:**
- G0 and G1, for the notices and the licence install.
- G1's gate, which is GUI.Forms' first run on it.
- No GUI.Forms code calls the allocator other than through
  `stxlib::memory`. Its one `release` (stxlib_state_probe.cpp:23) releases
  a block it allocated itself, through the shared stxlib_state.

**S3** (1 record in release): G3.

**M2** (section 5): G2.

## 5. What STXlib is missing

**M1. A parked shadow record survives in a release build.** Decision needed:
1. **(recommended)** `park_shadow` pins its record. The thread keeps one
   pinned slot beside the rolling one, and `restore_shadow` (or a new
   `release_parked_shadow`) unpins it. A second park while one is pinned
   behaves as today. Cost: one more record of 64 × 120 bytes = 7.5 KiB
   per thread block in Release. This is a layout change (layout 11). The
   failure reserve is unchanged. The nested `HookFrame` case keeps only
   the outermost park, and G3's gate shows that.
2. Caller-owned parking: `park_shadow_into(MutableView<ShadowFrameRecord>)`
   and `restore_shadow_from(View<...>)`. There is no layout change, but
   each `HookFrame` would carry up to 7.5 KiB on the stack, or a heap copy.
3. Accept the loss. It is detected (`not_found`), not wrong. GUI.Forms
   documents it in the 1.2 contract (G3).

Option 1 keeps C ABI 1.2's promise of release frames (A2-5 = 1) for B8 at
a fixed cost. Option 3 costs nothing, but weakens that promise for the B8
path.

**M2. The fail-fast reporter's call list.** fail_fast.hpp:22-27 does not
name `capture_stack_trace`, `write_stack_trace` or `describe_address`.
- The code allows them: src/core/stack_trace.cpp allocates nothing and
  takes no STXlib lock, and src/hosted/windows/images_windows.cpp:26 says
  `write_stack_trace` is called on the way to a fail-fast report.
- But the contract does not say so, and P0 needs the contract.
- The fix is doc-only: add the three functions to the list, with the
  loader-lock caveat from images.hpp. Add one test in which a reporter
  calls them.

**Not missing** (checked):
- the run-time count of records (`shadowing_enabled()` already tells
  development from release);
- formatting a single address for the borrow report (GUI.Forms formats
  from `describe_address`);
- a thread record released outside the loader lock (G4c option 1 avoids
  needing one).

## 6. Risks across the list

- **The pin move is the largest step:** 113 STXlib commits, a new
  allocator and a new layout in one fold. G1's gate runs the whole suite
  in both build types on all three hosts. A failure there is bisected on
  the STXlib side (stx_minmallocpp first; `STXLIB_ALLOCATOR=host` is the
  control run), not in GUI.Forms.
- **The remaining `catch (...)` blocks under a forced unwind:**
  - 38 remain under src/abi. They are cleanup-and-rethrow blocks, the
    splash screen and the park, for example
    src/abi/abi_windows.cpp:232, :353 and :376.
  - Many more remain outside src/abi (core/binding 27, controls/docking 18,
    core/application 17, core/window 16, and others).
  - A block that swallows rather than rethrows would end a glibc forced
    unwind badly. GUI.Forms starts none itself (no `pthread_cancel` or
    `pthread_exit`), but a foreign caller could.
  - This belongs to the early-exit check (need 7) and audit E. It is not
    an A2 patch.
- **Nothing here is proved.** The gates are tests, so every claim in this
  list is sampled. The slot conversion's coverage rests on the checker and
  the unchanged C ABI tests (stage section 4).
