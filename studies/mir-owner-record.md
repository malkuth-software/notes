# MIR: the owner's record on replacing the compiler

Collected 2026-12-24 by a read-only research agent from the laptop's Claude transcripts (`~/.claude/projects/*/*.jsonl`), the Codex thread that wrote the sushiclang documents (`~/.codex/sessions/2026/12/23/rollout-2026-12-23T12-12-52-01a2a41b-24b0-7463-9945-68b1edfd93f1.jsonl`), the Codex outputs in `~/Documents/Codex/2026-12-23/claude-thread-49c3859e-fbbf-440a-8cfc/outputs/`, and the memory files indexed by `MEMORY.md`.

## How authorship was established

A quotation is marked **owner-typed** only when it is the text of a `type: "user"` record with `isSidechain` false and no `toolUseResult`, or a Codex `role: "user"` message, with harness wrappers (system reminders, agent hand-backs, cross-session messages, task notifications, AGENTS.md injections) excluded, or the same text as a `queue-operation` enqueue. Other marks:

- **owner-typed, short reply**: one-line replies such as "Give it to a coder" or "Push it" pass the test above but may be a suggestion the app offered and the owner accepted; treat them as approvals, not as wording.
- **pasted by the owner, Codex-written**: text inside the owner's message that a Codex reply wrote first. The owner adopted it, and the edits the owner made are shown.
- **memory-recorded**: a quotation inside a memory file. Memory files are written by assistants; their quotes were not re-checked against transcripts unless stated. (Memory `verify-owner-quotes`: relayed phrases can be AI-written.)
- **Codex-quoted**: a quotation in a Codex output with a record number, not re-checked.
- **assistant**: words an assistant wrote, given only for context.

Timestamps are UTC as recorded; the owner's local time is about six hours earlier (2026-12-24 03:17 UTC is the evening of 2026-12-23 locally).

## 1. Trolley, renamed sushiclang (2026-12-01)

Session `70854162-a0ea-4f81-9334-95b50bd8aeaa` ("compilercoder", archived as `local_70854162-…`), a fork of the coordinator session of the day. The owner opened with "this is a side quest. you are forked." and asked why compilers are slow.

**Owner-typed, 2026-12-01 04:44:06 UTC, record `91b3311a-894a-4ffc-b320-6c9d90aaaab9`** (complete):

> I think we should write our own compiler.
>
> obviously- it starts with clang and clang's linker and our build environment.
>
> but what follows is actually more nuanced. more aware.
> the spiritual extension of house style- into modules, replaced piecemeal. its compiler of theseus- because completely writing a new compiler framework is as ambitious as gui.forms itself.
>
> it is purely speculative discussion at this point, also.
>
> I will speculate, you can engage with the speculation.
>
> so here's what i think. Today's compilers spend most of their time in mechanical processing, like a factory. the product at each stage is what is understood and wanted, and everything is put together to deliver it.
>
> it's not properly articulated. what is needed inverts this paradigm.
>
> instead of building an assembly line, we build a supplychain. the supplychain is needed to give the compiler the maximum ability.
>
> We'll call it Trolley. Clang- or some subset of clang- is a system inside of trolley.
>
> trolley answers some of the questions you just mentioned. it turns headers into lexed, parsed, checked, permutated, available artifacts. it does so as an independent pass over the source code, too. the compiler never re-reads.
>
> the same thing is done with templates- they get instantiated into a symbolic database, or other equivalent system where the compiler's pre-optimized representation is available and can be, if needed, optimized on the fly as a copy, or all pre optimized.
>
> we replace the parsing method with a sophisticated computational dag system that has an interpreter built into it as a markov bot system or maybe some other kind of engine. our goal is to yield far cheaper semantics, here.
>
> our goal in manually having articulated as much of the code as possible is to minimize the need for the optimize along safe, rational directions. there is a great deal of code that never gets optimized properly. to be optimized properly we have to combat the so-called "BIG DUMB". the big dumb is a mythical beast that invades projects and makes the compiler hallucinate the optimization we didnt intend, that actually makes the code slower than it could be. importantly, its not due to our fault. its due to the compiler having multiple possible representations, and our formulation of the source "the explanation" not sufficiently hinting the best one. to some degree, pragmas, restrict, etc help with this. big dumb is not necessarily common outside of tight simd code like fft kernels. to a different degree, the optimizer's real task is to present optimally inlined concise representations. that's most of what im guessing it does for gui.forms.
>
> to a degree, our use of the inline keyword helps, or doesnt help.
>
> optimization at link time, conversely, prunes a codebase, but technically, it should have been prunable earlier. the representation the compiler receives is insufficiently well informed.
>
> linking, conversely, is an excellent candidate for its own optimization. the faster the resolver, the better- and if requests can be pipelined or cherrypicked by multiple workers accumulating resolutions, then they can localize their search and increase the speed even further.
>
> build system overhead is its own problem. bazar exists, but replaces and takes over a lot of systems. a cmake compiler and engine that runs it faster, a parallel faster ninja, and the fact that everything so far is itself not only cache'd, independently of compiler objects, but done so efficiently. to do so efficiently a representation for source and target versions is needed that concisely is self-proven- this is valid because it inherits from a file /files that was not changed since this commit.
>
> compilation no longer really happens alone. emitting the compiled target happens alone, but it is itself assembled. if we know what we want, we can assemble it together faster than the compiler in some stages.
>
> we cannot help recompiling downstream of a change. but what we can do is make it faster to complete.
>
> this is trolley.
>
> independent of trolley, more use of module, as an optimization, and optimizing includes/heavy templates is a good idea- something for me to bring to the coordinator after/during the refactor stage?

**Owner-typed, 2026-12-01 05:10:26 UTC, record `42b3782e-5182-4219-bcec-4048f1d3761a`** (complete):

> when i say the big dumb -  bit more explanation i would give.  it is the term i used on some projects to direct many rounds of optimization. "go in and look for big dumb" - compare code with assembly, when assembly is doing the obviously wrong/suboptimal thing, tune up/modify code so it does not. it may seem like an overly simplified directive akin to, quote, magic genie, make computer run faster, quote. But the reality is that, and the irony is that a large language model or human programmer knows better than the compiler often - itself connected to the fact the compiler does not necessarily understand what the programmer wants. It only understands what is possible and likely within the lexical context of the immediate lines in the program. And more frequently than not, it makes choices that are therefore bad. Hence the big dumb.
>
> you mention rust. apparently, remarkably, their compiler has become increasingly slow. ah. roslyn. i know one of the guys- know of- josh varty- who worked on it/made its early versions. yea. and zig is popular for that.
>
> on the markov/interpreter: i agree. probablistic is not what i meant. what i meant is that essentially bigram/trigram is an embeddable, learned structure that can be queried. i was meaning to say a system that can build a query graph more efficiently than the compiler does, because the compiler discovers it on demand and at random, wheras a markov tree discovers it through scan. markov is not itself probabilistic, only its use is.
>
> on merkle trees- we have an plausible algo base for those. i thought to use it for cipher/proofing releases, but honestly, it might work better for this. i moved it out of stx because i didnt want to touch cipher stuff, but for this, its design might work well.
>
> correct on the hard to impossible for all of c++. indeed, and i dont want to run into that too fast- i dont want to ask for too much determinism too fast. but - it does align. as a harnessing system to boost compiler output and behavior. because- behaviorally- our use of c++, while it is not so simple as "c", is itself arranged around epistemic availability. because we have good epistemic availability, we are also able to depend on that more.
>
> We'll use a different name than trolly. we'll call it sushiclang.
> if we were to break down sushiclang into a series of modules, which give us the most pareto-payoff?

**Owner-typed, 2026-12-01 05:18:22 UTC, record `52fb6611-531d-4680-9ac7-3db98e50cf75`** (complete):

> sushiclang-asm. i think it can be an analytical module that examines assembly along with hints we can probabilistically extrapolate from the sourcs. and the only thing it looks for is clear counterexamples to the expected behavior. if it sees those, it trips with a warning - compiler is misoptimizing? and we go and spotcheck that source. it can of course identify known patterns that clang doesnt flag, too. but its not there to prevent a lack of optimization. it's only there to ensure that it doesn't happen unnoticed. given that the kernels are already optimized, it should typically never fire. but it might on some other custom parsers that have not been asm linted by hand.
>
> by default,in its initial version, it should only look for obvious known patterns that clang does not look for. this is minimal effort, maximal payoff. it becomes just one more source of knowledge, invisible until it matters.

**Owner-typed, 2026-12-01 05:38:19 UTC, record `a546c81a-350b-4cb3-a785-356f512c9c3f`**: "im going to cherrypick 5,6,and 10. can these be built today and integrated today?"

*Assistant* (the numbered list the owner picked from): "5. **Spills and reloads in the innermost loop** … 6. **Reloading the same address every iteration** … 10. **Unwind machinery in a `noexcept` hot path**". The definitions of the three checks are therefore assistant-authored; the selection is the owner's. sushiclang.md records that they already exist for AArch64 Mach-O under GUI.Forms `tools/opt_lint/`. The Merkle "algo base" the owner mentions is outside stx; its location was not found in these sources.

## 2. The work-order system, deferred and then commissioned (2026-12-23)

Coordinator session `783e7e35-d42c-4771-914a-be6c0d712f71`.

**Owner-typed, 07:57:16 UTC, record `1c449f17-a527-4afb-9a28-3751047f3d49`**:

> dune and closed. you say "all" my designs. well, that's true for this piece of it. but in my descriptions, i have essentially plans to replace all of it. its just .. too ambitious to be serious about right now. I even have discussions on here- find archived claude conversation "trolley" and it will mesh with what i talked about with astra. but for now, simply improving the scheduling is a good payoff.

**Owner-typed, 08:03:40 UTC, record `7a51f136-d691-4d41-aec2-208235931fa9`** (complete):

> right. there's a lot of systems that are in use in compression and database systems + atomics that make compiling basically a work-order atomic system. and such a system is no longer a series of chained processes. it is an optimal system from one end to the other, and only shipping an executable, arguably, at any point, is needed on a client system. its something close to what JIT/R2R is, but based around compile cacheing, where each part of the compiler is part of the same optimal engine. and it potentially goes so much further than bazaar which is really a trace and restart from cache'd state system for clang.
>
> i think its something that would work closer to useful in golang depending on task size but its not inherently antagonistic to c++, it just requires semantic structuring. everything is either a workorder or an optimization being carried out on workorders, with costed behavior at different tiers. but as i said, i think its too grand a scheme for now. if gui.forms gets demand i will look into designing it.

**Owner-typed, 12:54:32 UTC, record `42e7bc2d-7a87-49fb-b071-b364f20042e4`**:

> I wont be showing them. its not what i aimed to do. you're telling me that you've started trying to win by improving clang. I'm game to totally throw clang out! to just dismantle it to pieces and make each of them really fast by doing them differently.
>
> but while we're doing smart things, lets ask why the reordering runs more instructions.

**Owner-typed, 12:56:54 UTC**: "oh. lllvm assigns registers now. well no wonder it failed. you're listening to llvm." Then 13:01:21 UTC, short reply: "Yes, own registers".

**Owner-typed, 18:43:06 UTC, record `ca624fb6-61da-4ae8-af69-877e4f21452e`**: "patching it *is* possible since we use our own derivative chain, so i say put those patches in." (Memory `we-patch-our-own-compiler`, 2026-12-22, memory-recorded: "we're allowed to fully patch our own compiler.")

**Owner-typed, queued 2026-12-24 02:44:21 UTC** (STX.Build is created):

> stop your workers. go study the gui.forms layout for rules, desks, etc. make a new repository called stx_build, ie STX.Build. We're going full hog.  This is being promoted to equivalent level alongside gui.forms. you are the coordinator for said repository.
>
> move this work in there.

**Owner-typed, queued 02:48:25 UTC**: "when you work on the agents.md over the exact agents.md from gui.forms, change only the relevant strings and name of the subproject". Short reply 02:52:49 UTC: "Push it".

### The Priroda principles the owner set the same day

Owner-typed, 05:37:03 UTC, record `50cb6e98-0b95-4778-945d-c7b0091c7947` (excerpt): "priroda is the innermost component. it zips through the assembly to find locally optimal configurations. its the responsibility of the parent to eliminate aliases and ensure that fences or intervals are really important, like branches and unbounded delay loads. … since we solve bottom to top, the bottom work is already done, so those functions become bound costs. not bound upper. bound lower, sometimes upper. and then that can be moved around as a node at the higher level. … it also eliminates a great source of nondeterminism in the choice of instructions, which helps make builds more deterministically reliable."

Owner-typed, 05:48:15 UTC, record `a927767c-0664-4989-972d-5703aca77a66`: "Priroda can add is one ordering rule for every chip< priroda doesnt target chips. we target one build close neough to optimal to be very good on a better chip but not degraded on a lesser one. so its one rule for every platform."

Owner-typed, queued 08:46:19 UTC: "we failed to correctly price work itself into the cumulative budget. … my goal was to ensure that there is a continually sequential non-parallel work order that is maximally ordered for efficiency, and to let the processor figure out the rest. … suppose our re-ordering disregards the utility of minimizing evictions?"

Owner-typed, 13:38:25 UTC, record `8ff47d60-d8c2-470f-b0ad-655e09b19658` (excerpt): "real cpus are not sequential. they are budget-constrained transport, with multiple stages of this. any optimization of any sequence of operations is not for the cpu. it is for the cache system AND the cpu. … what if Priroda was capable of treating the entire graph as one thing, and we're just failing to represent reducible work correctly?" 13:41:25 UTC: "what this provides is also a continual cost-pressure assessment. thats a goal." 13:53:13 UTC: "now we need a forward pass called an eager buncher. what this does is identify clusterable pairs and then turns them into essentially one rail car from the perspective downstream. copy reducing zipper". 18:50:38 UTC: "design it so that it can hold a larger state engine that aware a budget must be shared across two levels, and optimize against that with the lowering and raising as part of the graph." 2026-12-24 01:02:57 UTC: "in the end, it wound up being Nash equilibria. the statistical majority of instructions contest for priority, and only a two way pass that first accumulates costs from the bottom and then strategically unwinds traffic from the top had any chance and even it was a case of intrinsically compressing a graph. this is my theory at this point."

Researcher fork (`49c3859e-fbbf-440a-8cfc-6eb013de30e0`), Codex-quoted in `Priroda-research-brief.md` with record numbers and partly re-checked: "I suspect a shortfall of epistemic awareness where we do not have the correct operators or measurements." (F 55); "there's no tensors for uncertainty, there's no budgets, there's no action graph" (F 186); "go far and think beyond us." (A 4235, not re-checked).

## 3. The Codex thread that wrote sushiclang.md and sushiclang-construction.md

Codex rollout `01a2a41b-24b0-7463-9945-68b1edfd93f1` (2026-12-23 local). All owner-typed:

- 2026-12-24 01:55:37 UTC: "go study gui.forms- its documentation, its house style, its code, its hidden epistemics and its implied behavior, its clever pieces and its fast ones. its io handling, its fourier transform, its screen handling. use the latest claude checkouts for this. read my trolley conversations with claude(archived). then go make me a plan to replace clang with a new compiler. plan each piece out! think about how you would want each to work optimally by asking what it should do and how that is done optimally"
- 02:19:45 UTC (rejecting the first version, which became sushiclang.md): "no. i read it and what i read is something designed to impress me. i can model your model of me. this is not what i wanted."
- 02:21:34 UTC: "you havnt told me what to build in terms that would describe a perfect lexer if someone was an infinitely intelligent engineer who had no idea what one is, but perfectly understood every theoretical design term and algorithm in the world"
- 02:21:49 UTC: "c++20 is too specific."
- 02:23:05 UTC: "that's not how its ideally done. that's how a 12 year old learns to do it."
- 02:24:52 UTC: "think about how you'd feed it to a computer that just makes what you ask"
- **02:36:01 UTC (the construction brief, complete):**

> now turn everything in your proposed compiler plan into articulations like this, and include similar articulations for the pieces you want to exist to connect them together and to make them work consistently and persistently. plan formats, online/warmed/offline cache loading, metadata, and take into account that this needs to work the same in a github worker as on a nuc, to have its products storable efficiently as packaged assets as part of a github release archive, locally in a warm cache, where each is updatable independently, where baseline versions can be migrated forward too.
>
> and for even more useful thinking, go study the long defunct conary packaging system from rpi linux. in other words, this also merely lives on top of the repository managing system as a necessity of convenience for github, and in an ideal and independent technical feature, dogfed from day one, the system of storage *must* be served or replicatable directly over the network between two cache servers. the backend for each kind of feature should be server-enough like that it is warmly able to not only consult/rapidly update against/update its cache system, but also serve up requests in response to a work order. a work order might be nothing more than a procedurally generated request, automatically fully enumerated, to complete the loadout or update a specific subset of atomic items, rapidly. a build might be itself a request for a repository version, branch, and featureset id, where featurersets encompass platforms and operating systems. the featureset must itself be an address- determination of whether or not the cache for any product at any stage is suitable already thus is maskable. for example, some compiled piece or another, this in turn likely being determined by the code and the tool, might intrinsically on production automatically be fingerprinted in such a way that it is reusable until source is updated- it is early in the pipeline. or it might be late, and thus is highly specific. the specificity shouldnt need searching to figure out. it should fall out as a product of generation.
>
> treat the system as a series of individual servers that dialogue together, locally, on the same machine. go forth and think and plan.

("rpi linux" is as typed; the Codex agents read it as rPath Linux, Conary's distribution.) Conary appears nowhere else in owner-typed text in these sources.

- 02:55:25 UTC: "what is the style of what i requested for our lexer? i just want a modest style statement i can use to tell fable to direct their workers using the same style." The reply (Codex-written) is the style paragraph the owner later pasted into the commission.
- 03:02:33 UTC: "concisely, is there anything in the trolley plan that necesarily goes beyond this"; 03:02:47 UTC: "i mean additional features or systems"; 03:05:44 UTC: "explain slightly more : - A verification, migration and reproducible bootstrapping system."

*Codex* (03:02:52 UTC) answered with nine systems: "A versioned, content-addressable repository and package manager. · A persistent computational database with dependency tracking and incremental invalidation. · A work-order execution and scheduling system. · A feature-addressed cache and applicability resolver. · Direct network replication between cache servers. · A build configuration and execution engine. · An incremental linker and product assembler. · An analytical system for detecting compiler misoptimization. · A verification, migration and reproducible bootstrapping system." Its 03:05:51 UTC reply defined verification ("Establish that retained, incrementally updated, remotely acquired and freshly computed products are equivalent under their declared contracts…"), migration ("Permit changes … without discarding all previously established work. Convert compatible products, selectively recompute invalidated ones, and preserve transactional rollback.") and reproducible bootstrapping ("…reconstructed from a specified minimal seed, including the ability to compile itself, reproduce its own executable under identical conditions, and establish independence from the toolchain it originally replaced.").

## 4. What MIR is to mean: the commission

**Owner-typed, coordinator session, 2026-12-24 03:17:28 UTC, record `778eaa79-7a2e-48c6-86c4-a678d00d8045`** (complete; the indented style paragraph is pasted by the owner, Codex-written at 02:55:32 UTC; several later sentences rework Codex's 03:02–03:05 wording, and the owner's edits are listed after the quotation):

> I stopped the workers scripts by the way, they may not have. okay. we're going to treat priroda as a *piece* of something new. that something new? it replaces the entire clang pipeline wholesale.  Your job will be to direct this, bruteforce.
>
> Use coding agents. that means they code, code, code. you give specific, explicit, detailed instructions, and they do it. use all Opus 5.5 agents. decide and plan how to sequence the coding so each piece of code fits in with the previous pieces of code. ensure a lower diagonal approach to each system by predetermining what will inherit what within each system and deciding subsystems.
>
> I want to see between 4 and 100 of them firing away, but not wastefully. you must manually lay out the complete plan for what you want and give each of them a piece of it- say a specific system you want done. use no more than you need at any given time to handle the pieces of what you've written out wanting.  treat each substantial subsystem of the compiler chain as its own standalone program in terms of triaging bugs, revision, and work. use a persistent opus 5.5 integrator thats independent to build each, with their own coders, up to 4 seats, to fix bugs and triage with the other integrators directly. tell them to only contact on one of two things: a system has a sufficiently complex need that is unexpressed that it requires further design and coding work, the build is successful, a tie breaker situation has emerged where it is unclear if the solution should live in one or the other program(strategic placement).
>
> I will immediately pause the integrator use of the NUC. have the integrators do builds there.
>
> make use of persistent agents, dont make then throw away agents. use research 5.5 agents to obtain exact knowledge you are looking for.
>
> When directing your coding agents,
>
> > Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system.
>
> Here is your commission: build MIR. MIR is our name for the total compiler system. Use MIR module names where desired to name each of the sub-systems.
>
> Treat the following codex artifacts as correct in intent, imperfect in design. eschew choices you believe are dangerous, inefficient, or footgun.
> /Users/ultimussecundai/Documents/Codex/2026-12-23/claude-thread-49c3859e-fbbf-440a-8cfc/outputs/sushiclang-transfer-fixtures.zip
>
> /Users/ultimussecundai/Documents/Codex/2026-12-23/claude-thread-49c3859e-fbbf-440a-8cfc/outputs/sushiclang-construction.md
>
> end of codex plan
>
> if you disagree with any part of this plan, ask me. don't use the badge style requests where i click a button for anything but permissions.  if there is any uncertainty and I can provide direction, give me tradeoff a,b,c options where pros and cons are concisely available.
>
> When the coding is done, building, and in a reasonable status and not before, start workers with specific documentation instructions, build a readthedocs type documentation in the gui.forms documentation style on the M4, and comprehensively document STX.Build.
>
> Then dogfood it. Transition STX.Build onto STX.Build, and continually improve until it is as good as or better than clang in terms of build outputs, and extremely fast.
>
> do not take shortcuts that are themselves representative of workload beyond the following:
>
> The clang toolchain we replace and cacheing system is designed to compile only C and C++, on ARM64 and X86-64 architectures of an exact generic width and configuration targeted by Priroda. All SIMD code should follow the gui.forms SIMD width- no AVX512, prefer generic factorization. use Gui.Forms tests automatically dogfed as soon as possible to ensure code quality. All clang features we rely on to make existing plugins work should have equivalent capabilities- designed by you, carefully, as native capabilities. Everything should work everywhere- on a windows desktop, osx device, or linux server, local or a github worker bootstrapping from a repository, with linux server, the NUC, being the first dogfed system.
>
> You may study recent gui.forms worker efforts to optimize that system, its current workflows and remote gui.forms repository behavior and compiler cache systems, remote and local , job to job reuse, static against versions, to see what we are up against. it is neither a modest nor impossible task. it is merely large and has considerable pieces.
>
> To make all of this work correctly, you need A persistent computational database system with dependency tracking and incremental invalidation. You need  work-order execution and scheduling systems. You need a feature-addressed cache and applicability resolver.  You need a build configuration and execution engine. You need A analytical forensics system for giving the clues needed for detecting compiler misoptimization.
>
> You do not need to configure Direct network replication between cache servers or A versioned, content-addressable repository and package manager. ..  For now, we work on top of GIT/rsync/cron type archeology.  We aim to be able to instantly distill a cold loadable built set of artifacts in a worker or locally and place them on a repository to allow someone to download and bootstrap stx.build along with a cache of gui.forms in mere minutes and from there to bootstrap a build of their gui.forms based application in only a few more.
>
> It is mainly ceremony, not desired, to perform validation work that retained, incrementally updated, remotely acquired and freshly computed products are equivalent under their declared contracts. The use of common hash metadata and touched records as part of a file format is sufficient. The online system should permit changes without discarding all previously established work. Convert compatible products, selectively recompute invalidated ones, and preserve transactional rollback, only to the extent that caches can maintain a stale history and efficiently retrieve and bring back into warm depth items that are once again useful.
>
> Reproducible bootstrapping: We are not finished until the entire compiler and its supporting infrastructure are able to be reconstructed from a specified seed, including the ability to compile itself, reproduce its own executable under identical conditions, and establish independence from the toolchain it originally replaced.
>
> Go far and go long. I am with you all the way.

The owner's edits against Codex's list (03:02–03:05 UTC), which carry the decisions:

| Codex's system | In the commission |
|---|---|
| Persistent computational database with dependency tracking and incremental invalidation | kept ("You need") |
| Work-order execution and scheduling system | kept, plural ("systems") |
| Feature-addressed cache and applicability resolver | kept |
| Build configuration and execution engine | kept |
| Analytical system for detecting compiler misoptimization | kept, renamed "analytical forensics system for giving the clues needed for detecting compiler misoptimization" |
| Versioned, content-addressable repository and package manager | excluded: "You do not need …"; "GIT/rsync/cron type archeology" instead |
| Direct network replication between cache servers | excluded (this reverses the owner's own 02:36 UTC "must be served or replicatable directly over the network between two cache servers") |
| Incremental linker and product assembler | **not mentioned** — neither required nor excluded |
| Verification | declared "mainly ceremony, not desired"; "common hash metadata and touched records as part of a file format is sufficient" |
| Migration | kept, bounded by "only to the extent that caches can maintain a stale history and efficiently retrieve and bring back into warm depth items that are once again useful" |
| Reproducible bootstrapping "from a specified minimal seed" | kept as "from a specified seed" ("minimal" dropped) |

Naming: the commission uses **MIR** for "the total compiler system" with MIR module names for its subsystems, and **STX.Build** for the repository and product to document and dogfood ("Transition STX.Build onto STX.Build", "bootstrap stx.build along with a cache of gui.forms"). The relation between the two names is not stated further. MIR is also the established name of LLVM's machine IR; the owner gave no sign of meaning that.

## 5. Related owner rulings from memory (memory-recorded, not re-verified unless noted)

- Caching and applicability: "they'll all use cache'd gui.forms and if they dont thats a regression. in other words they recompile as little as possible. each platform, whatever order they complete in, leaves warm cache information, and the others should look before jumping and warm inherit a prebaked tapeout" and "this doesnt apply to when the build happens on a github worker, so its a secondary path" (owner, 2026-12-22, `apps-inherit-one-tapeout`). Also: macOS apps "are also built on the nuc under this paradigm"; the GitHub macOS worker is used "only to assemble a package as the final step, from a prepared artifact".
- Equivalence: byte-identical Gallery builds across hosts proved cross-build equivalence (owner's test, 2026-12-20; passed 2026-12-22, `equivalence-by-bytes`); the owner holds that reproducible builds are mainly a Clang concern (paraphrase in memory).
- Runtime: "every platform shall use our own libc++ and our own libc, behind the stxlib shim that replaces much of it. every one. the sanitizers are the only part. their interceptors need porting. we port it." (2026-12-13, `own-libc-every-platform`).
- Allocator: "inside the membrane- anywhere in stxlib, stx, or gui.forms, we should be using it. … anywhere we dont use it inside is an error." (2026-12-15).
- Trust: "bounds checking shouldnt be needed, if we by design cant violate bounds. lets not add administrative churn to code designed to be good." and "no, no cetcompat. we dont only use intel, we support amd." (2026-12-21, `trust-by-design-not-checks`).
- Process proof: "lifecycle standards are themselves ceremonial proof. not authenticity. only the results matter." (2026-12-13, `own-integrity-certification`).
- One mechanism: "anything that's only on one OS isnt worth doing." (2026-12-15) and "thats inconsistency. denied , do something consistent or dont do it at all" (2026-12-23, `no-single-os-features`).
- Models: "from now on this is the only instance that may use 5.6. all others will be 5.5 until they get the bugs worked out." (2026-12-23, `only-coordinator-on-5-6`; the owner-typed 09:46:28 UTC message in the coordinator session confirms the reason).
- CI budget: "30 minutes is the budget. if it goes over 50 minutes this is a problem. if any test goes over 1 minute this is a problem. … big dumb needs to be fixed" (2026-11-29, relayed in a session; memory `sixty-minute-runs-too-large`).
- Process: workers write, only the integrator builds, once per stage (`coder-first-integrator-builds`); "sonnet doesnt do coding" (2026-11-28, `build-stack-and-model-roles`).

## 6. sushiclang.md compared with sushiclang-construction.md

sushiclang.md is the first Codex document (written about 01:55–02:19 UTC, rejected by the owner at 02:19 as "designed to impress me"); the construction document came after the 02:36 brief. Where sushiclang.md differs or says more:

- **Form.** It is a narrative study with four replacement milestones (own the request; own meaning with LLVM still generating code; own realization; own the dependency closure) and a phased order A–G. The construction document is an imperative specification of resident servers.
- **Says more: GUI.Forms lessons (ch. 02).** The meanings of a property write, `Theme::resolve`'s counterfactual activity flip (kept_resolutions, theme_resolution.cpp 607–615), the frame tracker's separate resolution/description/presentation bitsets, STXlib I/O debt and the multi-producer batch queue, PSFT's removal of the permutation pass, and house style read as a source of analysis leads, each turned into a compiler decision.
- **Says more: the disproving fixture (ch. 03).** The `MinimumSizeCapability::assign → PropertyCell::replace → same_value<Size>` path with a six-row table of controlled edits; "The decisive experiment is the addition of the friend": negative lookups must be stored. The construction document keeps only step 13.01.4.
- **Says more: the answer record and propagation (ch. 04).** Question, state, observations, product, evidence and cost per answer; "Equality belongs to the reader" with per-edge projections; a six-step edit propagation; handling cycles by meaning; a layered library order 0–7 inside one C++20 executable enforced by a layer checker. The construction document replaces this with keys F, R, B, Q, K, P, W, L and the J1/SUSHIP01 formats.
- **Differs: storage.** It says to "Prototype with an existing transactional index" and to use "an established digest implementation"; the construction document specifies its own formats. Neither mentions the owner's own Merkle algorithm.
- **Differs: the inherited toolchain.** It starts as a CMake compiler launcher around the pinned Clang, runs an executor in shadow beside Ninja, keeps "version-specific Clang plugins on their original host until equivalent native checks have matched", begins lowering through "LLVM IR as a replaceable handover", and says "Keep LLVM for all unowned targets"; milestone 3 "remains usable if this takes years".
- **Says more: optimizer and back end.** The "explanation of a refusal" as the first missing operator; pruning roots before realization; an uncertainty array indexed by realization × scenario × capability class × cost component; stopping by U − L; x86-64 Linux on the NUC as the first native host and AArch64 leaf functions next; ELF, Mach-O, COFF and WebAssembly writers; the patched macOS linker's empty-section unwind fixture.
- **Says more: measurements.** Source census at GUI.Forms `b09a31042` (1,022 `.cpp`, 35 C, 27 Objective-C++ under `src/`, 844 `.hpp`); include reach (`same_representation.hpp` from 895 of 1,084 roots); the historical cache proof (176 compilations, cold 67.63 s, relocated 1.25 s, one header edit missed 125 times and took 57.48 s); the FFT blocked-versus-sweep reversal; the existing opt_lint checks.
- **Says less.** No Conary, no feature-set address or generated selector, no servers or topology, no direct replication, no GitHub release layout, no packs, no loadouts or closure profiles, no migration of baselines.
- Its own attribution: "The owner supplied the direction. The names of work products, component interfaces, query rules, order of replacement, target priorities, experiments and retirement gates above are my proposals."

`Priroda-research-brief.md` (read in full) is Codex's interpretation of the researcher fork, not a compiler plan. It frames Priroda as the inner mechanism and stx_analysis as the parent, reads "bound lower, sometimes upper" as an instruction about what crosses a solved region's boundary, and ends with a seven-point test for a research answer. Its opening "commission, in your voice" is explicitly Codex's reconstruction, not the owner's words.

## Requirements the owner stated that the Codex construction plan omits or contradicts

Each item gives the owner's words and the construction section it conflicts with or leaves out.

1. **Direct replication between cache servers is not needed.** Owner (2026-12-24 03:17 UTC): "You do not need to configure Direct network replication between cache servers". The construction plan makes it the first act of installation ("Start two cache servers before admitting the first compiler feature", §01.06), gives it chapter 06 (peer protocol, synchronization, authority), puts "direct two-server exchange" in admission step 1 and "replicate through the peer route" in step 7 (§13.01), and includes `replicate` in the order language (§04.01). This also supersedes the owner's own earlier "must be served or replicatable directly over the network" (Codex thread, 02:36 UTC).
2. **No content-addressable repository or package manager; Git, rsync and cron instead.** Owner: "You do not need to configure … A versioned, content-addressable repository and package manager. .. For now, we work on top of GIT/rsync/cron type archeology." The plan's Repository server (§01.02, §01.05), SUSHIP01 packs and loadouts (§05.03–05.05), Conary inheritance of troves, shadows, changesets and filtered mirrors (§14.01), and "Repository before compiler" as admission step 1 (§13.01) contradict this.
3. **Equivalence validation is ceremony.** Owner: "It is mainly ceremony, not desired, to perform validation work that retained, incrementally updated, remotely acquired and freshly computed products are equivalent under their declared contracts. The use of common hash metadata and touched records as part of a file format is sufficient." The plan has a Validator server (§01.05), witnesses W and eligibility evidence (§02.05), "Require identical canonical products across equivalent repetitions and transport routes" (§13.03) and the adversarial orders table (§13.02). Consistent with the owner's 2026-12-13 ruling that process proof is ceremonial.
4. **Migration only as far as a stale cache history pays.** Owner: "preserve transactional rollback, only to the extent that caches can maintain a stale history and efficiently retrieve and bring back into warm depth items that are once again useful." The plan's baselines and migration (§07.03–07.04) and "migrate a retained earlier baseline" (§13.01.7) are not bounded this way.
5. **The whole Clang pipeline is replaced, not supplied.** Owner: "it replaces the entire clang pipeline wholesale"; "I'm game to totally throw clang out! to just dismantle it to pieces and make each of them really fast by doing them differently" (2026-12-23 12:54 UTC); "you're listening to llvm" / "Yes, own registers". The plan admits the existing toolchain as a supplier (§13.01.2), keeps "independently verified LLVM emission while replacing parsing" (§13.01.5) and retains "a reversible switch to the last accepted toolchain" with counts of remaining Clang and LLVM services (§12.09). It never commits to replacing LLVM's optimizer and register allocator, which the owner's Priroda work requires MIR to own.
6. **Scope: C and C++, AArch64 and x86-64, at Priroda's one generic configuration.** Owner: "designed to compile only C and C++, on ARM64 and X86-64 architectures of an exact generic width and configuration targeted by Priroda". The plan carries "the selected web profiles" (§13.01.6) and WebAssembly paths beyond this scope, and nowhere fixes one generic configuration per architecture. Open point the owner has not addressed: GUI.Forms' macOS host is Objective-C++ (27 files at `b09a31042`), which "only C and C++" does not cover.
7. **SIMD at GUI.Forms' width, no AVX-512, generic factorization.** Owner: "All SIMD code should follow the gui.forms SIMD width- no AVX512, prefer generic factorization." The plan's repeated-kernel service (§11.06) exposes vector widths as costed choices without this limit. (STXlib's tiers are scalar, 128-bit and AVX2+FMA selected by a function target attribute, never a command-line flag; the NUC itself has AVX-512.)
8. **Plugin capabilities become native capabilities.** Owner: "All clang features we rely on to make existing plugins work should have equivalent capabilities- designed by you, carefully, as native capabilities." The plan (§10.08–10.09) reproduces the harness's AST projection and the plugin fixtures but does not name the Clang features the plugins rely on (plugin loading, AST matchers, attributes, the reduced AST and JSON dump readers) as capabilities to design natively; sushiclang.md keeps the plugins on Clang until matched.
9. **One build per platform, good on the better chip and not degraded on the lesser.** Owner (2026-12-23 05:48 UTC): "we target one build close neough to optimal to be very good on a better chip but not degraded on a lesser one. so its one rule for every platform." The plan's scheduling service (§12.03) takes "a declared objective" but states no per-platform single-build rule and no lesser-chip gate.
10. **Work must be costed; sequential output; evictions priced.** Owner: "everything is either a workorder or an optimization being carried out on workorders, with costed behavior at different tiers" (08:03 UTC) and "we failed to correctly price work itself into the cumulative budget … a continually sequential non-parallel work order … minimizing evictions" (08:46 UTC). The plan's work orders (§04) carry resource bounds but no cost tiers, and its optimizer (§11.05) does not name eviction or retirement costs.
11. **Bootstrap downloads in minutes.** Owner: "instantly distill a cold loadable built set of artifacts in a worker or locally and place them on a repository to allow someone to download and bootstrap stx.build along with a cache of gui.forms in mere minutes and from there to bootstrap a build of their gui.forms based application in only a few more." The plan's GitHub transport (§08) states formats and limits but no time target, and couples delivery to its pack and replication machinery.
12. **GUI.Forms tests dogfed as soon as possible.** Owner: "use Gui.Forms tests automatically dogfed as soon as possible to ensure code quality." The plan reaches the GUI.Forms gallery and test consumers only at "Own meaning" (§13.01.5), after the repository, the existing-toolchain supplier and the first solved question.
13. **Everywhere, the NUC first.** Owner: "Everything should work everywhere- on a windows desktop, osx device, or linux server, local or a github worker bootstrapping from a repository, with linux server, the NUC, being the first dogfed system." The plan's worker parity (§08.03) covers GitHub and the NUC but not MIR itself running on Windows and macOS hosts.
14. **The order of work after coding.** Owner: documentation "on the M4" in GUI.Forms' style only "When the coding is done, building, and in a reasonable status and not before", then "Transition STX.Build onto STX.Build, and continually improve until it is as good as or better than clang in terms of build outputs, and extremely fast." The plan has no documentation stage and no self-hosting dogfood loop beyond §12.09.
15. **The seed is "a specified seed".** Owner dropped Codex's word "minimal". The plan's "pinned seed" (§12.09) agrees; neither says what it is (see `mir-hosts-and-seeds.md`).
16. **The owner's Merkle base.** Owner (2026-12-01): "on merkle trees- we have an plausible algo base for those … for this, its design might work well." The plan defines its own identity function H (§02.05, §05) without considering it.
17. **Our own libc++ and libc, our allocator inside the membrane** (memory-recorded, 2026-12-13 and 2026-12-15). The plan's runtime resolver (§12.07) preserves "STXlib's allocator ownership" but leaves the C library and C++ runtime as resolved inputs rather than ours on every platform.
18. **Misoptimization forensics stays silent until it matters.** Owner (2026-12-01): "the only thing it looks for is clear counterexamples to the expected behavior … invisible until it matters." The plan's emitted-code review (§11.07) is consistent and adds "rejected alternatives" and "the smallest decisive counterexample"; nothing contradicts, but the owner's renaming to "analytical forensics system for giving the clues" stresses clues for a person over verdicts.
19. **Not stated either way.** The incremental linker and product assembler, listed by Codex at 03:02 UTC, is absent from the owner's list of needed systems; the plan keeps it (§12.06). This needs the owner's ruling or a coordinator decision, not an assumption.
