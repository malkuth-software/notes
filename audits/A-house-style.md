# Audit A (1 of 3): STXlib house-style compliance

Auditor: seat sb3 (independent of the authors of the audited code), 2026-11-15.
Order: the coordinator's audit order of 2026-11-15, under the owner's mission
constraint (`notes/decisions/2026-11-15-mission-constraint.md`).

**Scope.**
- stxlib main `87ddedd`.
- The ready branches in `sb1/stxlib`: `claude/interfaces-a2-body` `cda6fb1`
  and `claude/interfaces-a3-prep` `cfa04bb`. `cfa04bb` contains `cda6fb1`,
  which contains `87ddedd`. The audit reads the `cfa04bb` tree once and
  attributes each finding to the commit that introduced it (section 6).
- The WIP branches, for a short note only (section 7): sc1
  `claude/interfaces-platform-rest` `5fa8617`, and sb2's
  `claude/appliance-c1-vm` `4a350c3` (runtime/ and appliance/shim/).

**Standards.**
- `~/Developer/notes/HOUSE_STYLE.md`, §1–§11.
- `docs/CODE_STYLE_APPENDIX.md` at `cfa04bb` (A1 floating point, A2 kernel
  freedoms, A3 immutability).
- AGENTS.md's guardrails: no std::, platform or kernel type in
  `include/stxlib/`; no exceptions in release code; OS headers and system
  calls only under `src/hosted/`, `runtime/` and `appliance/shim/`; state
  only in stxlib_state.
- The recorded decisions: D11, D12, D13, S2, S5, F5 and the 2026-11-15
  mission constraint.

**Method.** Every tree was read through git (`git archive` exports in
`sb3/dev/audit/`). Nothing was edited in another seat, and nothing was
compiled.

---

## 1. Method and evidence

### 1.1 Tools run on Neo (no compiler)

| Tool | Tree | Result |
|---|---|---|
| `tools/check_public_headers.py` (repository) | `87ddedd`, `cfa04bb`, sc1 `5fa8617` | "public headers: no std:: name and no angle-bracket include"; exit 0 on all three. |
| `sb3/dev/tools/style_scan.py` (written for this audit; text level, with comments and literals blanked) | `cfa04bb` include/src/tests | See below. Results in `sb3/dev/audit/scan-cfa04bb.tsv`. |
| `sb3/dev/tools/style_scan2.py` (same approach) | `cfa04bb` | Checks: OS headers outside the permitted directories, self-calls (recursion candidates), switches without a default, `.cpp` definitions without `[[nodiscard]]`, namespace-scope mutable state. Results in `sb3/dev/audit/scan2-cfa04bb.tsv`. |
| Same two scanners | sc1 `5fa8617`; sb2 `4a350c3` runtime/ appliance/ | `scan-sc1.tsv`, `scan2-sc1.tsv`, `scan-sb2.tsv`. |

**What the scans establish.** The scanners are text matchers, not parsers.
Their counts are sampled evidence. I read every hit before keeping or
dropping it. Results on `cfa04bb`, after triage:

- **None found:**
  - `auto`, `decltype(auto)` and trailing returns;
  - `->` member access;
  - lambdas (all 145 lambda hits are array declarators or `operator[]`);
  - structured bindings, coroutines and ranges pipelines;
  - `std::visit`, `std::any`, and defaulted comparisons.
- **decltype:** used only in the named traits at `gate.hpp:107` and
  `shadow.hpp:246`. Compliant (§11, type machinery).
- **throw/try/catch** (74 hits):
  - in `gate.hpp`, `exception_shadow.cpp` and the tests only;
  - all under `__cpp_exceptions`, compiled out of release builds (AGENTS).
- **C-style casts** (70 hits): no real C cast in `src/` or `include/`.
  - 48 are function-pointer declarators.
  - 22 are `(void)expr` discards (nit X7).
- **reinterpret_cast** (77 hits): reviewed by reading.
  - They are `std::launder` over owned storage, handle↔integer
    conversions, and address↔`uptr` conversions.
  - Each has a stated representation rule (§11, "representation casts
    require valid representation rules").
  - No violation found.
- **Raw new/delete** (50 hits):
  - every real hit is placement new into storage from `memory::allocate`;
  - the rest are identifiers spelt `new_…`;
  - no global or array `new`/`delete` is used.
- **malloc/free:** in the hosted backends (`realpath`, `__cxa_demangle`
  results), `state/allocator.cpp` (finding S1) and the tests only.

### 1.2 Tools not runnable on Neo

None of these was run. All three are queued for one M4 batch, if the
coordinator grants it.

| Tool | Why not | What it would add |
|---|---|---|
| The census (`proofs/b1/tools/census.py`; tree mode on the paused branch at `db553d6`) | Needs clang's AST (`-ast-dump=json`), and so a compiler front end. | A parser-level count of every §11 form, plus the recursion graph. It would replace the text scans of 1.1. |
| `tools/check_no_exceptions.py` (`cfa04bb`, A3 prep) | Runs `nm` over built objects. | The proof that release objects carry no exception tables, throws or personality routines. |
| clang-tidy `misc-const-correctness` (appendix A3, advisory) | A compiler front end. | Coverage of A3's immutability rule. Not audited here. |

The repository has no lifetime checker: no lifetime annotations, and no
`-Wdangling` or `-Wlifetime` configuration beyond the warnings in
CMakeLists.txt.

### 1.3 Reading coverage

- **Read line by line:**
  - all of `include/stxlib/`;
  - all of `src/core/`;
  - `src/hosted/` in full for POSIX, `c_library` and `cxx_runtime`;
  - all of `src/state/`;
  - in `src/algorithms/`: `calendar.cpp`, `random.cpp`,
    `row_height_index.cpp`, the verify path of `precedence.cpp`,
    `float_reduce.hpp`, and `math/dispatch.cpp` (its tables and the active
    pointer).
- **Read by targeted search, then the hit regions read (sampled):**
  - `src/hosted/windows/`: foreign entry points, casts, buffer bounds and
    recursion candidates;
  - `voting.cpp`: storage and overflow;
  - `numeric_text.cpp`: switches, clamps and the host calls;
  - `hash.cpp` and `simd.cpp`: volatile, asm and switches;
  - the `math/` kernels: A1 forms (contraction, fma, environment, extended
    precision, using-directives);
  - `stx_btree/` (about 12k lines): recursion, switches, size arithmetic,
    namespace-scope state, casts and includes;
  - the tests: recursion, globals, malloc, try/catch and line length.
  - Claims about these modules are sampled. Section 4 marks those cells "s".
- `src/zones/zone_data.inc` is generated. Its consistency is enforced at
  compile time by `tables_agree()` (`zones.cpp:93-120`). Not read.

### 1.4 Severity scale

- **Defect:** a rule is broken with real risk: undefined behaviour, a crash
  on reachable input, an unbounded allocation or stack depth driven by
  input, or a stated contract left unenforced.
- **Deviation:** a rule is not followed, but the behaviour is defined, or
  documented, or both.
- **Nit:** formatting, comments, consistency, or a rule followed in spirit
  but not to the letter.

---

## 2. Summary

| Severity | Count | IDs |
|---|---|---|
| Defect | 3 | A1, A2, C2 |
| Deviation | 15 | X2 (justified), X3, X4, X5, X10, I3, I4 (documented), C3, C6, H1, H2, H3, H5, S1, S3 |
| Nit | 21 | X1, X6, X7, X9, X11, I1, I2, C1, C4, C5, C7, C8, C10, H4, H8, S2, A3, A5, A7, T1, T2 |

**Overall.** The code is close to the house style's spelling rules
throughout (§11 holds without exception at text level).

**§1 and §2 hold in the platform layer.**
- Owners are explicit, and every allocation is checked.
- Iteration replaces recursion where the depth comes from input.
- Foreign results are classified.
- Identity counters refuse at their maximum.

**The defects are concentrated in one private module:** the optimal search
trees of stx_btree, which no public interface reaches yet, plus one
order-of-checks slip in `Path`.

**The deviations cluster in three patterns:**
- flags kept beside payloads, where §2 wants a single state shape;
- lenient acceptance of out-of-range arguments instead of refusal;
- process-wide data kept outside stxlib_state.

**Confirmed compliant, worth recording:**
- AGENTS public-header rule (check_public_headers, three trees).
- A1 is enforced:
  - in the build: `CMakeLists.txt:131` passes
    `-ffp-contract=off -fno-fast-math -fno-math-errno`;
  - in the source: `float_discipline.hpp:14-22` fails the build under
    fast-math and turns contraction off;
  - explicit `__builtin_fma` appears only in error-free transforms
    (`float_exact.hpp:249-251`, `kernel_support.hpp:81,187`);
  - nothing changes the FP environment, and no `long double` is used.
- F5's fixed reduction order is implemented (`float_reduce.hpp`).
- D11:
  - 4 MiB default stack (`threads.hpp:75`);
  - one guard page (`threads_posix.cpp:184`);
  - recursive locking trapped in check builds (`threads.cpp:120-129`,
    `STXLIB_LOCK_CHECKS` on in Debug);
  - named wait predicates (`threads.cpp:211-233`).
- S5: frames are recorded in release builds; the trace is
  development-only (`shadow_frames.cpp:43-47`).
- Identity counters check exhaustion before issuing (§3):
  - `threads.cpp:40-49`;
  - `shadow_frames.cpp:32`;
  - `trampoline.cpp:232` (a retired generation is never reissued);
  - `precedence.cpp:411`.
- `precedence::Verifier::verify` validates `info_count` before use
  (`precedence.cpp:475,518,534`). This answers the question the header
  raised: `precedence.hpp:111-124` lets `info_count` exceed
  `infos_per_epoch`.

---

## 3. Cross-cutting findings

| ID | Where | Rule | Sev | Finding | Fix |
|---|---|---|---|---|---|
| X1 | `include/stxlib/result.hpp` (`Status`, `Result`); `numeric_text.hpp` (`Formatted`, `Parsed`); `voting.hpp` (`PrvOutcome`); 30 `.cpp` definitions (scan2, `S11-nodiscard`). Internal ones without any `[[nodiscard]]`: `path.cpp` `owned_copy`/`adopt`/`finish`/`parse_checked`; `files.cpp` `from_host`/`open_temporary`; `children.cpp:60` `finish_output`; `console.cpp:77` `line_from`; `local_time.cpp:64` `zone_of_text`. The remainder are declared `[[nodiscard]]` in a header. | §11 "Mark consequential results [[nodiscard]]" | nit | The result types are not `[[nodiscard]]` at type level, so each function has to remember the attribute, and internal helpers forget it. | Declare `class [[nodiscard]] Status`, `template <…> class [[nodiscard]] Result` and the same for `Formatted`, `Parsed` and `PrvOutcome`. Every function returning one is then covered. |
| X2 | `result.hpp`; `numeric_text.hpp` (`Formatted`, `Parsed`); `voting.hpp` (`PrvOutcome`) | §2 / §11 "keep a result's or state's std::variant behind named factories and named queries" | deviation (justified) | Result and state shapes are hand-written tagged unions, not `std::variant`. The house style admits std::variant, but AGENTS forbids std:: types in public headers, and the shapes do follow §2's factories-and-queries discipline. The appendix says such conflicts are raised, and none is recorded. | Record the rule in the appendix (decision Q1, section 8). |
| X3 | `children.hpp:150-155` (`Child`: `process_`, `output_`, `waited_`); `console.hpp:69-70` (`ConsoleLine`: `text_` plus `ended_`); `events.hpp:110-111` (`EventDeferral`: `previous_` plus `active_`); `terminal.hpp:65-66` (`RawTerminal`: `saved_` plus `active_`). Related: `events_posix.cpp:152-158`, where EventDeferral goes silently inactive when `pthread_sigmask` fails. | §2 "a state shape holds only that state; no flag beside a payload"; §3 "prefer a shape that cannot hold contradictory values" | deviation | Each class can represent contradictory combinations: an ended `ConsoleLine` carrying text, a `Child` with `waited_` and no process. Each class keeps them consistent by hand. `ChildEnd` (`children.hpp:86-111`) shows the compliant form. | Use an enum state with named factories and queries, as ChildEnd does. For EventDeferral, also expose `active()` so the silent no-op is observable. |
| X4 | `random.hpp:139-142` (`uniform_below(0)` returns 0); `random.hpp:153-157` (`uniform_between` with low > high returns low); `calendar.cpp:138-187` (`format_iso8601` writes out-of-range fields as their low digits); `calendar.cpp:106-118` (`weekday_of`, `day_of_year` on an invalid date); `row_height_index.hpp:104-106` (an out-of-range estimate falls back to 64); `events.hpp:43` (`EventSet::of_bits` keeps undefined bits); `numeric_text.cpp:79,152,213` (width and precision clamped silently) | §2 "explicit results for expected alternatives; validate before mutating" | deviation | Invalid arguments yield plausible output instead of a refusal. Some cases are documented as total functions (random); others are not (calendar, numeric_text clamps). | Per function: refuse (Result, or `STXLIB_REQUIRE` for programmer errors), or state "total: X maps to Y" in the header. Recommended: refuse in `calendar` and `of_bits` (mask to defined bits); document the rest. |
| X5 | `files.cpp:367-400` (`read_file`); `children.cpp:60-71` (`finish_output`) | §1 "account for peak storage"; addendum "find the extent … before allocating" | deviation | Output is collected in a `Growable` and then copied into a fresh `Buffer`. Peak storage is twice the result: up to 2× the caller's limit. | Let `Buffer` adopt the `Growable`'s block (a `Growable::release_to_buffer`), or size the Buffer once from the known count before reading (`read_file` knows the file size). |
| X6 | No `.clang-format` in the repository. Lines over 120 columns: include 4, src/core 9, src/hosted 6, src/algorithms 113, tests 163. Examples: `view.hpp:6`, `path.cpp:153`, `files.cpp:661,667`. | §9/§10 "keep formatting consistent" | nit | Nothing enforces the 120-column layout most files follow. | Add a `.clang-format` (ColumnLimit 120, the observed style), then run a format check in CI with the next coding order. |
| X7 | 22 `(void)expr` discards in `src/` (for example `file_posix.cpp:154,205`, `children_posix.cpp:129-130,300-301`), beside `static_cast<void>` elsewhere (`events_posix.cpp`, `trampoline.cpp`) | §9 "make meaningful conversions explicit"; consistency | nit | Two spellings of the same discard. | Use `static_cast<void>(…)` throughout, the majority form in core. |
| X9 | Arrays declared without an initialiser and written before they are read: `float_reduce.hpp:79,106` (`T accumulator[lanes]`); `console.cpp:133` (`char chunk[4096]`); `file_posix.cpp:375` (`Byte chunk[16384]`); `children_posix.cpp:371`; `fail_fast.cpp:99` (`char readable[…]`); `trace_posix.cpp:73` (`pthread_attr_t attributes;`) | §3 "Initialize each variable explicitly" | nit | Each is written before it is read on every path; I traced each by reading. The rule asks for explicit initialisation regardless. | Add `{}`. Where a hot path's cost matters (`float_reduce`), keep it, with a comment naming the write that precedes every read. |
| X10 | `files.cpp` (`read_file`, `list_directory`); `children` (`read_output`); `console.cpp` (`read_console_line`); `environment.cpp` (`read_variable`); the `Path` factories | §6 "a procedure whose output grows with its input writes into storage its caller supplies … or say why the caller need not control it" | deviation | Growing outputs are returned as fresh `Buffer` or `Utf8String` values. The caller's limit bounds them, but the caller cannot supply or reuse storage, and the headers do not say why that is acceptable. | State the reason in each header (bounded by the caller's limit; one-shot reads), and add caller-storage variants only where GUI.Forms has a hot path (none known today). |
| X11 | `process.cpp:44-65` (holds `exit_lock` across `atexit`); `children_posix.cpp:309-318` (holds `environment_lock` across `posix_spawn`); `console.cpp:104-120` (holds `console_output_lock` across `fflush`) | §5 "when holding the lock is the point … state the lock order" | nit | Holding is the point in each case, and I found no inversion: `exit_lock` → libc's atexit lock is taken only before registration, and the handler runs only after it. The lock order is not written down anywhere. | Add one lock-order comment to `spin_lock.hpp`, listing each STXlib spin lock and the host locks taken under it. |

Accepted, not counted:
- Raw owning pointers in public classes (`Thread::state_`, `AtomicPool::state_`,
  `TrampolineTable::slots_`, and `RowHeightIndex::tree_` as `void*`) follow
  from the no-std public-header rule.
- Each has deleted copies, a defined moved-from state and one release path.

---

## 4. Per-module compliance

Key:
- ok: compliant as read;
- D, d, n: defect, deviation, nit (finding IDs in brackets);
- s: sampled (targeted reading only; see 1.3);
- `-`: not applicable.

"App" covers A1 floating point and A2 kernel freedoms. A3 is not assessed
(clang-tidy not run). "AG" is the AGENTS guardrails.

| Module | §1 | §2 | §3 | §4 | §5 | §6 | §7-9 | §10 | §11 | App | AG |
|---|---|---|---|---|---|---|---|---|---|---|---|
| include/ (public headers) | ok | d [X2,X3,X4,I3,I4] | n [I1] | ok | ok | d [X10] | ok | n [X6] | n [X1,I2] | ok | ok |
| core: errors, results, fail-fast, gate, shadow | ok | d [I4] | ok | ok | ok | ok | ok | ok | n [X1,C10] | - | ok |
| core: memory, text, utf8, wtf8, growable | ok | ok | ok | ok | - | ok | ok | ok | n [C5] | - | ok |
| core: path, files | D [C2], d [C3,X5] | ok | ok | ok | - | d [X10] | ok | n [X6,C4] | n [X1] | - | ok |
| core: platform facades (console, environment, process, children, desktop, entropy, local_time, capabilities) | d [X5] | d [X3] | ok | ok | n [X11] | d [X10] | n [X9] | n [C1] | n [X1] | - | ok |
| core: threads, pool, trampoline | n [C7] | d [C6] | ok | ok | n [C8] | ok | ok | ok | ok | - | ok |
| core: clocks, zones, civil, calendar | ok | d [X4] | ok | ok | - | ok | ok | ok | ok | - | ok |
| core: float_exact, float_reduce, subnormal, float_discipline | ok | ok | ok | - | ok | ok | n [X9] | ok | ok | ok | ok |
| hosted/posix | ok | d [H5], n [H4] | ok | ok | ok | ok | n [X7,X9] | ok | ok | - | d [H2] |
| hosted/windows | s | d [H1], n [H8] | s | s | s | s | s | s | s | - | ok |
| hosted/c_library, cxx_runtime | ok | ok | ok | - | - | ok | ok | ok | ok | - | ok |
| state (stxlib_state, allocator) | d [S3] | ok | ok | ok | n [S2] | ok | ok | ok | ok | - | d [S1] |
| algorithms: hash, random, precedence, voting, numeric_text, simd, row_height_index | d [I3] | d [X4] | ok | ok | - | ok | ok | ok | ok | ok | n [A5] |
| algorithms/math | s | s | s | - | ok | s | s | s | s | ok (s) | d [H3] |
| algorithms/stx_btree | D [A1,A2], n [A3] | ok (s) | ok (s) | s | s | s | s | ok | ok (s) | - | n [A7] |
| zones (generated) | ok | ok | - | - | - | - | - | - | - | - | ok |
| tests | n [T1] | ok | ok | - | ok | - | ok | n [X6] | n [T2] | - | ok |

---

## 5. Findings by module

### 5.1 include/stxlib (public headers)

| ID | Where | Rule | Sev | Finding | Fix |
|---|---|---|---|---|---|
| I1 | `identity.hpp:54-58` (`IdentityIssuer::resume`) | §3 "A counter read from storage is input: check it against the identities read beside it and against the maximum before adopting it" | nit | Accepts any stored value. It does not check against the identities restored beside it. | Take the restored identities (or their maximum) and refuse a resume value below them; or state in the header that the check is the caller's. |
| I2 | `random.hpp:208-221` (`shuffle`) | §11 "Use static_assert for compile-time requirements" | nit | The element's nothrow-move requirement is stated only in a comment. | `static_assert(std::is_nothrow_move_constructible_v<T> && std::is_nothrow_move_assignable_v<T>)`. The header may use `<type_traits>` only if the public-header rule allows it; otherwise use a builtin trait such as `__is_nothrow_constructible`. |
| I3 | `voting.hpp:39-44`; storage in `voting.cpp:125-145` | §1 "bound every input-sized allocation"; addendum "check it against a limit before allocating" | deviation | `count_preference_ranked`'s working storage is about 24·C·D + 48·C² bytes. Multiplication overflow is checked (`voting.cpp:46`), but no stated or caller-set limit exists: a large candidate count allocates whatever the host grants. | Add `max_working_bytes` to `PrvOptions` (a documented default), computed and checked before the first allocation. Refuse with `limit_exceeded`. |
| I4 | `shadow.hpp:279-295` (`enter_shadow_frame` / `leave_shadow_frame`) | §2 "state set for the length of an operation lives in a named scope object" | deviation (documented) | A by-hand pair, kept for GUI.Forms' frames (S3 = 1). The scope objects (`GateFrame`, `in_shadow_frame`) exist beside it. | None needed now. Keep the pair documented as GUI.Forms-only, and refuse out-of-order leaves (already `STXLIB_REQUIRE`, `shadow_frames.cpp:133`). |

### 5.2 src/core

| ID | Where | Rule | Sev | Finding | Fix |
|---|---|---|---|---|---|
| C1 | `capabilities.cpp:1-7` | §10 "remove stale comments" | nit | The header comment says threads and the local time zone are reported unsupported until their batch lands, but both now report true. | Rewrite the comment to the current table. |
| C2 | `path.cpp:262-270` (`from_posix_name`), `path.cpp:272-282` (`from_windows_name`) | addendum "Find the extent … and check it against a limit before allocating"; §1 | **defect** (low impact) | Both escape or convert the whole host name into a Growable, about 3×count bytes, before `parse_checked` compares the result against `maximum_path_bytes`. A huge host name allocates up to 3× its size before the refusal. | Refuse `count > maximum_path_bytes` first. Escaping never shrinks, so the check is exact for POSIX; for Windows, check the UTF-16 count against the same bound before converting. |
| C3 | `files.cpp:558` (`remove_tree`) | §1 "bound every input-sized allocation" | deviation | Each directory is listed with limit `usize_max`, and the work stack is unbounded. The tree's shape (a directory of 10^7 entries) sets the allocation. The traversal is iterative, so the recursion rule holds. | Add a caller limit (entries per directory, total depth), or list in bounded batches and delete as it goes. Refuse with `limit_exceeded` before deleting anything, or state what a partial removal leaves (§2). |
| C4 | `files.cpp:176-194` | §3 "never wraps" (identities) | nit | The temporary-name serial wraps. It is documented, and a collision is caught by `create_new`. The serial is a name, not an identity. | None required. Add one line saying why wrapping is safe here. |
| C5 | `growable.hpp:32-33, 85` | §1 / §3 bounds | nit | `operator[]` and `shrink` are unchecked, unlike `View` and `Buffer`. Internal use only. | `STXLIB_REQUIRE(index < count_)`, as View does, or document "unchecked, internal". |
| C6 | `thread_pool.cpp:251-268` (`begin` returns holding `run_lock`), `:270-287` (`wait`), `:165-175` (`destroy_state` takes `run_lock`), `:227-249` (`run`) | §2 "state set for the length of an operation lives in a named scope object"; S2 "record, then fail fast" | deviation | `begin` leaves `run_lock` held until `wait`. If the pool is destroyed with a batch open, or `begin` or `run` is called again first, the calling thread deadlocks instead of failing fast. A task that calls into its own pool also deadlocks. The header states both contracts (`thread_pool.hpp:15-17,24-25`) but nothing checks them, though `batch_open` and `is_worker()` are at hand. | In `destroy_state`, `begin` and `run`: if `batch_open`, fail fast; if `is_worker()`, refuse with invalid_argument (as `float_reduce::pooled_reduce` already does). Better: `begin` returns a `PoolBatch` scope object whose destructor waits. |
| C7 | `thread_pool.cpp:192-200` | §1 "check the whole size calculation"; "bound every input-sized allocation" | nit | `sizeof(Thread) * thread_count` is not checked; it cannot overflow on 64-bit, but can on 32-bit hosts. `thread_count` has no stated maximum, and 4 MiB stacks × count is left to the host to refuse. | Bound `thread_count` (for example 4096, or processor_count × 4) and use the checked product from `core/checked.hpp`. |
| C8 | `trampoline.cpp:145-151` (`wait_until_freed`) | §5 (waiting cost); consistency with `spin_lock.hpp` | nit | `revoke` and the destructor wait for in-flight callbacks with an unbounded `yield` loop and no sleep back-off. A long callback has the revoking thread burning a core. `spin::lock` has the policy that avoids this. | Reuse `spin::lock`'s waiting policy: yield 64 times, then sleep briefly. |
| C10 | `fail_fast.cpp:99-100` → `error.cpp:94-105` → `host::demangle_type_name` (`__cxa_demangle`) | S2 / §1 (the fail-fast path) | nit (documented) | The fail-fast report allocates when the record carries an exception type. It is documented in `fail_fast.hpp:23`. It happens in shadow builds only, because the type is copied only under `STXLIB_SHADOW`. If the failure is in the allocator, the report may hang. | Keep the documentation. Optionally skip demangling when `fail_fast_depth > 1`, or for records of kind `out_of_memory`. |

Compliant as read (no finding):
- `error.cpp`, `text.cpp`, `memory.cpp`, `report.cpp`, `require.cpp`,
  `wtf8.hpp`, `checked.hpp`, `subnormal.hpp`, `float_discipline.hpp`,
  `host_failure.hpp`.
- `console.cpp`:
  - the switch at `:28` names every enumerator and falls to the fallback;
  - the input lock is held across a blocking read by design;
  - `spin_lock.hpp`'s waiting policy keeps waiters off the CPU, and §5's
    "holding the lock is the point" applies.
- `environment.cpp`: the switch at `:41` is compliant, and the read lock is
  scoped narrowly (`:94-98`).
- `process.cpp`: the exit task is copied out under the lock and run outside
  it.
- `desktop.cpp`, `entropy.cpp`, `local_time.cpp`.
- `threads.cpp`, `exception_shadow.cpp`, `shadow_frames.cpp`.
- `trampoline.cpp`: generations retire at their limit; `TrampolineVisit`
  is the scope object.
- `zones.cpp`, `civil.hpp`, `float_exact.hpp`.
  - `orient2d`/`incircle` "self-calls" are float→double overloads, not
    recursion.
- `float_reduce.hpp`.
  - `ordered_sum`/`ordered_dot` "self-calls" are View overloads.

### 5.3 src/hosted

| ID | Where | Rule | Sev | Finding | Fix |
|---|---|---|---|---|---|
| H1 | `windows/local_time_windows.cpp:48-51` (`using WindowsZoneToIana = i32(__cdecl*)(…)`), `:89-92` (`GetProcAddress` plus memcpy) | §2 "Take a foreign entry point's type from its declaration, through decltype of the declared function or a static assertion against it; never retype it by hand" | deviation (UB if wrong) | ICU's `ucal_getTimeZoneIDForWindowsID` is retyped by hand. The two static_asserts check only sizes. A signature slip (for example UChar's type, or the status pointer's) would be a call through a mismatched type, which is undefined behaviour. | Include the Windows SDK's `<icu.h>` (10.0.17134 and later), and take the type as `decltype(&ucal_getTimeZoneIDForWindowsID)`, or static_assert `std::is_same` against it. sc1's `SymbolAddress::function<F>` (WIP) already documents this pattern. |
| H2 | `posix/events_posix.cpp:51` (`std::atomic<std::atomic<u8>*> handler_target`), used by `record_event` at `:53-61` | AGENTS "state lives in stxlib_state" | deviation | A namespace-scope mutable atomic in hosted code, so each module that links STXlib statically has its own copy. The installed handler belongs to the module that called `watch`. If that module unloads while the watch is active, the handler and its target dangle. | Point the handler at `ProcessState::pending_events` through the state accessor. `process_state()` returns a static's address and is async-signal-safe. Alternatively, record `handler_target` in `ProcessState` and state the module-lifetime rule for `EventWatch`. |
| H4 | `posix/file_posix.cpp:372, 390` (`copy_file`) | §2 foreign-interface hygiene ("say what the operation leaves behind") | nit | The copy takes the source's `st_mode & 07777`, including setuid, setgid and sticky bits. cp(1) without `-p` clears setuid and setgid. Not stated in `files.hpp`. | Mask with `0777`, or document that special bits are copied. |
| H5 | `posix/children_posix.cpp:294-301` | §2 (what a failure or race leaves); §5 (cross-thread effects) | deviation | `pipe()` then `fcntl(FD_CLOEXEC)` is a race. A concurrent fork or exec in another thread (foreign code included) inherits the write end, and `read_output` then waits for that unrelated process to exit before it sees EOF. The `fcntl` results are also ignored. | Use `pipe2(…, O_CLOEXEC)` on Linux and FreeBSD. On macOS, use `POSIX_SPAWN_CLOEXEC_DEFAULT` with explicit `addinherit_np`, or hold the environment lock (already taken for the spawn) around pipe-plus-fcntl as well. Check the fcntl results. |
| H8 | `windows/file_windows.cpp:561-566` (`resolve`, `GetFinalPathNameByHandleW` loop) | addendum "check it against a limit before allocating" | nit | Capacity grows to whatever the host reports. The host bounds it (about 32,767 units), but STXlib states no bound of its own. | Cap at `maximum_path_bytes` (converted to units) and refuse beyond it. |

Compliant as read:
- `threads_posix.cpp`: every host error is classified or fails fast;
  storage is static_asserted; the guard page is set.
- `console_posix.cpp`: the `const_cast` at `:83` is required by POSIX
  `iovec`.
- `file_posix.cpp`:
  - the switches at `:42` and `:103`; `:103` names every enumerator and
    the caller maps the fallback;
  - `realpath`'s result is freed with the host's `free`, as its contract
    requires.
- `desktop_posix.cpp`, `terminal_posix.cpp`.
- `trace_posix.cpp`: the frame walk stays inside the thread's stack bounds;
  the `_Unwind_Backtrace` callback's type is checked by the compiler.
- `local_time_posix.cpp`, `clocks_posix.cpp`, `entropy_posix.cpp`,
  `environment_posix.cpp`, `c_library.cpp`, `cxx_runtime/clocks.cpp`,
  `cxx_runtime/current_exception.cpp`.
- `windows/file_windows.cpp:574-609` (`read_link`): validates the reparse
  buffer's offsets in integer arithmetic before copying.
- `children_windows.cpp:81` (`append_quoted`): not recursive (the scan hit
  was a comment).

### 5.4 src/state

| ID | Where | Rule | Sev | Finding | Fix |
|---|---|---|---|---|---|
| S1 | `allocator.cpp:82` (`<cstdlib>`), `:135-155` (`std::malloc` / `std::free`) | AGENTS "every interface it touches is treated as foreign: the host C library …"; "interface modules live under src/hosted/<family>/" | deviation (by design) | stxlib_state calls the host C allocator from `src/state/`. This follows layout 5 (the allocator in the state), but no rule records the exception. | Decision Q2 (section 8). Record the exception in AGENTS, or move the malloc backend source under `src/hosted/c_library/` and compile it into stxlib_state. |
| S2 | `allocator.cpp:236-247` (`RegistryGuard`), held across `make_room` at `:262-285` | §5 (waiting cost); consistency | nit | The tag-build registry lock busy-spins with no yield. It is held across a rehash and a backend allocation: O(capacity) work while other allocating threads spin. Tag builds (Debug) only. | Use a yield and sleep back-off. If stxlib_state must not reach `host.hpp`, inline a `sched_yield` or `SwitchToThread` equivalent, or document the choice. |
| S3 | `state.hpp:102-148` (`ThreadState`) | §1 "account for peak storage" | deviation | By field arithmetic (not measured), each thread's state is about 43 KB: 64 frames × 120 B, plus 4 shadow records of about 8 KB, plus 8 recent ErrorRecords of about 330 B. Layout 8 roughly tripled it (layout 7 frames were 32 B). As a `thread_local` of a shared library loaded at start, it is static TLS for every thread in the process, foreign threads included. No budget is stated or asserted. | State the per-thread bytes in `state.hpp` and add `static_assert(sizeof(ThreadState) <= budget)`. Decide whether 4 full shadow records are needed in release (S5 requires frames in release, not 4 snapshots). |

Compliant as read:
- `state.cpp`: `constinit` storage; the layout version is checked at
  every access.
- `allocator.cpp`:
  - the size arithmetic is checked (`:138`, `:324`);
  - tags are checked before release;
  - the mimalloc backend is barred from sanitizer builds (`:89-96`).

### 5.5 src/algorithms

| ID | Where | Rule | Sev | Finding | Fix |
|---|---|---|---|---|---|
| A1 | `stx_btree/optimal_tree.hpp:727-740` (`chain_link`), called from `:714` | §1 "Recursion over runtime-shaped data is forbidden unless a finite maximum depth is established and enforced before traversal" | **defect** (latent) | Recursion over the solved chain-interval tree. Its depth is up to the chain length: the right spine of the left half plus the left spine of the right half. That length comes from the weights, and is about n/2 for skewed (for example geometric) weights. No bound is stated or enforced. Large skewed inputs overflow the stack. The module is private; batch 3c7's maps would be its first users. | Make it iterative with an explicit stack in `BottomUpState` (the interval pairs), or enforce a maximum chain length before solving and refuse beyond it. |
| A2 | `stx_btree/optimal_tree.hpp:686` (`side * side`), `:406` (`(key_count + 1) * (key_count + 2) / 2`) | addendum "Check the whole size calculation … an unrepresentable size is a failure"; §1 "bound every input-sized allocation" | **defect** (latent) | Two quadratic size products are unchecked. Both are fed by input-derived counts: the chain length, and the key count. An overflow would allocate a small table and then index it out of bounds. There is no caller limit on the quadratic working storage (for skewed weights `bottom_up`'s chain tables are also O(n²)). | Use the checked products from `core/checked.hpp`, plus a stated maximum of keys or working bytes refused before allocating. |
| A3 | `stx_btree/optimal_tree.hpp:619-637` (`bottom_up_build`) | §1 "state the enforced limit and the stack budget per level where recursion remains" | nit | Halving recursion. Its depth is at most ⌈log2 n⌉ + 1 (≤ 65), so it is bounded, but the bound and the per-level stack are not stated. | One comment with the bound, or a `static_assert` on the frame budget. |
| A5 | `numeric_text.cpp:161-170` (`std::to_chars`) | AGENTS "every interface it touches is treated as foreign: … the host C++ library" | nit | Floating formatting is delegated to the host C++ library from outside `src/hosted/`. The standard requires to_chars to round correctly (shortest round-trip), so its output should be host-independent. Its correctness is still the host's. | Forward to audit 3 (platform variance): add to_chars round-trip vectors to the cross-host bit-identity set, or move the call behind a `cxx_runtime` backend. |
| A7 | `stx_btree/detail/node.hpp:36` (`#include <cstdlib>`) | §10 (no dead dependencies); scan2's OS-header check | nit | Nothing from `<cstdlib>` is used in the file (searched for abs, div, abort, aligned_alloc and free). A leftover of the std::abort-to-`STXLIB_REQUIRE` adaptation. | Remove the include. |
| H3 | `math/dispatch.cpp:409-415` (`std::atomic<const Kernels*> active`) | AGENTS "state lives in stxlib_state" | deviation | A per-module memo of the process-wide SIMD selection. The selection itself is in state (`simd.cpp:136-160`, `ProcessState::simd_selection`) and never changes once selected, so the per-module copies agree. No rule says derived memos may live outside the state. | Decision Q3 (section 8). Document it as a derived, write-once memo, or store the table index in `ProcessState`. |

Compliant as read:
- `precedence.cpp`:
  - certificates are validated before use;
  - the restored `pending_count` is checked (`:368`);
  - the epoch refuses at its maximum (`:411`);
  - `tree_at` is an overload, not recursion.
- `calendar.cpp`: parse indices are guarded by `digits_at`'s length checks.
- `random.cpp`, `row_height_index.cpp`.
  - `erase` and `coarsen` clamp, as documented in
    `row_height_index.hpp:148-159`.
- `numeric_text.cpp:161` and `simd.cpp:166`: the switches name every
  enumerator, followed by the fallback.
- `hash.cpp:169`: the volatile secure erase is the intended idiom.
- `simd.cpp:43`: the `xgetbv` asm, read only after OSXSAVE.
- stx_btree:
  - the four `batch.hpp` switches (`:134,212,381,633`) name all seven
    `LaneState`s and fall to `done`;
  - `optimal_tree.hpp:79` names every construction, then returns a
    refusal;
  - the atomics flagged as globals are members (`latch.hpp:236-237`,
    `latched_tree.hpp:1833`, `pooled_page_allocator.hpp:233`);
  - every new is placement new into allocator pages.
- `math/`: A1 forms are respected (see section 2).
  - The `using namespace` directives at `constants.cpp:15` and
    `kernel_support.hpp:45` are confined to the variant namespaces. No
    house-style rule forbids them.

### 5.6 tests

| ID | Where | Rule | Sev | Finding | Fix |
|---|---|---|---|---|---|
| T1 | `threads_tests.cpp:275` (`use_stack`), `stx_btree/tree_invariants.hpp:86` (`check_node`), `stx_btree/optimal_tree_test.cpp:139` (`all_trees`) | §1 recursion rule (AGENTS: "tests included") | nit | The recursion is deliberate or bounded: the stack probe by its byte argument; `check_node` by the B-tree's height; `all_trees` by small n. No bound is stated. (`reference/wide.hpp:61,266` are overloads.) | One comment per site stating the bound. |
| T2 | `death_tests.cpp:285` (`sink_state`), `platform_tests.cpp:199,225`, `test_support.hpp:17` (a function-local static) | §1 owners and lifetimes; §5 assign mutable state to a context | nit | Mutable test-harness globals. | Acceptable in tests. Name the owner in a comment, or pass a context. |

The try/catch in the tests (56 hits) is the exception tests' purpose, built
with exceptions on. Compliant.

---

## 6. Attribution by branch

| Introduced on | Findings |
|---|---|
| main `87ddedd` (batches 1–3c6) | X1, X3 (ConsoleLine, EventDeferral, RawTerminal), X4, X5, X6, X7, X9, X10, X11, I1, I2, I3, C1, C2, C3, C4, C5, C6, C7, C8, H1, H2, H3, H4, H5, H8, S1, S2, A1, A2, A3, A5, A7, T1, T2 |
| a2 `cda6fb1` | S3 (layout 8: 120-byte frames; ThreadState about 3× larger); I4 (the pair kept beside the new `GateFrame`); C10 (the reporter contract, `fail_fast.hpp:23`); X3 touches `Child` (children.hpp changed for `PathText` arguments; the flag fields predate it) |
| a3 `cfa04bb` | None. `gate.hpp`'s exception-free results are compliant; `check_no_exceptions.py` is not runnable on Neo (1.2); the appendix is the standard audited against. |

---

## 7. WIP branches (short note only)

**sc1 `claude/interfaces-platform-rest` `5fa8617`.**
- Size and base: it sits on a2 `cda6fb1`, with 44 files changed and
  +4331 lines. It adds the FreeBSD family, library/image/known-directory/
  process-info facades and their backends, plus the Windows backends.
- `check_public_headers.py` passes on its tree.
- Text scan (sampled; the new files only):
  - no `auto`, `->` or lambdas;
  - `decltype` only in a named trait (`hosted/elf/image_regions_elf.cpp:44`,
    `PointeeOf`): compliant.
- `include/stxlib/library.hpp:72-77`: `SymbolAddress::function<F>()` tells
  the caller to take `F` from the declaration with `decltype`. That is §2's
  rule, applied at the API: the right pattern, and the one H1 should follow.
- Patterns already flagged recur:
  - X1: internal Result helpers without `[[nodiscard]]` in
    `known_directories.cpp:20-116`, `process_info.cpp:38-78`,
    `library.cpp:90` and `images.cpp:52`;
  - switches to read when it is ready: `capabilities.cpp:12,91`,
    `images.cpp:25`, `known_directories.cpp:129`.
- Audit in full when it is handed in.

**sb2 `claude/appliance-c1-vm` `4a350c3` (runtime/ and appliance/shim/).**
- Separate history: no ancestor in common with stxlib main; 52 commits;
  28 C and C++ files.
- Text scan:
  - no `auto` or `->`; 2 lambda hits, both false positives (iovec arrays).
- `runtime/supervisor/stxsupervisor.cpp:104-119`:
  - process-level globals (boot config, init workspace, service registry,
    boot facts);
  - AGENTS's stxlib_state rule binds the library, not the supervisor
    program;
  - §1 and §5 would still have them in one named context object passed
    down.
- `const_cast` at the system interfaces (`boot_slots_system.cpp:43-57`,
  `system_actions.cpp:227-242,319,401`; `iovec` and `execve`): required by
  those interfaces. Compliant.
- Placement new with `std::launder` into fixed slots
  (`boot_config.cpp:208,373`, `service_registry.cpp:162-182`).
- `appliance/shim/` is C (a kernel module), and the house style's §11
  addresses C++. Which sections bind the C shim is not recorded
  (decision Q5).

---

## 8. Decisions to raise

Numbered options, recommendation first. None is assumed here.

**Q1: Tagged unions or std::variant for result and state shapes (X2).**
1. Record an appendix rule. Public result and state shapes are tagged
   unions behind named factories and named queries, the form §2 asks of
   std::variant. Private code may use std::variant. *(recommended: it
   matches the code and AGENTS)*
2. Admit std::variant in public headers, as an exception to AGENTS's
   no-std rule.
3. Leave it unstated.

**Q2: The host allocator in stxlib_state (S1).**
1. Record the exception in AGENTS. stxlib_state's allocator backend may call
   the host C allocator (or mimalloc), and nothing else in `src/state/`
   touches the host. *(recommended)*
2. Move the malloc backend's source to `src/hosted/c_library/`, compiled
   into stxlib_state.

**Q3: Data outside stxlib_state (H2, H3).**
1. Rule: write-once, derived memos of state (H3) may be kept per module,
   when documented; mutable shared data never. Move H2 into the state.
   *(recommended)*
2. No exceptions: move both into `ProcessState` (layout 9).

**Q4: Fixing stx_btree in place (A1, A2, A7).** PROVENANCE pins its files
by SHA-256 and lists "adaptation points" per file.
1. Fix in place as new adaptation points, listed in each file's header and
   in PROVENANCE. *(recommended: the 3c6 batch set this precedent)*
2. Fix in the stx_btree source, then re-copy and re-pin.
3. Leave as is, keeping the optimal trees private until 3c7, and fix then.

**Q5: House-style scope for the C kernel shim (sb2, appliance/shim/).**
1. Sections 1–10 bind; section 11 is replaced by a short C profile. *(recommended)*
2. The shim is exempt, as kernel glue under FreeBSD's style(9).

---

## 9. Ranked fix list

Ranking:
- defects first, by reachability;
- then deviations, by risk and by fix size;
- then nits, grouped.

Branch: the branch to fix on. All are main-origin unless marked.

| Rank | ID | Sev | Size | Fix in one line |
|---|---|---|---|---|
| 1 | A1 | defect | S | `chain_link` iterative (explicit stack), before batch 3c7 exposes the optimal maps. Needs Q4. |
| 2 | A2 | defect | S | Checked products at `optimal_tree.hpp:406,686`, plus a maximum key count or working bytes refused before allocating. Needs Q4. |
| 3 | C2 | defect | XS | `Path::from_posix_name` / `from_windows_name`: refuse `count > maximum_path_bytes` before escaping. |
| 4 | H1 | deviation | XS | ICU entry point type via `decltype(&ucal_getTimeZoneIDForWindowsID)` from `<icu.h>`. |
| 5 | C6 | deviation | S | Thread pool: fail fast on destroy or begin with a batch open; refuse calls from a worker; consider a `PoolBatch` scope object. |
| 6 | S3 | deviation | XS | State the ThreadState budget and static_assert it; decide release shadow-record count (a2). |
| 7 | I3 | deviation | S | `PrvOptions::max_working_bytes`, checked before allocating. |
| 8 | C3 | deviation | S | `remove_tree` limits (entries, depth) or bounded batch listing; state what a partial removal leaves. |
| 9 | X5 | deviation | S | `Growable` → `Buffer` adoption; removes the 2× peak in `read_file` and `read_output`. |
| 10 | H5 | deviation | S | `pipe2(O_CLOEXEC)` / spawn-default-cloexec; check the fcntl results. |
| 11 | H2 | deviation | XS | Signal handler reads the state's `pending_events` through the accessor; delete `handler_target`. Needs Q3. |
| 12 | X3 | deviation | M | State shapes for `Child`, `ConsoleLine`, `EventDeferral`, `RawTerminal` (enum plus factories and queries). |
| 13 | X4 | deviation | M | Refuse or document each lenient input (calendar, of_bits, numeric_text clamps, random, row estimate). |
| 14 | S1 | deviation | XS | Record the allocator exception (Q2, option 1), or move the backend file. |
| 15 | H3 | deviation | XS | Document dispatch's memo (Q3, option 1). |
| 16 | X10 | deviation | XS | State in each growing-output header why fresh storage is acceptable. |
| 17 | X1 | nit | XS | `class [[nodiscard]]` on `Status`, `Result`, `Formatted`, `Parsed`, `PrvOutcome`. |
| 18 | C8, S2 | nit | XS | One waiting policy (yield, then sleep) for trampoline revocation and the tag registry. |
| 19 | C7 | nit | XS | Bound `AtomicPool::create`'s thread count; checked product. |
| 20 | H4 | nit | XS | `copy_file`: mask special mode bits, or document. |
| 21 | X6 | nit | S | Add `.clang-format` (120 columns) and a CI format check; reflow the 295 long lines. |
| 22 | others | nit | XS | C1 stale comment; C4, A3, T1 bound comments; C5 Growable checks; A7 drop include; H8 path cap; I1 resume check; I2 static_assert; X7 discard spelling; X9 initialisers; X11 lock-order comment; C10 skip demangle on nested fail-fast; T2 test globals. |

Sizes: XS under 20 lines; S under 100; M a few files.

**After the fixes**, one M4 batch, if granted, would replace this audit's
sampled evidence with proofs:
- the census over the fixed tree, at parser level;
- `check_no_exceptions.py` over release objects;
- clang-tidy `misc-const-correctness` (A3).
