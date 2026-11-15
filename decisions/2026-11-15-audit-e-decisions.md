# Audit E (early exit) decisions (2026-11-15)

From sb3's hand-in (`claude/audit-a-fixes` b1a7941; `audits/E-early-exit.md`).
All three as recommended.

1. **Gates and forced unwind:** a gate that sees glibc's cancellation unwind
   (`abi::__forced_unwind`) fails fast with a record naming cancellation,
   instead of glibc's silent abort.
2. **Cancellation at lock-held cancellation points** (console write, flush and
   read; children waitpid and possibly posix_spawn; the pool's condition waits
   and joins; caller-run pool tasks; TrampolineVisit without exceptions):
   `CancellationOff` scopes in those STXlib calls, as for the allocator (E1).
   The public docs say a cancellation is acted on only outside STXlib's locked
   sections.
3. **`exit_process` versus rule 3:** remove `stxlib::exit_process`. Consumers
   return from main or call exit themselves; STXlib's exit tasks still run
   from atexit.
