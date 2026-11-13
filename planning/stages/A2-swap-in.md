# A2 swap-in: gates, the C ABI slot wrapper and the platform layer (draft)

Draft by sb1, 2026-11-13, for the A2 swap-in stage (FORWARD_PROGRAMME,
"A2 Swap-in"). It continues `A1-shadowing.md` (the design and the decisions
S1-S5) and `A2-row-height-index.md` (the one adapter that moves off
stx_auxlib). Nothing here edits GUI.Forms. It says what GUI.Forms would
change, what STXlib still has to add first, and which choices are open.

Facts come from two places:
- GUI.Forms, read through git only at the integration clone's head
  `96b9d0438` (cp32 fold B, 2026-11-13);
- STXlib main `87ddedd`.

Counts exclude `tests/`.

## 1. Where the two sides stand

GUI.Forms has moved since the A1 note was written (cp29-cp32). It now has
its own throw-site capture and an ABI for reading it back:

- **Failure snapshots (C ABI 1.2):** `src/core/failure/failure_snapshot.hpp`
  defines `FailureSnapshot`. It holds:
  - the status, the table id and slot index;
  - a sequence number;
  - a 64-byte site and a 512-byte message;
  - up to 64 `ShadowFrame`s.

  It is thread-local, about 8 KiB per thread. It is taken by two callers:
  `fail_with_current_exception` (`abi_registry.cpp:1040`) and
  `fail_fast` (`fail_fast.cpp:145`).
- **Exception reflection:** a process switch. When it is on, an exception
  that has no status of its own gets `GF_STATUS_NATIVE_EXCEPTION`.
- **Frames:**
  - `ShadowFrameScope` (RAII) still detects an unwind with
    `std::uncaught_exceptions()` in the module that holds the scope.
  - `ShadowFrameCall` (`shadow_frames.hpp`) is a closed-mark frame
    (`returned()`), used where another module may throw. It is used at 6
    sites: window input dispatch (4), the layout pass and the paint pass
    (`window.cpp:1809, 2196, 2452, 2729, 4373`;
    `window_presentation.cpp:806`).
  - Frames are 112 bytes: kind, flags, interface id, function index,
    sequence, a 48-byte subject and a 32-byte name. The texts are copied, so
    two runs compare.
- **Slots:** under `src/abi` there are 276 `catch (...)` and 245
  `ShadowFrameScope`s. Every slot is the same shape: `try`, a scope for its
  `SlotIdentity`, the body, then `catch (...) { return
  fail_with_current_exception(slot); }`.
  `classify_current_exception` (`abi_registry.cpp:1009`) maps the
  exception types to statuses:

  | Exception | `gf_status` |
  |---|---|
  | `bad_alloc` | `OUT_OF_MEMORY` |
  | `WrongThreadError` | `WRONG_THREAD` |
  | `DisposedError` | `DISPOSED` |
  | `invalid_argument`, `out_of_range` | `INVALID_ARGUMENT` |
  | `length_error` | `LIMIT_EXCEEDED` |
  | `logic_error` | `INVALID_STATE` |
  | `exception`, unknown | `INTERNAL` |

- **Fail fast:** `call_failing_fast(std::string_view site, target, ...)`
  appears 319 times in 27 files. It writes the snapshot, the frames and a
  stack, then aborts.
- **Callbacks and class tables:**
  - `CallbackBinding::invoke` (`abi_registry.cpp:60`) and
    `SubscriptionBinding::emit` (`:104`, `:115`) are still `noexcept` with
    no gate.
  - The class bridge parks a failure as `std::exception_ptr`
    (`abi_class_bridge.hpp:145`) and rethrows it from `enter_class_frame`
    (`.cpp:205`, `:260`).

STXlib main already has what A1 promised:
- the gates: `call_gate`, `call_gate_classified`, `invoke_callback` and
  `invoke_callback_target` (`include/stxlib/gate.hpp`);
- closed-mark frames (`in_shadow_frame`) and the capture at the throw;
- `park_shadow` and `restore_shadow`;
- one state owner, `stxlib_state`, and the two-module test;
- `install_fail_fast_reporter`.

So the swap-in is no longer "add shadowing to GUI.Forms". It is "replace
GUI.Forms' own frame stack, snapshot capture and slot catch with STXlib's",
and that brings out three mismatches (section 2).

## 2. The mismatches, and what each needs

### 2.1 The frame (decision A2-1)

An STXlib frame is `{Operation (a static name), u64 first, u64 second}`
(`shadow.hpp`, `ShadowFrameRecord`). A GUI.Forms frame carries runtime
texts: the subject is a window's or control's stable id, the name is an
event's name. Those texts are what C ABI 1.2 hands to clients
(`gf_shadow_frame`). The A1 note (section 4, "logical stack") planned "the
same 112-byte records `GF_TABLE_DIAGNOSTICS` already defines". The A1 code
kept frames to a name and two numbers.

Options:
1. **(Recommended) STXlib frames take GUI.Forms' layout:**
   - the fields are kind, flags, first, second, sequence, a 48-byte subject
     and a 32-byte name. The texts are copied and cut at a whole UTF-8
     sequence;
   - the operation name becomes a kind value plus a static name;
   - `in_shadow_frame` gains an overload that takes the texts.

   Then GUI.Forms has one stack, in `stxlib_state`. Its `ShadowFrameScope`,
   `ShadowFrameCall` and `copy_failure_shadow_frames` become thin calls into
   STXlib, and its 1.2 ABI copies from `read_shadow`. The cost is the copy
   on push, which GUI.Forms pays today. The STXlib work is about a day of
   seat time: `shadow.hpp`, the state layout version, `read_shadow`, and the
   tests.
2. **Two stacks.** GUI.Forms keeps its stack and snapshot for its ABI.
   STXlib's gates keep their own frames, and the slot gate's record carries
   only those. The least change, but every slot pushes two frames, there are
   two captures to keep consistent, and GUI.Forms' in-module
   `std::uncaught_exceptions()` test stays: the test the GUI.Forms
   coordinator ruled out for STXlib.
3. **GUI.Forms frames become name plus numbers.** The subjects and names are
   lost, which breaks what C ABI 1.2 promises. Not recommended.

### 2.2 The message capacity (decision A2-2)

`ErrorRecord` keeps 200 bytes of message (`error_message_capacity`).
GUI.Forms' snapshot and its `FailureRecord` keep 512. An `ErrorRecord`
travels by value inside every failed `Result`, so raising its capacity
costs every STXlib failure.

1. **(Recommended) GUI.Forms copies the full `what()` itself.** STXlib's
   classifier hook gains a message sink: the classifier may copy up to the
   consumer's own capacity into a buffer the consumer owns. `ErrorRecord`
   stays at 200. Small STXlib change, in `gate.hpp` and
   `exception_shadow.cpp`.
2. Raise `error_message_capacity` to 512. Every failure result grows by 312
   bytes.
3. GUI.Forms accepts 200 bytes. Messages longer than 200 bytes reach C and
   C# clients cut, which is a visible change to C ABI 1.2.

### 2.3 Fail-fast sites (decision A2-3)

`call_failing_fast` takes the site as a runtime `std::string_view`.
STXlib's `Operation` is `consteval` from a literal.

1. **(Recommended) The call sites pass an `Operation`:**
   `call_failing_fast("windows.window_procedure", ...)` already passes a
   literal, so this is a signature change (`std::string_view site` becomes
   `stxlib::Operation site`) and a recompile of the 27 files. Any site built
   at run time fails to compile, which is wanted.

   `call_failing_fast`'s body becomes `stxlib::invoke_callback`. GUI.Forms
   installs one `FailFastReporter` that prints its report (site, message,
   frames from `read_shadow`, stack) from the `ErrorRecord`.
2. Keep GUI.Forms' `fail_fast` and its report. Then only the C ABI and the
   callbacks move to STXlib, with two fail-fast paths in one process.

## 3. The C ABI slot wrapper

### 3.1 What STXlib adds first

`call_gate` opens its frame with the numbers (0, 0). A slot's frame must
name its table and slot (`library_call`, interface id and function index).
So the gates gain a frame description: `GateFrame{operation, first,
second}`, accepted wherever an `Operation` is today (`call_gate`,
`call_gate_classified`). It is written on this branch (section 7).

### 3.2 The wrapper (GUI.Forms' code, sketched)

One function template in `abi_registry.hpp` replaces the 276 hand-written
catches. Under decision A2-1 option 1 the frame is a `library_call` with
the slot's numbers; under option 2 it is STXlib's own frame.

```cpp
// Calls body(arguments...) for `slot` behind STXlib's gate; the body returns
// the slot's gf_status as now (fail(...) included). An exception becomes
// GUI.Forms' status by the classifier below, and the failure snapshot is
// filled from the gate's record.
template <typename Body, typename... Arguments>
gf_status call_slot(const SlotIdentity slot, Body& body, Arguments&... arguments) noexcept {
    SlotCall<Body, Arguments...> call{body};
    const stxlib::GateFrame frame{"gui_forms.c_abi", slot.table_id, slot.slot_index};
    stxlib::Result<gf_status> outcome =
        stxlib::call_gate_classified(slot_classifier, frame, call, arguments...);
    if (outcome.succeeded()) return *outcome.value();
    return fail_with_record(slot, *outcome.error());
}
```

- `SlotCall` adapts a body that returns `gf_status` to the gate's
  `Result<gf_status>`: it calls the body and wraps the status as a success.
  An early `return fail(...)` stays a status, not an exception, exactly as
  today.
- `slot_classifier` is `classify_current_exception`, moved behind STXlib's
  `ExceptionClassifier`:
  - it recognises every type in the table of section 1;
  - it sets `ExceptionClass::kind` to the nearest `ErrorKind`;
  - it sets `code` to the `gf_status`. `INVALID_STATE` has no `ErrorKind`,
    which is why the code carries the status;
  - an exception that is not a C++ exception of this runtime keeps STXlib's
    `foreign_exception`, code 0.
- `fail_with_record(slot, record)` replaces `fail_with_current_exception`:
  - status: `record.code()` when set, else `GF_STATUS_INTERNAL`. With
    reflection on, `GF_STATUS_NATIVE_EXCEPTION`;
  - message: the classifier's full copy (A2-2 option 1) or
    `record.message()`;
  - frames: `read_shadow(record.shadow(), ...)`, into the same
    `FailureSnapshot` and `FailureRecord` as today.

  It runs after the catch has ended, which is safe because the record
  carries everything. The rule "before anything opens a frame" no longer
  applies.

A converted slot:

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
1. Move the `try` block's body into a named function.
2. Drop the scope, because the gate opens the frame.
3. Drop the `catch`.
4. Call `call_slot`.

It fits a tedium helper with a checker: no `catch (...)` and no
`ShadowFrameScope` left under `src/abi` except in the wrapper. GUI.Forms
already has no lambdas in `src`, so the named-function rule costs nothing
new.

### 3.3 The other boundaries, mapped

| A1 # | GUI.Forms site (cp32) | With STXlib |
|---|---|---|
| B1 | 276 slots; `run_class_base` (`abi_class_bridge.cpp:296, 324`); `abi_application.cpp:186` | `call_slot` (3.2) |
| B2 | `CallbackBinding::invoke`, `SubscriptionBinding::emit` | the client call goes through `invoke_callback_target` (or `invoke_callback` with a named functor) inside the event frame: record, then fail fast (S2 = 1) |
| B4 | `call_failing_fast`, 27 files | A2-3: the same calls, body `invoke_callback`, GUI.Forms' reporter installed once at start |
| B5 | the C++ API | unchanged before 1.0 (S3 = 1). The frames GUI.Forms opens in dispatch (`ShadowFrameCall`) become `in_shadow_frame` calls, so a client handler's exception is captured where it is thrown |
| B6 | worker and audio thread entries | the entry's body behind `invoke_callback` (fail fast) or `call_gate` (a result to the joiner), as each entry's policy says today |
| B8 | `enter_class_frame`: the entry call, and the park and rethrow | the entry call through `invoke_callback` (S2 = 1; this also restores `top_frame`, the observation of A1 3.3). At the park, `park_shadow()` is kept beside the `exception_ptr` in `HookFrame`; before the rethrow, `restore_shadow` |

## 4. The platform layer's use

What GUI.Forms calls today that an STXlib module covers. These are counts
of lines that match, outside `src/abi`. None is pre-1.0 work unless
decision A2-4 says so.

| Area | GUI.Forms today | Main sites | STXlib module |
|---|---|---|---|
| Clocks | `steady_clock` and `system_clock`, 122 lines in 28 files | the three hosts' run loops (`windows_host.cpp` 27, `macos_view_drawing.mm` 27, `linux_host.cpp` 14), the theme clock, the tree and object views | `clocks.hpp`: `IntervalTime` (frame pacing and timers, running across sleep where the host has it) and `ElapsedTime`; `WallTime` for shown times |
| Files | `std::filesystem` and the stream classes, 173 lines in 27 files | user themes (`theme_files.cpp` 34), the Linux dialogs (19), the host start-up (14 + 12), bundled fonts (14), audio (10) | `files.hpp` and `path.hpp` (lossless host names, D13 = a): `read_file`, `write_file`, `inspect`, `list_directory`, `temporary_directory` |
| Threads and locks | `std::mutex` and `std::condition_variable`, 189 lines in 37 files; `std::thread` identity in 15 files (the UI-thread binding, dispatcher state, the text worker probe) | the registry's `mutex_` and `ui_thread_`, the dispatcher, the text services | `threads.hpp`: `Mutex` and `ScopedLock` (recursive locking trapped in check builds, D11 = b), `ConditionVariable`, `ThreadIdentity current_thread()`, `Thread` |
| Environment | `getenv` and friends, 15 lines in 10 files | the hosts, theme lookup, the overlays | `environment.hpp` |
| Open and reveal | `NSWorkspace` and `openURL`, 10 lines in 6 files (macOS host) | `macos_view.mm`, the window delegates | `desktop.hpp`: `open_with_desktop`, `reveal_in_file_manager` |
| Console | `std::cerr`, `fprintf(stderr)` and `printf`, 43 lines in 21 files | the fail-fast report, diagnostics | `console.hpp`: `write_console_line` (WriteConsoleW on a Windows console) |
| Row heights | `stx_btree::RowHeightIndex<>` (2 files), comments in 4 more | the adapter | `stxlib::RowHeightIndex` (`A2-row-height-index.md`) |

The owner put "the platform layer" in GUI.Forms' pre-1.0 scope (survey
round 1). Its extent is open:

**Decision A2-4: how much of the platform layer moves before 1.0.**
1. **(Recommended) The failure path and the row heights only.** That is the
   console writes in the fail-fast report and the row height adapter. The
   rest stays on the C++ library until after 1.0, when GUI.Forms drops
   exceptions and the `std::` throwing APIs have to go anyway. The handoff's
   risk stays small, and the row heights are the one stx_auxlib dependency
   left.
2. Also clocks and files (the user themes and bundled fonts first): the
   areas where STXlib's behaviour is better than the library's (an interval
   clock across sleep, lossless paths). About 300 lines across 50 files.
3. Everything in the table before 1.0.

## 5. Order

1. STXlib:
   - `GateFrame` (on this branch);
   - A2-1's frame layout, if option 1;
   - A2-2's message sink, if option 1;
   - then a two-module test of a slot gate whose body throws in the other
     module.
2. GUI.Forms, through its coordinator:
   - `call_slot` and the classifier;
   - the slot conversion (tedium, with the checker);
   - B2 and B8;
   - the reporter and B4 (A2-3);
   - frames onto STXlib (A2-1);
   - the row height adapter;
   - then whatever A2-4 chooses.
3. Builds: `STXLIB_SHADOW = AUTO`, as A1 step 4 has it.

## 6. Decisions asked

| # | Question | Recommended |
|---|---|---|
| A2-1 | STXlib frames take GUI.Forms' 112-byte layout, two stacks, or GUI.Forms frames lose their texts | 1, the 112-byte layout in STXlib |
| A2-2 | the 512-byte message: a consumer message sink, a larger `ErrorRecord`, or accept 200 | 1, the sink |
| A2-3 | fail-fast sites become `Operation`s with GUI.Forms' reporter, or two fail-fast paths | 1, `Operation` sites |
| A2-4 | the platform layer before 1.0: the failure path and row heights, plus clocks and files, or all | 1, the failure path and row heights |

A2-1 and A2-4 touch GUI.Forms' ABI or scope, so they go to the owner and
the GUI.Forms coordinator. A2-2 and A2-3 are STXlib-side choices for the
STXlib coordinator.

## 7. Written on this branch

`GateFrame` (section 3.1) in `include/stxlib/gate.hpp`, with tests in
`tests/shadow_tests.cpp`. It is not compiled; the integrator builds it.
