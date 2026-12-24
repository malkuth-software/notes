# Priroda and stx_analysis: the design we build to

The owner's words come first and win over everything below them.

## The owner's design (2026-12-22, verbatim)

> priroda is the innermost component. it zips through the assembly to find locally optimal configurations. its the responsibility of the parent to eliminate aliases and ensure that fences or intervals are really important, like branches and unbounded delay loads. the parent system, stx analysis, has a lot of chores. it performs arbitrarily many permutations on valid and more optimal scheduling options, but it too is supposed to be informed by information that helps reduce that complexity- since we solve bottom to top, the bottom work is already done, so those functions become bound costs. not bound upper. bound lower, sometimes upper. and then that can be moved around as a node at the higher level. some of what analysis does is inform priroda, and some of it involves us. as in if run on gui.forms for example, it could emit recommendations for a refactor that is intelligent and moves instructions around for better optimality.

> so the wins start by more holistically figuring out the actual meaningful anchors and thus having a larger block for optimization. it also helps if the system we call priroda not only works at the instruction level but at a more macro level which is not instruction by instruction but rather stall by stall, so that blocks of work are intelligently treatable as individual nodes for rearrangement. thus there's a permutation system involved that does produce more ideal assembly. this is the premise.

> it also eliminates a great source of nondeterminism in the choice of instructions, which helps make builds more deterministically reliable.

After the first full build came out doing 4.2% more instructions (2026-12-23):

> we treated paths that cram instructions as efficient. but that wasn't my goal. my goal was to ensure that there is a continually sequential non-parallel work order that is maximally ordered for efficiency, and to let the processor figure out the rest.

> suppose our re-ordering disregards the utility of minimizing evictions? [...] we acted like we'ld never have to evict.

On what a stall is (2026-12-23):

> when we talk about stalls, we're talking at the wrong depth of the abstraction. and most stalls in practice are pipeline stalls. we are talking about pipeline stalls. we are talking about where the tracing marks an event where something waits on a cost.

On register assignment (2026-12-23), after the machine order was found to leave 705 more copies for LLVM's allocator: "oh. lllvm assigns registers now. well no wonder it failed. you're listening to llvm." Asked whether Priroda should assign registers itself on Arm64, replacing LLVM's register allocator: "Yes, own registers". From the first message of the project: "Our system consumes test.mir, performs its own scheduling and register allocation, and produces modified MIR."

On how Priroda should order (2026-12-23), approved for a trial ("sure, try it."):

> what if Priroda was capable of treating the entire graph as one thing, and we're just failing to represent reducible work correctly? [...] it builds backwards from the function exit/hop out, and says "this is ideal" at the end, and then does so backwards in further chunks to the beginning of the function, and its not a case of telling it about whats ideal. its a case of sliding the expensive things one step at a time away from or towards the end or around in their local neighborhood to reduce the overall cost, and furthermore, properly accounting for what actually happens, beginning to end?

> the thing is, what this provides is also a continual cost-pressure assessment. thats a goal. because when there's more local pressure, we try moving local problems around more

> now we need a forward pass called an eager buncher. what this does is identify clusterable pairs and then turns them into essentially one rail car from the perspective downstream. copy reducing zipper

> real cpus are not sequential. they are budget-constrained transport, with multiple stages of this. any optimization of any sequence of operations is not for the cpu. it is for the cache system AND the cpu.

After the first allocator lost in loops (2026-12-23), asked whether to rebuild it bottom-up by loops, inner loops solved first with their register cost passed up: "Rebuild bottom-up".

Earlier in the same project:

> we ask how can we settle- result in the final state- with the least amount of work.

> its gotta be good and its gotta go REALLY fast [...] we rearrange the macro permutation across so many states and for each we also know the budget at micro and we just pick what we want and then the function is solved and then we solve all functions bottom up and factor their costs in recursively

> i asked you to let llvm tell us whats legal and let priroda do the scheduling.

> we anticipate delay, and absorb it in such a way that the downstream cascade will work equally well if it is large or small [...] bound the safe minimum behavior.

> for what remains, in the very rare case there are exactly two choices and they are both uncertain and each is equal in cost and time, we just dont select- the one that was first remains first.

> as with gui.forms simd, our MIR is not configurable to target specific cpus

> priroda doesnt target chips. we target one build close neough to optimal to be very good on a better chip but not degraded on a lesser one. so its one rule for every platform.

## The owner's theory (2026-12-23, verbatim)

> in the end, it wound up being Nash equilibria. the statistical majority of instructions contest for priority, and only a two way pass that first accumulates costs from the bottom and then strategically unwinds traffic from the top had any chance and even it was a case of intrinsically compressing a graph. this is my theory at this point.

> id say the reason the greedy sometimes wins is that our amoritization schedule isnt actually fully correct yet. it may mean that the cost to retire something isnt priced in. it may also ignore a small difference between time for different kinds of fundemental ops.

## Terms

- **Fence.** A place work may not cross. A *real* fence is a branch whose outcome matters, a load or call whose delay has no bound, for the work that depends on it and nothing else, or an ordered effect. Everything else is a fence only because nobody proved otherwise.
- **Window.** The work between two fences. Priroda orders one window.
- **Stall.** An event in a trace of the running program: this instruction waited, on that one, for this long. It is observed, not assumed from a table of latencies.
- **Stall block.** The work between one stall and the next in the trace. It has no fixed size, and it passes through branches and calls, because the trace does. It is a single node at the next level. The engine's strands, which start at 150 instructions of one window, are not this.
- **Bound.** What a finished piece costs its parent: a lower cost, always known, and an upper cost, known only when nothing inside is unbounded.

## Who does what

| Part | Does | Never does |
|---|---|---|
| LLVM | Says what is legal | Chooses the order |
| Priroda, by instruction | Orders one window and prices it | Looks past the fence |
| Priroda, by stall | Orders stall blocks as nodes, with the same rule | Reopens a block to place it |
| stx_analysis | Clears false fences, proposes factorings, passes demand down and bounds up | Guesses a price |
| stx_analysis, for people | Turns fences only a source change can clear into a refactor recommendation | Edits source |

## Rules

1. A new order is committed only when its price beats the price of the order it replaces. Equal means unchanged, and unchanged means what LLVM itself would have done there, not the order before LLVM's scheduler ran. Keeping the order from before its scheduler broke 226 of 266 copy hints on twelve Clang files.
2. A comparison uses both bounds. The lower cost must not rise, the upper cost must not rise, and at least one of them, or the peak of live values, must fall. Live values are judged per register bank:
   - Inside the budget, the peak may rise freely. Registers that exist are there to be used.
   - Outside the budget, every value that does not fit is charged as an eviction (rule 12), and the times are compared with that charge in them. A time that ignores missing registers is not a real time.
   An unknown upper cost never counts as an improvement. When both upper costs are unknown, the finish with a stated long delay must not rise either.
3. Bounds compose. Pieces separated by a fence that drains the clock add. Pieces that may overlap do not: use the longest dependent path as the lower cost. Work that waits for several inputs takes the largest of each bound. Where control takes one of several paths, the lower cost is the smallest and the upper cost the largest. A bounded number of visits multiplies. One unknown upper cost makes the parent's upper cost unknown, and leaves the lower cost intact.
4. Solve children first and once. A parent never expands a child to decide where it goes.
5. The result is a function of the input program alone. No address, hash order, clock, thread or environment may influence a choice. Exact ties keep incoming order.
6. Legality comes from LLVM's own analyses. A fence is removed only by a proof, never by a likelihood.
7. A likelihood, such as a block frequency, may set priority or weight a report. It never permits a move, and it never lets one path pay for another: across a branch, no exit may get later. This wins over rule 2: an order that makes an exit later is refused even if it is the only one that fits the registers.

8. A priced order must survive to the final code. LLVM's later passes can undo one, as its machine sinking pass did with raised work. Every pass after ours is checked for this.
9. One build per platform. The budget is what every chip of that platform can be counted on to have. An order is good when it is very good on a better chip and no worse on a lesser one. No chip is named, detected or tuned for anywhere.

10. Work is priced. The order is one sequential line of work: each instruction takes its own place in it, and nothing is free because a slot beside it looks empty. How much runs at once is the processor's business.
11. No path does more work than before. Work may move up above a branch only if every way out needs it. Work that only one way out needs moves down to it, which removes work from the others, unless that makes the way out that needs it later. Rule 7 wins there. Work is counted in machine instructions wherever they are known. In LLVM's earlier form an operation that normally folds into another is not counted.
12. Evictions are priced. A value that no longer fits costs a save and a reload, at the visits of the places they would run. Values that only pass through a window occupy registers there. Leaving a cache line and coming back to it later has a small price of its own, below one tick, so it decides only between orders that are otherwise equal. Orders equal in this too stay as they were.
13. LLVM's preferences are inputs, not noise. Besides the edges that make an order legal, LLVM's scheduler carries what it knows about the steps after it: weak edges that keep a copy where the register allocator can remove it, a bias that keeps copies of physical registers at the ends of a region, and clusters of accesses that merge. An order may break one only where the price includes what breaking it costs: a register move, a split pair.

## What the first full build showed

Clang 23.1.7 on the M4, stock and reshaped (6578453) building Clang side by side: instructions +4.25%, cycles +1.33%, output identical. The model had promised fewer ticks. It priced time on a machine that starts two instructions per tick, so instructions raised above branches looked free wherever a slot was empty.

Twelve Clang files compiled by Clangs reshaped by different stages, 6 rounds, medians of the paired differences against stock (records/m4-2026-12-23/ablate-raw.json; ablate.log summarises the same runs differently). The standard error on cycles is 0.11 to 0.17, and single files vary by up to 2.5%.

| Stages on | Instructions | Cycles |
|---|---|---|
| all | +4.27% | +1.30% |
| branches only (6578453, with LLVM's machine sinking switched off in blocks that received work) | +4.28% | +1.09% |
| IR windows and machine, no branches | +0.26% | +0.31% |
| machine only | -0.18% | +0.25% |
| IR windows only | +0.02% | +0.08% |

The branch stage and its sinking switch-off together caused the extra work. How much each caused was not measured. The two-starts explanation is a reading of the model, not a measurement. The other stages did not help on the M4, and their cycle differences are close to the noise.

## What the corrected version showed

Compiler cef164f with engine f6ce4f5, 2026-12-23, M4. The Clang it reshaped rebuilt Clang exactly: 3,563 outputs, none different, with 2,764 of 2,881 objects changed in between.

Twelve Clang files, 8 rounds, paired differences against stock, medians with standard errors (records/m4-2026-12-23/judge-raw.json):

| Clang | Instructions | Cycles |
|---|---|---|
| stock again under another name | +0.00% (0.02) | -0.08% (0.11) |
| work moved down, and the machine order | +0.19% (0.02) | +0.13% (0.10) |
| work moved down only | -0.02% (0.03) | +0.00% (0.12) |
| **stock with `SmallVector::push_back` reading its size once** | **-0.19% (0.01)** | **-0.83% (0.10)** |

All outputs were identical. The machine order runs more instructions than stock and is therefore off by default. Moving work down changes nothing measurable. The source change came from the fence map's list of repeated loads.

## The order from the owner's backwards-and-slide, with the buncher

Compiler 4f7e139 on branch `registers`, LLVM's register allocator, `STX_SHAPING=demands STX_READY=live`. On the M4, 2026-12-23:

- The Clang it reshaped rebuilt Clang exactly: 3,563 outputs, none different, with 2,690 of 2,881 objects changed in between. That reshaped Clang had the same SHA-256 (2f131eb6…) as the one built separately for the counted runs, so the shaping is reproducible across builds.
- Twelve Clang files, 6 rounds against stock: retired instructions -0.23% (standard error 0.03), cycles +0.45% (0.11), with the renamed stock at +0.01% and +0.29% (0.10). The fall in instructions is real. The cycles are not settled.
- Priroda's own allocator in its first version: retired instructions +1.32% with LLVM's order, because its saves and reloads land in hot code.
- The second version, bottom-up by loops (`STX_REGISTERS=loops`, 843b77a), counted on the twelve files and weighted by LLVM's block frequencies: reloads 7,827 against greedy's 9,261, spills 3,942 against 2,685, copies 290,365 against 244,258, static instructions +1.14%. No spill code lands inside a solved loop. The extra spills are in loops that hold calls: there a value keeps one register through the whole loop or gives it up, where greedy splits it around each call. Run time not measured.
- The third version, one budget over two levels (`STX_REGISTERS=budget`, d59ccc7 and b1bf86a), on the same twelve files. Spills, reloads, copies, recomputations and callee-saved saves weighted together: 279,946 against greedy's 280,966 in LLVM's order (−0.4%), and −0.3% in d's order. It spills three times as much as greedy, saves half as many callee-saved registers, and emits 2.24% more static instructions. Forced moves fall to 2,884 from the second version's 64,123 edge copies. The lower bound was never above the plan, but greedy's cost sits at or under that bound in 629 functions, so greedy and the bound are not yet priced alike. Compiling is 8.6 times slower than with greedy. Run time not measured.

## Loads sent up to where their address is known

`STX_REQUESTS=on`, branch `requests` (77ffd72), on top of d. Weights are LLVM's estimates; the index holds no block counts. On the M4, 2026-12-23:

- By weight, 58% of loads have an address that only arrives with other data, so they cannot move. Only 9.4% have a legal lead that crosses a block or a call, and nearly all of that is in two APInt loops.
- What blocks the rest, unweighted: branches the load's block is not control-equivalent to (52%), calls that may write (38%). These are the parent's false fences to clear.
- Twelve files, 12 rounds, four layouts: cycles −0.14% on average and lower under every layout; retired instructions +0.01%. Rule 11 fails, so the switch stays off. The extra instructions are probably register moves where a moved load's value is held (+914 `mov` in the reshaped Clang's text); that is unproven.

## Functions placed by the calls they make

Branch `layout` (7cfb404), tools under `bootstrap/layout/`. Stock clang-23 relinked from its own objects with an ld64 order file; nothing is recompiled. On the M4, 2026-12-23:

- The order comes from measured call counts: a stock build with only `-finstrument-functions-after-inlining` added, run once over the twelve judge files. Functions are clustered along their hottest calls, up to 256 KiB a cluster, and ties go by stock address. The order file and the binary both reproduce byte for byte.
- The sixth pass's store summaries, composed along the recorded call order, gave the same far counts as a direct LRU count in every check, at three sizes each.
- Candidates were picked by the modelled far count at the Cortex-A72's 48 KB instruction cache. At that size function order barely matters (−0.8%); its large effect is on pages, where the chosen order has about half the far count of stock.
- Twelve files, 12 rounds: cycles −1.91% against stock, −1.53% against the 2112-byte shift, the strongest layout control. Instructions −0.07%. Every file is faster, and every output is identical.
- Six files outside the profile, 8 rounds: cycles −1.31%, instructions unchanged.
- The same stock order applied to the patched base and to d's product (b02ef6e). It still finds 99.9% of its calls; the missing ones are functions the fixes now inline. Twelve files, 12 rounds, against stock:

  | Compiler | Instructions | Cycles |
  |---|---|---|
  | base | −0.52% | −0.84% |
  | base with the order | −0.52% | −2.57% |
  | d's product | −0.67% | −0.83% |
  | d's product with the order | −0.71% | −2.42% |

  The fixes and the order add up in full. With the order in place, d's product runs 0.18% fewer instructions than the base, all of them in the front-end libraries; its cycles equal the base's. One run showed it 0.16% slower, but four runs gave +0.16, +0.07, −0.18 and +0.00%. Regrouping the order by d's own function sizes changed nothing. On the six held-out files the base with the order gives −1.70% cycles and d's with the order −1.59%. A full build of the patched source by d's product with the order gave round one's 3,563 outputs exactly.
- The order is a build option (`--order-file`, a2daafd). It sets Clang's own `CLANG_ORDER_FILE`, and each tool checks the file's digest. Per file, d's product with the order loses cycles to the base with the order in the frontend files (Verifier, ParseExpr, PPExpressions, Lexer, each about +0.45%) and gains in MachineScheduler (−0.41%). It runs fewer instructions in every file. One-millisecond sampling is too coarse to name the functions.
- Not run: the Pi 4.

## What the first attempt showed

Measured over Clang 23.1.7 by the previous thread:

- The last scheduler saw 4.2 instructions per region, and the stage before it 5.0 per window.
- Ordering within existing fences is worth 2.81% of modelled time on the two-start Arm budget, which is not a measured saving, weighted by real block counts. Of that, 98% comes from single windows. Moving calls adds 0.04% of modelled time.
- The compiler committed every new order without pricing the old one.
- No alias analysis was consulted, so loads never passed stores.
- The nested cost reached the last level as four bits.

So the fences decide the size of the prize.

## The three pieces of work

1. **compiler** (`trees/compiler`): the pricing gate in every compiler level, alias proofs, frequency-weighted nested costs, and full bounds passed to the machine level.
2. **fences** (`trees/fences`): the map. Price Clang with each kind of fence released in turn, weighted by the recorded block counts, and name the source line behind each fence that costs the most.
3. **stalls** (`trees/stalls`): bounds, stall blocks, and the second Priroda level over them.

The map was priced on the two-start budget, without rules 10 to 12, so its savings and its order of fences are withdrawn until it is repriced. Its list of repeated loads stands, because removing a load removes work under any price.

Ten source fixes taken from that list were measured one by one on the M4, 20 rounds each against stock, with identical output (`repeats/RESULTS.md`). Two clearly beat the noise: `FunctionDecl::getBuiltinID` fetching its attribute list once (instructions −0.264%) and `SmallVector::push_back` reading the size once (instructions −0.197%). The push_back cycle gain held under every code layout tried, between −0.32% and −0.72%. Seven fixes together lowered instructions by 0.51% and cycles by 0.85%. The owner ruled on 2026-12-23 that these patches go into our own derivative chain; branch `patches` carries them as the base build (19a3bd6, `bootstrap/tools/base.py`). Built that way, the base gives stock's objects on the twelve files, and the private compiler on the base passes the three-round byte judge. Over 12 rounds against stock, the base runs −0.52% instructions and −0.87% cycles. d's product on the base runs −0.67% instructions; its cycles equal the base's within the noise.

## Judges

- **On by default:** a stage is on only if real programs built with it run no more instructions than stock and no more cycles than stock beyond the measured noise, on at least one judge, and lose on none. A model price is never enough.
- **Legal:** before anything moves, the chosen order is checked against every edge. A violation stops the compiler.
- **Repeats:** between two different binaries, cycle differences move between separate runs by more than one run's standard error. Instruction counts repeat to 0.01%, and two copies of the same binary agree. A cycle difference between compilers counts only if it holds across separate runs.
- **Inputs:** the output depends on the source, the flags and the nested-cost table, which is a declared input with its digest recorded. Study switches are for studies and are off in every default build.

- **Correct:** the reshaped Clang rebuilds Clang byte for byte.
- **Deterministic:** two runs of the shaping compiler over the same input give identical objects.
- **Less work, fewer stalls on wide hardware:** the M4, on a full Clang build with nothing else running.
- **Better order:** one build, run unchanged on a better chip and a lesser one of the same platform, against LLVM's build for that platform. It must win or tie on both. For Arm64 that is the M4 and the Pi 4 (Cortex-A72). For x86-64 it is the NUC, and a lesser chip is still to be found.
