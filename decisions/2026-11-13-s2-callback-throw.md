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
