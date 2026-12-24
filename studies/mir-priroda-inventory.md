# MIR: interface inventory of STX.Build (Priroda, the LLVM-bound stages, the inspector, the judges)

2026-12-23. Read-only study: text search and reading only, nothing compiled, built, run or changed in either repository. Purpose: let MIR, the total compiler system that replaces the Clang pipeline, take Priroda (as its instruction-ordering and register-allocation service) and the inspector (as part of its forensics) without rediscovery.

Conventions. `path:line` cites the file on the branch named; where no branch is named the file is on `main` of `~/Developer/stx_build`. `notes:` means `~/Developer/work/stx_build/notes` (branch `stx_build`, head dfa35b3). **Observed** statements are read from code or records. Statements marked *Inference* are mine.

## 0. Heads read

| Ref | Head | Date | Subject | Relation |
|---|---|---|---|---|
| main | 0c7cd14 | 2026-12-23 | the owner's charter, a README, the licence; inspector docs to docs/ | carries `priroda/` = `priroda/stalls` f6ce4f5 exactly (only `AGENTS.md` differs); no gate, allocator or requests code |
| compiler | 23db11b | 2026-12-23 07:32 | log LLVM's weak copy edges and copy bias; let LLVM order regions Priroda does not win | base of patches, layout, registers, requests; forked from f42cf6f |
| patches | 19a3bd6 | 16:04 | prove the private compiler on the patched base | ⊃ compiler, and registers up to 23e5e1c (allocator v2) |
| layout | 1d64db2 | 20:47 | **Unfinished**: the fixed judge (tally), as left when the owner stopped the coder | ⊃ patches |
| registers | 0acc28b | 20:47 | **Unfinished**: priced operations and the repair fix, as left when the owner stopped the coder | ⊃ compiler; most complete gate and allocators (v1, v2, v3) |
| requests | af8daf3 | 19:37 | document the repeat check, fixed-register readers | ⊃ patches, layout a2daafd, registers up to 27bffd6 |
| fences | b6ee4d0 | 00:21 | visits that join a trace late get a trace of their own | 2 commits on f42cf6f; the fence map |
| sim | 93c7dd6 | 07:08 | read micro-op trace lines, name what a full queue waits on | forked at compiler's 03708f1; gem5 stall reader |
| priroda/stalls | f6ce4f5 | 2026-12-22 | let a caller link sites that belong next to each other | the engine every compiler branch links (compiler f87105a "Link the engine at a named commit") |

The work branches do not contain `priroda/`; `bootstrap/tools/compiler.py` links an engine built elsewhere (registers:bootstrap/tools/compiler.py:146). The gate (`scheduler/llvm/gate.*`), the allocators and `budget.*` exist only on compiler-descended branches; the most complete copy is `registers`. `main` holds an older `scheduler/llvm/ready_bridge.cpp` (439 lines) and no gate.

---

## 1. Priroda (`priroda/`, = priroda/stalls f6ce4f5)

### 1.1 Public headers (`priroda/include/stx_priroda/`)

| Header | Lines | Declares |
|---|---|---|
| encoder.hpp | 200 | `Tick`=u64, `Count`=u32, limits `maximum_sites`=4,000,000, `maximum_operands`=16,000,000, `maximum_charge`=10¹² (:9–13); `enum Architecture {arm64, x86_64, arm64_line, x86_64_line}` (:21); `Bank {none, integer, vector, unknown}` (:22); `Kind {compute, multiply, divide, load, store, decision, branch, marker, call, fixed_call, opaque, cut, ordered_call, external_call}` (:23–26); `Budget {integer_values, vector_values, issue, memory}` and `budget(Architecture)` (:27–33); `Site`, `Gap`, `Value`, `constant` (:35–38); `Operation {kind, bank, inputs_end, charge}` (:40–45); `Tape {parameters, code, operands, exports; append()}` (:50–57); `Pressure {integer, vector, unresolved}` (:59–63); `Work` (:65–75); `Wait {none, issue, memory_port, heavy_unit, operand, memory_order, control, drain}` (:77); `Moment` per-site timeline (:79–90); `Summary` (:92–107); `Refusal` (:109–112); `Price {finish, delta}`, `Sensitivity {hidden_extra, recoverable}`, `Quote`, `Inventory`, `Interval` variants (:113–127); `class Encoder` immutable index with `summary, at, live, limits, move, move_pressure, carried, same_piece, split, call_price, edge, extend, retime, sensitivity, replace_piece, ticker` (:135–198) |
| program.hpp | 88 | `Function`, `Effects {ordered, independent}`, `Contract {identity, result, effects}`, `Binding {call, callee}`, `FunctionCost {local, expanded, invocations}` (:8–28); `class Program`: `add(Contract, Tape, bindings)`, `select(root)`, `cost`, `visits`, quotes `move/substitute/extend/retime/edge/split/replace_piece`, `representative` (:35–64); 4096-slot direct-address dictionary that "never proves equality" (:83–85) |
| image.hpp | 23 | `Document {Program, labels}`; `class Image { byte_limit = 512 MiB; pack; open }` — "A versioned, address-free query image" (:13–21) |
| flow.hpp | 13 | `architecture(name)`, `label(Kind)`, `load_flow`, `read_flow`, `read_image`, `write_image` (:7–12) |
| bound.hpp | 97 | `Visits {least, greatest}` (:8–18); `Bound {lower, optional above}` — upper below lower unrepresentable, absent = unknown (:23–36); composition `across_drain, overlapping(path), wait_for_both, either_path, repeat` (:42–53), overflow throws (:38–39); `Claim {time, peak, stretch}` (:57–61); `fits`, `excess`, `on_line` (:64–69); `eviction_lower`=2, `eviction_upper`=6 (:74–75); `charged` (:79); `worsens`, `improves` = design rules 1–2 (:81–95) |
| ready.hpp | 188 | `dispatch::Lane {ordinary, memory, product}`, `Service {lane, minimum=1, padding, demand}`, `Dates {minimum, padded}`, `ReadyRow`, `Candidate {site, raises_excess, continues_group}`, `Priority` with total order `before` (:10–44, :93–101); `class Ready` streaming cursor: `follow, restart, price, issue, join, release, launched, finish, floor` (:49–84); slot rule `start` (:113–120) |
| residency.hpp | 59 | `Version`, `Holding {integer, vector}` register-ticks; `class Residency`: `reset(arch, sites, operands, through)`, `incoming, define, read, retain, start, opens_excess, issue, live, peak, cost` (:9–58) |
| dispatch.hpp | 96 | `capacity`=29 sites, `input_capacity`=16, `maximum_delay`=2²⁰ (:10–12); `Failure` (:14–16); `Policy {longest, conserve, slack}` (:21); `Entry`, `Interface`, `Order` (:23–43); `class Scene {prepare, prepare_scope, schedule}` bit-mask dispatcher (:51–93) |
| order.hpp | 176 | `stalls::horizon`=2³¹ (:11); `Flow {plain, gate, drain}` (:16); `Row {lane, flow, bank, endless, minimum, padding}` (:18–28); `Edge {value, reader, holds}` (:34–38); `LiveIn {bank, arrival}` (:40–44); `no_exit`, `LiveOut {value, exit, demand, holds}` (:52–58); `Link {first, second}` (:66–69); `Graph {architecture, rows, edges, live_in, live_out, links, through, exits, open, long_delay, relief}` (:73–93); `maximum_levels`=4, `maximum_passes`=25, `attention`=4, `strand_sites`=150 (:99–107); `Grain {automatic, site, repeated, block}` (:112); `Audit` (:114–137); `Decision {order, before, after}` (:139–147); `class Planner { order(Graph, Grain); audit() }` (:152–174) |
| stalls.hpp | 78 | `fence(Kind)`; `probe` (long-clock stand-in for an unbounded delay) (:8–14); `class Extract` (tape → per-window `Graph`) (:18–42); `Proposal`; `plan`, `propose`, `exits_later`, `rearranged`, `price` over a whole tape (:44–76) |
| blocks.hpp | 205 | `block_sites`=64, `block_inputs`=16 (:11–12); `Window` (indexed graph) (:23–88); `Block` strand summary {sites, inputs, outputs, effects, time Bound, swell, change} (:96–108); max-plus `Delay` with `unreached`=−2⁶⁰ (:111–115); `Blocks {single, cut, delay}` (:119–203) |
| hierarchy.hpp | 98 | `Frames`, `Storage {resident, save_across_calls}`, `Depth {islands, strands}`, `Price {elapsed, peak, frames}`, `Level`, `Record` (per body: original/minimum/inherited/micro/regions/strands/selected prices, `Bound cost`, order) (:12–67); `Solution`, `Hint`; `solve(Program, hints, Storage, Depth)` bottom-up (:81–85); `Expansion`, `expand` bounded diagnostic replay (:87–97) |

Libraries (priroda/CMakeLists.txt:16–23): `stx_priroda` (encoder, program, image, flow) ← `stx_priroda_dispatch` (dispatch, ready, residency) ← `stx_priroda_stalls` (bound, window, blocks, reserve, order, stalls) ← `stx_priroda_hierarchy` (regions, hierarchy, expand, bounds, validate). Installed as CMake package `STX::stx_priroda*` (:30–32). Private headers: src/regions.hpp, src/reserve.hpp, src/shelf.hpp.

### 1.2 Input representations

Priroda has three input forms, all LLVM-free.

**A. The ordered stream (`Tape`, encoder.hpp:47–57).** Parameters (one `Bank` each) take the first value ids; operation *i* defines value `parameters.size()+i` (also for a void result); `inputs_end` is an exclusive end in the shared `operands` array; operands must be earlier values or `constant` (enforced, encoder.cpp:294–296); `exports` stay live to the last gap. Each operation has `Kind`, result `Bank`, and an explicit integer `charge`. Dependencies are implicit: data by operand; memory by the encoder's conservative rule "All reads wait for earlier writes. Each store waits for prior memory accesses" (docs/format.md:5); control: "A branch holds later starts until its completion" (:5); a surviving call is a drain (:7). Text form `stx.flow.1` (docs/format.md:20–36): `body LABEL CONTRACT EFFECT RESULT PARAMETERS` / `KIND BANK CHARGE [@CHILD] [INPUT…]` / `end [OUTPUT]`, banks `i v u -`, `_` immediate.

**B. The window graph (`stalls::Graph`, order.hpp:73–93)**, which the compiler uses. One `Row` per instruction in incoming order with `Lane`, `Flow` (plain/gate/drain), result `Bank` (memory lane without bank = store), `endless` (no known upper cost), `minimum` and `padding` ticks. `Edge {value, reader, holds}`: values below the row count are row results, later values are live-ins; `holds` keeps the register until the reader starts (:30–38). `LiveIn {bank, arrival Dates}`; `LiveOut {value, exit, demand, holds}` — each exit's cost is its latest wanted value plus the work that follows on that path; each inner branch is an exit (:46–58). `Link` pairs to be kept adjacent (:60–69). `through` = pressure of values live across but not named; `open` = non-drain work follows; `long_delay` = stand-in for unknown delay (0 derives it); `relief` (published budgets only).

**C. The ready-queue cursor (`dispatch::Ready`, ready.hpp:46–84)**: caller-owned `ReadyRow` array (service, available dates, tail dates); `follow(producer, consumer)` once per completion edge in reverse topological order; `price(Candidate)` → `Priority`; `issue` / `join` / `release`. With `Residency` for the live-value ledger (residency.hpp:15–31; docs/ready.md:19–25).

Costs are caller-supplied. Defaults in the clients:

| Client | Ordinary | Multiply | Divide | Load | Store | Source |
|---|---|---|---|---|---|---|
| inspector `.flow` export | 1 | 3 | 12 | 8 | 2 | docs/format.md:34; docs/model.md:19–27 |
| IR stage (binder) | 1 | 3 (Mul, FMul) | 12 (U/SDiv, U/SRem, FDiv) | 4 per 64-byte line, padding 1 per line | 1 per line, padding 0 | registers:bootstrap/llvm/binder.cpp:15–39 |
| machine stage (ready_bridge) | 1 | 3 (MUL, IMUL, MADD, MSUB, SMUL, UMUL) | 12 (SDIV, UDIV, IDIV, DIV) | 4 per 64-byte line, padding 1 per line | 1 per line | registers:scheduler/llvm/ready_bridge.cpp:290–318 |
| machine study (machine/) | 1 | 3 | 12 | [4, 300] per line, nominal 8 | [1, 300], nominal 2 | machine/MODEL.md:23, :39 |

Bundled, call, terminator, inline-asm, ordered, atomic, volatile, read-modify-write and multi-memoperand instructions get no price; their regions are left to LLVM (ready_bridge.cpp:295–304; scheduler/README.md:23). A may-alias normal memory edge gives the writer +1 padding (ready_bridge.cpp:649–654). A conditional-branch input producer gets demand ≥ 1 (ready_bridge.cpp:322–336).

### 1.3 Outputs

| Entry point | Returns |
|---|---|
| `Encoder` queries | `Quote = Price{finish, delta} | Refusal`; `Sensitivity{hidden_extra H, recoverable R}`; exact one-change response `visits × max(−R, d − D − H)` (docs/format.md:62–70) |
| `stalls::Planner::order` | `Decision{order: new position → incoming row, empty = unchanged; before, after: Claim}`; storage valid to next call (order.hpp:139–147); `Audit` totals (:114–137) |
| `stalls::propose` | `Proposal{order, before, after, audit}`, kept only if it improves (stalls.hpp:60–63) |
| `dispatch::Scene::schedule` | `Order{sites[29], length, finish, peak} | Failure` (dispatch.hpp:38–45) |
| `Ready` | `Priority` per candidate; `Dates` per issue; `finish()` both clocks |
| `hierarchy::solve` | `Solution{Program, Record per body}`; `Record.cost` is the `Bound` callers use (hierarchy.hpp:39–73) |

### 1.4 Image format

Magic `{'P','R','I','R','O','D','A',3}` — version 3 (priroda/src/image.cpp:9, written :175, checked :259). "The version 3 image retains the tape and cached query geometry. It encodes IDs and slack as unsigned variable-length integers, stores a prior record reference for identical geometry, and retains each body contract and call bindings separately. It has a version, capacity checks and a transfer-damage checksum. The checksum provides no authentication." (docs/format.md:74). Limits: 4M sites or parameters, 16M input occurrences, 262,144 bodies, 2 MiB input line, 512 MiB flow or image, 10¹² ticks per site (:76). File extension `.dna` in examples (README.md:26–32). Measured: 891 Clang TUs, 1,853,216 block records sharing 407,178 Arm64 encodings, 105.3 MB of images; warm call-move query 9.42 ns vs 131.58 ns full replay (README.md:67).

### 1.5 The budgets and every number

`budget()` (priroda/src/encoder.cpp:273–283), `Budget{integer_values, vector_values, issue, memory}`:

| Budget | Integer | Vector | Issue/tick | Memory/tick | Source / meaning |
|---|---|---|---|---|---|
| `arm64` (published) | 8 | 8 | 2 | 1 | encoder.cpp:275; docs/format.md:9–16 adds store starts 1, multiply-or-divide starts 1 |
| `x86_64` (published) | 6 | 4 | 4 | 2 | encoder.cpp:276; same table |
| `arm64_line` | 28 | 32 | 1 | 1 | encoder.cpp:277–279: "Of 31 integer registers the platform, frame and link registers are spoken for" |
| `x86_64_line` | 14 | 16 | 1 | 1 | encoder.cpp:278–280: "On x86-64 it is the stack and frame pointers of 16" |

Further numbers used by the engine and its clients:

| Number | Value | Where |
|---|---|---|
| Heavy unit | multiply and divide share one, one start per tick | encoder.cpp:142–172 (`heavy`) |
| Eviction | 2 ticks lower, 6 upper, per value beyond budget | bound.hpp:74–75; gate.hpp:43 |
| Callee-preserved across a call | Arm64 line: 10 integer (x19–x28), 8 vector (low 64 bits of v8–v15); x86-64 line: 5 integer, 0 vector ("only the ones Linux and macOS preserve") | registers:scheduler/llvm/gate.cpp:118–125 |
| Accounting line | 64 bytes ("one common 64-byte accounting unit") | ready_bridge.cpp:290; binder.cpp:34 |
| Requests line budget | 512 lines × 64 B (smallest L1D of the Arm64 family: Cortex-A72 32 KiB) | requests:bootstrap/llvm/requests.hpp:106–109; requests:docs/requests.md:42–50 |
| Measured cache facts | A72 L1D 32 KiB 2-way 64 B; M4 E-core L1D 64 KiB/128 B; M4 P-core L1D 128 KiB/128 B | requests:docs/requests.md:44–48 |
| L1I model | 3-way, 256-set, 64 B (A72, 48 KiB) | layout:bootstrap/layout/fetch.cpp:10–12; DESIGN.md:153 |
| Line widths used by machine study | 128 B Arm64 (M4), 64 B x86-64 | machine/MODEL.md:39 |
| Window sizes, real chips | M1 ~330 retire entries, ~623 renames (Dougall Johnson); A72 ~128 "from memory, unchecked" | notes:planning/IDEAS-2026-12-23.md:32, :213 |
| Measured region sizes | 4.2 instructions per machine region; 5.0 per IR window | notes:planning/DESIGN.md:173 |
| Allocator price table (unfinished, 0acc28b) | A72: issue 3, store 1, load 1 retire / 4 latency, ALU 0.5 / 1, callee-saved pair 1; M4: issue 8, store 0.5, load 0.33 / 3.0, ALU 0.15, move 0.9, recompute 1.0, callee-saved 0.42; M4 store→reload same slot 3.75 cycles | registers:docs/registers.md:116–127 |
| Engine work limits | `maximum_passes` 25, `maximum_levels` 4, `attention` 4, `strand_sites` 150, `horizon` 2³¹; blocks ≤ 64 sites, ≤ 16 inputs; dispatcher ≤ 29 sites, 16 inputs, 1,305 operand occurrences, 45 exports, charges ≤ 2²⁰ | order.hpp:11, :99–107; blocks.hpp:11–12; docs/dispatch.md:58 |
| Encoder | sparse table over blocks of 32 gaps; dictionary 4096 slots | encoder.cpp:11; program.hpp:85 |

No store-buffer size, load-queue size or port count beyond issue/memory/heavy appears anywhere in the code or records (searched). *Inference*: the engine's machine is "issue width + memory starts + one heavy unit + conservative memory order + branch gate + drain at calls", nothing more.

### 1.6 Algorithms, complexity, invariants

| Algorithm | Where | Complexity (as stated) | Invariants |
|---|---|---|---|
| Encoder: prefix P / suffix S per gap; joined pieces across each removable call; bypass range-maximum; pressure sparse table | priroda/DESIGN.md:13–21; encoder.cpp | linear sweeps plus O((N+E) log N) for the latency-replacement index; one call-move query is a fixed number of table lookups (DESIGN.md:17–21; README.md:63) | queries are independent and allocation-free; positions refer to the unedited baseline (encoder.hpp:132–134) |
| Two clocks (minimum and padded) | ready.hpp:113–173 | O(1) per price and per issue | both clocks follow the same choices; slack caps any hint (ready.hpp:127–134); "A stall already absorbed by the whole stream does not penalize the next consumer again" (docs/ready.md:11) |
| Ready priority | ready.hpp:93–101 | O(1) | order: earliest launch, then continues_group, then protected launch, then longer remaining, then lower incoming index — "An exact tie keeps incoming order even if the queue is reversed" |
| Residency ledger | residency.hpp; docs/ready.md:21–25 | constant-time `opens_excess`; commit updates only the values read | last reader found by count + XOR of reader indices; register-ticks on both clocks; saturates |
| Dispatcher (29-site scene) | dispatch.hpp; docs/dispatch.md:28–42 | ≤ 435 candidate visits for 29 ops; no heap | one commitment per operation; policies longest/conserve/slack |
| Stall planner | order.cpp; docs/stalls.md:41–53 | each pass linear in sites and edges apart from one sort and a log in the queue and storage ledger; ≤ 25 passes (order.hpp:95–100) | quick exit when at lower bound on both clocks and within budget (stalls.md:47; order.cpp:644–651, :1027–1028); two base sequences (incoming, Sethi–Ullman depth-first) (order.cpp:464–467); `Reserve`: "No choice can lead into a corner, and nothing is undone" (reserve.hpp:6–11); if non-drain work follows, nothing beyond may see a later date (stalls.md:53); links closed after search, linear in edges (order.cpp:1106–1110) |
| Strand blocks ("stall level") | blocks.hpp; stalls.md:31–37, :51 | summary costs (inputs+1) sweeps per block, constant per site by the 64/16 limits (blocks.hpp:9–12) | max-plus summary exact for the block in isolation, checked by slot replay (stalls.md:35); a block opens whole, reserves its registers, then runs site by site (stalls.md:37) |
| Bounds | bound.hpp; stalls.md:15–29 | O(1) | rule 3 composition; overflow throws, never becomes unknown (bound.hpp:38–39) |
| Hierarchy | hierarchy.cpp; docs/hierarchy.md:21–31 | one topological sweep, explicit stack (5,000-call chain) | children before parents, child solved once; adoption only on strict improvement; `semantic_permission: false` |
| Lower bound / certificates | bounds.cpp; hierarchy.md:39–41 | — | floor((m−1)/c) resource argument; `finish_certified`, `joint_certified` |
| Frames | hierarchy.md:43–59 | one sum and one peak per body per bank | `edge_pairs = max(0, L − max(0, K − P))`, proved optimal for that boundary policy, checked by tests/frame_oracle.hpp |
| Lean proofs | priroda/proof/ (1,398 lines with certify.py) | — | `accepted_equivalent`, `issue_sound`, `frontier_safe`, `dispatch_safe`, `run_rename`, `body_sound`, alias and miss lemmas (proof/Priroda.lean:8–28) — legality of permutations that only cross commuting operations |

### 1.7 Determinism

"Use one planner per thread. The result depends on the graph alone." (order.hpp:151); "Exact ties keep incoming order" (DESIGN rule 5); dictionary collisions never prove equality (program.hpp:83–85); the gate sorts reads canonically because the engine's answer may depend on edge order (registers:scheduler/llvm/gate.cpp:614–616). Measured: two reshaped Clangs built separately had the same SHA-256 (notes:planning/DESIGN.md:133).

### 1.8 Tools, tests, build, size

- Installed tools: `stx-priroda` (modes `encode`, `flow`, `inspect`, `ticker`, `query`, `revise`; queries `summary limits move split piece retime extend edge replace`; src/main.cpp:157–186, :249–273), `stx-dispatch`, `stx-hierarchy` (flags `--body --verify --frames --save --guide --strands`) (CMakeLists.txt:41–43, :67–74). Bench executables (not installed): priroda-bench, -corpus, -queries, -million, -recover, -nested, -forest, -stalls, -windows.
- Tests (CMakeLists.txt:27–97): replay, program, image, ready, dispatch, dispatch-mixed, hierarchy, order, stalls-check {summaries, levels, arm64, x86_64}, nested-sample, forest-sample/-frames, recover-first, dispatch-sample/-open; Python CLI tests hierarchy-commands, commands, dispatch-commands.
- Build: C++20 (no extensions), CMake ≥ 3.20, optional Python ≥ 3.9 for tests, `STX_SANITIZE` (ASan+UBSan), MSVC `/W4` or `-Wall -Wextra -Wconversion -Wshadow -pedantic` (CMakeLists.txt:1–15). "There is no LLVM dependency in this repository." (README.md:19).
- Size (main, text files only): C++ public headers 1,321 + sources 6,950 = 8,271 lines; tests 2,711; bench 3,292; Lean proofs and certifier 1,398; docs 739; 21,320 lines of text in `priroda/` excluding PDF/JSON/CSV/archives.

---

## 2. The LLVM-bound parts

### 2.1 Overlays versus our own code

Overlays of LLVM sources: exactly four files, patched as text at build time and compiled via `-ivfsoverlay`, never committed as copies (registers:bootstrap/tools/compiler.py:88–125). Each `replace` requires its anchor exactly once (compiler.py:17–19).

| LLVM file | Patch | Defined by |
|---|---|---|
| llvm/lib/CodeGen/MachineScheduler.cpp | `stx_llvm::Region` around `ScheduleDAGMILive::schedule`; pressure tables off when Priroda supplies pressure; `pickNode` follows `stx_llvm::pick` when Priroda owns the region; `tryCandidate` hook | registers:scheduler/tools/build.py:23–52 |
| llvm/lib/CodeGen/MachineSink.cpp | skip instructions marked raised (study only); `release(MF)` at end | compiler.py:32–40 |
| llvm/lib/CodeGen/TargetPassConfig.cpp | allocator recorder/assignment/greedy-with-filter/report | compiler.py:43–60 |
| clang/lib/CodeGen/BackendUtil.cpp | `stx_boot::Scope`; `stx_boot::reshape(*TheModule, *TM)` after the optimization pipeline when codegen is required | compiler.py:22–29 |

Source patches (not overlays): seven Clang/LLVM source fixes applied by `git apply` without fuzz to build the "patched base" (patches:bootstrap/patches/README.md; patches:bootstrap/tools/base.py:1–20). They are workload fixes, not compiler logic.

Our own code linked into the private Clang (compiler.py:127): scheduler/llvm `ready_bridge, gate, study, registers, budget` and bootstrap/llvm `network, bounds, proofs, folds, lives, binder, windows, sinking, branches, shaper` (+ `requests` on requests). LLVM-include count per file (registers branch):

| LLVM-free (0 LLVM includes) | Calls LLVM APIs |
|---|---|
| scheduler/llvm/gate.{hpp,cpp} (517+1,267), budget.{hpp,cpp} (160+1,266), boundary.hpp (forward-declares llvm::Function only), study.{hpp,cpp}, detached.cpp; bootstrap/llvm/network.{hpp,cpp}, bounds.{hpp,cpp}, folds.cpp, index.hpp, windows.hpp, sinking.hpp, branches.hpp, shaper.hpp; machine/window.{hpp,cpp} | scheduler/llvm/ready_bridge.cpp (1,220; 11 includes), registers.cpp (4,897; 43); bootstrap/llvm/shaper.cpp (833; 11), binder (467; 9), proofs (139; 17), lives (310; 5), branches.cpp, sinking.cpp, windows.cpp, collect.cpp, folds.hpp; requests (requests branch, 759); machine/llvm/bridge.cpp (808; 12) |

*Inference*: `gate.cpp` and `budget.cpp` are already the re-hostable cores of the machine ordering and of the third allocator. Everything with LLVM includes is adapter code that builds their inputs from MachineInstr / LiveIntervals / IR.

### 2.2 Algorithms of ours, stated without LLVM

**(a) Demand shaping (IR stage, `STX_SHAPING=demands`).** Input per module: the call graph condensed into SCCs (bootstrap/llvm/network.hpp:54–57); per function the CFG condensed likewise; per block the windows between fixed operations, priced by Priroda; callee bounds from the same module, or from the cross-object index (static work, chain, depth, incoming calls, flags per symbol; native-endian, private; bootstrap/llvm/index.hpp:12–28; registers:docs/registers.md:136); block frequencies as visits per entry in 1/65536 fixed point (network.hpp:34–42), for priority and reports only. Computation: blocks solved from the exits back, so a value's demand is the remaining chain of work waiting for it; a use on a path that may not be taken adds nothing to the lower number; a use around a loop makes the upper unknown (registers:bootstrap/METHOD.md:52; DESIGN rule 3). A finished function is a `Bound`: lower = cheapest entry→return path in issue slots, upper = dearest path run apart, unknown if a loop, recursion, unknown call or ordered/bulk effect lies on a returning path; "No trip counts are proved yet, so every loop is open" (METHOD.md:50). Output: per block two `Demand{least, optional most}` — on values leaving the block and on arguments of its calls — written as 4-operand metadata `stx.ready` on the terminator (registers:bootstrap/llvm/shaper.cpp:500–506, :711) and read by the machine stage (`downstream`, shaper.cpp:792–808; scheduler/llvm/boundary.hpp:17–30). A demand ranks; it never permits a move.

**(b) The d order (machine stage, `STX_READY=live`, source `slide`).** Input per scheduling region (gate.hpp:232–299): sites with `Service`; value versions with `Bank`, reads, definitions, retained (live-out) values; carried pressure of values passing through; `require(from, to, completion)` dependences; `drain` (calls); `branch`; `home` block numbers along a path; `want(site, exit, demand)`; `unbounded`; `link`/`offer` pairs; `line` numbers for accesses known to share a 64-byte line; `weak(before, after)` — the copy-coalescing preferences of LLVM's DAG; `end(site, top)` — copies from/into physical registers. Computation: eager buncher → backwards placement → slide (see e) → price → judge against the incoming order. Price (gate.hpp:30–40): `finish{minimum, padded}`, per-bank peak, `work` (instructions to each exit), `evictions`, `returns` (to a line; below one tick, tie-breaker only). Judge (gate.hpp:82–93): rules 1–2; peaks cut to budget; work rising on any exit refused; fewer at same price wins; relief only on published budgets. Evictions are counted but **not priced by default** ("evictions" study only), because the pre-allocation count did not track real spills (registers:scheduler/llvm/study.hpp:19–24; registers:bootstrap/METHOD.md:68). A plan that wins is still refused if it costs the allocator more moves than LLVM's order (44aa145); a region whose plan does not win is ordered by LLVM's own strategy (study.hpp:25–30). Before an improved verdict the route is checked against every `require` edge, linear in sites + edges (gate.hpp:297–302), fixing review H1. Output: a permutation (`route`) and `Decision`. Re-hosting needs: the region DAG with completion/order edges, value versions per bank, live-out set, live-through count, physical-register copy ends, coalescing preferences, pairable accesses, fusion pairs, call/branch positions, per-block demand.

**(c) The allocators (Arm64 only, `STX_REGISTERS`).** Common inputs: the line order (instructions in block layout order, slot-indexed); loop tree (tiles) with the function body as root; blocks with estimated visits per entry; per value: live interval, defs and uses, register class → bank and width in units, rematerialisable flag, copy partners with weights; fixed physical registers and reserved registers; call positions and register masks (callee-saved set; masks that preserve a caller-saved register add it to the budget across that call); critical edges and whether they can be split; EH pads; lane-tracked sub-ranges. LLVM supplies legality through AllocationOrder, LiveRegMatrix, register classes, sub-registers, tied operands, and the machinery: InlineSpiller, SplitKit, VirtRegRewriter, reMaterialize, stack slots (registers:docs/registers.md:139–143, :424–430).

| Version | Algorithm | Output |
|---|---|---|
| v1 `own` | line-order queue; free legal register preferring copy partners; when none free, give up the value whose spill code is fewest instructions weighted by visits, then furthest next use; split into blocks, then spill (docs/registers.md:381–401) | assignment per virtual register |
| v2 `loops` | Callahan–Koblenz hierarchical by loop tiles: split edges, one piece per tile, through-pieces owned by the parent, tiles allocated innermost first with physical registers, parent prefers child's register at edges; spill code only on tile edges (`inside` = 0) (docs/registers.md:211–329) | assignment + edge copies |
| v3 `budget` | per tile with its children in full and grandchildren as curves; per value a **minimum cut** over places with two binaries (in register, memory valid), costs raise/store weighted by visits; Lagrangian prices λ per point (budget) and μ per grandchild, Polyak steps, 16 steps (8 for curves), Boykov–Kolmogorov flow warm-started (Kohli–Torr); repair lowers cheapest at over-budget points; curve per bank h = 0…31 (GPR) / 0…32 (FP) computed at full callee-saved count; root sweeps callee-saved count m; up pass then down pass; binding top-down, retries lower the budget on failing regions, fourth try splits (docs/registers.md:25–191). Solver interface `stx_budget::Problem{points, budget[], weight[], values[], grandchildren[]}` → `Plan{feasible, lower, upper, in_register[][], invalid[][], through_units[]}` (scheduler/llvm/budget.hpp:21–108) — LLVM-free | per place residence, lower and upper bound, forced moves |

**(d) Early requests (`STX_REQUESTS`, requests branch).** Input per simple load: its address expression followed through arithmetic, PHIs, selects; dominator tree, post-dominance (rule 11), loop membership, "repeats" (cycles not named by the loop tree); alias answers against stores and calls on the way; may-not-return instructions and a dereferenceability proof; volatile/atomic/fences; live values where the load's value would be held and calls held across (Arm64 preserved 10 + 8); lines touched between (each access its size in lines + 2; calls of known longest path 4 lines per tick; other calls exceed the budget). Origin classes computed / carried / enclosed (requests:bootstrap/llvm/requests.hpp:22–35, :37–53; requests:docs/requests.md). Limits: 1,024 steps, 64 blocks, 32 between-blocks (requests.hpp:120–123). Output: the load (with its address arithmetic) moved to the earliest legal point inside the safe lead; only moves that cross a block or a call are made.

**(e) The eager buncher and the slide.** Buncher (registers:scheduler/llvm/gate.cpp:869–875; gate.hpp:182–187): forward pass binding offered pairs into "cars" by kind in order of value — copy beside the instruction its weak edge names or beside its call (can vanish), LDP/STP pair (one instruction), SUB beside CMP of the same operands, LLVM macro-fusion pair (adjacency only, never free); a car has ≤ 4 members; a bind is refused if a site is already bound on that side, if the car would exceed four, if an edge inside runs backwards, or if a third instruction would have to sit between members (cycle check by Kahn's walk over cars, gate.cpp:823–825). Backwards placement: last consumer first, each instruction as late as its readers allow, copies into physical registers last, copies from them first (gate.hpp:476–481). Slide (gate.cpp:1072–1080): move one unit (instruction or car), or two or three side by side, to a neighbouring place, keep only if the price falls; budget four attempts per instruction, spent where the pressure score is highest; exact ties keep the current order. Slide price (gate.cpp:760–764): line finish (second of a merging pair takes no tick) + one move per broken copy preference + a save and a reload per value the budget or a call evicts. Inputs and outputs as in (b).

### 2.3 Status

| Piece | State | Evidence |
|---|---|---|
| Patched base (7 source fixes) | finished, measured, byte judge passed | −0.52% instructions, −0.87% cycles over 12 rounds (DESIGN.md:189) |
| Function order from call counts (`--order-file`) | finished, measured, build option | −1.91% cycles, −0.07% instr on 12 files; −1.31% on 6 held-out (DESIGN.md:147–166) |
| Demand shaping + d order (buncher, backwards, slide) | finished, measured, behind switches `STX_SHAPING=demands STX_READY=live`; not on by default (the judges need cycles no worse than stock beyond noise, and the cycles are not settled) | −0.23% retired instructions (se 0.03), cycles +0.45% (0.11) vs renamed stock +0.29% (DESIGN.md:131–134) |
| Sinking work to the one exit that needs it | finished | "changes nothing measurable" (DESIGN.md:127) |
| Astra planner machine order | measured, off | +0.19% instructions (DESIGN.md:123, :127) |
| IR windows and branch paths | measured, off by default; LLVM's later passes undo them | DESIGN.md:104–112; REVIEW M1 |
| Raising above branches (two-starts model) | failed | +4.25% instructions, +1.33% cycles (DESIGN.md:100) |
| Allocator v1 `own` | failed | +1.32% retired with LLVM's order (DESIGN.md:135) |
| Allocator v2 `loops` | static only, target not met | reloads below greedy, spills +47%, copies +19%, static +1.14%; run time not measured (DESIGN.md:136; registers.md:349–371) |
| Allocator v3 `budget` | static only; last commit unfinished and unreviewed | weighted with saves −0.4%, spills 3× greedy, +2.24% static, 8.6× compile time; greedy at or under bound in 629 functions (DESIGN.md:137; registers.md:193–209; 0acc28b) |
| Early requests | measured, off | cycles −0.14%, instructions +0.01% → rule 11 fails (DESIGN.md:141–145) |
| Stall level (strands) | never runs on real code (strands start at 150 sites; regions are 4–5) | REVIEW M4 |
| Fence map | priced on the disproved two-start model; ranking withdrawn, repeated-load list stands | REVIEW H3; DESIGN.md:187 |
| Legality check of routes | present in gate (`check`) on registers | gate.hpp:297–302 |
| Rule 8 (later passes keep the order) | not implemented beyond MachineSink hook | REVIEW M1 |
| Engine rule 2 | engine's published-budget `relief` still encodes the superseded reading; line budgets charge evictions | REVIEW M3; bound.hpp:81–95 |

---

## 3. The inspector (`src/`, `tools/`, `bench/`, `docs/`)

| Component | Extracts / does | Format | LLVM-bound? |
|---|---|---|---|
| `stx-extract` (src/extract.cpp, 397) | per function, per site: op, kind, bank, bits, uses, block, source file/line/column from optimized IR | JSONL facts, `{"format":1,"function","sites":[…]}` (extract.cpp:353) | yes (reads IR) |
| `stx-flow` (src/flow.cpp, 597) | lowers SSA identities, path visits, direct-call bindings | `stx.flow.1` text (docs/format.md:20–36) | yes (reads IR) |
| `stx-count` (src/count.cpp, 126) | instruments blocks with ordinals matching stx-flow; 56-bit input fingerprint in the profile hash field | llvm-profdata text counters (docs/recursive.md:23–37) | yes |
| recorder (src/record.cpp, 36) | first invocation of one leaf: block entries, load/store addresses | event trace on fd 2 (docs/model.md:6) | runtime hook only |
| tools/stx/graph.py | windows of 1–4,096 events (default 512) as DAGs with data, memory, guard, cut edges | `stx.region.1` JSON | no |
| tools/stx/geometry.py | max-plus input→output delay matrices; composition by + along, max at joins | JSON | no |
| tools/stx/context.py, inventory.py | facts that cross a cut: live inputs, through values, outputs | JSON | no |
| tools/stx/rollup.py, tools/recursive.py | collapse measured call SCCs; propagate exclusive costs; reconcile per sample | `summary.json`, `observed.jsonl`, `nested.json` (recursive.md:15–19) | no |
| tools/stx/repetition.py | repeated work: visits − entries lower bound, weighted by local price (recursive.md:47) | JSON | no |
| tools/stx/branches.py, explore.py | static CFG, structural path examples, HTML ticker | HTML | no |
| tools/dna.py | drives stx-flow + stx-priroda for price queries | Priroda images | no (orchestration) |
| fence map (fences branch: src/fences.cpp 1,215, fence_graph 682+127, fence_unit 612+122, tools/fences.py 300) | prices each block with one kind of fence released (alias, calls, markers, branches, registers…), ranks fences, names source lines; `compiler` vs `person` verdict; `repeated_load` by work (fences:docs/fences.md) | report.txt, ranked.json | partly: legality questions (alias, isSafeToSpeculativelyExecute) are LLVM's |
| gem5 stall reader (sim branch: bootstrap/sim/stalls.py 436, compare_stalls.py) | each stalled cycle charged to one instruction; per-core comparison; costliest pairs | stalls.json | no (reads gem5 traces) |
| emitted-code checks (machine/tools/reload.py, check_reload.py, relink.py, survey.py) | source counterfactuals checked on the built compiler; relinked comparisons | JSON | yes (drives LLVM tools) |

Analyses that are independent of LLVM in principle: nested costs (bounds up, demand down, SCC roll-up), repeated-work lower bound, max-plus region summaries, cut inventories, fence pricing given a graph and legality answers, refactor recommendations (the `person` fences, the ratio rule of IDEAS idea 10), the stall reader, the far-touch/LRU layout counts. LLVM-bound: only the extractors (IR → facts/flow), the counter instrumentation, and the legality oracles. Known defect: the fence map defaults to `Architecture::arm64` (published budget) and the old `improves` (fences:src/fences.cpp:110, :1127; fence_graph.cpp:612), so its savings and order are withdrawn (REVIEW H3).

---

## 4. Judges and measurement tools

| Tool | Branch:path | Input | Output | Notes |
|---|---|---|---|---|
| Three rounds (byte judge, full) | bootstrap/tools/rounds.py (158–167) | stock Ninja tree, compiler path | round 1 stock, 2 shaping compiler builds Clang, 3 the round-2 Clang builds Clang; equal paths, fixed epoch, ccache off | options `-O3`, targets AArch64;X86, assertions off (layout:bootstrap/tools/rounds.py:16–23) |
| Products comparison | bootstrap/tools/products.py (237); rounds_cmp.py; layout/manifest.py | three Ninja graphs | SHA-256 and byte comparison of every output, symlinks, bin entries | "Correct" judge: 3,563 outputs identical (DESIGN.md:116) |
| Byte judge on 12 files | layout:bootstrap/tools/judge_base.py `bytes` | SPEC JSON {stock, measure, compilers{path, env}} | SHA-256 per object per compiler | env cleared of `STX_`/`CMAKE_`, compiler's own switches added (judge_base.py:9–17) |
| Counting judge | judge_base.py `count`/`report`; layout/judge.py; tally/tally.py | compilers, rounds, seed | per-record instructions, cycles (via launcher), clean flag | 12 files: Lex/Lexer, Lex/PPExpressions, Basic/Diagnostic, Parse/ParseExpr, CodeGen/CGExpr, Support/APInt, Analysis/ValueTracking, IR/Verifier, CodeGen/MachineScheduler, AST/Decl, Sema/SemaStmt, MC/MCAssembler (tally.py:34); shuffled, two at a time |
| Launchers | bootstrap/tools/count_driver.cpp; tally/tally_launch.cpp | the real compiler | rusage counters before reap; tally: `rusage_info_v6` incl. P-core counts, energy, machine busy ticks (tally_launch.cpp:1–7) | **macOS only** (libproc, mach) |
| Measure lock | `/Volumes/Storage/priroda/measure.lock`; guard.py; measure.sh; tally.sh | — | guarded builds SIGSTOP while the lock exists; judges wait for no foreign compiler/linker/ninja (tally 15 s, layout 180 s quiet) | notes:results/m4-2026-12-23/requests/guard.py:1–15; AGENTS.md:125 |
| Layout controls | layout/relink.sh | a tree | relinks `same`, `rev`, `p2112` (2064-byte pad → 2112 shift), `order`, `order-p2112` | noise floor: layout alone moves cycles up to 0.25% (notes:experiments/repeats/RESULTS.md, Noise) |
| Function order from calls | layout/calls.cpp (recorder, `-finstrument-functions-after-inlining`), layout/layout.py `c3-CAP` (Ottoni–Maher call-chain clustering, 256 KiB), `density`, `first`, `loggap`; ties by stock address | edges (callee, site, count), first-entry order, trace windows | ld64 `-order_file`, digest-checked | layout.py:1–22; calls.cpp:1–10; **ld64/Mach-O specific** |
| Store summaries / far counts | layout/fetch.cpp `segments`, `count`, `compose` | trace, layout | LRU stack-distance histograms at 64/128 B lines and 4/16 KiB pages, A72 L1I model; per-region store summaries composed along the sequence equal the direct count | fetch.cpp:1–20; DESIGN.md:152 |
| Allocator judge | registers:bootstrap/study/registers_judge.py | builds | weighted spills, reloads, copies, recomputations | lock-aware |
| gem5 | sim:bootstrap/sim/machine.py | program | `inorder` (Minor 2-wide), `ooo2`, `ooo8` (O3) cores; patched Minor page-crossing (REVIEW L5) | not yet run to completion (IDEAS:215) |

Known defects:
- **Run-to-run cycle drift.** "between two different binaries, cycle differences move between separate runs by more than one run's standard error. Instruction counts repeat to 0.01%, and two copies of the same binary agree." (DESIGN.md:195). Renamed stock moved cycles +0.29% (IDEAS B6, :38). Cause identified in tally: a binary's file pages are placed in physical memory once when written, so one run measures one placement (layout:bootstrap/tally/README.md:22–24). Fix (unfinished, layout 1d64db2): fresh byte copies per round (3), shuffled order, P-core counters, thermal note; a single run's standard error is admissible only after the three-run chi-square spread test passes (README.md:40–44). Not yet shown to pass.
- The old judge holds one placement per run (`TALLY_FIXED=1` reproduces it).
- All launchers, layout, lock and sampling tools are macOS/ld64-specific; the Pi 4 has no counter tooling (IDEAS B2, :29–30).
- Static weights are LLVM estimates; the index has no block counts (registers.md:135).

---

## 5. The owner's rules and statements (verbatim, notes:planning/DESIGN.md)

Copied programmatically from notes:planning/DESIGN.md (head dfa35b3); every line is the file's own text, prefixed by its line number. Lines 3–51 are the section "The owner's design (2026-12-22, verbatim)" with its later verbatim additions; lines 53–57 "The owner's theory"; lines 77–96 "Rules". The judges (191–201) bind any stage too and are included.

### The owner's design

- DESIGN.md:3 — The owner's words come first and win over everything below them.
- DESIGN.md:5 — ## The owner's design (2026-12-22, verbatim)
- DESIGN.md:7

  > priroda is the innermost component. it zips through the assembly to find locally optimal configurations. its the responsibility of the parent to eliminate aliases and ensure that fences or intervals are really important, like branches and unbounded delay loads. the parent system, stx analysis, has a lot of chores. it performs arbitrarily many permutations on valid and more optimal scheduling options, but it too is supposed to be informed by information that helps reduce that complexity- since we solve bottom to top, the bottom work is already done, so those functions become bound costs. not bound upper. bound lower, sometimes upper. and then that can be moved around as a node at the higher level. some of what analysis does is inform priroda, and some of it involves us. as in if run on gui.forms for example, it could emit recommendations for a refactor that is intelligent and moves instructions around for better optimality.

- DESIGN.md:9

  > so the wins start by more holistically figuring out the actual meaningful anchors and thus having a larger block for optimization. it also helps if the system we call priroda not only works at the instruction level but at a more macro level which is not instruction by instruction but rather stall by stall, so that blocks of work are intelligently treatable as individual nodes for rearrangement. thus there's a permutation system involved that does produce more ideal assembly. this is the premise.

- DESIGN.md:11

  > it also eliminates a great source of nondeterminism in the choice of instructions, which helps make builds more deterministically reliable.

- DESIGN.md:13 — After the first full build came out doing 4.2% more instructions (2026-12-23):
- DESIGN.md:15

  > we treated paths that cram instructions as efficient. but that wasn't my goal. my goal was to ensure that there is a continually sequential non-parallel work order that is maximally ordered for efficiency, and to let the processor figure out the rest.

- DESIGN.md:17

  > suppose our re-ordering disregards the utility of minimizing evictions? [...] we acted like we'ld never have to evict.

- DESIGN.md:19 — On what a stall is (2026-12-23):
- DESIGN.md:21

  > when we talk about stalls, we're talking at the wrong depth of the abstraction. and most stalls in practice are pipeline stalls. we are talking about pipeline stalls. we are talking about where the tracing marks an event where something waits on a cost.

- DESIGN.md:23 — On register assignment (2026-12-23), after the machine order was found to leave 705 more copies for LLVM's allocator: "oh. lllvm assigns registers now. well no wonder it failed. you're listening to llvm." Asked whether Priroda should assign registers itself on Arm64, replacing LLVM's register allocator: "Yes, own registers". From the first message of the project: "Our system consumes test.mir, performs its own scheduling and register allocation, and produces modified MIR."
- DESIGN.md:25 — On how Priroda should order (2026-12-23), approved for a trial ("sure, try it."):
- DESIGN.md:27

  > what if Priroda was capable of treating the entire graph as one thing, and we're just failing to represent reducible work correctly? [...] it builds backwards from the function exit/hop out, and says "this is ideal" at the end, and then does so backwards in further chunks to the beginning of the function, and its not a case of telling it about whats ideal. its a case of sliding the expensive things one step at a time away from or towards the end or around in their local neighborhood to reduce the overall cost, and furthermore, properly accounting for what actually happens, beginning to end?

- DESIGN.md:29

  > the thing is, what this provides is also a continual cost-pressure assessment. thats a goal. because when there's more local pressure, we try moving local problems around more

- DESIGN.md:31

  > now we need a forward pass called an eager buncher. what this does is identify clusterable pairs and then turns them into essentially one rail car from the perspective downstream. copy reducing zipper

- DESIGN.md:33

  > real cpus are not sequential. they are budget-constrained transport, with multiple stages of this. any optimization of any sequence of operations is not for the cpu. it is for the cache system AND the cpu.

- DESIGN.md:35 — After the first allocator lost in loops (2026-12-23), asked whether to rebuild it bottom-up by loops, inner loops solved first with their register cost passed up: "Rebuild bottom-up".
- DESIGN.md:37 — Earlier in the same project:
- DESIGN.md:39

  > we ask how can we settle- result in the final state- with the least amount of work.

- DESIGN.md:41

  > its gotta be good and its gotta go REALLY fast [...] we rearrange the macro permutation across so many states and for each we also know the budget at micro and we just pick what we want and then the function is solved and then we solve all functions bottom up and factor their costs in recursively

- DESIGN.md:43

  > i asked you to let llvm tell us whats legal and let priroda do the scheduling.

- DESIGN.md:45

  > we anticipate delay, and absorb it in such a way that the downstream cascade will work equally well if it is large or small [...] bound the safe minimum behavior.

- DESIGN.md:47

  > for what remains, in the very rare case there are exactly two choices and they are both uncertain and each is equal in cost and time, we just dont select- the one that was first remains first.

- DESIGN.md:49

  > as with gui.forms simd, our MIR is not configurable to target specific cpus

- DESIGN.md:51

  > priroda doesnt target chips. we target one build close neough to optimal to be very good on a better chip but not degraded on a lesser one. so its one rule for every platform.


### The owner's theory

- DESIGN.md:53 — ## The owner's theory (2026-12-23, verbatim)
- DESIGN.md:55

  > in the end, it wound up being Nash equilibria. the statistical majority of instructions contest for priority, and only a two way pass that first accumulates costs from the bottom and then strategically unwinds traffic from the top had any chance and even it was a case of intrinsically compressing a graph. this is my theory at this point.

- DESIGN.md:57

  > id say the reason the greedy sometimes wins is that our amoritization schedule isnt actually fully correct yet. it may mean that the cost to retire something isnt priced in. it may also ignore a small difference between time for different kinds of fundemental ops.


### Rules

- DESIGN.md:77 — ## Rules
- DESIGN.md:79 — 1. A new order is committed only when its price beats the price of the order it replaces. Equal means unchanged, and unchanged means what LLVM itself would have done there, not the order before LLVM's scheduler ran. Keeping the order from before its scheduler broke 226 of 266 copy hints on twelve Clang files.
- DESIGN.md:80 — 2. A comparison uses both bounds. The lower cost must not rise, the upper cost must not rise, and at least one of them, or the peak of live values, must fall. Live values are judged per register bank:
- DESIGN.md:81 —    - Inside the budget, the peak may rise freely. Registers that exist are there to be used.
- DESIGN.md:82 —    - Outside the budget, every value that does not fit is charged as an eviction (rule 12), and the times are compared with that charge in them. A time that ignores missing registers is not a real time.
- DESIGN.md:83 —    An unknown upper cost never counts as an improvement. When both upper costs are unknown, the finish with a stated long delay must not rise either.
- DESIGN.md:84 — 3. Bounds compose. Pieces separated by a fence that drains the clock add. Pieces that may overlap do not: use the longest dependent path as the lower cost. Work that waits for several inputs takes the largest of each bound. Where control takes one of several paths, the lower cost is the smallest and the upper cost the largest. A bounded number of visits multiplies. One unknown upper cost makes the parent's upper cost unknown, and leaves the lower cost intact.
- DESIGN.md:85 — 4. Solve children first and once. A parent never expands a child to decide where it goes.
- DESIGN.md:86 — 5. The result is a function of the input program alone. No address, hash order, clock, thread or environment may influence a choice. Exact ties keep incoming order.
- DESIGN.md:87 — 6. Legality comes from LLVM's own analyses. A fence is removed only by a proof, never by a likelihood.
- DESIGN.md:88 — 7. A likelihood, such as a block frequency, may set priority or weight a report. It never permits a move, and it never lets one path pay for another: across a branch, no exit may get later. This wins over rule 2: an order that makes an exit later is refused even if it is the only one that fits the registers.
- DESIGN.md:90 — 8. A priced order must survive to the final code. LLVM's later passes can undo one, as its machine sinking pass did with raised work. Every pass after ours is checked for this.
- DESIGN.md:91 — 9. One build per platform. The budget is what every chip of that platform can be counted on to have. An order is good when it is very good on a better chip and no worse on a lesser one. No chip is named, detected or tuned for anywhere.
- DESIGN.md:93 — 10. Work is priced. The order is one sequential line of work: each instruction takes its own place in it, and nothing is free because a slot beside it looks empty. How much runs at once is the processor's business.
- DESIGN.md:94 — 11. No path does more work than before. Work may move up above a branch only if every way out needs it. Work that only one way out needs moves down to it, which removes work from the others, unless that makes the way out that needs it later. Rule 7 wins there. Work is counted in machine instructions wherever they are known. In LLVM's earlier form an operation that normally folds into another is not counted.
- DESIGN.md:95 — 12. Evictions are priced. A value that no longer fits costs a save and a reload, at the visits of the places they would run. Values that only pass through a window occupy registers there. Leaving a cache line and coming back to it later has a small price of its own, below one tick, so it decides only between orders that are otherwise equal. Orders equal in this too stay as they were.
- DESIGN.md:96 — 13. LLVM's preferences are inputs, not noise. Besides the edges that make an order legal, LLVM's scheduler carries what it knows about the steps after it: weak edges that keep a copy where the register allocator can remove it, a bias that keeps copies of physical registers at the ends of a region, and clusters of accesses that merge. An order may break one only where the price includes what breaking it costs: a register move, a split pair.

### Judges

- DESIGN.md:191 — ## Judges
- DESIGN.md:193 — - **On by default:** a stage is on only if real programs built with it run no more instructions than stock and no more cycles than stock beyond the measured noise, on at least one judge, and lose on none. A model price is never enough.
- DESIGN.md:194 — - **Legal:** before anything moves, the chosen order is checked against every edge. A violation stops the compiler.
- DESIGN.md:195 — - **Repeats:** between two different binaries, cycle differences move between separate runs by more than one run's standard error. Instruction counts repeat to 0.01%, and two copies of the same binary agree. A cycle difference between compilers counts only if it holds across separate runs.
- DESIGN.md:196 — - **Inputs:** the output depends on the source, the flags and the nested-cost table, which is a declared input with its digest recorded. Study switches are for studies and are off in every default build.
- DESIGN.md:198 — - **Correct:** the reshaped Clang rebuilds Clang byte for byte.
- DESIGN.md:199 — - **Deterministic:** two runs of the shaping compiler over the same input give identical objects.
- DESIGN.md:200 — - **Less work, fewer stalls on wide hardware:** the M4, on a full Clang build with nothing else running.
- DESIGN.md:201 — - **Better order:** one build, run unchanged on a better chip and a lesser one of the same platform, against LLVM's build for that platform. It must win or tie on both. For Arm64 that is the M4 and the Pi 4 (Cortex-A72). For x86-64 it is the NUC, and a lesser chip is still to be found.

Other verbatim owner statements recorded beside these and binding on the back end: "Yes, own registers"; "Rebuild bottom-up"; "compilers dont have perfect forecasting. so we dont really know when to transition behavior or forecast uncertainty." and "design it so that it can hold a larger state engine that aware a budget must be shared across two levels, and optimize against that with the lowering and raising as part of the graph." (registers:docs/registers.md:3, :5, :27). AGENTS.md hard boundaries (AGENTS.md:120–127): C++20; one build per platform; deterministic output; no Clang or heavy processing on the laptop and no builds while `measure.lock` exists; "A model result is not a measurement."

---

## 6. What "one build per platform, never targeting chips" fixes

**Observed.**
- Rule 9 and the owner: no chip "named, detected or tuned for anywhere" (DESIGN.md:91, :49–51). The judge pairs: Arm64 = M4 and Pi 4 (Cortex-A72); x86-64 = the NUC, lesser chip "still to be found" (DESIGN.md:201). The NUC is an i7-1165G7 (docs/inspector.md:60).
- Register file implied by the line budgets: Arm64 28 of 31 GPRs (x18 platform, x29 frame, x30 link excluded) and 32 vector; x86-64 14 of 16 GPRs (rsp, rbp excluded) and 16 vector (encoder.cpp:277–280).
- Callee-saved set used: Arm64 x19–x28 and the low 64 bits of v8–v15 (gate.cpp:119–122; requests.hpp:111–113); x86-64 5 integer, 0 vector, "only the ones Linux and macOS preserve" (gate.cpp:120–123).
- Instruction forms the buncher prices: LDP/STP pairs, SUB+CMP merge, macro-fusion pairs (gate.hpp:182–187).
- The family's smallest store sets the requests budget: 512 × 64 B (A72 L1D 32 KiB) (requests.md:42–50). Layout candidates were chosen at the A72's 48 KB instruction cache (DESIGN.md:153).
- Measured builds: native `arm64-apple-macosx` with no `-mcpu`/`-march` in the CMake options (layout:bootstrap/tools/rounds.py:16–23); tests use `arm64-apple-macosx26.0.0` (bootstrap/tests/kernel.ll:1) and generate for `apple-m1` and `cortex-a53` (layout:bootstrap/tests/run.py:418–419). x86-64 code was generated on the M4 from frozen bitcode; there was no native x86 Clang performance comparison (docs/recursive.md:51; scheduler/README.md:59).
- GUI.Forms' SIMD rule, which the owner ties to MIR ("as with gui.forms simd, our MIR is not configurable to target specific cpus", DESIGN.md:49): one 128-bit tier (SSE2 on x86-64, NEON on arm64, "both the architecture's baseline"), an optional runtime-selected AVX2+FMA 256-bit tier, "There is no AVX without AVX2, no SSE4 tier and no AVX-512 tier (owner, 2026-11-01)" (~/Developer/stxlib/include/stxlib/simd.hpp:9–15); Armv8.1 LSE atomics are detected at run time, not assumed (simd.hpp:57); stx_skia ships at "the compiler's baseline, SSE2 on x86-64 and NEON on arm64" (~/Developer/stx/stx_skia/docs/ISA_PROFILES.md:3).

*Inference* — the baselines these imply:

| Platform | Baseline ISA | Registers counted | Not assumed | Reason |
|---|---|---|---|---|
| AArch64 | Armv8.0-A + AdvSIMD/FP (mandatory) | 28 GPR, 32 V; callee-saved x19–x28, d8–d15 (64-bit) | LSE (v8.1), RCpc, dot product, FP16, SVE/SVE2, SME, pointer auth | the lesser chip is Cortex-A72 (v8.0); x18 excluded because Apple and Windows reserve it, so one budget fits every OS; LSE is runtime-detected in STXlib |
| x86-64 | x86-64 baseline (v1: SSE2) | 14 GPR, 16 XMM; callee-saved rbx, r12–r15 | SSE3/SSSE3/SSE4.x, AVX, AVX2, FMA (compiler-wide), AVX-512 and its 32 registers and masks, APX's 32 GPRs | 16 vector registers is the SSE2/AVX register count; owner's tier rule; 0 callee-saved XMM is the SysV/Win64 intersection (Win64 preserves xmm6–15, SysV none) |

Conflicts to resolve for MIR: (1) the measured Arm64 builds used Clang's macOS default CPU (*inference*: apple-m1, i.e. above v8.0), so no measured binary was built at the baseline the rules imply; (2) the NUC supports AVX-512 (*inference* from the i7-1165G7 model) and must not be the reason it is used; (3) x86-64 Windows (RAVEN is Win11 ARM64; COLDSTONE offline) has no judge in these records.

---

## Interfaces MIR's back end must supply to Priroda

1. **Per region, the `stalls::Graph`** (order.hpp:71–93) or, equivalently, the `stx_gate::Planner` description sequence (gate.hpp:236–296): rows in incoming order with `Lane`, `Flow`, result `Bank`, `minimum`/`padding` ticks, `endless`; value versions (one per definition) with reads before definitions; `Edge{value, reader, holds}` including order-only edges; live-ins with arrival dates; live-outs per exit with demand; carried pressure of untouched live-through values; exits including each inner branch.
2. **Legality as explicit edges.** Every data, anti, output, memory (after alias proof), call, ordered-effect and control constraint as a `require(from, to, completion)` edge. Priroda never infers legality; the route is checked against these edges before commit (gate.hpp:297–302).
3. **Service classes** per instruction: lane, minimum and padded ticks per 64-byte line for memory, 3/12 for multiply/divide, 1 otherwise; unpriced kinds (calls, atomics, volatile, RMW, inline asm, bundles) must end the window or be drains.
4. **Register facts per value**: bank and width in units; fixed/physical registers at region ends (`end(site, top)`); copy-coalescing preferences (`weak`); call positions with the callee-saved count per bank across them.
5. **Pairing and fusion offers** (`offer(first, second, Car, vanishes)`): pairable loads/stores, flag-setting subtraction + compare, fusion pairs, copies that vanish.
6. **Memory line identities** (`line(site, number)`) for accesses known to share an object line.
7. **Demands from the level above** (boundary.hpp:17–30): per block, `Demand{least, optional most}` on values leaving and on call arguments; and callee `Bound`s from a bottom-up pass over the call graph (rule 4).
8. **Block frequencies** as fixed-point visits per entry (1/65536), for priority and reporting only (rule 7).
9. **For the allocator** (budget.hpp:21–83): per tile pair, points with a budget each (allocatable less fixed, callee-saved count across calls), per value places (uses, defs, call crossings, block entries/exits, gaps) with raise/store costs weighted by visits, frozen (unsplittable critical) edges, rematerialisability, grandchildren curves; plus a legality oracle for physical binding (allocation order, interference, classes, sub-registers, tuples).
10. **A determinism contract**: canonical edge order (reads sorted by reader, value, holds; gate.cpp:614–616), no address/hash/thread input, exact ties keep incoming order.

## Algorithms to re-host, in order of maturity

1. **Priroda engine** (encoder, bounds, ready/residency, planner, hierarchy) — finished, tested, LLVM-free; take as is, landing the line budget and eviction-charged rule 2 already present (bound.hpp:81–95) and removing published-budget relief from MIR's path.
2. **Function order from measured call counts** (c3-256 KiB clustering, deterministic ties) — measured −1.91% cycles; needs a portable linker order mechanism (today ld64 `-order_file`).
3. **The gate** (pricing on the line, work per exit, judge, legality check) — LLVM-free (gate.cpp/hpp).
4. **Demand shaping and callee bounds** (exits-back demands, SCC bottom-up bounds) — measured as part of d.
5. **Eager buncher + backwards placement + slide (d order)** — measured −0.23% instructions, cycles unsettled; LLVM-free in gate.cpp.
6. **Sinking to the only exit that needs it** — correct, no measurable effect.
7. **Allocator v3 `budget`** (per-value min-cut, Lagrangian λ/μ, curves, two-level up/down, callee-saved sweep) — solver LLVM-free (budget.cpp); static −0.4% with saves, 8.6× compile time, last commit unfinished; run time not measured.
8. **Allocator v2 `loops`** (tiles, edge pieces) — static target not met.
9. **Early requests** — legal walk complete, off (rule 11 fails on instructions).
10. **Stall level (strands)** — never exercised on real code; and **fence map** — must be repriced on the line budget before use.

## Numbers that define the generic targets

| Quantity | AArch64 | x86-64 | Source |
|---|---|---|---|
| Starts per tick on the line | 1 | 1 | encoder.cpp:279–280 |
| Memory starts per tick on the line | 1 | 1 | same |
| Allocatable integer registers | 28 | 14 | same |
| Allocatable vector registers | 32 | 16 | same |
| Callee-preserved across a call | 10 integer, 8 vector (64-bit) | 5 integer, 0 vector | gate.cpp:118–125 |
| Eviction price | 2 / 6 ticks | 2 / 6 ticks | bound.hpp:74–75 |
| Load / store service | 4 + 1 padded per 64-B line / 1 per line | same | ready_bridge.cpp:307–309 |
| Multiply / divide | 3 / 12, one heavy unit | 3 / 12 | ready_bridge.cpp:311–317; encoder.cpp:142 |
| Accounting line | 64 B | 64 B | ready_bridge.cpp:290 |
| Safe lead for early requests | 512 lines × 64 B | not set | requests.hpp:106–109 |
| Smallest L1D / L1I of the family | 32 KiB 2-way / 48 KiB 3-way (A72) | lesser chip not chosen | requests.md:46; fetch.cpp:11–12 |
| Published (study-only) budgets | int 8, vec 8, issue 2, mem 1, store 1, heavy 1 | int 6, vec 4, issue 4, mem 2, store 1, heavy 1 | encoder.cpp:275–276; format.md:9–16 |
| Vector width | 128-bit (NEON) | 128-bit (SSE2); AVX2+FMA only as a runtime library tier; no AVX-512 | stxlib/include/stxlib/simd.hpp:9–15 |
| Window scale | M1 ~330 ROB; A72 ~128 (unchecked) | not recorded | IDEAS:32 |
| Real region size today | 4.2 instructions (machine), 5.0 (IR) | — | DESIGN.md:173 |
