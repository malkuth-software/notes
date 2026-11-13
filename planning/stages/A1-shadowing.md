# A1: exception shadowing in development builds

Design note of 2026-11-13 by seat sb1 (boundary), written before any code,
as the track asks. It answers the question the owner left open (does
shadowing need unwinding?) with numbered options and a recommendation, and
checks that the design does not stand in the way of the post-1.0 move of
GUI.Forms release builds to no exceptions. Recommendations are this note's;
nothing is decided until the owner, or the GUI.Forms coordinator for what is
theirs, answers.

GUI.Forms facts are read at `b1313f3896f407cba7dd31e867901fc6d9301aa0`
(origin/main as fetched, 2026-11-11), through git only. The commit first
named for this work, `2fe87fd9b` (2026-10-29), has none of the machinery
below: no `gf_abi.h`, no shadow frames, no fail-fast boundary, no C#
bindings, 30 `catch` sites in `src/abi/` against 263 now. A design read
from it would have been wrong; see the A0 migration note, section 2.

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

## 2. What GUI.Forms already has (b1313f389)

Most of the edge already exists; shadowing completes it rather than adding a
new mechanism.

| Piece | Where | What it does | What it lacks for shadowing |
|---|---|---|---|
| **C ABI slot catch** | every slot in `src/abi/stable/` (263 `catch (...)`), `fail_with_current_exception` in `registry/abi_registry.cpp:996` | maps the exception to a `gf_status` by type (`bad_alloc`, `WrongThreadError`, `DisposedError`, `invalid_argument`, `out_of_range`, `length_error`, `logic_error`, `exception`, unknown) and keeps a 512-byte message in a thread-local, fixed-size `FailureRecord` (`failure/abi_failure.hpp`), read through `runtime.error_detail` | the exception's type name; the logical stack at the throw (the slot's `ShadowFrameScope` is constructed inside the `try`, so its frame is already popped when the `catch` runs); any native trace |
| **Shadow frames** | `include/gui_forms/diagnostics/shadow_frames/shadow_frames.hpp`, `GF_TABLE_DIAGNOSTICS` | a per-thread fixed stack of 64 logical frames (library call, input dispatch, event callback, layout pass, paint pass, posted callback), pushed and popped only by `ShadowFrameScope`, never allocating, readable through the C ABI | a link to failures: nothing snapshots it when an exception passes |
| **Callbacks to native clients** | `CallbackBinding::invoke` and `SubscriptionBinding::emit`, `registry/abi_registry.cpp:58-120` | call `gf_callback.invoke` inside an `event_callback` frame; the functions are `noexcept`; `gf_abi.h:1754` puts "a callback never unwinds into the library" on the binding | a C++ client whose callback throws reaches a `noexcept` frame and the process ends in `std::terminate` with no record |
| **C# bindings** | `bindings/csharp/GuiForms.Interop/Callbacks.cs`, `ShadowStack.cs`, `Abi.cs` | the `[UnmanagedCallersOnly]` thunk catches every managed exception, snapshots the shadow frames while they are still pushed, and either keeps it for the managed caller (rethrown by `Abi.check`) or raises `CallbackFailure.unhandled` under an event loop, with `fail_fast` as the default policy; library failures become `GuiFormsException(status, message)` | the native side's exception type, logical stack at the throw and trace on `GuiFormsException` |
| **Fail-fast boundary** | `src/core/failure/fail_fast.hpp` (owner, 2026-11-11), enforced by `tools/check_native_boundaries.py` with a shrinking baseline | every native callback entry (window procedures, COM and UI Automation methods, GObject and AT-SPI tables, AppKit selectors, timers) goes through `call_failing_fast`, which writes the site, the message and a stack to stderr and aborts | the stack is taken in the `catch`, after unwinding, so it shows the boundary, not the throw; no type name; no logical stack |
| **C++ public API** | `gui_forms_application` (shared; macOS force-loads the archives, MinGW exports all symbols), which the C ABI library links | the C++ surface itself, `std::` types and exceptions included, crosses this shared-library boundary in both directions: GUI.Forms' `std::invalid_argument` reaches C++ clients, and a client handler's exception unwinds through GUI.Forms' dispatch frames | any record; behaviour today is native C++ propagation |
| **Other surfaces** | the experimental drawing C API (`gui_drawing_c_api`, `drawing_c_api.cpp`, 7 catches), the Win32 compatibility shim DLL (33 `extern "C"` entries), `gui_forms_threading` (the C thread pool), worker and audio threads | partial catches, each its own way | one gate and one record |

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

`ShadowFrameScope`'s destructor can tell whether it runs because of an
exception: `std::uncaught_exceptions()` ([except.uncaught], C++17) is higher
at destruction than it was at construction. The **innermost** scope
destroyed by an unwind therefore sees the whole logical stack exactly as it
was at the throw, before popping its own frame. It copies the stack into the
thread's pending shadow record (fixed size, no allocation, a few hundred
stores once per exception) and marks the record as taken for this
exception, so outer scopes do not overwrite it. In the same destructor it
can take a native trace: the frames from that scope outward are still
intact. The gate's `catch` then adds what only a handler can know: the
exception's type (`__cxa_current_exception_type()`,
`cxa_exception.cpp:602-613`, same caveat; `typeid` of the caught type
elsewhere) and its message.

This is standard C++, works the same on every host, imposes nothing on
foreign code, and costs one compare per scope exit when no exception is in
flight. What it cannot trace are the native frames between the throw and the
innermost shadow scope (inside one library call, the core's own frames).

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
   `gf_status` contract and the C# bindings' recoverable failures would
   break. Not "seamless".
4. **Gate catch only, the record built in the catch.** Adds the type name
   and keeps today's stacks (boundary, not throw). Cheapest; loses the
   innermost logical frame and every throw-site context.

**Recommendation: 1 now; 2 later only if the owner wants native throw-site
traces for foreign throws** (libc++ internals, third-party code), as a
development-build stage of its own.

## 4. The shadow record

One record format everywhere: the survey's D14 recommendation (open; used
provisionally). For a shadowed exception it holds:

| Field | Content | Builds |
|---|---|---|
| kind and our code | the closed set (invalid argument, wrong thread, disposed, limit, out of memory, internal...); GUI.Forms maps it to `gf_status` as `fail_with_current_exception` does today | all |
| operation | table and slot for the C ABI; the site name (`windows.window_procedure`) for native entries | all |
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
| B1 | C ABI slots (`gf_abi`, and the drawing `gd_` API) | client into GUI.Forms | one gate template replacing the hand-written `try`/`catch` (a named target with its arguments, as `call_failing_fast` takes them; no lambdas) | full record; status returned as today | record without type and trace; status as today |
| B2 | callbacks to native clients (`gf_callback.invoke`) | GUI.Forms into client | a gate at the invoke site, inside the `event_callback` frame | decision S2 | today's `noexcept` |
| B3 | the C# bindings | both | the thunk (exists) and `Abi.check` | `GuiFormsException` carries the native record read through a diagnostics slot (decision S4); `CallbackFailure` unchanged | unchanged |
| B4 | native entries from the OS (window procedures, COM, UI Automation, AT-SPI, AppKit, timers) | OS into GUI.Forms | `call_failing_fast` (exists) | fail fast as decided on 2026-11-11, but the report is the full record: type, logical stack at the throw, trace | fail fast, report without trace |
| B5 | C++ public API (`gui_forms_application`) | both | none added before 1.0 | observe only: the scope capture records a shadow when a client handler's exception passes through GUI.Forms' dispatch frames, or a GUI.Forms exception leaves an exported function; propagation unchanged (decision S3) | unchanged |
| B6 | thread entries (workers, the thread pool, audio) | runtime into GUI.Forms | the entry's gate | full record, then the entry's existing policy | the entry's existing policy |
| B7 | STXlib's own interface modules | STXlib into the host's C++ library | a gate around each host call that may throw (`std::thread`'s constructor, `std::filesystem`, allocation) | full record, returned as a failure result | STXlib release builds use no exceptions from the start, so they call the non-throwing forms (error-code overloads, platform threads, non-throwing allocation) |

B2 and B6 are the gaps today; B1, B3 and B4 exist and gain content; B5 is
where the post-1.0 move will be felt.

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
  through; slots do not change shape, and the 263 hand-written catches are
  gone either way.
- **The record is the release error record.** Shadowing fills optional
  fields of the same D14 record that results carry after the move; no second
  format to retire.
- **The scope capture compiles without exceptions.** `std::uncaught_exceptions()`
  returns zero there and the capture branch is dead; the scope stays as the
  logical stack's only writer.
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
| 1 | STXlib (sb1, A1 code) | the record, the gate, the frame scope with capture on unwind, trace capture per host family, tests with a planted throw per boundary kind and per platform |
| 2 | GUI.Forms, through its coordinator (A2) | the C ABI slots move to the gate (mechanical, 263 sites; `fail_with_current_exception`'s mapping stays as GUI.Forms policy); `ShadowFrameScope` gains the capture or becomes STXlib's; `call_failing_fast` prints the record; the callback gate (B2) |
| 3 | GUI.Forms C ABI 1.x, if S4 is option 1 | an additive diagnostics slot that copies out the calling thread's last record (type, frames, trace), and `Abi.check` attaching it to `GuiFormsException` |
| 4 | builds | `STXLIB_SHADOW` = `AUTO` (on in Debug and sanitizer builds), as stx_auxlib's allocation tags are |

## 8. Decisions asked

| # | Question | Options | Recommendation | Whose |
|---|---|---|---|---|
| S1 | How the throw site is captured (does shadowing unwind) | 1 gate plus innermost-scope capture, no hook; 2 as 1 plus per-platform throw observers; 3 fail fast everywhere; 4 gate catch only | **1**, with 2 later if wanted | the owner |
| S2 | A native client's callback throws into GUI.Forms | 1 the gate catches at the invoke site, records, and fails fast through the fail-fast report; 2 catches, records, and carries on as a callback failure (as the C# bindings' `continue_running`); 3 as today (`std::terminate`, no record) | **1**: a C client cannot throw, so only a C++ client breaking the header's rule reaches it, and it is a defect to show, not recover | the owner, then the GUI.Forms coordinator |
| S3 | The C++ public API before 1.0 | 1 observe only; 2 catch and convert at exported entries | **1**: 2 changes GUI.Forms' behaviour, which the owner kept out of the pre-1.0 scope | the owner |
| S4 | How the parent developer reads the full record | 1 an additive C ABI diagnostics slot, surfaced on `GuiFormsException`; 2 stderr and the fail-fast report only | **1** | the GUI.Forms coordinator |
| S5 | Trace in release builds | 1 none (type and frames development-only); 2 always | **1**: release builds keep today's cost | the owner |
