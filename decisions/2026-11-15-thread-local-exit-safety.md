# Thread-local and exit safety (2026-11-15)

Source: an owner decision for both projects, relayed by the GUI.Forms
coordinator ("Malkuth GUI forms status review"), with the owner's words
"this also of course applies to stxlib". Recorded here as relayed; the
coordinator told the owner the same turn.

## The decision, as relayed

1. **Publish first, destroy after.** A replaced value is moved out, the new
   one installed, and only then is the old one destroyed. If its destructor
   calls exit(), the thread-local already holds a whole value that exit
   destroys once.
2. **Every thread_local is trivially destructible** (a pointer, an index or a
   flag). Real per-thread state lives in explicitly owned storage
   (stxlib_state), released by our own thread-exit hook, so libc never
   destroys our state at exit and an exit() from anywhere cannot double-free
   it.
3. **The shared early-exit check** (template_harness, claude/early-exit-check)
   flags non-trivially-destructible thread_locals, destroy-before-publish
   around foreign calls, and exit/quick_exit calls in our code. Fail-fast
   keeps abort.

## What follows for STXlib

- AGENTS.md gains the three rules beside the early-exit rule
  (`2026-11-15-early-exit-integrity.md`); sb3's audit E covers them.
- stxlib_state's ThreadState (layout 9, a thread_local of plain data, 24 KiB
  release / 48 KiB development) moves to explicitly owned per-thread records:
  a trivially destructible thread_local pointer, the record allocated by
  stxlib_state on first access (allocation does not unwind; failure is
  named or fails fast), and released by STXlib's own thread-exit hook. A side
  effect: threads that never touch STXlib no longer carry its state as static
  TLS.
- That per-thread record API is the shared mechanism GUI.Forms will use; it
  goes to the GUI.Forms coordinator once it exists.

## Rule 1 reworded (owner, 2026-11-15, in the STXlib session)

The owner was unsure of "publish first, destroy after" and gave the goal:
mitigating double free, in a termination ("that's an attempt to talk about
saving or conserving something, when the reality is we are doing a
termination"). The coordinator proposed a rewording; the owner: "accepted
for reword on rule 1."

**Rule 1, as accepted:** termination frees nothing twice. An owner lets go
of a resource (clears the pointer, or marks the slot released) before
releasing it, and process termination (exit, fail-fast) releases none of our
state; the operating system reclaims it. Only a normal thread exit releases
that thread's records, once, through our hook. The shared check flags a free
or destroy while the owner still holds the resource.

## Vector's in-place moves (owner, same day)

Vector insert before the end and erase, for element types whose move
assignment can throw, rely on noexcept turning a throw into termination.
Answer: **accept termination** (recommended), documented; consistent with
rule 1 as reworded. No signature changes.

## First-touch allocation failure (owner, same day)

STXlib's per-thread state is a record created on a thread's first use
(`planning/stages/E-thread-records.md`, revision 2). If that allocation
fails, options were: degrade for the thread's life (recommended; 32 bytes
of static TLS per thread); a ~1 KiB static failure reserve in the anchor;
keep the whole ThreadState static. **Answer: the 1 KiB failure reserve.**
The anchor carries the sequence counter, one shadow record without a native
trace, and an 8-frame shadow stack, so failure reporting on such a thread
keeps its sequence and a short stack. Every thread pays about 1 KiB of static
TLS, foreign threads included.

Correction (same day): the reserve as implemented (sb3, 277f14f) is 2,056
bytes by field arithmetic on 64-bit hosts (static_assert bound 2,112), not
the ~1 KiB the coordinator quoted; each shadow frame record is 120 bytes.
Asked again with 4 frames (~1.1 KiB) or 8 frames (~2 KiB): **keep 8, ~2 KiB.**

## Parked failures (owner, same day)

From sb1's A2 patch list (M1): with 1 shadow record in release, a GUI.Forms
ParkedFailure loses its frames if another capture happens between the park
and the rethrow (reported as not_found, never wrong frames). Options: pin the
parked record (recommended; +7.5 KiB per thread record in release); the
caller owns the parked frames; accept and document. **Answer: the caller owns
the frames.** GUI.Forms copies the frames into its own parked object when it
parks; STXlib provides the copy-out and changes no layout for it.
