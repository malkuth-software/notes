# Every foreign call is a possible early exit (2026-11-15)

## The owner's direction

"for our integrity related direction: we must treat every call to code we
don't control as a possible early exit. Either finish the work that may
panic before breaking an invariant, or make the broken state safe to unwind
through. Allocators must not unwind."

## How the coordinator applies it (technical reading, not the owner's words)

- **Code we don't control** is anything outside STXlib's own sources: the
  host C and C++ libraries, OS and kernel interfaces, ICU, vendored code
  (mimalloc, stx_btree's origin aside since STXlib is now its source), and
  every callback into a consumer (GUI.Forms, programs) through the gates.
- **Early exit** covers a C++ exception, a longjmp, a forced unwind (glibc's
  pthread cancellation and pthread_exit unwind the stack), and a callback
  that never returns. Fail-fast and process exit end the process; they break
  no invariant anyone can observe afterwards, except durable state on disk,
  which D13's durability levels already govern.
- **At each foreign call site,** one of two holds and is stated:
  1. the invariants are whole before the call (the call comes before the
     mutation, or after it is complete), or
  2. the partial state is safe to unwind through (a guard restores or
     completes it, and the state's destructor-time view is consistent).
- **Allocators must not unwind:** STXlib's allocation path (stxlib_state,
  both backends) never throws, longjmps or calls code that can; exhaustion
  is the named `out_of_memory` result (D8 = a). No new-handler is called on
  STXlib's path. mimalloc is checked for any unwinding path STXlib reaches.

## What follows

- AGENTS.md gains the rule; sb3 audits every foreign call site in STXlib
  against it (`audits/E-early-exit.md`), with fixes on its branch.
- smi checks mimalloc v3.6.1 and STXlib's allocator wrapper for any path that
  can unwind.
- The seats writing code apply it to what they write now.
