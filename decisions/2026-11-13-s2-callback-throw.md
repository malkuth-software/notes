# Owner decision, 2026-11-13: S2, a client callback that throws

The owner answered survey item S2 (`planning/stages/A1-shadowing.md`) in the
GUI.Forms coordinator's session ("Malkuth GUI forms status review") on
2026-11-13. That coordinator relayed it to the STXlib coordinator the same
day, quoting the owner:

> Record, fail fast

Applied: S2 option 1. When a C++ client's callback throws into GUI.Forms, a
gate at the invoke site catches it, writes the shadow record and fails fast
through the fail-fast report. Today the exception reaches `std::terminate`
with no record. It is recorded here from the relay, so it is open to the
owner's correction.

The GUI.Forms coordinator's own calls, recorded for reference (theirs, not
the owner's): M3 option 1 (GUI.Forms gets STXlib through the stx package,
one pin `stx.lock`); S4 option 1 (an additive C ABI diagnostics slot,
surfaced on `GuiFormsException`, landed as an ordinary additive ABI change
in a checkpoint).

## Boundary behaviour is STXlib's (later the same day)

After the coordinator reported its advice to the GUI.Forms integrator on
cross-module shadow frames on Windows (a closed-frame marker set by the
gate's call wrapper, with the shadow state in one owning module, in place
of `std::uncaught_exceptions()`):

> its ultimately our ownership because in the end we control that boundary
> behavior anyway. we are the armor around gui.forms. good.

Applied: the behaviour at GUI.Forms' boundaries (gates, shadow frames,
unwind detection, the shadow record) is owned by STXlib. GUI.Forms' interim
versions follow STXlib's design and are replaced by STXlib's gate at the
swap-in.

## S5 and release-build frames (later the same day, coordinator)

GUI.Forms' contract for the A2 swap-in (item 2.3) asks that shadow frames be
recorded in release builds too, with only the native trace and the
exception type development-only. S5 = 1 was put as "none (type and frames
development-only)" with the reason "release builds keep today's cost".
GUI.Forms already records its shadow frames in release today, so dropping
them would add a regression, not keep today's cost. Applied by the
coordinator: frames are recorded in release; the trace and the exception
type stay development-only. Open to the owner's correction.
