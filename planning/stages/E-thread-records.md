# E: per-thread records

Seat sb3, branch `claude/audit-a-fixes`, 2026-11-15.

This note fixes the per-thread record API that STXlib uses for its own thread state and that GUI.Forms can use for its own per-thread state. It follows from `decisions/2026-11-15-thread-local-exit-safety.md` (notes a3f05ba), rules 1 (as reworded) and 2, and from `2026-11-15-early-exit-integrity.md`.

**Status.** The API (section 2) is fixed. The implementation is being written on the branch, and nothing here has been built or run yet.

## 1. What changes

At 0461eb7, `ThreadState` is a `constinit thread_local` in `stxlib_state` (`src/state/state.cpp:12`). It is 24 KiB in release builds and 48 KiB in development builds, and every thread of a process that loads `stxlib_state` carries it as TLS.

After this change, the only thread_local is one trivially destructible anchor of 16 bytes:
- the block pointer;
- a count of how many times the thread-exit hook has run on this thread;
- flags.

On a thread's first touch of STXlib, `stxlib_state` allocates a **thread block** through its allocator path, which does not unwind. The block holds the `ThreadState` and one pointer per registered record type. STXlib's own thread-exit hook releases the block. Threads that never touch STXlib carry 16 bytes and nothing else.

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
// (the allocation failed; the next call tries again).
[[nodiscard]] Result<void*> thread_record(ThreadRecordSlot slot) noexcept;

// The calling thread's record of `slot` if it exists, else null. Never
// allocates and never calls initialize.
[[nodiscard]] void* existing_thread_record(ThreadRecordSlot slot) noexcept;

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
- **Re-creation.** Suppose code touches STXlib, or a slot, on a thread whose hook has already run, for example a later TLS or key destructor of another library. The record is then created again and armed for another release:
  - **POSIX:** the key value is set again, and POSIX calls the destructor again in a later round, up to `PTHREAD_DESTRUCTOR_ITERATIONS` (4 on glibc and macOS).
  - **Last round:** a record created after the hook's last round, or after `DLL_THREAD_DETACH` on Windows, which has no later round, is never released by the hook. It is counted in `ProcessState::late_thread_records` and left to the operating system, as at termination. It is never released twice. `thread_record` does not fail for this reason.
- **The allocation does not unwind.** It goes through `stxlib_state`'s allocator path, the same one `memory::allocate` uses, under the R6 discipline.
  - `thread_record` names a failure as `out_of_memory`.
  - STXlib's internal `current_thread()` cannot take a result. It fails fast: a fixed message ("STXlib could not allocate this thread's state") goes straight to the host's error stream, and the process aborts.
  - That fail-fast path uses no thread state at all, because there is none to use. The same path now also covers the layout-mismatch case. At 0461eb7 that case went through `STXLIB_REQUIRE` into `fail_fast`, which calls `current_thread()` again.

## 3. The thread-exit hook

| Host | Hook | Why this one | Order relative to the C++ runtime's thread_local destructors |
|---|---|---|---|
| glibc (Linux) | A `pthread_key_create` destructor. The key is created once, on the first block allocation in the process, and each new block is armed with `pthread_setspecific`. | POSIX runs key destructors for every thread that exits through `pthread_exit` or a return from its start routine, whoever created the thread. | `start_thread` calls `__call_tls_dtors()` (C++ thread_local destructors), then `__nptl_deallocate_tsd()` (key destructors), as consecutive statements (glibc release/2.39, `nptl/pthread_create.c`, read from source). `pthread_exit` and cancellation unwind to the same `setjmp` point before both calls. Key destructors run in ascending key index, for up to `PTHREAD_DESTRUCTOR_ITERATIONS` rounds, and each value is set to NULL before its destructor runs (`nptl/nptl_deallocate_tsd.c`). So a consumer's C++ thread_local destructor runs while our records are still alive. |
| macOS | The same key destructor. | As for glibc. | In libpthread `src/pthread_tsd.c` (apple-oss-distributions, main), `_pthread_tsd_cleanup_new` runs, for `PTHREAD_DESTRUCTOR_ITERATIONS` rounds, the dynamic keys in ascending index, then the shared-cache keys, then the static keys. Each slot is cleared before its destructor runs. Darwin runs C++ thread_local destructors through libdyld's `_tlv_atexit` list. Read, not confirmed: that list is driven by a key libdyld creates before ours, so it runs earlier in the same round. The test in section 6 confirms the order on the M4. The design is safe in either order because of re-creation. |
| Windows, shared `stxlib_state.dll` | `DllMain` with `DLL_THREAD_DETACH`. `DisableThreadLibraryCalls` is never called. | Microsoft's `DllMain` page: "A thread is exiting cleanly … The call is made in the context of the exiting thread". It also states that the entry point is called for a terminating thread even when it never received `DLL_THREAD_ATTACH`, as for threads that already existed when the DLL loaded. That covers foreign threads. No `DLL_THREAD_DETACH` is sent at process termination or for `TerminateThread`, which agrees with rule 1. | Microsoft does not document the order between modules. A module's C++ thread_local destructors run from its own CRT TLS callback at the same notification. Either order is safe because of re-creation and the late count. |
| Windows, static `stxlib_state` | A TLS callback (`PIMAGE_TLS_CALLBACK` in `.CRT$XLY`), which receives the same `DLL_THREAD_DETACH` reason. | The PE format's TLS callbacks receive the `DllMain` reasons for the image they belong to, for every thread. | Within the image, `.CRT$XL*` callbacks run in section-name order. The CRT's thread_local destructor callback therefore runs before ours (`XLY`), so a thread_local destructor in the same image still finds our records. That callback is in `.CRT$XLD`, recalled from vcruntime's `tlsdtor.cpp`, not confirmed. If it were later than `XLY`, re-creation would cover it. |

**FLS is not used** on Windows. A fiber-local value is per fiber, and its callback runs when the fiber is deleted, possibly on another thread. Records are per thread.

The shared DLL pins itself (`GetModuleHandleExW` with `GET_MODULE_HANDLE_EX_FLAG_PIN`) so it is never unloaded under a live thread. On ELF and Mach-O, `stxlib_state` is linked with `-z nodelete` (Mach-O: it is never `dlclose`d) for the same reason.

**What the hook does, on the exiting thread:**
1. For each consumer slot, newest type first: let go (read the pointer, clear the slot), call `release(record, context)`, then free the memory. If a release callback re-created a slot, repeat the pass, bounded by `thread_record_type_capacity` passes.
2. Let go of the block: clear the anchor's block pointer and increment its hook count. Then free the block, which includes `ThreadState`.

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
- **Static TLS left after the move, from STXlib's own code:** 16 bytes, the anchor, which is in static TLS only when `stxlib_state` is loaded at start. Before the move it was 24 KiB (release) or 48 KiB (development).
- **mimalloc's own TLS** is not counted here. smi owns the `-ftls-model=initial-exec` flag on the mimalloc object, which the coordinator reports from the mimalloc audit. smi should also confirm that `mi_free` from our key destructor is valid after mimalloc's own thread-done hook has run, since its key has a lower index on glibc.

## 6. Layout and tests

- **Layout version 10.** The changes:
  - `ThreadState` is reached through the block;
  - `ProcessState` gains the record-type table (16 entries: size, alignment, both callbacks, context), its lock, `late_thread_records`, and the key or hook state;
  - new `stxlib_state` exports:
    - `thread_record_register(u32 layout, const ThreadRecordType*, u32* slot)`;
    - `thread_record_get(u32 layout, u32 slot, void** record)` (status result);
    - `thread_record_existing(u32 layout, u32 slot)`;
    - `thread_state_status(u32 layout)`, which says why `thread_state` returned null: layout mismatch or out of memory.
- **Tests** (`tests/thread_records_test.cpp`, for the M4 batch):
  - registration limits;
  - first access, with one call to `initialize`;
  - re-entrant access from inside `initialize`, which is refused;
  - release called exactly once, newest type first, on a thread started by `pthread_create` directly (a foreign thread);
  - a C++ thread_local destructor that calls STXlib (prints the observed hook order);
  - re-creation from a later key destructor;
  - the main thread's records not released at `exit`.
