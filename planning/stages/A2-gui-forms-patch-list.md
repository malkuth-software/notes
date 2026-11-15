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
G0 (STXlib round + stx pin) ──> G1 (pin move) ──┬──> G2 (P0)
                                                ├──> G3 (B8 under S3, M1 option 2)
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

### G0. The STXlib round GUI.Forms pins, and the stx pin

**In STXlib** (sb1, branch `claude/a2-support`; the next small round):
- STXlib's own install rules now install its licence files at
  `share/licenses/stxlib`, under the names stx already uses: `LICENSE`,
  `stx_btree-LICENSE`, `stx_btree-NOTICE` and `tzdata-LICENSE`, plus
  `stx_minmallocpp-NOTICE`, which carries mimalloc's licence. The notice
  is installed in every configuration, Emscripten's host backend
  included, so GUI.Forms' install rule for it holds everywhere.
  `mimalloc-LICENSE` is installed only when `STXLIB_ALLOCATOR=mimalloc`.
- stx fetches STXlib with `FetchContent_MakeAvailable` (integration-stx
  cmake/Stxlib.cmake), so these rules run in stx's install, and the stx
  package carries the notice with no change to stx.
- The same round carries `park_shadow_into` and `restore_shadow_from`
  (G3) and the reporter-safe stack calls (G2).

**In stx** (repository stx, not GUI.Forms):
- stxlib.lock moves to that round once it is pushed.
- stx's own licence installs (cmake/Stxlib.cmake:101-110) copy the same
  files under the same names again. That is harmless, and they can go.
- The one that matters is :107-108, which installs
  `third_party/mimalloc/LICENSE` unconditionally. When STXlib removes the
  vendored mimalloc, that file is gone and the install fails. stx should
  drop it at this pin move or at the latest at that one.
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

**Reporter safety (M2, done in G0's round):**
- fail_fast.hpp now lists `capture_stack_trace`, `write_stack_trace` and
  `describe_address` among a reporter's calls.
- Checked from the code: neither allocates in STXlib's code nor takes an
  STXlib lock on any family.
- One fix was needed, on Linux and FreeBSD. `capture_stack_trace` went
  through the frame walk, whose stack-bounds query allocates:
  - glibc 2.41 `pthread_getattr_np` reallocs a cpuset and takes the
    thread's lock on every call; on the initial thread it also opens and
    reads /proc/self/maps;
  - FreeBSD `pthread_attr_get_np` mallocs a cpuset.
  So `capture_stack_trace` now uses the unwinder only on those hosts. It
  keeps the walk on macOS, where the bounds are read without a lock or an
  allocation.
- `write_stack_trace` now holds POSIX cancellation off for its writes.
- Below STXlib, still the host's (stack_trace.hpp, images.hpp and
  trace_posix.cpp state what was read):
  - libgcc's first lookup in frames registered with
    `__register_frame_info` (JIT code) allocates under `object_mutex`;
  - the loader's lock in `dladdr`. It is recursive on glibc, and was not
    read for musl or FreeBSD;
  - Windows is closed source, so nothing there is established.
- None of these functions is async-signal-safe. STXlib never fails fast
  from a signal handler.
- Test: `reporter_stack_unallocated`
  (STXlib tests/reporter_stack_tests.cpp). The reporter refuses C++
  allocation everywhere and the C library's on glibc, and calls all three.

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
- On Linux and FreeBSD, `capture_stack_trace` now uses the unwinder, as
  glibc's `backtrace` did, so frames without frame pointers do not end it.
  On macOS the frame walk is used, and frame pointers are always kept on
  arm64.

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

**The owner chose M1 option 2:** the caller owns the parked frames.
STXlib makes no layout change; the API is in G0's round
(include/stxlib/shadow.hpp).

```cpp
inline constexpr usize parked_shadow_frame_room = shadow_frame_capacity; // 64
inline constexpr usize parked_shadow_trace_room = shadow_trace_capacity; // 32

struct ParkedShadow final {
    ShadowReference reference{}; // the parked record, readable until overwritten
    CapturePoint point{CapturePoint::gate};
    usize frame_count{0}; // frames copied, outermost first
    usize frames_lost{0}; // deeper than shadow_frame_capacity, never recorded
    usize trace_count{0}; // copied, innermost first (0 in a release build)
};

// In the handler, in place of park_shadow.
Result<ParkedShadow> park_shadow_into(MutableView<ShadowFrameRecord> frames, MutableView<uptr> trace) noexcept;
// Just before the rethrow, in place of restore_shadow.
ShadowReference restore_shadow_from(const ParkedShadow& parked, View<ShadowFrameRecord> frames,
                                    View<uptr> trace) noexcept;
```

**How the API behaves:**
- `park_shadow_into` parks as `park_shadow` does, then copies all of the
  record's frames, and its trace if `trace` is not empty.
- The rooms are checked against their stated sizes before anything is
  parked: at least 64 frames, and either an empty trace or at least 32
  addresses. If the room is too small, the call fails with
  `limit_exceeded` and leaves the pending capture untouched.
- It fails with `not_found` only when the thread's shadow sequence is
  exhausted.
- `restore_shadow_from` files the copy as a new record and makes it
  pending, so the outer gate attaches the throw's frames and capture point
  whatever was captured in between.
- On the failure reserve (8 frames), the outermost frames are kept and the
  rest are counted as lost.
- A release build drops the trace.
- A `ParkedShadow` that parked nothing (its reference is absent) restores
  nothing.

**What changes in GUI.Forms** (src/abi/stable/failure/abi_failure.hpp:62-76,
abi_failure.cpp:59-79):
- `ParkedFailure` gains the copy:
  - `stxlib::ParkedShadow parked{}`;
  - `stxlib::ShadowFrameRecord frames[stxlib::parked_shadow_frame_room]`
    (7,680 bytes);
  - optionally `stxlib::uptr trace[stxlib::parked_shadow_trace_room]`
    (256 bytes), so development builds keep the trace across the rethrow.
  It replaces `shadow`.
- `park()` calls `park_shadow_into` in place of `park_shadow`. On failure,
  which happens only for an exhausted sequence, since the rooms are sized
  by the constants, it keeps the exception with an empty `ParkedShadow`.
  It still returns the parked `ShadowReference`
  (`parked.reference`) for the park's own snapshot. failure_snapshot.cpp
  reads that at once, so nothing else changes there.
- `rethrow()` calls `restore_shadow_from(parked, View(frames,
  parked.frame_count), View(trace, parked.trace_count))` in place of
  `restore_shadow`, then rethrows. Afterwards it clears `parked`.
- **Size:** `HookFrame` (abi_class_bridge.hpp:145) grows by about 7.7 KiB
  (about 8 KiB with the trace). A HookFrame lives on the stack of a class
  entry, so each nested hook adds that much stack. If that is too much,
  GUI.Forms can keep the copy in one per-thread array indexed by hook
  depth. As a thread_local it is plain data, so rule 2 allows it, and a
  `ThreadRecord` would also do.
- Comments: abi_failure.hpp:58-61 and failure_snapshot.hpp:92 ("the
  thread's last stxlib::shadow_record_capacity") no longer apply to the
  rethrow. The park's own snapshot still reads the record at once.

**Gate:**
- A new case in gf_abi_callback_gate.cpp beside `test_parked_failure`
  (:181). Between `parking_slot` and `rethrowing_slot`, file at least five
  other failures on the thread, one more than a development build keeps.
  Then `holds_original_throw(rethrown)` must hold. Run it in Release and in
  Debug.
- A nested park: an inner `HookFrame` parks while an outer one holds a
  failure, and both rethrown failures carry their own throw's frames.
- STXlib's equivalent tests are in tests/shadow_tests.cpp:
  `a_copied_park_survives_later_captures` and
  `a_park_into_too_little_room_parks_nothing`.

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

**S3** (1 record in release): G3, through M1 option 2.

**G0's STXlib round** (copy-out, reporter-safe stack calls, licence
install): G1 pins it; G2 and G3 use it.

## 5. What STXlib was missing (now on `claude/a2-support`, G0's round)

**M1. Parked frames that survive later captures.**
- The owner chose option 2: the caller owns the parked frames, and there
  is no layout change.
- Built as `park_shadow_into` and `restore_shadow_from`; see G3.

**M2. The fail-fast reporter's call list.**
- The three functions are listed in fail_fast.hpp.
- Checking them against the code found the allocation in Linux and
  FreeBSD's stack-bounds query, which is now fixed.
- `write_stack_trace` now holds cancellation off.
- Test: `reporter_stack_unallocated`.
- See G2 for what remains the host's.

**G0. The licence install** of `stx_minmallocpp-NOTICE` is now in STXlib's
install rules.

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
