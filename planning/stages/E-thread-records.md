# E: per-thread records

Seat sb3, branch `claude/audit-a-fixes`, 2026-11-15.

This note fixes the per-thread record API that STXlib uses for its own thread state and that GUI.Forms can use for its own per-thread state. It follows from `decisions/2026-11-15-thread-local-exit-safety.md` (notes a3f05ba), rules 1 (as reworded) and 2, and from `2026-11-15-early-exit-integrity.md`.

**Status.** The API (section 2) is fixed. Revision 2 settles GUI.Forms' four points:
- re-entry during release (section 2, "Hook phases");
- the Windows loader lock (section 3, and `end_thread_records`);
- LeakSanitizer (section 5);
- the failure path (section 7).

The implementation is being written on the branch, and nothing here has been built or run yet.

## 1. What changes

At 0461eb7, `ThreadState` is a `constinit thread_local` in `stxlib_state` (`src/state/state.cpp:12`). It is 24 KiB in release builds and 48 KiB in development builds, and every thread of a process that loads `stxlib_state` carries it as TLS.

After this change, the only thread_local is one trivially destructible anchor of 32 bytes:
- the block pointer;
- the thread's identity;
- the fail-fast depth and the in-reporter flag (so fail-fast never needs the block);
- the hook phase.

On a thread's first touch of STXlib, `stxlib_state` allocates a **thread block** through its allocator path, which does not unwind. The block holds the `ThreadState` and one pointer per registered record type. STXlib's own thread-exit hook releases the block. Threads that never touch STXlib carry 32 bytes and nothing else.

## 2. The API (public header `include/stxlib/thread_records.hpp`)

```cpp
namespace stxlib {

// How many record types a process may register (STXlib's own ThreadState is
// not one of them), and the largest record and alignment accepted.
inline constexpr usize thread_record_type_capacity = 16;
inline constexpr usize thread_record_size_limit = 1024 * 1024;
inline constexpr usize thread_record_alignment_limit = 64;

// A record type, registered once per process. Both callbacks are foreign
// code (the early-exit rule applies to their call sites; section 4).
struct ThreadRecordType final {
    usize size{0};          // 1 .. thread_record_size_limit
    usize alignment{0};     // a power of two, 1 .. thread_record_alignment_limit
    // Called once on the record's thread, after the record is allocated and
    // zero-filled and before it is published; null: zero-filled is the
    // initial state.
    void (*initialize)(void* record, void* context) noexcept{nullptr};
    // Called once on the record's thread when that thread exits normally,
    // after the record has been let go (no longer reachable through
    // thread_record) and before its memory is released; null: nothing to do.
    void (*release)(void* record, void* context) noexcept{nullptr};
    void* context{nullptr};
};

// A registered type: a small copyable handle, valid for the process's life.
class ThreadRecordSlot final {
public:
    constexpr ThreadRecordSlot() noexcept = default;
    [[nodiscard]] constexpr bool valid() const noexcept;
private:
    u32 index_{u32_max};
};

// Registers a type. Failures: invalid_argument (size or alignment out of
// range), limit_exceeded (the table is full). Registration is permanent:
// there is no unregister, so the module holding the callbacks must stay
// loaded for the process's life.
[[nodiscard]] Result<ThreadRecordSlot> register_thread_record(const ThreadRecordType& type) noexcept;

// The calling thread's record of `slot`, created on first access (allocate,
// zero-fill, initialize, publish). Failures: invalid_argument (an invalid
// slot, or a call from inside this slot's own initialize), out_of_memory
// (the allocation failed; the next call tries again), disposed (this
// thread's records are ending: end_thread_records ran or the thread-exit
// hook has started; nothing is created or re-created after that).
[[nodiscard]] Result<void*> thread_record(ThreadRecordSlot slot) noexcept;

// The calling thread's record of `slot` if it exists and has not been let
// go, else null. Never allocates and never calls initialize. While records
// are ending, a record still waiting its turn is returned whole; one let go
// or being released is null.
[[nodiscard]] void* existing_thread_record(ThreadRecordSlot slot) noexcept;

// Releases the calling thread's consumer records now, outside any loader
// lock, exactly as the thread-exit hook would (newest type first), and ends
// them: afterwards thread_record fails with disposed on this thread. STXlib
// itself stays usable on the thread until it exits. Idempotent. A thread
// whose release callbacks need what a loader lock forbids (Windows: User32,
// GDI32; section 3) calls this before it returns.
void end_thread_records() noexcept;

// The typed form. Record is nothrow default constructible and nothrow
// destructible; initialize constructs it in place, release destroys it.
// Both run in the consumer's translation unit (this template is
// instantiated there).
template <typename Record>
    requires std::is_nothrow_default_constructible_v<Record> && std::is_nothrow_destructible_v<Record>
class ThreadRecord final {
public:
    [[nodiscard]] static Result<ThreadRecord> register_type() noexcept;
    [[nodiscard]] Result<Record*> get() const noexcept;      // thread_record
    [[nodiscard]] Record* existing() const noexcept;         // existing_thread_record
    [[nodiscard]] ThreadRecordSlot slot() const noexcept;
private:
    ThreadRecordSlot slot_{};
};

} // namespace stxlib
```

### Semantics

- **A record belongs to its thread.** A pointer to it may be handed to another thread, but the record lives only until its own thread's normal exit.
- **Release order at thread exit.** Consumer records are released first, newest type first. STXlib's own `ThreadState` is released last, so a release callback may still call STXlib.
- **Termination releases nothing** (rule 1). Process exit (`exit`, a return from `main`, fail-fast, `abort`, `ExitProcess`) releases no record, on any thread. The main thread's records are therefore never released by the hook unless the main thread ends through `pthread_exit` (POSIX). A thread killed by `TerminateThread` releases nothing either.
- **Hook phases** (revision 2, replacing re-creation). Each thread's records go through four phases, kept in the anchor: *none*, *live*, *ending* and *ended*.
  - **live → ending.** The thread enters *ending* when the hook starts, or when `end_thread_records` is called.
  - **In *ending* and *ended*,** `thread_record` returns `disposed` and never creates or re-creates a record. `existing_thread_record` returns the live record of a slot still waiting its turn, whose invariants are whole, and null for a slot already let go or being released.
  - **No record is ever re-armed.** On glibc, records first created by a consumer's C++ thread_local destructors are created before the hook starts, because `__call_tls_dtors` runs before the key destructors (section 3). They are therefore released normally.
  - **macOS.** On macOS, a thread_local destructor that runs after our key destructor gets `disposed`. Whether that happens on macOS is what the order test settles.
- **STXlib's own `ThreadState` after the hook: degraded mode.** The hook frees the block last and leaves the thread in *ended*. A later call into STXlib on that thread, for example from another library's TSD destructor, neither fails fast nor re-creates the block. Instead, every STXlib facility runs with *no thread state* (table below). The same mode applies on a thread whose first-touch allocation failed (section 7).

  | Facility | With no thread state |
  |---|---|
  | Error records (`error.cpp`) | Made as usual, with sequence number 0 ("unnumbered", already the counter's exhausted value). |
  | Shadow frames (`shadow_frames.cpp`) | Enter and leave do nothing. Reading the stack gives an empty stack. Depth stays balanced, because the mode cannot change between an enter and its leave (see section 7 for why the allocation-failed state is final for the thread). |
  | Gate capture and recent ring (`exception_shadow.cpp`) | Nothing is captured or kept. The gate still converts the exception into its error record, without a shadow. |
  | Trampolines (`trampoline.cpp`) | `enter` fails: `disposed` while ending, `out_of_memory` if the allocation failed. A trampoline needs the open-invocation stack to detect self-revocation, and refusing is the safe choice. The self-revocation checks (`inside`, `inside_table`) see no open invocation. |
  | Thread identity (`threads.cpp`) | Unaffected: the identity is in the anchor. |
  | Fail-fast (`fail_fast.cpp`) | Unaffected: the depth and the in-reporter flag are in the anchor. |
  | Pool, mutex owner checks | Unaffected: they use the identity. |
- **The allocation does not unwind.** It goes through `stxlib_state`'s allocator path, the same one `memory::allocate` uses, under the R6 discipline.
  - `thread_record` names a failure as `out_of_memory`.
  - STXlib's internal accessor (`state::current_thread_state()`) now returns a pointer, and null means degraded mode, so every facility handles the null case explicitly.
  - Only a layout mismatch fails fast. It writes a fixed message straight to the host's error stream and aborts, using no thread state at all. At 0461eb7 that case went through `STXLIB_REQUIRE` into `fail_fast`, which calls `current_thread()` again.

## 3. The thread-exit hook

| Host | Hook | Why this one | Order relative to the C++ runtime's thread_local destructors |
|---|---|---|---|
| glibc (Linux) | A `pthread_key_create` destructor. The key is created once, on the first block allocation in the process, and each new block is armed with `pthread_setspecific`. | POSIX runs key destructors for every thread that exits through `pthread_exit` or a return from its start routine, whoever created the thread. | `start_thread` calls `__call_tls_dtors()` (C++ thread_local destructors), then `__nptl_deallocate_tsd()` (key destructors), as consecutive statements (glibc release/2.39, `nptl/pthread_create.c`, read from source). `pthread_exit` and cancellation unwind to the same `setjmp` point before both calls. Key destructors run in ascending key index, for up to `PTHREAD_DESTRUCTOR_ITERATIONS` rounds, and each value is set to NULL before its destructor runs (`nptl/nptl_deallocate_tsd.c`). So a consumer's C++ thread_local destructor runs while our records are still alive. |
| macOS | The same key destructor. | As for glibc. | In libpthread `src/pthread_tsd.c` (apple-oss-distributions, main), `_pthread_tsd_cleanup_new` runs, for `PTHREAD_DESTRUCTOR_ITERATIONS` rounds, the dynamic keys in ascending index, then the shared-cache keys, then the static keys. Each slot is cleared before its destructor runs. Darwin runs C++ thread_local destructors through libdyld's `_tlv_atexit` list. Read, not confirmed: that list is driven by a key libdyld creates before ours, so it runs earlier in the same round. The test in section 6 confirms the order on the M4. In the other order, a thread_local destructor gets `disposed` from `thread_record` and degraded STXlib (section 2). |
| Windows, shared `stxlib_state.dll` | A TLS callback in the DLL (`.CRT$XLY`, the mechanism mimalloc's `prim/windows/prim.c` already uses in this module), which receives `DLL_THREAD_DETACH` as `DllMain` would. `DisableThreadLibraryCalls` is never called. | Microsoft's `DllMain` page: "A thread is exiting cleanly … The call is made in the context of the exiting thread". It also states that the entry point is called for a terminating thread even when it never received `DLL_THREAD_ATTACH`, as for threads that already existed when the DLL loaded. That covers foreign threads. No `DLL_THREAD_DETACH` is sent at process termination or for `TerminateThread`, which agrees with rule 1. | Microsoft does not document the order between modules. A module's C++ thread_local destructors run from its own CRT TLS callback at the same notification. In either order nothing is freed twice. A thread_local destructor that runs after our hook gets `disposed` and degraded STXlib. |
| Windows, static `stxlib_state` | A TLS callback (`PIMAGE_TLS_CALLBACK` in `.CRT$XLY`), which receives the same `DLL_THREAD_DETACH` reason. | The PE format's TLS callbacks receive the `DllMain` reasons for the image they belong to, for every thread. | Within the image, `.CRT$XL*` callbacks run in section-name order. The CRT's thread_local destructor callback therefore runs before ours (`XLY`), so a thread_local destructor in the same image still finds our records. That callback is in `.CRT$XLD`, recalled from vcruntime's `tlsdtor.cpp`, not confirmed. If it were later than `XLY`, those destructors would see `disposed` and degraded STXlib. |

**FLS is not used** on Windows. A fiber-local value is per fiber, and its callback runs when the fiber is deleted, possibly on another thread. Records are per thread.

The shared DLL pins itself (`GetModuleHandleExW` with `GET_MODULE_HANDLE_EX_FLAG_PIN`) so it is never unloaded under a live thread. On ELF and Mach-O, `stxlib_state` is linked with `-z nodelete` (Mach-O: it is never `dlclose`d) for the same reason.

**The Windows loader lock.** On Windows, the hook runs at `DLL_THREAD_DETACH` under the loader lock. Microsoft's "Dynamic-Link Library Best Practices" says DllMain "is called while the loader-lock is held" and lists what never to do there. The list includes:
- "Call functions in User32.dll or Gdi32.dll", because some of them load another DLL;
- `LoadLibrary`;
- the registry functions;
- synchronising with other threads;
- `CreateProcess`, `CreateThread` and `ExitThread`;
- COM initialisation;
- the dynamic CRT's memory functions before that CRT is initialised.

So, on Windows, a release callback run by the hook must keep to that list's "safe" side: Kernel32 functions, memory, files. It must not call GDI (`DeleteDC`, `DeleteObject`) or User32. The header states this constraint.

A thread whose records hold GDI or User32 objects calls `end_thread_records()` before it returns. That runs the same release sequence on the thread, outside the loader lock. GUI.Forms' threads are its own, so it can make this call at the end of each thread's entry. For a foreign thread that never makes the call, the hook releases the records under the loader lock, and the constraint applies.

On POSIX there is no loader lock during key destructors. The constraint there is only the early-exit rule.

STXlib's own work under the loader lock is limited to clearing slots, taking the registry's spin lock, and freeing memory through the allocator backend. The spin lock is held only around list edits that call nothing, so it never waits on a thread that waits on the loader lock, which is Microsoft's lock-order rule.

**What the hook does, on the exiting thread:**
1. The thread enters *ending*.
2. For each consumer slot, newest type first: let go (read the pointer, clear the slot), call `release(record, context)`, then free the memory. A release callback cannot create a record, because the thread is in *ending*.
3. Let go of the block: clear the anchor's block pointer, unlink the block from the registry, and set the phase to *ended*. Then free the block, which includes `ThreadState`.

`end_thread_records` performs steps 1 and 2 only.

Every foreign call in the hook is made with our invariants whole (form 1). An early exit from a release callback can therefore leak that one record, but it cannot leave a dangling slot.

## 4. Early-exit classification of the API's foreign calls

- **`initialize`: form 1.** The record is not yet published. An early exit leaks the allocation and leaves the slot empty. The slot's "initializing" mark is cleared first. The type is `noexcept`, so an exception in a consumer frame compiled with exceptions terminates there.
- **`release`: form 1.** The record has already been let go of. An early exit leaks the memory and frees nothing twice.
- **A `longjmp` out of either callback** is outside the contract (house rule: callbacks must not longjmp out). A callback that never returns blocks only its own thread's exit, and no STXlib lock is held during the call.
- **The allocation** carries `STXLIB_NO_UNWIND` (R6).

## 5. TLS model and loading

- **The anchor uses the default TLS model for a shared library,** global-dynamic. The compiler may use local-dynamic for an internal symbol. No `-ftls-model=initial-exec` is set on `stxlib_state`'s own sources. So the anchor never needs the static-TLS surplus, and `stxlib_state` stays loadable through `dlopen`.
- **The static `stxlib_state`** (`STXLIB_STATE_SHARED=OFF`) is linked into an executable, where local-exec is the default.
- **Loading.** `stxlib_state` is meant to load both at start (`DT_NEEDED`) and through `dlopen`. The case for `dlopen`: a consumer's plug-in module that links STXlib may be loaded by a host that does not link STXlib, and `stxlib_state` then arrives as that plug-in's `DT_NEEDED` at `dlopen` time. No recorded decision restricts this. If the owner chose load-at-start only, initial-exec would become allowed, but nothing here needs it.
- **Static TLS left after the move, from STXlib's own code:** 32 bytes, the anchor, which is in static TLS only when `stxlib_state` is loaded at start. Before the move it was 24 KiB (release) or 48 KiB (development).
- **mimalloc's own TLS** is not counted here. smi owns the `-ftls-model=initial-exec` flag on the mimalloc object, which the coordinator reports from the mimalloc audit. smi should also confirm that `mi_free` from our key destructor is valid after mimalloc's own thread-done hook has run, since its key has a lower index on glibc.

- **LeakSanitizer.** Every live thread block is linked into a process-wide registry, a doubly linked list whose head is a static of `stxlib_state`. A block is unlinked by the hook just before it is freed.
  - The main thread's block, and any block of a thread still running at exit, therefore stays reachable from a global root for the process's life. LSan does not report it as a leak on Linux or macOS, whether or not that platform's LSan scans TLS.
  - Consumer records are reachable through their block.
  - The M4 batch's sanitizer configuration runs the thread-records test with `detect_leaks=1` on both hosts to confirm this. That run is needed and not yet done.

## 6. Layout and tests

- **Layout version 10.** The changes:
  - `ThreadState` is reached through the block;
  - `ThreadState` loses `thread_identity`, `fail_fast_depth` and `in_reporter`, which move to the anchor (exported as `ThreadFlags`);
  - the record-type table (16 entries: size, alignment, both callbacks, context), its lock, the block registry and the POSIX key are internal to `stxlib_state`;
  - new `stxlib_state` exports:
    - `thread_record_register(u32 layout, const ThreadRecordType*, u32* slot)`;
    - `thread_record_get(u32 layout, u32 slot, void** record)` (status result);
    - `thread_record_existing(u32 layout, u32 slot)`;
    - `thread_state(u32 layout)` now returns null in degraded mode as well;
    - `thread_flags(u32 layout)` returns the anchor's flags, and never allocates;
    - `thread_records_end(u32 layout)`.
- **Tests** (`tests/thread_records_test.cpp`, for the M4 batch):
  - registration limits;
  - first access, with one call to `initialize`;
  - re-entrant access from inside `initialize`, which is refused;
  - release called exactly once, newest type first, on a thread started by `pthread_create` directly (a foreign thread);
  - a C++ thread_local destructor that calls STXlib (prints the observed hook order);
  - a call from a later key destructor, which gets `disposed` and degraded STXlib;
  - `end_thread_records`, then `thread_record` returning `disposed`;
  - the main thread's records not released at `exit`.

## 7. STXlib's own failure path when the first-touch allocation fails

GUI.Forms keeps its shadow and failure records as plain thread_locals, because they are written on failure paths. STXlib's equivalents are in `ThreadState`, which now depends on a first-touch allocation.

**What happens.** If that allocation fails, the thread enters degraded mode, and the state is final for that thread: the block is not retried. The reason it is final is that a later success in mid-stream would pair a shadow-frame leave with an enter that was never recorded.
- Failures are still named. Every error record is made and returned, with sequence number 0 and no shadow.
- Fail-fast works in full: its state is in the anchor.
- What is lost on that thread: error-record sequence numbers, the shadow stack and shadow capture (in development builds, the shadow of exceptions caught there), the recent-gate ring, and trampoline entry (refused with `out_of_memory`).

**This is a trade between static TLS size and robustness on the failure path,** so it goes to the owner as numbered options, recommendation first:
1. **Degrade, as above** (recommended). Static TLS stays at 32 bytes per thread. A thread that cannot get 24 KiB (release) or 48 KiB (development) at its first STXlib call keeps named failures and fail-fast, but loses sequence numbers, shadows and trampolines for its life.
2. **A small static reserve.** Add to the anchor a trivially destructible failure reserve: the record sequence counter, one shadow record without a native trace, and a short shadow stack (8 frames). That is about 1 KiB of static TLS per thread when `stxlib_state` is loaded at start. Failure recording, including one shadow, then survives the allocation failure. Trampolines still refuse.
3. **Keep `ThreadState` in static TLS,** as at 0461eb7 (24/48 KiB per thread), and use the records only for consumers. This contradicts the decision's direction ("moves to explicitly owned per-thread records"), so it is listed only for completeness.
