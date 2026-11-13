# A2 swap-in: what GUI.Forms takes from STXlib before 1.0 (proposal)

Written by sb1 for the GUI.Forms coordinator, 2026-11-13. It stands alone.
It continues two earlier notes: `A1-shadowing.md` (the shadowing design and
decisions S1-S5) and `A2-row-height-index.md` (the one adapter already
moved). The owner's scope before GUI.Forms 1.0 has three parts (survey round
1, `decisions/2026-11-13-survey-round-1.md`): the owned boundary types, the
platform layer, and exception shadowing in development builds. Behaviour
changes are kept out of pre-1.0 (S3 = 1: the C++ API is observed only).

**Sources.** Two trees are read, and citations are `file:line` at these
commits:
- GUI.Forms at `96b9d0438`, cp32 fold B, the integration clone's head. It
  was read through git only and never edited. The stx switch branch,
  `claude/cp33-stxlib-switch`, is cited where named.
- STXlib at main `87ddedd`, unless the citation says "body". "Body" means
  the branch `claude/interfaces-a2-body`, which holds the STXlib half of
  this proposal (section 6). It is written but not yet built.

Counts cover `src/` and `include/` and exclude `tests/`. The counts are from
`sb1/dev/tools/gf_inventory.py`, re-run at `96b9d0438`, with its tables in
`sb1/dev/logs/inventory-96b9d0438/`. That tool is a lexical scan, not a
proof of completeness: each step re-reads the files it touches.

**Decisions.**
- Taken:
  - A2-2 = 1: the message sink, realised as the classifier's guarantee;
  - A2-3 = 1: fail-fast sites as Operations;
  - the path bound of 98,304 bytes, which follows from D13 a;
  - A2-4 = narrow (owner, relayed);
  - A2-5 = 1: frames in release builds. The coordinator accepted it and
    is telling the owner.
- A2-1 is refined by GUI.Forms' contract to the 120-byte record, and built
  that way.
- Sections 1-8 are the proposal as first sent. Section 0 supersedes them
  where they differ.

---

## 0. The final API (body `1e55845`), for GUI.Forms

This is the STXlib surface GUI.Forms writes against. It answers items
1.1-5 of GUI.Forms' contract list (`claude/cp33-stxlib-gates`, "STXlib API
contract").

Everything is `noexcept` except `in_shadow_frame`, which lets the target's
exception pass. Every function touches only the calling thread's state,
except the reporter installation.

```cpp
// shadow.hpp
inline constexpr usize shadow_frame_capacity = 64, shadow_trace_capacity = 32;
inline constexpr usize shadow_subject_capacity = 48, shadow_name_capacity = 32;
inline constexpr u32 shadow_frame_kind_gate = 0;            // other kinds are the consumer's
inline constexpr u32 shadow_subject_truncated = 1, shadow_name_truncated = 2;

struct ShadowFrameRecord final {                             // 120 bytes (static_assert)
    u32 kind; u32 flags; u64 first; u64 second; u64 sequence;
    u32 subject_count; u32 name_count; char subject[48]; char name[32];
    TextView subject_text() const&; TextView name_text() const&;  // rvalue forms deleted
};
struct GateFrame final {                                     // GateFrame{"op", a, b} keeps its meaning
    Operation operation; u64 first{0}; u64 second{0};
    u32 kind{shadow_frame_kind_gate}; TextView subject{}; TextView name{}; u64 sequence{0};
};
struct ShadowFrameText final { u32 kind{0}; TextView subject{}; TextView name{};
                               u64 first{0}; u64 second{0}; u64 sequence{0}; };   // kind != 0
struct ShadowStackState final { usize depth; usize recorded; u64 pushes; u64 dropped; };
struct ShadowFrameMark final { u32 depth{0}; };

ShadowFrameMark enter_shadow_frame(const ShadowFrameText& frame) noexcept;
void leave_shadow_frame(ShadowFrameMark mark, bool closed) noexcept;
R in_shadow_frame(Operation operation, u64 first, u64 second, Target& target, Arguments&... arguments);
R in_shadow_frame(const ShadowFrameText& frame, Target& target, Arguments&... arguments);
ShadowStackState read_shadow_stack(MutableView<ShadowFrameRecord> frames) noexcept;
Result<ShadowSummary> read_shadow(ShadowReference, MutableView<ShadowFrameRecord>, MutableView<uptr>) noexcept;
ShadowReference park_shadow() noexcept;  void restore_shadow(ShadowReference) noexcept;
bool shadowing_enabled() noexcept;  usize shadow_depth() noexcept;
usize recent_failure_count() noexcept;  Result<ErrorRecord> recent_failure(usize age) noexcept;

// gate.hpp
struct ExceptionClass final { ErrorKind kind; u32 code; };
struct ExceptionClassifier final { bool (*classify)(void* context, ExceptionClass&) noexcept; void* context; };
R call_gate(GateFrame | Operation, Target&, Arguments&...) noexcept;                       // Status or Result<V>
R call_gate_classified(const ExceptionClassifier&, GateFrame | Operation, Target&, Arguments&...) noexcept;
R invoke_callback(GateFrame | Operation, Target&, Arguments&...) noexcept;                 // record, fail fast
R invoke_callback_classified(const ExceptionClassifier&, GateFrame, Target&, Arguments&...) noexcept;
R invoke_callback_target(GateFrame | Operation, const CallbackTarget<R(A...)>&, A&...) noexcept;

// fail_fast.hpp
struct FailFastReporter final { void (*report)(void* context, const ErrorRecord&) noexcept; void* context; };
Status install_fail_fast_reporter(FailFastReporter) noexcept;  [[noreturn]] void fail_fast(const ErrorRecord&) noexcept;
```

### What each part promises

- **Frames in every build** (contract 2.3, with its extension).
  - In every build: the frame stack, the throw-site capture of frames, a
    gate record's `ShadowReference`, the frames `read_shadow` returns, and
    `park_shadow`/`restore_shadow`.
  - Only with `STXLIB_SHADOW` (development builds): the native trace
    (`trace_count` is 0 otherwise), `exception_type()`, and the
    recent-failure ring.
- **The message sink** (A2-2 = 1, contract 1.5). There is no separate sink
  function. Instead, `classify`:
  - runs inside the gate's handler, on the catching thread;
  - runs exactly once per caught exception, whatever it returns;
  - runs before the record is made;
  - gets `context` unchanged.

  The consumer copies the full `what()` from there.
- **Texts** (contract 2.1 and 2.2).
  - They are copied at the push, and borrowed only for the push.
  - A text that does not fit is cut at the last whole UTF-8 sequence that
    fits. The truncation flag is set, and the rest of the field is zero.
  - `TextView` is valid UTF-8 by construction, so an ill-formed text never
    reaches a frame.
  - A gate-kind frame's name is its operation's name, cut to 32 bytes. Its
    subject is empty.
- **The reporter contract** (contract 3.2; `fail_fast.hpp`).
  - It runs on the failing thread, with that thread's state intact.
  - It may call `read_shadow`, `read_shadow_stack`,
    `exception_type_for_display`, `write_console`, `write_console_line` and
    `ErrorRecord`'s accessors. Console writes are safe because STXlib never
    fails fast while a thread holds the console lock.
  - It must not open a frame (no gate, no `in_shadow_frame`), install a
    reporter, or throw. In a development build, opening a frame or
    installing a reporter fails a requirement.
  - A nested `fail_fast` on the same thread writes STXlib's own report and
    ends the process. The reporter is not called again.
  - Several threads may call it at once, each on its own thread.

### Differences from sections 1-8 and from the work order

1. **`GateFrame`** carries kind, texts and sequence, and is defined in
   `shadow.hpp`. It is not renamed to `ShadowFrame`.
2. **The record is 120 bytes**, with `u64` first and second. GUI.Forms
   narrows it to its 112-byte `gf_shadow_frame` (contract 2.1, which
   refines A2-1).
3. **Release builds record frames.** There is no `STXLIB_RELEASE_FRAMES`.
   A2-5 is settled as option 1.
4. **Not in STXlib:**
   - `stxlib::call_slot`. Contract 1.1 makes `call_slot` GUI.Forms code
     over `call_gate_classified`, as section 1.3 sketches. An STXlib form
     would be an unused second one.
   - `read_failure` and a public `write_failure_report`. GUI.Forms copies
     the S4 data (type and trace) itself when it files a failure, from
     `read_shadow` and `exception_type_for_display` (contract 4.2). Its
     reporter writes its own report.
   - A `message` member on `ExceptionClassifier`. The classifier's
     once-per-exception guarantee is the sink.
5. **A2-4 is narrow.** Before 1.0, the platform layer is only the failure
   path (fail-fast reporting, exit tasks, writing the record out) and the
   row heights. Section 2.2's P2 moves after 1.0.
6. **Added from the contract:**
   - `read_shadow_stack`, with `dropped` (2.5);
   - public `enter_shadow_frame` and `leave_shadow_frame` (2.2b), for the
     bodies of GUI.Forms' `ShadowFrameCall` and `ShadowFrameScope`.
7. **Thread state** is about 42 KiB per thread: 64 live frames plus 4
   records of 64 frames, at 120 bytes each.

### What STXlib cannot do, and why

- **An operation name longer than 32 bytes** is cut in a gate-kind frame,
  because that is the fixed size of the record's field. The full name stays
  in the record's `operation()`.
- **A text that is not valid UTF-8** cannot be pushed, because the push
  takes `TextView`. GUI.Forms validates once at its boundary, or keeps its
  stable ids ASCII.

---

## 1. Shadowing: the swap

### 1.1 What GUI.Forms has now

GUI.Forms built its own shadowing in cp29-cp32, following STXlib's design
(owner: "boundary behaviour is STXlib's", `decisions/2026-11-13-s2-callback-throw.md`).
It is a public part of the C++ API and of C ABI 1.2:

- **Frames.** `include/gui_forms/diagnostics/shadow_frames/shadow_frames.hpp`:
  - `ShadowFrameKind` (`:34`), with six kinds. Their values are fixed by
    `gf_shadow_frame_kind` (`include/gui_forms/c/gf_abi.h:1783`).
  - `ShadowFrame` (`:72`), 112 bytes: kind, flags, interface id, function
    index, sequence, a 48-byte subject and a 32-byte name, both copied.
  - The capacities are 48, 32 and 64 (`:65-68`).
- **Scopes.**
  - `ShadowFrameScope` (`:98`) detects an unwind with
    `std::uncaught_exceptions()` in an inline destructor (`:113-116`), so
    it sees only throws counted by its own module's runtime.
  - `ShadowFrameCall` (`:134`) is the closed-mark frame, with `returned()`
    (`:143`). It is used at 6 sites: window input dispatch
    (`src/core/window/window.cpp:1809, 2196, 2452, 2729`), layout
    (`:4373`), and paint
    (`src/core/window/presentation/window_presentation.cpp:806`).
- **Readback.**
  - `copy_shadow_frames` and `copy_failure_shadow_frames` (`:153`, `:166`).
    The second reads frames that have already been popped, by the
    "unwinding mark".
- **Snapshots.**
  - `FailureSnapshot` (`src/core/failure/failure_snapshot.hpp:51`): status,
    table and slot, sequence, a 64-byte site, a 512-byte message, and 64
    frames. It is thread-local, about 8 KiB.
  - It is filled by `record_failure_snapshot` (`:77`, `:81`).
  - C ABI 1.2 hands it out through `GF_TABLE_DIAGNOSTICS`:
    - `gf_shadow_frame` (`gf_abi.h:1820`) and `gf_failure_snapshot`
      (`:1887`);
    - `failure_snapshot` (`:1943`) and `clear_failure_snapshot`;
    - exception reflection.

  The snapshot is taken in every build, release included.
- **C ABI slots.** Under `src/abi` there are 276 `catch (...)` and 245
  `ShadowFrameScope`s, all of one shape. For example,
  `src/abi/stable/tables/abi_controls.cpp:79-91`:
  1. `try`;
  2. a scope for the slot's `SlotIdentity`
     (`src/abi/stable/failure/abi_failure.hpp:14`);
  3. the body;
  4. `catch (...) { return fail_with_current_exception(slot); }`
     (`src/abi/stable/registry/abi_registry.cpp:1040`).

  `classify_current_exception` (`abi_registry.cpp:1009`) maps exception
  types to `gf_status`:

  | Exception | Status |
  |---|---|
  | `bad_alloc` | out of memory |
  | `WrongThreadError` | wrong thread |
  | `DisposedError` | disposed |
  | `invalid_argument`, `out_of_range` | invalid argument |
  | `length_error` | limit exceeded |
  | `logic_error` | invalid state |
  | anything else | internal, or native exception when reflection is on |

- **Fail fast.** `call_failing_fast(std::string_view site, ...)`
  (`src/core/failure/fail_fast.hpp:52`, `:63`) is used on 285 lines in 24
  files. It wraps the native callback entries: window procedures, AppKit
  and AT-SPI methods. `fail_fast` (`fail_fast.cpp:141`) prints the snapshot,
  the frames and a stack, then aborts.
- **Callbacks.**
  - `CallbackBinding::invoke` (`abi_registry.cpp:60`) calls a C client's
    `gf_callback` with no gate. A C or C# client cannot throw into C++,
    because the C# thunks catch.
  - `SubscriptionBinding::emit` (`:104`, `:115`) opens an `event_callback`
    frame with the sender's stable id and the event name.
- **Class tables.** The class tables park a failure as
  `std::exception_ptr` (`src/abi/stable/classes/abi_class_bridge.hpp:145`)
  and rethrow it (`abi_class_bridge.cpp:260-261`).

### 1.2 What STXlib has, and what the body adds

At main `87ddedd`:
- **Gates** (`include/stxlib/gate.hpp`): `call_gate` (`:135`),
  `call_gate_classified` (`:159`) and `invoke_callback` (`:183`). Each opens
  a closed-mark frame, `detail::ShadowFrameScope` (`shadow.hpp:101`), and
  records the exception at the catch.
- **Frames** (`include/stxlib/shadow.hpp`):
  - `in_shadow_frame` (`:142`);
  - `read_shadow` (`:171`);
  - `park_shadow` and `restore_shadow` (`:182-183`);
  - `recent_failure` (`:191`).
- **State.** The whole frame and record state lives in `stxlib_state`
  (`src/state/state.hpp:107`, `ThreadState`; layout 7, `:64`). It is reached
  through one exported accessor (`:263`), so every module's copy of STXlib
  pushes onto one stack.
- **Fail fast.** `fail_fast(record)` and a consumer reporter
  (`include/stxlib/fail_fast.hpp:26`, `:35`, `:38`).

The body adds what GUI.Forms' layout and ABI need. These are decisions
taken by sb1 under the coordinator's standing authority, each with its
reason:

1. **`GateFrame` is the whole frame** (`shadow.hpp`): operation, `u64`
   first and second, a consumer `kind` (0 is a gate's own frame), subject,
   name and sequence. Every gate and callback gate takes it, so a slot or
   event frame appears once (contract 1.3).
2. **Frames keep GUI.Forms' texts.** `ShadowFrameRecord` is 120 bytes (state
   layout 8). The texts are copied at the push and cut at a whole UTF-8
   sequence, with GUI.Forms' flag values (contract 2.1). `ShadowFrameText`
   and the public `enter_shadow_frame`/`leave_shadow_frame` are for
   consumer frames (2.2, 2.2b). `read_shadow_stack` adds a dropped
   counter (2.5).
3. **The message sink (A2-2 = 1)** is the classifier's guarantee: it runs
   once per caught exception, inside the handler, before the record is
   made (contract 1.5). `ErrorRecord` stays at 200 bytes.
4. **`invoke_callback_classified`** keeps the full message for fail-fast
   reports (contract 1.4, A2-3 = 1).
5. **Frames in every build**, including the records' references and
   park/restore. The trace and the type stay development-only (contract
   2.3, A2-5 = 1).
6. **The reporter contract** is in `fail_fast.hpp` and checked in
   development builds (contract 3.2).

Section 0 has the exact signatures.

### 1.3 The slot wrapper, GUI.Forms' side

`abi_registry.hpp` gets one template, which replaces the 276 catches. This
is a sketch, written against the body's API:

```cpp
bool classify_slot(void* context, stxlib::ExceptionClass& decided) noexcept; // table of 1.1; code = gf_status;
                                                                             // copies the full what() into context
gf_status refuse_slot(const SlotIdentity slot, const stxlib::ErrorRecord& record,
                      const SlotMessage& message) noexcept;                  // fills FailureSnapshot

template <typename Body, typename... Arguments>
gf_status call_slot(const SlotIdentity slot, Body& body, Arguments&... arguments) noexcept {
    SlotMessage message{};                                    // the classifier's 512-byte copy
    const stxlib::ExceptionClassifier classifier{classify_slot, &message};
    const stxlib::GateFrame frame{.operation = "gui_forms.c_abi", .first = slot.table_id,
                                  .second = slot.slot_index, .kind = GF_SHADOW_FRAME_KIND_LIBRARY_CALL};
    SlotCall<Body, Arguments...> call{body};                  // wraps the body's gf_status as Result success
    const stxlib::Result<gf_status> outcome = stxlib::call_gate_classified(classifier, frame, call, arguments...);
    if (outcome.succeeded()) return *outcome.value();
    return refuse_slot(slot, *outcome.error(), message);      // after the handler: may open frames
}
```

A converted slot is a named body plus a one-line entry:

```cpp
gf_status suspend_layout_body(gf_object object) {
    Control::Ptr control;
    const gf_status entered = enter_live_control(object, suspend_layout_slot, control);
    if (entered != GF_STATUS_OK) return entered;
    (*control).suspend_layout();
    return GF_STATUS_OK;
}
gf_status GF_CALL controls_suspend_layout(gf_object object) noexcept {
    return call_slot(suspend_layout_slot, suspend_layout_body, object);
}
```

The conversion is mechanical, per slot:
1. Move the `try` body into a named function. GUI.Forms has no lambdas in
   `src`, so there is no new rule.
2. Drop the scope.
3. Drop the catch.
4. Call `call_slot`.

A checker states when it is done: no `catch (...)` and no
`ShadowFrameScope` under `src/abi` outside the wrapper. This fits a tedium
helper.

**The classifier.** `classify_slot` keeps the table of 1.1 and sets
`decided.code` to the `gf_status`. `INVALID_STATE` has no `ErrorKind`,
which is why the code carries the status.

**`refuse_slot`:**
- status: `record.code()` when set, else internal, or native exception
  when reflection is on;
- message: the classifier's copy;
- frames: from `read_shadow(record.shadow(), ...)`, narrowed to
  `gf_shadow_frame` (`u64` first and second to `u32` table and slot, the
  texts as they are); type and trace (development builds) from
  `exception_type_for_display` and `read_shadow`. It writes the same
  `FailureSnapshot` as today, so C ABI 1.2 is unchanged.

### 1.4 Frames and snapshots onto STXlib (one stack)

| GUI.Forms now | With STXlib |
|---|---|
| `ShadowFrameScope` (`shadow_frames.hpp:98`), in-module `uncaught_exceptions` | removed from `src/abi` by `call_slot`; the remaining sites become `stxlib::in_shadow_frame(ShadowFrameText{...}, body, ...)` |
| `ShadowFrameCall` (`:134`), 6 sites | its body (in a GUI.Forms source) calls `enter_shadow_frame` and `leave_shadow_frame(mark, returned_)` |
| `copy_shadow_frames` (`:153`) | kept as GUI.Forms API, implemented over `read_shadow_stack` |
| `copy_failure_shadow_frames` (`:166`) | replaced inside GUI.Forms by `read_shadow` on the gate's record (the unwinding mark goes) |
| `FailureSnapshot` and its ABI (`failure_snapshot.hpp:51`, `gf_abi.h:1887-1943`) | unchanged: GUI.Forms' own storage and C layout, filled from the record |
| the class tables' parked `exception_ptr` (`abi_class_bridge.hpp:145`, `.cpp:260`) | `park_shadow()` stored beside it in the parking frame; `restore_shadow` just before `rethrow_exception` |

The public `ShadowFrameScope` and `ShadowFrameCall` stay declared until
after 1.0 (S3: the C++ API is unchanged). Their bodies forward to STXlib.

### 1.5 Fail fast, and the S2 callback gate

- **`call_failing_fast`** (`fail_fast.hpp:52`, `:63`):
  - the site parameter becomes `stxlib::Operation`. All 285 call sites
    pass literals, so this is a recompile. A site built at run time stops
    compiling, which is wanted;
  - the body becomes `stxlib::invoke_callback_classified` (the classifier
    of 1.3, so the full message is kept);
  - GUI.Forms installs one `FailFastReporter` at start-up. It writes
    GUI.Forms' snapshot (status: native exception, site from the
    operation), then its report, from `read_shadow` and
    `exception_type_for_display`, through `write_console_line` (the
    reporter contract, section 0);
  - `fail_fast(std::string_view, std::exception_ptr)` (`fail_fast.cpp:141`)
    is kept for its non-exception callers until they are counted.
- **S2** (owner: "Record, fail fast"). A C++ client's callback that throws
  into GUI.Forms is caught at the invoke site, recorded, and fails fast. The
  invoke sites are the native entries above and posted callbacks. A frame
  for an event callback is
  `GateFrame{.operation = "gui_forms.event", .kind = 3, .subject = id, .name = event}`.

  `Event::emit` in the C++ API (`include/gui_forms/event/event/event.hpp:147`)
  is not `noexcept`, and lets a handler's exception reach its C++ caller.
  That is unchanged before 1.0 (S3), and only observed: the frame records
  it.

### 1.6 The S4 diagnostics slot

`failure_snapshot` (`gf_abi.h:1943`) already covers the status, the frames
and the message. S4 = 1 adds what development builds know beyond that: the
exception's type and the native trace.

The proposal is a 1.x additive function on `gf_diagnostics_table`,
`failure_detail(type_buffer, capacity, required, trace, trace_capacity,
trace_required)`. It is filled from what GUI.Forms copied into its snapshot
when it filed the failure (`exception_type_for_display`, `read_shadow`'s
trace; contract 4.2). In a release build it returns empty, with status OK.
`Abi.check` attaches it to `GuiFormsException`.

The C layout is GUI.Forms' to write; STXlib supplies the data.

---

## 2. The platform layer

### 2.1 What moves, by area

These are direct host calls in GUI.Forms at `96b9d0438` (refreshed
inventory). "Out" is outside `src/host/`; "Hosts" is inside it. The STXlib
module named is at main unless marked.

| Area | Out: files / occ. | Hosts: files / occ. | Main sites | STXlib module |
|---|---|---|---|---|
| Threads, locks, condition variables | 67 / 353 (+ pthreads 2 / 51) | 14 / 59 | `src/abi/stable/registry/abi_registry.cpp` (registry mutex, UI thread), render services, `src/core/threading/atomic_pool/atomic_pool.c` | `threads.hpp` (`Mutex`, `ScopedLock`, `ConditionVariable`, `ThreadIdentity`, `Thread`; D11 = b), `thread_pool.hpp` (the same C pool, ported) |
| Clocks | 17 / 37 | 11 / 98 | `src/core/theme/familiar_themes/familiar_themes.cpp:1975`, the hosts' run loops (`windows_host.cpp`, `macos_view_drawing.mm`, `linux_host.cpp`) | `clocks.hpp`: `IntervalTime` (frame pacing, timers), `ElapsedTime`, `WallTime` (D12 = a) |
| Files and paths | 19 / 132 | 8 / 59 | `src/runtime/user_themes/theme_files.cpp:113` (16 sites), `src/core/resources/fonts/bundled_font_set.cpp:104`, `src/audio/audio.cpp:245`, the Linux dialogs | `files.hpp`, `path.hpp` (lossless names, D13 = a; bound 98,304, body) |
| Environment | 11 / 20 | 6 / 8 | `theme_files.cpp`, the invalidation overlay | `environment.hpp` |
| Console and diagnostic output | 32 / 103 (stdio) + 19 / 58 (streams) | 14 / 77 + 14 / 41 | `src/core/failure/fail_fast.cpp`, `borrowed_view.cpp`, `windows_host.cpp` (61) | `console.hpp`, and `fail_fast.hpp` for the failure path |
| Executable path and arguments | 1 / 16 | n/a | `theme_files.cpp:113` (`GetModuleFileNameW`, `_NSGetExecutablePath`, `_NSGetArgv`) | `current_executable` (`desktop.hpp:36`); arguments: platform work, seat sc1 |
| Stack capture, module lookup | 1 / 3 | n/a | `src/core/failure/fail_fast.cpp:129` (`backtrace`, `RtlCaptureStackBackTrace`, `dladdr`) | the shadow trace (`read_shadow`, development builds); address-to-module lookup: platform work, sc1 |
| Own-image sections | 1 / 4 | n/a | `src/core/text/localizable/localizable.cpp:169` | platform work, sc1 |
| Dynamic loading | 2 / 14 | n/a | `src/abi/drawing_platform_windows.cpp:245`, `src/abi/drawing_skia_c_api.cpp:129` | platform work, sc1 |
| Main-thread test | 1 / 2 | 1 / 1 | `src/runtime/application/application.cpp:421` (`pthread_main_np`) | platform work, sc1 |
| Transcendental math, numeric text | 30 / 96, 119 / 456 | 14 / 40 | `color.cpp`, `theme_compiler.cpp` | `math.hpp` (owned, disciplined IEEE), `numeric_text.hpp` |
| Row heights | 2 files | n/a | `src/controls/collections/row_height_index.hpp` | `row_height_index.hpp`: done (section 5) |

**What stays in GUI.Forms' hosts:**
- the window systems: Win32, GDI, UI Automation, AppKit, CoreGraphics,
  CADisplayLink, X11 and its extensions, ATK;
- the self-pipe wake and its signals (`linux_host.cpp`);
- the system font bytes (GDI `GetFontData`, CoreText);
- the GDI compatibility paint path;
- `task_info` diagnostics.

These are window-system or rendering adapters, not platform services
(A0 migration note, section 5).

### 2.2 Stages

The owner's rule is no behaviour change before 1.0, so each stage changes
which code calls the host, not what the program does.

| Stage | Content | Behaviour risk |
|---|---|---|
| P0 (with the shadowing swap) | the failure path: `fail_fast.cpp`'s stack capture and stderr writing go through STXlib's fail fast and report | none: the same report, from one path |
| P1 | row heights (done), plus the `stxlib_state` sharing (done) | none |
| P2 (A2-4 option 2) | clocks in the run loops and the theme clock; files and paths for user themes and bundled fonts | small: `IntervalTime` is the monotonic clock GUI.Forms already uses; paths become lossless (only more names open) |
| P3 (after 1.0) | threads and locks (`Mutex` traps recursion in check builds: a behaviour change for code that relies on it), environment, console, executable path, arguments, image sections, dynamic loading, main-thread test | the D11 locking rules are behaviour |

Decision A2-4 (section 8) asks where the 1.0 line falls. Recommended: P0
and P1 before 1.0, P2 and P3 after. The STXlib modules for P3 are written
ahead by seat sc1, each reporting `capability_supported` true or false per
host.

---

## 3. The boundary types

**State.**
- The C ABI is `std::`-free: `gf_abi.h`, `gf_abi.hpp`, `drawing_c_api.h`
  and `atomic_pool.h` each have 0 `std::` names.
- The C++ public surface is not. Of 683 public headers:
  - owning text and containers: 3,265 occurrences in 360 headers;
  - views: 1,632 in 287;
  - ownership and callables: 1,086 in 202;
  - states: 1,055 in 185;
  - time: 95 in 40;
  - exceptions: 40 in 15;
  - threads: 40 in 18;
  - `std::filesystem::path`: 9 in 4.
- GUI.Forms already has owned names over `std::` layouts: the borrowed-view
  aliases (`include/gui_forms/borrow/borrowed_view/borrowed_view.hpp`:
  `BorrowedSpan`, `BorrowedText`, `LendingVector`).

**Proposal: minimal and staged. The names are owned now; the layouts move
after 1.0.**

| Stage | What | Change in behaviour or ABI |
|---|---|---|
| T0 (with the shadowing swap) | one private bridge header, `src/platform/stxlib_bridge.hpp`, the only place GUI.Forms converts between `std::` and STXlib's vocabulary: `std::string_view` and `TextView`/`PathText` (validated, or carried losslessly), `std::filesystem::path` and `stxlib::Path`, `std::chrono` durations and `stxlib::Duration`, and `stxlib::Status`/`Result` to exceptions where the C++ API throws today (as the row index adapter does) | none; private |
| T1 (before 1.0) | owned aliases for the host types that leak the platform through public headers: `std::filesystem::path` (4 headers: `audio/audio.hpp`, `capture/offscreen_raster/offscreen_raster.hpp`, `engine/light_planes/light_planes.hpp`, `resources/application_resources/application_resources.hpp`), `std::chrono::steady_clock::time_point` (4 control headers), `std::thread` (`surface_root/sub_surface/sub_surface.hpp`), `std::mutex` (`control/control/control.hpp`). Each is a `gui_forms::` alias of the same `std::` type, as `BorrowedSpan` is | none: the same type under an owned name |
| T2 (after 1.0, with no exceptions) | the aliases change their underlying type to STXlib's (`Path`, `IntervalTime`, `Thread`, `Mutex`); then text, containers, callables (`std::function`, 22 headers) and states | behaviour and ABI: post-1.0 |

T1 is the minimum that makes T2 a change of definitions rather than of 600
headers. GUI.Forms' coordinator owns the alias names. STXlib has no
requirement on them beyond a one-to-one mapping.

---

## 4. Folds, CI, risks

Each fold builds and tests on its own.

| Fold | GUI.Forms | Depends on | CI must show |
|---|---|---|---|
| F0 | the stx switch and row index (done on `claude/cp33-stxlib-switch`, folds in cp33) | STXlib pin | the row index, `stxlib_state` sharing and package tests on all three hosts |
| F1 | STXlib pin to the body; `call_slot`, classifier, sink, refusal; T0 bridge | body folded in STXlib | the C ABI tests unchanged (status, message, frames) on all three; the C# binding tests (`GuiFormsException` frames); a planted throw per slot kind |
| F2 | the slot conversion (tedium plus checker) | F1 | the checker clean; the same C ABI tests |
| F3 | frames onto STXlib: the scopes forward, `ShadowFrameCall` sites, class-table park and restore, `copy_shadow_frames` over STXlib | F1 | the diagnostics tests (`shadow_frames`, the 1.2 snapshot tests) bit for bit; a Windows cross-module throw test (the cp31 case) |
| F4 | fail fast: `Operation` sites, the reporter, the S2 gates; P0 | F1 | the fail-fast death tests with the report's text; one planted client-callback throw |
| F5 | the S4 slot (additive 1.x) | F3 | the slot in a Debug build (type, trace) and empty in Release |
| F6 | T1 aliases (P2 is after 1.0: A2-4 narrow) | F0 | an installed-consumer build (`verify_install.py`) |

**Risks:**
- **Frame copy cost.** Every push copies up to 80 bytes of text, as
  GUI.Forms' frames do today. The body does no more.
- **Thread state size.** About 42 KiB per thread in `stxlib_state` (TLS of
  a shared library, global-dynamic, so it works under `dlopen` from C#).
- **Release frames** are on in every build (A2-5 = 1), so 1.2's release
  snapshots keep their frames; an unwinding exception copies up to 64
  frames (7.5 KiB), on the exception path only.
- **Two runtimes on Windows.** The closed mark is a member of the wrapper's
  own scope object, so it is right whichever module threw. The cp31
  Windows case (`b8e702fa6`) is the test.
- **The slot conversion** touches 276 functions. The checker and the
  unchanged C ABI tests carry it. It is not proved.
- **The STXlib body is not yet built.** It is folded by STXlib's integrator
  in one run.

---

## 5. Already done

- **Row height index.** `A2-row-height-index.md`. GUI.Forms commit
  `3eddef1c4` on `claude/cp33-stxlib-switch`: the adapter
  `src/controls/collections/row_height_index.{hpp,cpp}` wraps
  `stxlib::RowHeightIndex` by value. Refusals map to the adapter's existing
  exceptions and `false` results. `stx_auxlib.lock` and
  `cmake/StxAuxlib.cmake` are gone, and `stx.lock` is the one pin (M3 = 1).
  The facade measured 1.06x of the template on `row_to_offset` (sampled,
  accepted).
- **The stx switch and shared state.** `36f81449f`: `stxlib_state` ships
  shared with the SDK and the programs:
  - one allocator, one mimalloc, one identity issuer and one SIMD
    selection per process;
  - `tests/stxlib_state_sharing_tests.cpp` moves blocks between the
    library's and the executable's copies both ways.

  This is the precondition for one shadow stack (section 1.2).
- **STXlib side of this proposal:** the body branch (section 6).

---

## 6. The STXlib body (`claude/interfaces-a2-body`)

The branch is main `87ddedd`, plus the first `GateFrame`, the lossless child
arguments, the path bound, and (`1e55845`):

| Piece | Files |
|---|---|
| `GateFrame` (whole frame), `ShadowFrameRecord`, `ShadowFrameText`, enter/leave, `read_shadow_stack`, frames in every build, layout 8 | `include/stxlib/shadow.hpp`, `src/core/shadow_frames.cpp`, `src/core/shadow_capture.hpp`, `src/state/state.hpp` |
| gates over `GateFrame`, `invoke_callback_classified`, the classifier guarantee, shadow references in every build | `include/stxlib/gate.hpp`, `src/core/exception_shadow.cpp`, `include/stxlib/error.hpp` |
| the reporter contract and its development-build checks; frames with texts in STXlib's report | `include/stxlib/fail_fast.hpp`, `src/core/fail_fast.cpp` |
| tests | `tests/shadow_tests.cpp` (slot gate with GUI.Forms' kind and the sink, texts cut, hand frame, live stack, dropped count, plus the earlier boundary kinds), `tests/two_module_tests.cpp` (a slot gate in the program around a hand frame in the library), `tests/gate_no_exceptions_tests.cpp`, `tests/gate_tests.cpp`, `tests/death_tests.cpp` (`callback_frames` in every build, `callback_frame_texts`, `reporter_contract`, `reporter_opens_frame`, `reporter_nested`) |

None of it touches `src/hosted/`.

---

## 7. Order

1. STXlib: the body folds (one integrator run).
2. GUI.Forms: F1, F2, F3 and F4 in cp33 or cp34. Then F5. Then F6 and
   whatever A2-4 chooses.
3. Builds: `STXLIB_SHADOW` follows the build type (on in Debug and the
   sanitizer builds); frames are recorded in every build.

---

## 8. Decisions

| # | Question | Options | Recommended | For | State |
|---|---|---|---|---|---|
| A2-1 | the frame layout | 1 STXlib frames carry GUI.Forms' 112-byte content (kind, flags, numbers, sequence, 48 + 32 bytes of text); 2 two stacks; 3 GUI.Forms frames lose their texts | 1 | owner, GUI.Forms | refined by GUI.Forms' contract to a 120-byte record (u64 numbers); built so |
| A2-2 | the 512-byte message | 1 message sink; 2 a larger ErrorRecord; 3 accept 200 | 1 | STXlib | **decided 1** |
| A2-3 | fail-fast sites | 1 `Operation` sites, GUI.Forms' reporter; 2 two paths | 1 | STXlib | **decided 1** |
| A2-4 | the platform layer before 1.0 | 1 P0 + P1 (the failure path and row heights); 2 also P2 (clocks, files); 3 all | 1 | owner, GUI.Forms | **answered: narrow** (owner, relayed) = option 1 |
| A2-5 | frames in release builds | 1 release builds capture frames (every build), keeping C ABI 1.2's release snapshots; type and trace stay development-only (S5 read as "no trace, no type"); 2 S5 as written: release snapshots carry no frames, which is a visible change to 1.2; 3 GUI.Forms keeps its own release stack beside STXlib's | 1 | owner (it refines S5) | **accepted 1** by the coordinator (GUI.Forms records frames in release today; S5's reason was today's cost); owner being told; no switch |

T0-T2 (section 3) are a proposal to the GUI.Forms coordinator, not an
STXlib decision.
