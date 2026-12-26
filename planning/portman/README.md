# The Portman Project

26 December 2026 · Clang3 · Apache-2.0 WITH LLVM-exception

Replace Clang incrementally while retaining a functioning C and C++ toolchain. Start from the LLVM 23.1.7 release. Keep its ordinary invocation, plugins, target selection, diagnostics, generated code and other observable effects under continuous comparison. Split computation where it is independently replaceable. Preserve a direct call where an exchange of live state is cheaper than a process boundary. Give tools that already have a complete input and output contract an independent entry point. Introduce residence without assuming that a compiler instance or its globals survive a request safely.

**The decisive test is a complete clean build of unmodified Clang by a self-built Clang3 against a complete clean build of the same Clang by stock Clang.** Require equivalent results and a repeatable reduction in elapsed time. Determine what the changes to the source contribute independently from physical placement and profile-guided construction. Keep construction cost, elapsed time, CPU time, instruction counts and output identity separate. The performance of code the compiler emits is a different experiment.

This programme starts with a working Clang. The earlier MIR construction plan and its wave gates are historical. The [Priroda design and measurements](../DESIGN.md) remain relevant when ordering work. A compilation cache, precomputed answers for the benchmark and changes to the user's optimization level are inadmissible as evidence for a faster compiler.

## Engineering method

For each system a single investigator establishes intent, general problem, system constraints, physical work, the corresponding general operations and the best combination of techniques known for those operations. State what would change the choice. Two designers then contest the application and architecture, specify the abstract pieces, and work out which pieces can supply which others in construction order. Record the disagreements that changed the design. Settle boundaries between systems before implementing them.

| Area | Investigation | Design and construction contract |
|---|---|---|
| STXlib types, storage, authority and services | [Foundation](foundation-research.md) | [Foundation design](foundation-design.md) |
| Sources, preprocessing, semantics and interchange | [Frontend](frontend-research.md) | [Frontend design](frontend-design.md) |
| Lowering, optimization, machines and image | [Engine](engine-research.md) | [Engine design](engine-design.md) |
| Invocation, controller, bootstrap and qualification | [Operations](operation-research.md) | [Operations design](operation-design.md) |

The system boundaries describe capabilities. A working change can remove a boundary that formerly forced two components to discover the same fact. A change that prevents another consumer from recovering information it needs has a cost even when that consumer is absent from the timing run. No code may claim reuse of an answer whose full conditions of validity remain unknown.

## Scope of substitution

An upstream implementation remains the supplier until an independently qualified replacement takes over. Inventory changed paths, admission results and unchanged components together. An added command that just invokes the installed compiler cannot establish replacement. Use the actual candidate executable and its linked components in the build. Distinguish native one-shot execution, service execution with isolated children, and an engine that retains compilation state. Evidence from one of these modes supports claims only for that mode.

New Portman code follows the [house style](https://github.com/malkuth-software/notes/blob/main/HOUSE_STYLE.md) and STXlib's vocabulary and ownership rules. The STXlib fork is a set of explicit changes over a pinned revision, developed and distributed with STX.Build. No host library or allocator is silently substituted into a target program. Keep existing third-party notices. Publish construction material with [STX.Build](https://github.com/malkuth-software/stx_build/tree/portman/portman), experiments and results with the notes. Publish neither local machine records nor unrelated files.

## Independent products

[D03 investigation](components-research.md) and [the standalone frontend and assembler](components-design.md) define the first executable boundaries. The [service contract](service.md) covers calls, outcomes, isolation and the limits of persistent state. Qualification of each separate entry is independent of the monolithic compiler proof.

## Build systems and downstream applications

The [downstream comparison](dogfood-research.md) exercises the compiler on STXlib, stx and GUI.Forms at independent, mutually compatible pins. Preserve each project's own dependency graph and verify its real targets under both drivers. Label unavailable configurations explicitly.

The [native launcher investigation](driver-research.md) and [build-session design](driver-design.md) address ordinary parallel build calls. The launcher keeps the real compiler visible to the build system and serves opted-in batch work through a run-scoped local controller. Its costs need independent measurements. A compiler speedup in direct mode says nothing about the effect of taking this additional route.

## Selecting further source work

The [diagnostic investigation](diagnose-research.md) and [paired reconstruction procedure](diagnose-design.md) state how to make individual compiler costs observable after both self-builds. The selected jobs cannot settle whole-build performance. Keep their validation split unused until there is a specific frozen change.
