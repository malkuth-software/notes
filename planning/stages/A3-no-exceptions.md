# A3: GUI.Forms release builds without exceptions (staging note)

Written by sb1, 2026-11-13. It is written now and used after GUI.Forms 1.0.
Nothing here is asked of GUI.Forms before 1.0: S3 = 1 means the C++ API is
only observed until then. Owner decision D7 sets the goal: release code
without exceptions for everything ours, which for GUI.Forms comes after
1.0 (`DECISION_SURVEY.md`, status block). This note is for the GUI.Forms
coordinator when that time comes. Until then it is the plan the STXlib side
is built against.

**Sources.**
- STXlib at main `cda6fb1`, plus the branch `claude/interfaces-a3-prep`
  (sb1, written, not built). That branch is called "prep" below.
- GUI.Forms at its integration head `9d79318c9` (cp32 fold C), read through
  git only.

Counts are lexical (`git grep` over `src/` and `include/`, comments
included), so they size the work and do not prove completeness.

---

## 1. What STXlib already supplies

### 1.1 The gate's result path

`call_gate` and `call_gate_classified` (`include/stxlib/gate.hpp`) call a
target that returns `Status` or `Result<Value>` and return its result:
- with exceptions, an exception that leaves the target becomes the same
  type's failure, with an `ErrorRecord` for the operation;
- without exceptions (`__cpp_exceptions` undefined), the gate is a direct
  call with the same signature and the same shadow frame.

A slot written over a gate therefore needs no change when its translation
unit drops exceptions. `tests/gate_no_exceptions_tests.cpp`, compiled with
`-fno-exceptions`, holds every gate form to that.

### 1.2 The error record and results

`ErrorRecord` (`include/stxlib/error.hpp`; D14 a, provisional) is a
fixed-size value. It holds:
- our closed kinds, and an optional code whose meaning the operation
  defines;
- the foreign code as a separate datum;
- the static operation name;
- a 200-byte message;
- the sequence number and the shadow reference.

`Status` and `Result<Value>` (`include/stxlib/result.hpp`) carry it. A
consumer's classifier already maps its own exception types to a kind and a
code (`ExceptionClass`). GUI.Forms uses this for `WrongThreadError` and
`DisposedError` (`src/abi/stable/registry/abi_registry.cpp:1014-1016`).
Those codes become the result codes once the exceptions are gone.

### 1.3 Failing fast, and the callback gates

- `fail_fast(record)` writes one report and ends the process
  (`include/stxlib/fail_fast.hpp`). A consumer's reporter replaces the
  report under a stated contract.
- `invoke_callback`, `invoke_callback_classified` and
  `invoke_callback_target` call client code that must not throw. With
  exceptions, an exception is recorded and the process fails fast (S2 = 1).
  Without exceptions, they are direct calls.

GUI.Forms' `call_failing_fast` (`src/core/failure/fail_fast.hpp:52-71`; 320
lines in `src/`) is GUI.Forms' wrapper. After the A2 swap it rests on
these gates and on GUI.Forms' reporter. Without exceptions it becomes a
direct call too.

### 1.4 STXlib itself has no exceptions

Every STXlib library target is compiled with `-fno-exceptions` in every
build (`CMakeLists.txt`, `stxlib_state`, `stxlib_boundary`,
`stxlib_algorithms`). There is one exception, the recorder
(`src/core/exception_shadow.cpp`). It is compiled with exceptions because
the gates are templates instantiated in consumers that have them, and their
handlers call it.

### 1.5 New in prep (this work order; needs no open decision)

- **`call_as_result`** and **`call_as_result_classified`** (`gate.hpp`) are
  gates for a target that returns a plain value or nothing. They return
  `Result<Value>` (or `Status` for `void`):
  - with exceptions, a thrown exception becomes the failure;
  - without, the value is wrapped as a success.

  They let GUI.Forms offer result-returning API forms (stage G4) before its
  internals stop throwing.
- **`take_or_fail_fast(result)`** and **`check_or_fail_fast(status)`**
  (`fail_fast.hpp`) are for a site that states it cannot handle a failure.
  The record goes to `fail_fast`, and on success the value is handed on.
  This is how such a site is written without exceptions (D8 a: "fail-fast
  only where a site states it cannot handle it"; also any D8 answer).
- **`STXLIB_EXCEPTIONS`** is a CMake option, default `ON`:
  - `ON` is today's build, with the recorder.
  - `OFF` builds STXlib for a process with no exceptions anywhere (the
    appliance's supervisor and PID 1, or an application built without
    them):
    - every target, tests included, gets `-fno-exceptions`;
    - the recorder is reduced to the recent-failure accessors;
    - the C++ runtime's exception-type query is compiled out;
    - `gate.hpp` refuses, with `#error`, to compile in a translation unit
      that has exceptions, since nothing would record them.
- **The configure-time check**, `stxlib_check_exception_flags`. Every
  STXlib library target must carry `-fno-exceptions`, and the only source
  with `-fexceptions` must be the recorder, in an `ON` build only. In an
  `OFF` build every target must carry `-fno-exceptions`, except one
  deliberate probe.
- **The object check** (`tools/check_no_exceptions.py`, the ctest
  `stxlib_no_exception_symbols`). It lists the symbols of every object in
  the library targets with the toolchain's `nm` and fails on any reference
  to the exception runtime:
  - throw, rethrow, catch;
  - the personality routines;
  - `_Unwind_Resume`;
  - the MSVC handler names.

  The `ON` build allows two objects, the recorder and the exception-type
  query. A probe object compiled with exceptions must show those symbols,
  so the check cannot pass by failing to see them.
- **A CI step**: "No exceptions (Release)" in the glibc job. It configures
  `STXLIB_EXCEPTIONS=OFF` in Release, builds everything and runs ctest.

---

## 2. Two process shapes

**Shape A: GUI.Forms without exceptions, application unknown.**
- GUI.Forms' own translation units are compiled `-fno-exceptions`.
- The application linking GUI.Forms may still use exceptions.
- STXlib is built `ON`.

An exception from client code must never unwind through a GUI.Forms frame.
Code compiled without exceptions has no cleanups. Clang marks it as not
unwinding *(confirm at 22.1.8)*, so unwinding through it is undefined, not
merely leaky. Every call into client code therefore needs its handler on
the client's side: a template in a GUI.Forms public header, instantiated
in the application's translation unit, that calls `stxlib::invoke_callback`.
- If the application has exceptions, the handler records and fails fast,
  as today.
- If it has none, the template is a direct call.

Callbacks through the C ABI are C function pointers and cannot throw
across it by contract.

**Shape B: no exceptions anywhere.** This is the supervisor, PID 1, and any
application built without exceptions. STXlib is built `OFF`. No object in
the process refers to the exception runtime, and `tools/check_no_exceptions.py`
can check the whole link.

---

## 3. What GUI.Forms changes, in order

The size, at `9d79318c9`:
- 1,980 `throw` in 330 files under `src/`, and 69 in 41 files under
  `include/`;
- 673 `try` and 753 `catch` under `src/`.

The thrown types, by count:

| Type | Count |
|---|---|
| `std::invalid_argument` | 1,153 |
| `std::logic_error` | 277 |
| `std::out_of_range` | 215 |
| `std::length_error` | 86 |
| `std::runtime_error` | 69 |
| `std::bad_alloc` | 35 |
| `NativeFailure` | 29 |
| `MaskLimitFailure` | 13 |
| `std::overflow_error` | 9 |
| `PreparedTextPaintFailure` | 3 |
| `DisposedError` | 3 |
| `WrongThreadError` | 1 |

**G0. Before A3 starts (at 1.0).** The A2 swap is folded:
- the C ABI slots run over `call_gate_classified`;
- `call_failing_fast` runs over `invoke_callback` and GUI.Forms' reporter;
- the frames are STXlib's.

STXlib's `OFF` build is green in CI.

**G1. Classify every throw site** into one of five classes, by a GUI.Forms
tool in the style of `tools/check_native_boundaries.py`:
1. *Invalid input at an API edge* (`invalid_argument`, `out_of_range`,
   `length_error`, `overflow_error`): becomes a result with the matching
   kind.
2. *A broken invariant* (most `logic_error`): becomes a requirement that
   fails fast. It was never meant to be caught.
3. *A foreign failure* (`runtime_error`, `NativeFailure`, the paint and mask
   failures): becomes a result from the interface call, with the foreign
   code.
4. *Allocation* (`bad_alloc`): handled in G5, under D8.
5. *Contract violations of the component model* (`WrongThreadError`,
   `DisposedError`): a policy for GUI.Forms. They can become result kinds
   with the classifier's codes, or fail fast. The C ABI already returns them
   as statuses.

**G2. Move every client-code handler to the client's side** (shape A).
Each place GUI.Forms calls application code is found:
- the `call_failing_fast` sites that call client callbacks, such as UI
  timers, motion listeners and host-event callbacks;
- event dispatch;
- `CallbackTarget` calls.

Each gets a client-side template that calls `stxlib::invoke_callback`. The
sites where foreign *native* code calls GUI.Forms need no client handler:
window procedures and COM or AppKit entries simply stop throwing in G3 and
G6. G2 must be complete before G6. Otherwise, after G6, a client exception
unwinds through code built without exceptions.

**G3. Internals return results, leaves first.**
- Each converted function returns `Status` or `Result`.
- Its callers propagate the failure explicitly.
- The C ABI slots call the converted internals directly; their gates stay
  and become direct calls in G6.
- While the C++ public API still throws, a GUI.Forms-owned adapter at the
  API edge rethrows a failure as the old exception type. It exists in
  exceptions builds only and is deleted in G4.

**G4. The C++ public API's failure surface.** This is GUI.Forms' decision
with the owner. The options as seen from here:
1. Every fallible public call returns `Status` or `Result`. This is an API
   change under GUI.Forms' versioning, possibly folded into 1.1's owned
   vocabulary (D15 a).
2. A result-returning form beside each throwing form. The throwing forms
   exist only in builds with exceptions and are retired later.
   `call_as_result` makes the result forms available at once, as wrappers
   over the throwing implementation, before G3 reaches them.
3. Results at the C ABI only; the C++ API keeps exceptions (D7's c, which
   the owner did not choose for release builds).

**G5. Allocation failure, under D8.**
- *If D8 = 1 (a, as coded):*
  - sites that can recover move to STXlib's owned allocation (`Buffer`, the
    named calls) or to `new (std::nothrow)` with an explicit check;
  - sites that cannot, chiefly every `std::` container, fail fast. Without
    exceptions, `operator new` cannot report failure to a `std::` container.
    GUI.Forms installs a new-handler at application start that calls
    `stxlib::fail_fast` with an `out_of_memory` record, so exhaustion ends
    the process with the report rather than an unwinding `bad_alloc`.
  - The 35 `throw std::bad_alloc` sites become results or fail-fast calls
    by the same rule.
- *If D8 = 2 (c):* only the new-handler and the fail-fast sites; no recovery
  paths.

Either way the new-handler is the application's choice, since it is
process-wide. STXlib does not install it (AGENTS.md: no global allocator
policy imposed on foreign code).

**G6. Flip the release build.**
- GUI.Forms' release targets get `-fno-exceptions`; STXlib stays `ON`
  (shape A).
- The libc++ calls that would throw end through libc++'s verbose abort.
  libc++ lets a program replace that function *(confirm at 22.1.8)*, and an
  application may route it to `stxlib::fail_fast`. That is an application
  choice, like the new-handler.
- Third-party code GUI.Forms links (Skia, HarfBuzz) is checked for its own
  exception setting *(confirm per dependency)*.

---

## 4. How each stage is tested

| Stage | Test |
|---|---|
| STXlib prep | `stxlib_gate_no_exceptions_tests` (every gate form without exceptions, including `call_as_result`, `take_or_fail_fast`, `check_or_fail_fast`); `stxlib_gate_tests` (the same forms with exceptions: a thrown exception becomes the failure); the death cases `take_or_fail_fast` and `check_or_fail_fast`; `stxlib_no_exception_symbols` in every CI job; the `OFF` Release step |
| G0 | GUI.Forms' slot conformance and death tests, unchanged, over the swapped gates |
| G1 | the classification tool: every `throw` under `src/` and `include/` is in exactly one class, and the census of class 2 sites is zero by the end of G3 |
| G2 | a GUI.Forms death test per client entry kind: a client functor that throws, compiled with exceptions, against a GUI.Forms built without them; the report names the frame (the S2 regexes in STXlib's `CMakeLists.txt` are the pattern); plus a tool that every client call goes through a client-side template |
| G3 | each converted function's existing tests, now on the failure value; the slot conformance tests unchanged (same `gf_status`, same message) |
| G4 | per public call: the result form returns the same kind and code that the throwing form's exception classified to (an equivalence test over the existing exception tests) |
| G5 | an allocation-failure test with a refusing allocator (STXlib's host backend under a limit, or a counted allocator that refuses the n-th request): recoverable sites return `out_of_memory`; container sites end with the fail-fast report |
| G6 | `tools/check_no_exceptions.py` over GUI.Forms' release objects with no allowance (shape A puts every handler in the application's objects); the full GUI.Forms suite in the release configuration; the G2 death tests again |

The object check is a proof of a narrow property, not a sample. If no object
in the set names an exception-runtime symbol, then no code in it throws,
catches or runs a cleanup during unwinding. This rests on the symbol list
being complete for the toolchains in use: the Itanium ABI on macOS, Linux
and LLVM MinGW. The probe object shows that the scan sees those symbols on
each host it runs on.

---

## 5. Open, and whose

- **D8** (owner): decides G5's shape (SURVEY-round-5, D8).
- **G4's API shape** (GUI.Forms' coordinator, with the owner): options 1-3
  above.
- **The policy for G1 class 5** (GUI.Forms' coordinator).
- **Whether STXlib should also offer an out-of-line client-call helper.**
  That would be a type-erased call in the recorder's translation unit, for
  callbacks GUI.Forms cannot route through a public template. Not written:
  G2's templates cover the cases seen so far. Raise it if G2's survey finds
  one they do not.
