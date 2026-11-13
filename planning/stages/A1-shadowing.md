# A1: exception shadowing in development builds

Design note of 2026-11-13 by seat sb1 (boundary), written before any code,
as the track asks, and refreshed the same day against GUI.Forms cp31. It
answers the question the owner left open (does shadowing need unwinding?)
with numbered options and a recommendation, and checks that the design does
not stand in the way of the post-1.0 move of GUI.Forms release builds to no
exceptions. Recommendations are this note's; nothing is decided until the
owner, or the GUI.Forms coordinator for what is theirs, answers. Section 8
records what has been. Revised the same day after the decisions, for the
A1 code (branch `claude/interfaces-a1-boundary`): section 3.1 now detects
the unwind with a closed-frame marker, and section 3.4 says how frames in
several modules reach one state.

GUI.Forms facts are read at `491156eac71497fab7c0577187034ce010474eba` (the
head of PR #482: cp29, cp30 and cp31, 2026-11-13), through git only, in
`~/Developer/gui_forms_workers/integration/gui_forms`. The first draft read
cp28 (`b1313f389`); what changed is in section 2.1. The commit first named
for this work, `2fe87fd9b` (2026-10-29), has none of the machinery below and
is not used.

## 1. What is asked

The owner's decisions record (`decisions/2026-11-13-survey-round-1.md`, D7
and the correction): for developers, every exception at every ABI boundary
is shadowed, its information and trace captured and made visible; whether
that means unwinding is open. Release code that is ours is built without
exceptions; for GUI.Forms that comes after its 1.0. Before 1.0, GUI.Forms
takes only the owned boundary types, the platform layer and this
development-build shadowing.

Read here as: in a development build, an exception that reaches any
boundary between GUI.Forms and the outside (in either direction) leaves a
**shadow record** we own (what was thrown, its message, where in GUI.Forms'
logical story it happened, and a native trace), the record is readable by
the parent developer on their side of the boundary, and the program's
behaviour is the same as in a release build. Native unwinding never crosses
the boundary (STXlib guardrail; the status-review design: catch at the edge,
record, carry as a value, rebuild).

## 2. What GUI.Forms already has (491156eac)

Most of the edge already exists; shadowing completes it rather than adding a
new mechanism.

| Piece | Where | What it does | What it lacks for shadowing |
|---|---|---|---|
| **C ABI slot catch** | every slot under `src/abi/` (276 `catch (...)`, 299 catches in all; 245 `ShadowFrameScope`s), `fail_with_current_exception` in `src/abi/registry/abi_registry.cpp:1040` (declared at `abi_registry.hpp:339`) | maps the exception to a `gf_status` by type (`bad_alloc`, `WrongThreadError`, `DisposedError`, `invalid_argument`, `out_of_range`, `length_error`, `logic_error`, `exception`, unknown) and keeps a 512-byte message (`failure_message_capacity`, `failure/abi_failure.hpp:21`) in a thread-local, fixed-size `FailureRecord`, read through `runtime.error_detail` | the exception's type name; the logical stack at the throw (the slot's `ShadowFrameScope` is constructed inside the `try`, so its frame is already popped when the `catch` runs); any native trace |
| **Shadow frames** | `include/gui_forms/diagnostics/shadow_frames/shadow_frames.hpp`, `GF_TABLE_DIAGNOSTICS` | a per-thread fixed stack of 64 logical frames (library call, input dispatch, event callback, layout pass, paint pass, posted callback), pushed and popped only by `ShadowFrameScope`, never allocating, readable through the C ABI | a link to failures: nothing snapshots it when an exception passes |
| **Callbacks to native clients** | `CallbackBinding::invoke` (`abi_registry.cpp:60`) and `SubscriptionBinding::emit` (`:104`, `:115`) | call `gf_callback.invoke` inside an `event_callback` frame; the functions are `noexcept`; `gf_abi.h:1768` says "A callback never unwinds" into the library | a C++ client whose callback throws reaches a `noexcept` frame and the process ends in `std::terminate` with no record |
| **Class tables (ABI 1.3, new)** | `include/gui_forms/c/gf_abi_classes.h` (`GF_TABLE_CLASSES` 24, `gf_classes_table`: `create`, `base_raiser`); `src/abi/stable/classes/abi_class_bridge.cpp`, `tables/abi_classes.cpp`, the generated `abi_class_registry.cpp` | a client subclass's override (`gf_hook_entry`) runs where the C++ raiser would, before the subscribers; calling `base` re-enters the library (`run_class_base`, `abi_class_bridge.cpp:240`, a gated slot with its own `ShadowFrameScope`), which runs the raiser and the subscribers. An exception under `base` is caught (`:264`), parked in the entry's `HookFrame` as an `exception_ptr` (`:268`, first failure wins), reported to the entry as a status (`:270`), and rethrown by `ClassBridge::enter_class_frame` once the entry returns (`:233-235`). The C# entries catch every managed exception and record it (`CallbackFailure.record`, generated `*.Hooks.g.cs`) | the entry call itself (`:225`, comment "A C function: it does not throw") has no gate and no `noexcept`; the parked exception loses its throw-site context when it is rethrown (section 3.3) |
| **C# bindings** | `bindings/csharp/GuiForms.Interop/Callbacks.cs`, `ShadowStack.cs`, `Abi.cs`; `GuiForms.Forms` hook entries | the `[UnmanagedCallersOnly]` thunks catch every managed exception, snapshot the shadow frames while they are still pushed, and either keep it for the managed caller (rethrown by `Abi.check`) or raise `CallbackFailure.unhandled` under an event loop, with `fail_fast` as the default policy; library failures become `GuiFormsException(status, message)` | the native side's exception type, logical stack at the throw and trace on `GuiFormsException` (S4, now decided: section 8) |
| **Fail-fast boundary** | `src/core/failure/fail_fast.hpp` (owner, 2026-11-11), enforced by `tools/check_native_boundaries.py` with a shrinking baseline; `call_failing_fast` named in 26 files under `src/` besides its own | every native callback entry (window procedures, COM and UI Automation methods, GObject and AT-SPI tables, AppKit selectors, timers) goes through `call_failing_fast`, which writes the site, the message and a stack (`RtlCaptureStackBackTrace`, `fail_fast.cpp:59`; `backtrace`, `:77`; `dladdr` since cp29) to stderr and aborts | the stack is taken in the `catch`, after unwinding, so it shows the boundary, not the throw; no type name; no logical stack |
| **C++ public API** | `gui_forms_application` (shared), which the C ABI library links | since cp29 it exports only declarations marked `GUI_FORMS_API` (generated export lists, `cmake/exports/`; dllexport on Windows), but the surface, `std::` types and exceptions included, still crosses it in both directions: GUI.Forms' `std::invalid_argument` reaches C++ clients, and a client handler's exception unwinds through GUI.Forms' dispatch frames. `gui_forms_threading`'s CMake records the same for the thread pool (a worker's failure rethrown by `join`; `std::logic_error`) | any record; behaviour today is native C++ propagation |
| **Other surfaces** | the experimental drawing C API (`gui_drawing_c_api`, `drawing_c_api.cpp`, 7 catches), the Win32 compatibility shim DLL (33 `extern "C"` entries at cp28), `gui_forms_threading` (the C thread pool), worker and audio threads | partial catches, each its own way | one gate and one record |

### 2.1 What moved since cp28

- **The class tables** (ABI 1.3) are a new boundary in both directions, and
  the first where an exception is deliberately carried across a client frame
  as a value and rethrown on GUI.Forms' side (boundary B8, section 3.3).
- **Counts:** `catch (...)` under `src/abi/` 263 to 276; the
  `fail_with_current_exception` definition moved from `abi_registry.cpp:996`
  to `:1040`, the bindings from `:58-120` to `:60-115`, and the header's
  callback rule from `gf_abi.h:1754` to `:1768`.
- **Exports:** the C++ API library no longer exports every symbol. This
  narrows what B5 can be entered through but does not change how exceptions
  cross it.
- **Unchanged:** the 512-byte message, 64 shadow frames, the C# thunk
  policy, the fail-fast design (plus `dladdr` symbol lookup on POSIX).

## 3. Does shadowing need unwinding?

Three different things can be meant, and they have different answers.

1. **Unwinding across the boundary** (a native unwind passing from one side
   into the other): **never**. The guardrail forbids it in both directions,
   and nothing in the design needs it.
2. **Unwinding inside our side, up to the gate**: **yes, where the boundary
   recovers.** The C ABI promises a `gf_status` from every function; to
   return one, destructors between the throw and the slot must run (locks,
   the UI-thread binding, shadow frames). That is ordinary C++ unwinding,
   ending at the gate.
3. **Capturing the throw site**: **must happen before unwinding.** By the
   time a `catch` runs, the frames between the throw and the catch are gone,
   which is why today's fail-fast stack shows the boundary. The Itanium ABI
   (macOS, Linux; MinGW's C++ layer too) throws in two phases: a search
   phase that walks the stack without unwinding, then a cleanup phase that
   unwinds (Itanium C++ ABI, Exception Handling, section 1.2, unconfirmed at
   a pinned revision). libc++abi's `__cxa_throw` enters
   `_Unwind_RaiseException` and, if no handler is found, terminates without
   unwinding (`libcxxabi/src/cxa_exception.cpp`, LLVM `llvmorg-22.1.8`,
   lines 284-304 and `failed_throw` at 143-153, read through a web view; to
   reconfirm at the toolchain pin). On MinGW with LLVM's libunwind, the throw
   is a Windows exception `STATUS_GCC_THROW` (`0x20474343`) raised for the
   search phase, with unwinding only later through `RtlUnwindEx`
   (`libunwind/src/Unwind-seh.cpp`, same tag, lines 44 and 401-403; 176-214).

So the real question is how much of the throw site to capture, and whether
to hook the C++ runtime to get it.

### 3.1 The mechanism that needs no hook

Every shadow frame is opened by a wrapper that owns its scope object:
`in_shadow_frame(operation, first, second, target, arguments...)`, and each
gate for its own operation. The wrapper opens the frame, calls the named
target (no lambda), marks the frame closed, and returns. The scope's
destructor runs on every way out; one that finds its frame unclosed is
running in an unwind. The **innermost** unclosed frame an unwind leaves
therefore sees the whole logical stack as it was at the throw, its own frame
still on it, and copies it into a new shadow record of its thread (fixed
size, no allocation, a few hundred stores once per exception) together with
a native trace: the frames from that scope outward are still intact. It
marks the record as the thread's pending capture, so the outer frames of the
same unwind only pop. The gate's `catch` then adds what only a handler can
know: the exception's type (`__cxa_current_exception_type()`,
`cxa_exception.cpp:602-613`, same caveat) and its message, and attaches the
pending capture to the error record it files.

No query of the C++ runtime is made. A first draft compared
`std::uncaught_exceptions()` ([except.uncaught], C++17) at construction and
destruction; the GUI.Forms coordinator ruled it out on 2026-11-13: with a
static C++ runtime per module it counts only the calling module's throws,
and GUI.Forms' Windows tests showed a frame opened in a library unseen by an
exception thrown in the executable. The closed mark is a member of the
scope object on the opener's stack, written by the wrapper that opened it,
so it is right whichever module threw.

A pending capture stops being current when normal execution resumes, seen
as the next frame opened (a push counter moves) or the next frame closed
(the capture is cleared). An exception an ordinary handler consumed
therefore lends nothing to the next one; an exception thrown from a handler
before either happens (a translation) keeps the capture of the one it
translates, which is the throw site that matters. When no frame saw the
unwind (a throw directly under a gate, or caught by a handler that parks
it), the capture is taken at the handler and says so (capture point
"gate").

This is standard C++, works the same on every host, imposes nothing on
foreign code, and costs one store per normal frame exit. What it cannot
trace are the native frames between the throw and the innermost shadow
frame (inside one library call, the core's own frames).

### 3.2 Options (decision S1)

1. **Gate catch plus capture at the innermost shadow scope (3.1), no
   runtime hook. Recommended.** Every boundary gets one gate; unwinding runs
   only inside our side and ends at the gate; the record carries the type,
   the message, the operation, the logical stack at the throw and a native
   trace from the innermost scope outward. Portable, the same code in
   release (without the trace), and nothing in it hooks the C++ runtime.
   Gap: native frames below the innermost scope.
2. **Option 1 plus a throw-site observer in development builds,** per
   platform, inside STXlib's interface modules: on Windows a vectored
   exception handler that only observes `STATUS_GCC_THROW` during the search
   phase (vectored handlers run before frame-based ones: Microsoft's
   documentation of `AddVectoredExceptionHandler`, unconfirmed at a pinned
   revision); on ELF targets `--wrap=__cxa_throw` applied to our own modules
   only; on macOS no way was found that avoids interposition (ld64's lack of
   `--wrap` is unconfirmed), so macOS stays at option 1. Full throw-site
   traces where available, at the cost of per-platform code that is dead in
   release and dead again after the no-exception move. The vectored handler
   runs for every throw in the process, foreign code included, which brushes
   against the guardrail against imposing on foreign code.
3. **No unwinding at all: fail fast at every boundary.** Extend
   `call_failing_fast` to the C ABI and the callbacks, and take the trace in
   a terminate handler while the stack is intact. Whether it is intact is
   implementation-defined ([except.terminate]/2), and the C ABI's
   `gf_status` contract, the class tables' parked failures and the C#
   bindings' recoverable failures would break. Not "seamless".
4. **Gate catch only, the record built in the catch.** Adds the type name
   and keeps today's stacks (boundary, not throw). Cheapest; loses the
   innermost logical frame and every throw-site context.

**Recommendation: 1 now; 2 later only if the owner wants native throw-site
traces for foreign throws** (libc++ internals, third-party code), as a
development-build stage of its own.

### 3.3 A parked exception keeps its record (the class tables)

`run_class_base` catches an exception thrown under `base`, files it as the
base call's status, and parks it in the entry's `HookFrame`;
`enter_class_frame` rethrows it after the client's entry returns, so it
continues up GUI.Forms' raiser and dispatch frames to the outer gate. Under
3.1 that is two unwinds: the first captures the throw site correctly and
ends at `:264`; the rethrow at `:235` starts a second, and its innermost
scope would capture the rethrow site, losing the original.

The design therefore parks the record with the exception: where GUI.Forms
parks an `exception_ptr`, the gate's helper also copies the pending shadow
record into the frame (fixed size, beside `failure`), and the rethrow
re-installs it as taken for the new unwind, so outer scopes keep the
original throw site and only append the rethrow's operation. The same
helper serves any later place that carries an exception as a value
(`std::exception_ptr` in the C++ API's dispatcher, background worker and
application headers, B5 and B6). It needs no identity for the exception
object, which matters because whether `std::rethrow_exception` rethrows the
same object is implementation-defined.

**An observation for the GUI.Forms coordinator** (by reading, not tested):
`enter_class_frame` pushes `top_frame = &frame` before the entry call
(`:223`) and restores it after (`:226`) with no scope guard, and the
function is not `noexcept`. A C++ client entry that throws (breaking the C
rule the comment relies on) would unwind out with `top_frame` still pointing
at the dead frame, which the next `find_hook_frame` (`:135-136`) reads. The
B8 gate (section 5) closes this; a scope guard alone would too.

### 3.4 Several modules, one state

When STXlib is linked into several shared libraries, each has its own copy
of STXlib's code and, with a static C++ runtime, its own runtime: on Windows
always, and on ELF and Mach-O once modules hide their symbols (GUI.Forms'
export lists). No `thread_local`, static, destructor or function body is
assumed to be shared across modules. All per-thread and per-process state
(the shadow stack, the pending capture, the shadow records, the ring of
recent records, the record and shadow sequence counters, the open
trampoline invocations and the fail-fast reporter) lives in one module, the
`stxlib_state` shared library, and nowhere else.

A frame opened in module A reaches that state like this: the scope object
is inline and lives on A's stack; its constructor and destructor call
`shadow_frame_enter` and `shadow_frame_leave` in A's copy of STXlib; those
call `stxlib::state::thread_state(layout_version)`, the one exported
accessor (`__declspec(dllexport)` on Windows, default visibility elsewhere),
which returns the calling thread's state in `stxlib_state`. A gate in
module B reads the same state through B's copy and the same accessor. The
caller passes its `layout_version`; a module built from a different layout
gets null and fails its requirement at its first access instead of reading
misplaced fields. Every module is built from one STXlib pin (decision M3),
so the check guards against a mistake, not a supported mix.

The state is plain data, constant-initialised and trivially destructible, so
`stxlib_state` needs no thread-exit handling and calls nothing; it links on
its own. A consumer that is a single module may build it static
(`STXLIB_STATE_SHARED=OFF`).

The A1 two-module test (`tests/two_module_tests.cpp`) links a shared library
and an executable, each with its own hidden copy of the boundary. An
exception thrown in the executable unwinds a frame opened in the library:
the record the executable's gate files has the frames [executable gate,
library frame], captured at the throw site. A gate in the library catches an
exception thrown under an executable frame, and both copies read one shadow
depth and one record sequence.

## 4. The shadow record

One record format everywhere: the survey's D14 recommendation (open; used
provisionally). For a shadowed exception it holds:

| Field | Content | Builds |
|---|---|---|
| kind and our code | the closed set (invalid argument, wrong thread, disposed, limit, out of memory, internal...); GUI.Forms maps it to `gf_status` as `fail_with_current_exception` does today | all |
| operation | table and slot for the C ABI; the site name (`windows.window_procedure`) for native entries; for a parked and rethrown exception, both the base slot and the rethrowing entry | all |
| message | `what()`, cut at a whole UTF-8 sequence to a fixed capacity | all |
| exception type | the demangled type name, cut to capacity; "foreign" when the exception is not a C++ exception of this runtime | development |
| logical stack | the shadow frames at the throw (3.1), the same 112-byte records `GF_TABLE_DIAGNOSTICS` already defines | development |
| native trace | up to a fixed number of return addresses, each as module and offset (as `fail_fast.cpp` prints on Windows today); symbolized after the fact, never in-process | development |
| sequence | a per-thread counter, so the parent developer can tell records apart | all |

Each thread owns its record (fixed size, never allocating, as
`FailureRecord` is today). Development builds also keep a small ring of the
last records per thread, so a failure that was handled (an exception a gate
turned into a status the caller ignored) stays visible.

## 5. The boundaries

| # | Boundary | Direction | Gate | Development-build behaviour | Release behaviour |
|---|---|---|---|---|---|
| B1 | C ABI slots (`gf_abi`, the class tables' `create` and `base_raiser`, `run_class_base`, and the drawing `gd_` API) | client into GUI.Forms | one gate template replacing the hand-written `try`/`catch` (a named target with its arguments, as `call_failing_fast` takes them; no lambdas) | full record; status returned as today | record without type and trace; status as today |
| B2 | callbacks to native clients (`gf_callback.invoke`) | GUI.Forms into client | a gate at the invoke site, inside the `event_callback` frame | decision S2 | today's `noexcept` |
| B3 | the C# bindings | both | the thunks (exist, including the hook entries) and `Abi.check` | `GuiFormsException` carries the native record read through the diagnostics slot (S4 decided: option 1); `CallbackFailure` unchanged | unchanged |
| B4 | native entries from the OS (window procedures, COM, UI Automation, AT-SPI, AppKit, timers) | OS into GUI.Forms | `call_failing_fast` (exists) | fail fast as decided on 2026-11-11, but the report is the full record: type, logical stack at the throw, trace | fail fast, report without trace |
| B5 | C++ public API (`gui_forms_application`, its `GUI_FORMS_API` exports) | both | none added before 1.0 | observe only: the scope capture records a shadow when a client handler's exception passes through GUI.Forms' dispatch frames, or a GUI.Forms exception leaves an exported function; propagation unchanged (decision S3) | unchanged |
| B6 | thread entries (workers, the thread pool, audio) | runtime into GUI.Forms | the entry's gate | full record, then the entry's existing policy | the entry's existing policy |
| B7 | STXlib's own interface modules | STXlib into the host's C++ library | a gate around each host call that may throw (`std::thread`'s constructor, `std::filesystem`, allocation) | full record, returned as a failure result | STXlib release builds use no exceptions from the start, so they call the non-throwing forms (error-code overloads, platform threads, non-throwing allocation) |
| B8 | class-table entries (`gf_hook_entry`, ABI 1.3) | GUI.Forms into client, re-entering through `base` | a gate at the entry call in `enter_class_frame`, which also restores `top_frame`; the parked failure keeps its record (3.3) | an exception thrown out of the entry itself: as B2 (decision S2); an exception under `base`: parked with its record, rethrown with it, filed by the outer gate | today's behaviour, with `top_frame` restored |

B2, B6 and the entry call of B8 are the gaps today; B1, B3 and B4 exist and
gain content; B5 is where the post-1.0 move will be felt.

A foreign exception (an MSVC C++ exception from a client built with MSVC, an
Objective-C exception, an exception from another C++ runtime) may reach a
gate. Whether `catch (...)` under libc++abi catches it, and whether a
MinGW frame's personality sees an MSVC exception at all, is unconfirmed; the
gate records "foreign" when it can catch, and the A1 tests include a planted
foreign throw per platform.

## 6. Not in the way of the post-1.0 no-exception move

The check the track asks for:

- **The gate is the only `catch`.** Its signature already returns a result
  (status plus record). Compiled without exceptions (`__cpp_exceptions`
  undefined), the gate is a direct call that passes the target's result
  through; slots do not change shape, and the 276 hand-written catches are
  gone either way.
- **The record is the release error record.** Shadowing fills optional
  fields of the same D14 record that results carry after the move; no second
  format to retire.
- **The frames work without exceptions.** The closed-frame marker needs
  nothing from the C++ runtime: compiled without exceptions, every frame is
  closed by its wrapper before it is left, so no capture is ever taken and
  the scope stays the logical stack's only writer. The capture code is
  never reached rather than removed, and the record keeps its frames field
  for results that want the logical stack at a failure.
- **Parking becomes plain.** Without exceptions, `run_class_base` returns its
  status and there is nothing to park or rethrow; the record helper of 3.3
  reduces to carrying the record with the status.
- **Nothing hooks the runtime (option 1).** Dropping exceptions removes
  code and adds none. Option 2's observers would become dead code, one
  reason to keep them optional.
- **The C ABI contract does not change.** Every function already returns a
  `gf_status`; C and C# clients see the same behaviour before and after.
- **Two things the move itself must settle,** outside this note: the C++
  public API's failure surface (B5: today exceptions; after the move,
  results), and allocation failure, since libc++ without exceptions aborts
  where `operator new` would throw (survey D8 table; D8's option a gives the
  named failure instead).

## 7. Staging before 1.0

| Step | Where | What |
|---|---|---|
| 1 | STXlib (sb1, A1 code) | the record, the gate, the frame scope with the closed-frame capture, the park-and-restore helper (3.3), trace capture per host family, the `stxlib_state` owner (3.4), tests with a planted throw per boundary kind (including a throw under a class-table `base` and a rethrow) and per platform, and the two-module test |
| 2 | GUI.Forms, through its coordinator (A2) | the C ABI slots move to the gate (mechanical, 276 sites; `fail_with_current_exception`'s mapping stays as GUI.Forms policy); `ShadowFrameScope` gains the capture or becomes STXlib's; `call_failing_fast` prints the record; the callback gate (B2) and the class-entry gate (B8) |
| 3 | GUI.Forms C ABI 1.x (S4 decided: option 1) | an additive diagnostics slot that copies out the calling thread's last record (type, frames, trace), landing as an ordinary additive ABI change in a checkpoint, and `Abi.check` attaching it to `GuiFormsException` |
| 4 | builds | `STXLIB_SHADOW` = `AUTO` (on in Debug and sanitizer builds), as stx_auxlib's allocation tags are |

## 8. Decisions

| # | Question | Options | Recommendation | Whose | State |
|---|---|---|---|---|---|
| S1 | How the throw site is captured (does shadowing unwind) | 1 gate plus innermost-scope capture, no hook; 2 as 1 plus per-platform throw observers; 3 fail fast everywhere; 4 gate catch only | **1**, with 2 later if wanted | the owner | **decided: 1**, as long as the unwind has reasonable visibility |
| S2 | A native client's callback or class-table entry throws into GUI.Forms | 1 the gate catches at the invoke site, records, and fails fast through the fail-fast report; 2 catches, records, and carries on as a callback failure (as the C# bindings' `continue_running`); 3 as today (`std::terminate` for callbacks, an unguarded unwind for class entries; no record) | **1**: a C client cannot throw, so only a C++ client breaking the header's rule reaches it, and it is a defect to show, not recover | the owner, then the GUI.Forms coordinator | **decided: 1** (record, fail fast) |
| S3 | The C++ public API before 1.0 | 1 observe only; 2 catch and convert at exported entries | **1**: 2 changes GUI.Forms' behaviour, which the owner kept out of the pre-1.0 scope | the owner | **decided: 1** |
| S4 | How the parent developer reads the full record | 1 an additive C ABI diagnostics slot, surfaced on `GuiFormsException`; 2 stderr and the fail-fast report only | 1 | the GUI.Forms coordinator | **decided: 1** (an additive slot on `GuiFormsException`'s path, landing as an ordinary additive ABI change in a checkpoint) |
| S5 | Trace in release builds | 1 none (type and frames development-only); 2 always | **1**: release builds keep today's cost | the owner | **decided: 1** |

The decided entries are as reported by the STXlib coordinator on
2026-11-13. The closed-frame detection (3.1) and the single state owner
(3.4) are the GUI.Forms coordinator's instructions of the same day.
