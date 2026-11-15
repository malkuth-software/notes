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
