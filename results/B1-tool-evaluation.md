# B1 tool evaluation: results

Draft by seat sb3, 2026-11-13, written while phase B runs. Everything
marked **[phase B]** is filled from `results/B1-tool-evaluation/runs.jsonl`
by `b1_records.py`; nothing in those places is estimated. The plan is
`planning/stages/B1.md`; section numbers below refer to it.

## 1. What this records

B1 records, for each of the 24 benchmark functions, the distance that
remains to formally verifiable dialects (section 5.1, the owner's
definition in `decisions/2026-11-13-thesis-definition.md`). There is no
baseline and no outside comparison, and defect detection is not measured:
the mutants and probes only show that each proof is not vacuous. The gate
(FORWARD_PROGRAMME section 8) is that the distance is recorded per
function in `results/`, whatever it shows.

The record has two sides:

- **source side**: the construct census (section 5.3) and the constructs
  outside the Clight discipline, StrictC's further exclusions and house
  style (section 5.2), from `census.py` over clang 22.1.8's AST;
- **tool side**: what ESBMC, CBMC, cpp-verify and GenMC prove, reject or
  approximate at equal bounds (sections 4 and 5.4), from `run_b1.py`.

Per-function records are in `results/B1-distance/<row>.md`, the summary
table in `results/B1-distance/summary.md` and the tool-gap list in
`results/B1-distance/tool-gaps.md`.

## 2. What was run

| Item | Value |
|---|---|
| Code under test | stx_auxlib at the pin of section 2, lifted verbatim by span with SHA-256 checks (`proofs/b1/tools/lift.py`); no stx_auxlib code committed |
| Harnesses | branch `claude/verification-b1-harnesses`, head `e39e118c1fb805d23afdd30d91d158ad2ca011fd`, `proofs/b1/` |
| Census | clang 22.1.8 (`/opt/homebrew/opt/llvm@22`), census-2 at head `dbabe9a`; the census code has not changed since except for reporting where clang errors fall (`e39e118`) |
| Proof host | M4, macOS, one run at a time, one slot (GUI.Forms keeps priority) |
| ESBMC | 8.6, macOS arm64 release; solvers Z3 and Bitwuzla; rows 01-21 and 24 |
| CBMC | 6.11.0; SAT back end and cvc5; rows 01-21 and 24 |
| cpp-verify | 0.1.1 (LLVM 23.1.3 front end); rows 01, 02, 12, 13, 15 and 16, as contracts |
| GenMC | 0.20.0 in an Ubuntu arm64 VM on the M4 (decision B1-6), built on LLVM and clang 20.1.2 with libstdc++ 13; RC11 and IMM; rows 22 and 23 |
| Budget | 900 s wall clock and 16 GiB per run (the runner's RSS watchdog) |
| Runs planned | 536 (the runner's dry run at the head) |
| Phase B | **[phase B]** start and end time, m4sbrun log paths |

**Recorded deviations from the plan:**

1. GenMC runs in a VM with clang 20.1.2, not on the host with clang
   22.1.8 (decision B1-6): its runtime C library and `<atomic>` conflict
   with libc++ 22 and the macOS SDK, so rows 22 and 23 cannot be compiled
   for GenMC on the host. The census for these rows is still clang 22.1.8.
2. ESBMC's macOS release lacks clang's builtin headers; the runner puts
   the resource include directory of the LLVM it links
   (`/opt/homebrew/opt/llvm@21`) on its include path. This changes no
   semantics; it is recorded as part of ESBMC's front end in the trusted
   base.
3. ESBMC's `--memlimit` cannot be enforced on macOS (setrlimit); the 16
   GiB budget is enforced by the runner for every tool instead.
4. GenMC runs with `-disable-mm-detector`, so the memory model checked is
   the one stated (otherwise it moves RC11 programs to RA).
5. Row 22 lifts `threads.hpp` by verbatim spans (lines 60-76, 80-92 and
   124-158) instead of including the header whole, so libstdc++'s
   threading headers stay out of GenMC's input.
6. Row 24 unwinds 64 instead of the row's own loop bound: ESBMC's model of
   string length over the `std::system_error` message needs about 30
   iterations, which the smoke run reported as "bound too small". The
   unwinding assertions stay on.

## 3. Tool side

### 3.1 Outcomes per tool

**[phase B]** Per tool: the count of each result (proved, refuted,
bound-too-small, timed-out, out-of-memory, unsupported, tool-error).

### 3.2 Per row and tool

**[phase B]** Per (row, tool, configuration): the outcome at the headline
size, the largest N proved, the unbounded attempt, whether every mutant
was refuted, whether the probe was reached, annotations beyond the
contract, solver time and peak memory (section 5.4, measures 1, 4 and 6).

### 3.3 Zero-annotation proved

**[phase B]** Per tool, the rows proved with no annotation (original
proved at the headline size, mutant refuted, probe reached), over the 24
rows (section 5.4, measure 5). This fraction is the summary of the tool
side.

### 3.4 What the smoke runs already show

Smoke runs check that every flag and verdict works, at the smallest size,
with a 300 s cap and one configuration per tool. They are **sampled**, not
results; phase B replaces them. Rerun 6 (head `dbabe9a`, logs
`sb3/dev/logs/b1-smoke-1113-073933.log` and
`b1-smoke-vm-1113-083513.log`):

| Tool | Proved | Timed out (300 s) | Unsupported | Other |
|---|---|---|---|---|
| cpp-verify | 01, 02, 12, 16 | | 13, 15 | |
| ESBMC (Z3) | 01, 03, 14, 16, 18; 20 at capacity 16 (u16, u32; about 160 s each) | 02, 12, 13, 15, 19, 21; 20 at capacity 30 and with 64-bit units | 04-11, 17 | 24: bound too small (fixed: unwind 64) |
| CBMC (SAT) | | | all 27 | |
| GenMC (RC11, VM) | 22 (2 and 3 threads) | | 23 (4 batches) | |

Timeouts: rows 02, 12, 13, 15, 19 and 21 have no length sweep, so the
time is the solver's on wide multiplication and division, `__int128` and
floating point, not the length of the input; 900 s may not be enough for
all of them, and Bitwuzla, the second configuration, is the one to watch.
Row 20 grows with capacity and slot width.

### 3.5 Tool gaps found so far (smoke)

Each is what the tool named, mapped to the construct it rejects. These
are tool-side gaps (B1-5); the code is not rewritten for them.

| Tool | Rows | The tool's message | Construct | Owner of the closing change |
|---|---|---|---|---|
| cpp-verify 0.1.1 | 13 | unsupported C++ type in verification: `calendar_detail::CivilDay` | a struct return type (C18) | tool: aggregate types in cpp-verify; code: return through out-parameters |
| cpp-verify 0.1.1 | 15 | unsupported C++ type in verification: `detail::Product` | a struct return type (C18) | as row 13 |
| ESBMC 8.6 (abstract C++ library) | 06, 07, 08, 09, 10, 11 | no member named `in_place_index` in namespace `std` | `std::variant` construction by index (C9, C10) | tool: the model lacks `std::in_place_index`; diagnostic after phase B with `--no-abstracted-cpp-includes` |
| ESBMC 8.6 | 07, 08 | no viable conversion from `char` to `basic_string_view<char>` | `std::string_view` model (C10) | tool |
| ESBMC 8.6 | 04, 05 | no member named `numeric_limits` in namespace `std` | `std::numeric_limits` (C10) | tool; row 01 lifts the same lines and is proved, and row 02 lifts row 05's and reaches the solver, so the gap depends on which headers the row's unit includes (to confirm in the diagnostic) |
| ESBMC 8.6 | 17 | no member named `as_writable_bytes` in namespace `std` | `std::as_writable_bytes` (C10) | tool |
| CBMC 6.11 | all | `line 0: parse error` inside the SDK's libc++ headers | the C++ standard library as shipped with the host | tool: CBMC's C++ front end; CBMC parses trivial C++ on the host |
| GenMC 0.20 (VM) | 23 | unknown type name `pthread_key_t`, `pthread_once_t`; undeclared `pthread_cond_wait` | libstdc++'s threading layer (`<mutex>`, `<memory>`) over POSIX keys, once and condition variables (C12) | tool: GenMC's runtime headers; decided to leave row 23 unsupported for B1 (models of `unique_ptr`, `variant` and `mutex` would change what is verified) |

**[phase B]** The full list, with every configuration, is generated into
`results/B1-distance/tool-gaps.md`.

### 3.6 Bound-effect configuration (after phase B)

Owner direction of 2026-11-13 (`decisions/2026-11-13-root-failsafe-bound-
effect.md`): arithmetic is an effect with stated bounds, not control flow.
Rows 02, 12, 13 and 21 get a second harness, `effect.cpp`, under the
config `bound-effect`: each arithmetic result on a lifted line is replaced
by any value within its stated bound (`//@ abstract`, listed in the run's
report), so the run verifies control flow and the definedness of what stays
exact. A time-out there is a control-flow result.

| Row | Abstractions | What the configuration checks | Mutant |
|---|---|---|---|
| 02 | 2 (quotient, product) | the division is reached only with `left != 0` | m2: the guard removed |
| 12 | 5 | P0 of what stays exact (branches, linear steps) | none: no control-flow property beyond P0 |
| 13 | 7 | P0; the month is 1-12 (from `shifted_month` in [0, 11] through the branch) | m1, as in the treatment |
| 21 | 11, with `sincos_core.hpp` lifted so its index mask stays exact | the table index in [0, 256); conversions to float defined | m1, as in the treatment |

Not applied: row 15 (straight-line modular arithmetic, kept as a solver
measure), row 19 (no arithmetic effect on its reachable lifted lines: tags,
alignment and offsets are control and memory), row 20 (its comparisons and
counts are its control flow).

**[phase B, then the run]** Results per row and tool.

Each bound is a numeric obligation, established outside the run:

- exhaustive, done (sb3, Python, 2026-11-13): row 13's `year_of_era`,
  `day_of_year`, `shifted_month` and `day` over the 146097 values of
  `day_of_era`; row 12's `day_of_year`, `day_of_era` and result over
  their operands' ranges;
- by identity, to discharge: the floor-division bounds (`era`,
  `day_of_era` in row 13, `year_of_era` in row 12);
- exhaustive, to run: row 21's |r| <= 2^-4 over the 2^32 floats (a
  compiled enumeration on the M4), and the table's 256 entries in [-1, 1].
  Row 21's numeric accuracy (P4) is already exhaustive in stx_auxlib
  (`math.hpp:24-27`);
- from the types: row 02's two bounds.

Found while writing it: row 21's treatment leaves `kernel_constants`
undefined (declared `extern` in `constants.hpp`, defined in
`constants.cpp`, which is not lifted), so the tools see arbitrary
constants in `sincos_step`. P0 is still checked over every value, but a
spurious failure or a slower proof is possible. To check after phase B by
lifting the definition. The bound-effect harness abstracts every use of
the constants.

## 4. Source side: the distance (census-2)

Clang 22.1.8, 24 rows, 105 distinct functions (a function used by several
rows counted once):

| Column | Functions | Entries | Status counted |
|---|---|---|---|
| Clight discipline | 57 | 59 | distance |
| StrictC's further exclusions | 3 | 3 | distance |
| House style | 0 | 0 | distance |
| cpp-verify 0.1.1 subset | 81 | 124 | tool gap (tool side) |

48 functions have no source-side distance. The three StrictC entries are
counted as calls through a function pointer, in `text::integer_prefix`,
`text::whole` (`src/text.cpp`) and `call_once_slow`
(`src/hosted/threads.cpp`). Checked by hand against the source, only
`call_once_slow`'s is one (`entry(context)`, line 194, inherent to its job);
the other two are dependent calls inside template patterns that census.py
counts by mistake (section 4.1, defect 1). Only two functions have more
than one Clight entry: `destroy_state` and `create` (row 23). House style
counts nothing: no escaping local address, no change of the
floating-point environment, and no write to an input that crosses as a
read-only type, as far as the census's syntactic rules see (section 5.3
states what they miss).

Row 24's clang errors fall on harness lines only (the census lifts without
the harness's lock substitution); the lifted `acquire` parses whole, so its
census is recorded as it is, not substituted.

### 4.1 Census defects found by checking records by hand

Rows 01, 10, 11, 12, 22, 23 and 24 were checked against the stx_auxlib
source at `08c8132`. The Clight entries, the exception entries, the
concurrency entries and the input-mutation entries checked are right. Five
defects were found. None touches the Clight or house-style counts; they
are to be fixed in `census.py` and re-counted (census-3, one M4 run) after
phase B:

1. **Dependent calls counted as function-pointer calls (C6).** A call in a
   template pattern whose callee is still unresolved
   (`Parsed<Integer>::failure`, `std::from_chars`) falls into the census's
   catch-all branch. StrictC's column is then 3 functions where it should
   be 1.
2. **Template patterns attributed to namespace scope (C9).** The 4
   distinct templates defined in the lifted spans (`Prefix`,
   `integer_prefix` and `whole` in `src/text.cpp`, rows 10 and 11; one at
   `vector_count.hpp:33`, row 20) are counted, but under `<namespace
   scope>`, not under the template's own function.
3. **Out-of-line member functions named without their class**, for
   example `stx_auxlib::parse@src/paths.cpp:58` for `Path::parse`; the
   place keeps every name unique.
4. **Value-preserving literal conversions counted as value-changing
   (C16).** An integer literal converted to an unsigned type of the same
   width (`month <= 2`, row 12) is counted. The status is recorded only, so
   no count of distance changes.
5. **cpp-verify's column against cpp-verify's runs.** The census counted
   every call of a library template member (`size`, `data`, `move`,
   `std::numeric_limits<...>::max`) as outside cpp-verify's stated subset
   ("templates"): 64 of the 66 functions with that gap had it only that
   way. cpp-verify itself proved rows 01 and 02, whose lifted lines call
   `std::numeric_limits<std::size_t>::max()`. Conversely, it rejected rows
   13 and 15 for struct types ("unsupported C++ type in verification:
   `calendar_detail::CivilDay`", "`detail::Product`"), which its release
   notes do not list and the census did not count.
   **Rule (decided by the coordinator, 2026-11-13):** a tool gap is
   measured from the tool's behaviour, not from its release notes. In
   cpp-verify's column, C9 counts only templates defined in the code
   under test (patterns in the lifted spans and calls of them); uses of
   library templates are recorded under C9 and C10 and not counted; a
   function that returns a struct (class) type is a gap, as cpp-verify's
   own messages name it. This fixes both directions of the mismatch:
   rows 01 and 02 lose a gap the tool does not have, and rows 13 and 15
   gain the one it reports.

The per-function table is `results/B1-distance/summary.md`. The constructs
behind each count, their lines, the entries listed beside the counts
(permitted by house style, advisory, not decidable from the AST) and the
closing change for each gap are in `results/B1-distance/<row>.md`,
generated from census-2's `census/<row>.json`. The cpp-verify part of the
tool-gap list, from the census: templates in 67 functions (see defect 5),
member functions in 48, range-`for`, floating point and exceptions in 3
each, standard containers in 1.

## 5. Closing changes

For each gap, the record names who would close it (section 5.5):

- **code**: a rewrite in the STXlib successor that keeps the contract; for
  the Clight entries, hoisting side effects and nested calls into their
  own statements, and returning failures as values instead of throwing;
- **tool**: a change in the tool (cpp-verify's member functions, templates
  and aggregate types; ESBMC's library models; CBMC's C++ front end;
  GenMC's POSIX runtime);
- **none**: inherent to the function's job (concurrency in rows 22 and 23,
  the foreign exception in row 24; `call_once_slow`'s StrictC entry, if
  census-2's record shows it is the call through the caller's function).

**[phase B]** Counts per owner, from the records.

## 6. Threats to validity

- The same seat wrote the harnesses and the census rules. Mitigation: the
  census is mechanical over the AST, lifting is verbatim and hashed, and
  the coordinator is to review the harness diff (section 5.5).
- The 24 rows were fixed before any tool ran; a row changed after the
  first results is recorded with its reason (rows 22, 23 and 24 above:
  lifting, models and unwind, none changing the property).
- Environment models (rows 19, 22, 23, 24) are labelled in the harness
  and counted by the lifter; a proof that leans on a model is a proof
  about that model.
- The census's syntactic rules can miss an escape or a write through an
  alias; a missed escape can still show in ESBMC's and CBMC's pointer
  checks, a missed write cannot (section 5.3).
- Smoke results (section 3.4) are sampled; only phase B's are results.
- GenMC's rows were compiled by clang 20.1.2, not the pin (deviation 1).
- The census names an out-of-line member function by its namespace
  without its class (for example `stx_auxlib::parse@src/paths.cpp:58` is
  `Path::parse`); the place makes each name unique, so no count changes.
  To fix in `census.py` after phase B.

## 7. After phase B

1. The bound-effect configuration (section 3.6) and census-3 (section
   4.1) in one commit, then their runs.
2. One diagnostic run of ESBMC with `--no-abstracted-cpp-includes` on rows
   04-11 and 17; if it changes verdicts, it becomes a recorded second
   configuration.
3. Generate the records, the summary and the tool-gap list from census-2
   and `runs.jsonl` with `b1_records.py`, and fill the **[phase B]**
   places here.
4. Propose the D16 answer from the numbers.
