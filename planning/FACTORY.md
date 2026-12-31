# The factory: MIR as the owner specified it

2026-12-24. This document restates the owner's construction specification (`sushiclang-construction.md`, Revision 1, with the study `sushiclang.md` beside it, in `Documents/Codex/2026-12-23/claude-thread-49c3859e-fbbf-440a-8cfc/outputs/`) as the plan of work for where the work stands today. It changes the specification only where the commission, a later ruling of the owner's or `planning/FOUNDATION.md` requires, and where a choice of the specification's is dangerous, inefficient or a trap; section 11 names each such change with its reason. By FOUNDATION rulings 39 to 41 it governs `planning/MIR.md` sections 4.24 and 4.25, its waves and its milestones, and section 10 states every change it makes to the plan and to the briefs. Section numbers of the form 01.05 or 13.01 are the specification's.

## 1. The owner's words

**2026-11-25**

> there doesnt need to be a store, set, or revert. its just a chained sequence.

**2026-12-24**

> inherently, it always remains online, because its a build system on a build server.

**2026-12-24**

> the fact that you asked suggested you did not understand what was requested. what do you mean by a resident compiler?

**2026-12-24**

> so, i say add our MCP system too if you like, but i want this thing as easily handled as an openwrt router's uci system or windows net user system. I do not want it to be arcane or brittle commandments. I want it to be easy to target and issue commands to. if people want to use it like clang, yes, it should be an on demand command, but the pipeline is the same pipeline, shares the same warm systems.
>
> but- the fact that you did it the opposite of what i asked for is concerning. I expect someday, not today, to be a claude agent, where I can build a program by proscribing a semantic explanation of what i want and a much cheaper model that knows what we have assembles the functions we have into a presented summary, as function definitions and inspectable code, I then use them in the program, and i then send this definitions + glue spec to the compiler and quickly get the program i ask for- and i can save this recipe or share it with others. I expect in that world every function's exports and imports are visibly part of a networked graph, and every program that is a composition of functions is a dag, and all such dags and graphs are not merely visual representations but also combined into proofs of safety and correctness at the granular level. I suppose in the same world the language itself evolves, but i have no clear expectation of the shape it would take.
>
> Todays request was the first step towards such a world- an online factory to rapidly, very rapidly, even from cold status, build programs. i gave sufficient specificity.

**2026-12-24**

> c. it will be fine. the compiler isnt a compiler. it is pieces of a system. right now on github when i want to compile gui.forms there is no compiler. there is a bazillion files and objects being manhandled. so theres really no compiler. and theres no such thing as a compiler. there are only a series of components that produce a further output. clang is just a system that rolls that all up into one system. and does it inefficiently. such commands do things like administer updating from or to a remote cache, request a build, etc. think carefully here. you're still too interested in the compiler aspect.

**2026-12-24**

> it was A> why would we need to be able to address.. functions???

**2026-12-24**

> listen. i gave you a very detailed set of explanations about what to do i had multiple conversations about what to do i modeled the world of what to do and i expect common sense that supports that and corresponds to that. tomorrow's function chaining capacity is itself a possible additional component that digests a recipe and turns it into files to be built. the influence of conary /rpi linux is very much so alive and well here.

## 2. What MIR is

MIR is a standing system of resident, independently replaceable components that manufacture typed, versioned products on demand (01.01). A request names a repository coordinate, a feature address and a selection of programs or packages; the system resolves it once into an immutable description of the result, determines which constituents it already holds and which still hold under their recorded observations, obtains from an attached cache layer those made elsewhere, has its components produce the rest, and publishes the completed collection, keeping the observations that justify each constituent so that the next request, here or on another machine, consumes the answer instead of repeating the work (01.01, 03). Every constituent is a product with a stable name and an immutable identity, and a larger product is a named collection of exact identities (01.02, narrowed in section 3). The unit of reuse is the smallest product an independent consumer can accept or refuse on its own, a preprocessed header, a declaration, a layout, an object, an image, a test result, and grouping products into a piece of work, a cache layer or an installation changes no product's identity (01.03). A component is anything that turns stated inputs into a further output: fetching a repository at a revision, reading a manifest, preprocessing, parsing, lowering, encoding, linking an image, running a test, distilling a cache layer, publishing or fetching one. None is privileged; the shipped seed's Clang and LLD are coarse components scheduled from the first day, and each finer component of MIR replaces part of one behind an unchanged surface. The system is one process per machine, on the build host a service started with the machine and never stopped for idleness, holding the store, the attached layers, the live view of the sources and the loaded components (01.04). Its commands administer it as `uci` administers a router: what it holds, what it is doing, its sources and their pins, its components and their versions, its caches and their remotes, and the requests made of it, each command one line in and one reply out.

## 3. The standing system

### 3.1 One process, one store

The factory is the process `mir serve`, run on the build host as the unit `mir-factory.service` in `mir.slice` (YARD.md), enabled at boot, restarted by the service manager if it exits, and with no idle end. It owns the store (MIR.Base) and is its only writer; it holds the attached layers (MIR.Cache), one live view of every source it serves (MIR.Base `view`), the registry of components, the order table, and MIR.Order's worker threads. Components written in MIR run in that process as registered producers. External components (the seed's tools, Git, the release tool, a repository's own configure step) run as child processes under MIR.Order `process`, each staged with its declared inputs, under a deadline, its outputs taken by content. The same program runs on every host (plan rule 5). On a host with no service unit, the first `mir` line that finds no factory starts `mir serve` there, detached, on that host's store, and then sends its line to it; the factory runs until the machine ends or `mir stop factory` stops it, and on the build host the service manager starts it again. A new version of the factory takes over through `mir activate factory order=<n>`, on the same store. There is no second way to answer a request: nothing runs a request in the client's own process.

The factory takes the yard's build slots through the same lock files `slot` uses (`run/queue.lock`, `ticket.<n>`, `slot.<k>`), at most two, holding a slot only while work of its own is running and releasing both when idle, so that `slot --measure` and the CI runners keep the rules of YARD.md; `pause` freezes it with everything else in `mir.slice`. Its workers are the slots it holds times `MIR_JOBS` (4).

### 3.2 The specification's servers here

| Server (01.05) | Commission | Here | Program, module | Name here |
|---|---|---|---|---|
| Repository | narrowed: no repository or package manager; Git, rsync and cron as transport | a source is a Git repository pinned or followed at a branch; a revision is resolved once per order and recorded; uncommitted changes are the content of a working tree seen through the view, recorded with the commit it sits on | MIR.Build `source` (fetch through the Git component); MIR.Base `root_names`, `view`; MIR.Factory `intake` (resolution) | source |
| Feature registry | kept | permanent slots, typed values, complete assignments with identities; profiles, defaults, implications and exclusions in a catalog; false, absent, inapplicable and unresolved kept apart | MIR.Base `feature` | profile, feature set |
| Planner | kept | an order is sealed from its request, enumerated against what is held, queued with every other order, executed as pieces of work, and recorded | MIR.Factory `intake`, `plan`, `work`; MIR.Order executes | order, work |
| Cache | kept; replication dropped | the store, selectors, layers, distillates, retention, and the two remotes of W4 | MIR.Base (store, questions, history); MIR.Cache (`selector`, `layer`, `resolve`, `distill`, `retain`, `remote`, `loadout`) | cache |
| Compiler services | kept, as components | every producer, the seed's tools first, MIR's own programs 6 to 23 by kind as each stands | programs 6 to 23; MIR.Build `component`, `execute` | component |
| Resolver and linker | kept | one component among the others | MIR.Link | component `link` |
| Validator | dropped ("mainly ceremony"; identity and touched mark suffice) | none; tests compare against the seed, Forensics gives clues, nothing gates reuse on a verdict | none | none |
| Publisher | kept | live layers to the cache branch, stable distillates to release assets, installed collections switched atomically | MIR.Cache `distill`, `remote`; MIR.Build `export`; MIR.Factory `install` | cache remote, install |

The factory's own parts, which the specification places in 01.04 and 04.04 as every server's endpoint and conversation, are MIR.Factory's: `line` (the command grammar and replies), `serve` (the endpoint), `mcp` (the same commands through `stxlib::mcp`), `cc` (the Clang-style translator), `client` (the `mir` command). The yard (MIR.Boot) is the host beneath it: the slice, the slots, the mirrors, the run hosts, the timers.

### 3.3 Components

Every component is registered with what it consumes, what it produces, and an identity of its implementation: an external tool by the digest of its files, a MIR component by its rule epoch (MIR.Base `epoch`). An order may name the components it permits (`with=`); otherwise the factory takes, for each kind of product, the finest registered component whose epoch builds.

| Component | Consumes | Produces | Identity | Stands from | Retired when |
|---|---|---|---|---|---|
| `git` | a source and a revision or branch | a checkout at a commit; a push of a cache branch | digest of the host tool, pinned in the yard's tools root | F1 | never; it is the transport |
| `rsync`, `release` | a directory or a release asset name | the files, checked against their names and trailers | digest, pinned | F2 | never |
| `seedbuild` | a `mir-program` package and its parents | MIR's programs, their tests run | its own build by the seed list | F1 | when MIR.Build `describe` reads format 1; it remains stage 0 |
| `repo_build` | an imported package (its own CMake build: configure, build, test) | the build tree's products and test results, by content | the source's own toolchain files and the seed | F1 | per package, when MIR.Build `import` serves it |
| `cmake` | an imported package's configure inputs | its Ninja graph, as an opaque action under declared inputs | digest of the host's CMake, pinned | F2 | per package, when MIR.Port's manifest for it lands |
| `clang` (seed) | one compile, assemble or preprocess action with its observed inputs | object, preprocessed text, dependency file, diagnostics | `seed.lock` identity | F1 | per product kind, as MIR's components answer that kind |
| `lld`, `llvm-ar` (seed) | link or archive actions | images, archives | `seed.lock` identity | F1 | when MIR.Link answers `link.image` for the target |
| `test` | a test program, its data, a run host | a result per test, as an answer | MIR.Build `test` epoch | F1 | never |
| `oracle` (seed) | a corpus unit and an oracle kind | the seed's tokens, trees, layouts, objects | `seed.lock` identity | F2 | when the seed is retired |
| MIR's components | questions of their kinds | answers of their kinds | rule epochs | as each program stands | never; superseded by epoch |

`repo_build` is the coarsest component: a repository's own build run whole, so that GUI.Forms and its tests are built and run by the factory from its first day. `cmake` with the seed's `clang` is the next grain: the factory reads the Ninja graph and runs each edge as its own piece of work, each compile keyed by its observed inputs. MIR's own components then replace the seed's `clang` kind by kind: first `prep.preprocessed` (MIR.Prep's preprocessed text compiled by the seed), then objects, then images. Building MIR requires only the seed and STXlib (FOUNDATION ruling 35); an imported package requires what its own repository requires, and the factory registers those tools by digest.

### 3.4 Names of the present plan

| Present name | Disposition | Reason |
|---|---|---|
| MIR.Driver (row 24) | dissolved; row 24 is MIR.Factory | it named a program that drives a compiler; the row's work is the standing system and its doors |
| Driver `resident` | dissolved into MIR.Factory `serve` | the factory is the system, not a mode of a command |
| Driver `pipeline` | renamed `compose`, a producer of `invocation.outputs` like any other | a pipeline with an entry presumes a privileged path |
| Driver `command_core`, `command`, `render` | MIR.Factory `cc` and `render`: the Clang-style translator | a door into the system |
| `mir-driver` | `mir-factory` | follows the row |
| `driver.kinds`, kinds 192 to 199 | `factory.kinds`, same numbers | follows the row; nothing has been built under them |
| MIR.Front, `front.md`, `front-2.md`, `front.kinds`, `mir/front/` | MIR.Prep, `prep.md`, `prep-2.md`, `prep.kinds`, `mir/prep/`; program number 9 and every kind number unchanged | "front" names a place in a compiler; the program turns files into preprocessed token streams |
| MIR.Base `order` | moved to MIR.Factory `intake`; Base keeps the evaluation modes (load only, permitted producers, tier) | the order record is the factory's; Base evaluates questions |
| MIR.Forensics `export` | `llvm_text` | `export` is an order of the system |
| "compiler programs", "MIR's front end" (plan and briefs) | "components", "the language components" | the words name nothing in the system |
| MIR.Order | kept | it executes and schedules work, the commission's "work-order execution and scheduling" |
| Boot `stages`, `witness` | `stages` become orders of the factory (section 9, step 7); `witness` withdrawn (X33) | a stage build is a build from an empty store |

## 4. The address of a request

### 4.1 Paths

Everything the system holds is addressed by a dotted path. A segment is one or more of `A-Z a-z 0-9 _ -`; `.` separates segments and never occurs in one. The first segment is either one of the system's nouns, `factory`, `source`, `profile`, `cache`, `order`, `work`, `component`, `setting`, `install`, `host`, or a package name. A package name equal to a noun is refused when its source is added. A prefix of a path addresses everything beneath it. Nothing finer than a product of a package is addressed: no source file, no unit, no function. What the store keys on inside is MIR.Base's and is no part of the surface.

A package is what a source declares: a format-1 manifest's package (`planning/MANIFEST.md`), a `mir-program` package of stx_build, or an imported CMake project, named by its source. Its products are its programs, libraries and tests, addressed `<package>.<product>`, the names its manifest's `uses` already writes (`stxlib.state`, `core.test`) or the CMake target names of an imported project.

### 4.2 The coordinate, the feature address and the selection

A request carries, besides its path, named attributes: `rev=` (02.01): a branch name, a full commit, `pin` (the source's pin, the default when one is set) or `tree` (the working tree as it is, recorded with its base commit), resolved once when the order is sealed and never read again within the order; `profile=` (02.02): a named profile of `profile.*`, expanded under the catalog into a complete feature set with its identity, an unresolved value refusing the request; `closure=` (04.03): `run`, `consume`, `test`, `reuse` or `rebuild`; `source=`: the source a package is taken from where more than one declares it (a yard mirror, section 9); `with=`: the components permitted, as component paths; `permit=build` or `permit=load` (04.02: a load never builds); `store=fresh`: the order runs on an empty store of its own (13.01 step 7). The sealed order records the request as written and its resolution: the commit, the feature-set identity, the selection expanded against the sources' packages, the closure and the permitted components (04.01).

### 4.3 What is addressed

| Kind of thing | Path | Example from the owner's repositories |
|---|---|---|
| the factory itself | `factory` | `factory.state` |
| a source | `source.<name>` | `source.gui_forms` (malkuth-software/gui_forms) |
| a source's attribute | `source.<name>.<attribute>` | `source.gui_forms.pin`, `source.gui_forms.branch` |
| a profile | `profile.<name>` | `profile.linux-x64` (GUI.Forms' platform names: `linux-x64`, `linux-arm64`, `macos-arm64`, `windows-x64`, `windows-arm64`) |
| a package | `<package>` | `gui_forms`, `gui_forms_tests`, `stx`, `plan-paint`, `stxlib`, `core` |
| a program of a package | `<package>.<product>` | `gui_forms.gui_forms_gallery_linux` |
| a library of a package | `<package>.<product>` | `stxlib.state`, `gui_forms.gui_forms_core` |
| a test of a package | `<package>.<product>` | `plan-paint.paint-warp-tests`, `core.test` |
| the store | `cache.store` | `cache.store.generation` |
| a cache layer | `cache.layer.<name>` | `cache.layer.l0007` |
| a cache remote | `cache.remote.<name>` | `cache.remote.live` (the branch of W4), `cache.remote.stable` (the release assets of W4) |
| an order | `order.<number>` | `order.2043` |
| a piece of work | `work.<number>` | `work.88` |
| a component | `component.<name>` | `component.clang`, `component.seedbuild`, `component.prep` |
| a setting | `setting.<name>` | `setting.workers`, `setting.history_bytes` |
| an installed collection | `install.<name>` | `install.gui_forms-sdk-linux-x64` |
| a run host | `host.<name>` | `host.m4mini`, `host.raven-win` |

## 5. The commands

### 5.1 The line

A command is one line: an optional tag `#<word>`, a verb, at most one path, and `key=value` attributes in any order. `<path>.<key>=<value>` is the same as `<path> <key>=<value>`, so every fact line a reply prints can be pasted back as an attribute. A value is a bare word of `A-Z a-z 0-9 _ . / : @ + -`, or a JSON string, number or array. Lines chain: `a && b` runs `b` only if `a` succeeded, `a ; b` runs both, and one reply numbers the parts. `mir <words>` sends one line made of its words and prints the reply; `mir` with no words reads lines from standard input and replies to each before reading the next. There is no staging, no commit, no revert, no session and no prompt: a line takes effect when accepted, and the system's state is the only state. A verb with no path lists; a verb with a path acts on that thing. An unknown or mistyped attribute is refused before anything is done, and the refusal names the valid attributes. Settings, sources and profiles are tables a person edits, in the manifest's TOML subset (FOUNDATION ruling 7): `<state>/factory.toml` (`setting.*`, `cache.remote.*`), `<state>/sources.toml` (`source.*`) and `<state>/profiles.toml` (`profile.*`). The factory reads them through its view at each order, so an edit takes effect at the next line with no command; `show` prints what it read. There is therefore no `set` verb. A pin is the system's own state and is made by `pin`.

### 5.2 Verbs

| Verb | Operation (04.01) | Acts on | Does |
|---|---|---|---|
| `help` | | anything | the verb's or the path's arguments, their types and one example; an unknown path names the nearest |
| `show` | | anything | every fact under the path, one per line; no path: the state of the system |
| `resolve` | `resolve` | a selection | seals the order and prints its resolution; runs nothing |
| `plan` | `plan` | a selection | prints the enumeration (04.02): counts of keep, obtain, derive and retire, and the components each derive takes |
| `build` | `build` | a selection | accepts an order, prints its resolution and plan, and returns; the work runs in the factory |
| `check` | `check` | a selection | as `build`, with the selection's tests run and their results kept as answers |
| `load` | `load` | a selection | brings the selection's closure into the store or an install from attached layers; never builds; a missing constituent is its result |
| `update` | `update` | a cache remote, a source, an install | brings the thing current from where it comes from: a remote's new layers fetched and attached; a source's branch fetched and its head recorded; an install updated to a new build of its members (07.02) |
| `export` | `export` | a cache remote, a selection | sends products out: a delta layer distilled and pushed to `cache.remote.live`; a consolidated distillate uploaded as a release of `cache.remote.stable`; a selection's closure written to a directory (`to=`) as an offline bundle (08.01) |
| `migrate` | `migrate` | `cache.store` | converts stored answers after a change of record schema by the converters their kinds register (07.04); a change of rule needs no command |
| `activate` | `activate` | an install, `factory` | switches the install to an order's built collection, atomically, if its generation is `expect=` (04.01); for `factory`, restarts the factory into an executable an order built, on the same store |
| `pin` | | a source, a component | fixes the revision or version a path resolves to by default |
| `follow` | | an order | prints each change of the order's state until it ends, then its verdict |
| `why` | | a product and an order | the first observation that differed, or that nothing did (13.01 step 3) |
| `stop` | | an order, a piece of work, `factory` | cancels it (04.06); a shared piece of work stops when no order needs it |

`replicate` is not a verb (section 11). A form is guessed from two others: `show gui_forms` and `build gui_forms` give `check gui_forms`, `why gui_forms` and `load gui_forms`.

### 5.3 The reply

A reply is zero or more lines, then one verdict line. A fact is `<path>=<value>`, the full path every time, so that lines can be filtered and pasted. A failure is `error: <code>: <message>` followed by `hint: <text>`. The verdict is `. ok`, `. error`, or in a chain `. error at <n>`, followed by the tag when one was given. The exit status of `mir` is 0 after `. ok` and 1 after an error. Replies are in English, never localized, never aligned in columns. A follow prints facts as the state changes and its verdict at the end.

| Code | Meaning | Hint gives |
|---|---|---|
| `not_found` | no such path | the nearest paths |
| `ambiguous` | a package declared by two sources | the sources, for `source=` |
| `invalid_arguments` | an unknown, missing or mistyped attribute | the verb's attributes and types |
| `unknown_verb` | no such verb | the verbs |
| `refused` | the order would need work its attributes forbid; a reserved name | the attribute that would allow it |
| `missing` | a load whose closure is not all held | the missing products, sorted, as facts before the error |
| `conflict` | an activation whose expected generation is not the current one; a pin to a commit not on the branch | the current generation or the branch head |
| `unavailable` | a capability the order needs is absent: a component, a run host, the network (13.02, last row) | which one |
| `unsupported` | a format or version the factory cannot read | the versions it reads |
| `corrupt` | bytes from outside that do not match their identity | the file and its expected identity |
| `failed` | a piece of work failed | the piece of work and the path of its captured output |
| `stopped`, `deadline_reached` | the order was stopped or hit its bound | the piece of work |
| `busy` | the order table is at its bound | the orders running |
| `internal` | a broken invariant in the factory | the factory's log path |

### 5.4 The commands and their replies

The values below are examples; the forms are exact.

Updating from a remote cache:

```text
$ mir update cache.remote.live
order.2041=update
order.2041.remote=cache.remote.live
order.2041.stack=4a0c9e2b7d118f53a6c2e90d1b7f3e85
order.2041.layers.fetched=1
order.2041.bytes=48213504
cache.layer.l0007.attached=yes
. ok
```

Updating a remote cache from this one:

```text
$ mir export cache.remote.live
order.2042=export
order.2042.layer=cache.layer.l0008
order.2042.objects=1917
order.2042.bytes=61734912
order.2042.consolidated=no
order.2042.pushed=cache/live
. ok
```

Publishing a stable version:

```text
$ mir export cache.remote.stable name=gui_forms-1.0.6 profile=linux-x64 closure=consume
order.2050=export
order.2050.release=gui_forms-1.0.6
order.2050.layers=4
order.2050.bytes=187695104
. ok
```

Requesting a build and following it:

```text
$ mir check gui_forms_tests profile=linux-x64
order.2043=check
order.2043.source=gui_forms_tests@1d7e0c5a90b34f6e8a12c4d7b9e03f56a8c21b47
order.2043.profile=linux-x64
order.2043.features=91b0d2c6e4a87f13b5d09e2c7a6f4318
order.2043.plan.keep=2291
order.2043.plan.obtain=0
order.2043.plan.derive=49
order.2043.state=running
. ok

$ mir follow order.2043
order.2043.done=12
order.2043.done=49
order.2043.state=committed
order.2043.checks.passed=926
order.2043.checks.failed=0
. ok
```

Asking why something was or was not rebuilt:

```text
$ mir why gui_forms.gui_forms_gallery_linux order=2043
gui_forms.gui_forms_gallery_linux.rebuilt=yes
gui_forms.gui_forms_gallery_linux.first=work.88
work.88.does="compile src/core/binding/binding/binding.cpp"
work.88.observed="include/gui_forms/binding.hpp"
work.88.was=c27e14f09a3b58d6e1f2a7c4b09d3e61
work.88.now=6f3a90b1d27c4e58a0b9f1e2d3c47a85
. ok

$ mir why stxlib.state order=2043
stxlib.state.rebuilt=no
stxlib.state.answer=order.2031
stxlib.state.reason=observations-equal
. ok
```

Listing what the system holds, at each level:

```text
$ mir show
factory.state=up
factory.generation=412
factory.workers=8
order.running=1
order.queued=0
work.running=8
source=["gui_forms","gui_forms_tests","stx","stxlib","stx_build","plan-paint"]
cache.layers=7
. ok

$ mir show cache
cache.store.generation=412
cache.store.bytes=21474836480
cache.layer.l0007.class=project
cache.layer.l0007.bytes=48213504
cache.remote.live.url=https://github.com/malkuth-software/stx_build.git
cache.remote.live.branch=cache/live
cache.remote.live.stack=4a0c9e2b7d118f53a6c2e90d1b7f3e85
cache.remote.stable.url=https://github.com/malkuth-software/stx_build/releases
. ok

$ mir show gui_forms
gui_forms.source=gui_forms
gui_forms.kind=cmake
gui_forms.products=["gui_forms_core","gui_forms_gallery_linux","gui_forms_text_engine"]
gui_forms.built.linux-x64=order.2043
. ok

$ mir show component.clang
component.clang.version=23.1.7-gf2
component.clang.lock=seed.lock
component.clang.produces=["unit.object","unit.preprocessed","invocation.outputs"]
component.clang.replaced=["unit.preprocessed"]
. ok
```

The state of the system's work, and stopping a piece of it:

```text
$ mir show work
work.88.order=order.2044
work.88.does="compile src/core/binding/binding/binding.cpp"
work.88.component=component.clang
work.88.state=running
work.89.order=order.2044
work.89.state=waiting
. ok

$ mir stop order.2044
order.2044.state=stopped
order.2044.work.stopped=2
. ok
```

Pinning and activating a version:

```text
$ mir pin source.gui_forms rev=1032b9c71fcffd824f0a2f97a793971e1ed5b032
source.gui_forms.pin=1032b9c71fcffd824f0a2f97a793971e1ed5b032
source.gui_forms.branch=main
. ok

$ mir activate install.gui_forms-sdk-linux-x64 order=2043 expect=3
install.gui_forms-sdk-linux-x64.generation=4
install.gui_forms-sdk-linux-x64.order=order.2043
. ok

$ mir activate install.gui_forms-sdk-linux-x64 order=2047 expect=3
error: conflict: install.gui_forms-sdk-linux-x64 is at generation 4
hint: expect=4
. error
```

A load that may not build, and a mistyped path:

```text
$ mir load gui_forms profile=macos-arm64 closure=consume
gui_forms.missing=["gui_forms.gui_forms_core"]
error: missing: 1 product is not held and load does not build
hint: build gui_forms profile=macos-arm64 closure=consume
. error

$ mir show gui_form
error: not_found: gui_form
hint: gui_forms gui_forms_tests
. error
```

A chain, as a timer of the yard runs it:

```text
$ mir update source.gui_forms && check gui_forms_tests profile=linux-x64 && export cache.remote.live
...
. ok
```

### 5.5 Closure profiles

| Profile (04.03) | Includes | Held here as |
|---|---|---|
| `run` | images, runtime obligations, configuration, assets | MIR.Cache profile `run` |
| `consume` | the selected SDK, public headers, import libraries, export records, required tools | `consume`, with MIR.Build's export record |
| `test` | the exact tested build, settings, test inputs, required source | `test` |
| `reuse` | products, selector paths, the observations needed to reuse them | `reuse` |
| `rebuild` | the source closure, tools, policies, every input needed offline | `rebuild` |

Mirror is dropped with replication. A profile is part of the request and of the distillate it produces; an installed application is never offered as a means to rebuild (04.03).

### 5.6 Authority and reach

Authority is the operating system's user. The endpoint is `<state>/run/factory`, a socket of mode 0600 in a directory of mode 0700 on POSIX hosts and a pipe restricted to the user on Windows; the factory accepts a connection only when the peer's user is its own, checked by the kernel. On the build host `<state>` is `~/mir`. A command from another machine is `ssh linux_build mir <words>`; ssh carries the user. A GitHub worker runs a factory of its own (section 8) and is never reached from outside.

## 6. The same commands through MCP

`mir mcp` serves the owner's MCP system, `stxlib::mcp`, on standard input and output; `ssh linux_build mir mcp` is the remote form. Every verb is one tool, named as the verb (`show`, `build`, `update`, …), declared once in MIR.Factory `line`'s command table from which the line grammar, `help` and the MCP tools are all generated. A tool's input schema has `path` and the verb's attributes, closed (`additionalProperties` false); its output schema is `{facts: [{path, value}], verdict}`; read-only verbs are annotated `read_only`, `stop` and `activate` `destructive`. Each call is sent to the factory as one line and its reply returned as structured content with the same lines as text. Errors are MCP tool results marked `isError` carrying the same code and hint. The modern revision of `stxlib::mcp` carries everything in each request and keeps no session, as the line form does. Since `stxlib::mcp` admits `.` in a tool name, nothing is flattened: paths are arguments, never tool names.

## 7. The Clang-style command

`bin/clang`, `bin/clang++`, `bin/clang-23`, `bin/clang-scan-deps`, `bin/ld.lld`, `bin/ld64.lld` and `bin/lld-link` are hard links to `mir`. Under those names `mir` is MIR.Factory `cc`: it scans its command line by the census's option table (the present Driver brief, sections 2.1 and 2.2, unchanged in substance) into a canonical invocation, its root bindings, its working directory and the closed list of environment variables, and sends one request, an `invocation` order whose subject is that canonical invocation, to the factory on its host, starting it if none runs (3.1). The factory answers it through `compose`, which asks the registered producers of `invocation.outputs`: the seed's `clang` as one coarse action from the first day, MIR's components as each answers its kind. The factory writes the outputs, since client and factory are one user on one file system, and replies with standard output, standard error, the files written with their identities, and the exit status, which the translator reproduces byte for byte. A Ninja build of GUI.Forms with these names as its compiler therefore runs every compile in the one warm system, and each compile is a piece of work any other order can reuse. A command line the option table does not model is served by the seed's `clang` as an opaque action with its whole argument vector as input, its outputs taken by content and nothing reused from it (09.01, 03.02); once the seed's `clang` is retired for that kind, such a line is refused with its finding. The translator is the only part of MIR that knows Clang's command language.

## 8. Rapid from cold

### 8.1 Loading

| Mode (07.01) | First action | On a missing constituent | Success |
|---|---|---|---|
| Warm local | sweep the view of the order's sources; look up each sealed root question | its producer runs, or a layer's answer is mapped | every product current; a no-change order is one sweep and one lookup per root |
| Cold online | `update cache.remote.stable` (or `.live`): fetch the stack file, then only the layers the store lacks; attach | build, if `permit=build` | the order answered from attached layers, no producer run for what they hold |
| Warm online | `update cache.remote.live` while the attached stack keeps serving | fetch the new delta layer; attach it as a new generation | the new generation switched in one commit (MIR.Base `root`) |
| Offline pinned | resolve a pinned source and an attached stack; no network component is permitted | `missing` with the sorted set, or a build from the offline closure | zero network access |
| Offline import | `update cache.remote.<dir>` from a directory carried in (rsync or removable media) | each layer's base list must be the stack's | the target reproduces after the directory is removed |
| Ephemeral CI | a factory started in the job on a fresh store; `update cache.remote.stable`, then the order | as cold online | the same products as on the NUC for the same sealed order |

A missing prerequisite, an unsupported format, a corrupt file and a prohibited network access are the distinct codes `missing`, `unsupported`, `corrupt` and `unavailable`; authorization is the user and is not an outcome.

### 8.2 GitHub as a transport

The owner's W4: the live cache is a branch rewritten at each consolidation with the deltas kept between, and stable versions are release assets, each a distillate consolidated at a named version from which a clean machine bootstraps; ordinary history is not used. The specification's release layout (08.01) is held as MIR.Cache's: its catalog is the stack file, its partitioned index is each layer's root file and paged index, its packs are sealed segments of at most 64 MiB named by their BLAKE3 digest, its grouping by lifetime is the distill classes (foundation, dependency, project, volatile), its private material is kept out by profile masks, and its air-gapped bundle is a distillate's directory. `export cache.remote.live` distills one delta layer over the attached stack, commits the new layer files and the new stack file, and pushes the branch with Git's delta search off for layer files; after the eighth layer above the foundation it consolidates, and the push rewrites the branch. `export cache.remote.stable` uploads a consolidated distillate as release assets and never edits an earlier release (08.02). A stable release whose stack refers to layers of an earlier one keeps that release while referred to, or is consolidated whole. A worker attaches what it downloaded only after every file is checked against its name and trailer (08.03); an Actions cache is a candidate inventory and is checked the same way.

The seed reaches a worker from where the owner already ships it (FOUNDATION ruling 35), checked against `seed.lock`; the factory's own executable is an asset of the stable release it serves.

GUI.Forms' existing archives are imported first (08.04): `update source.gui_forms` reads `gui_forms.lock` in the tests repository and the build- and test-cache releases it pins, checks each digest, keeps the original archive as a product deliverable byte for byte to a consumer pinned to it, and indexes its file tree as members, so that the present consumers keep working while their supplier changes.

### 8.3 The numbers it is held to

From `studies/mir-build-cache-baseline.md`, "The numbers to beat":

| Measure | Today | Held to | Gate |
|---|---|---|---|
| no-change rebuild of GUI.Forms, per platform | 111–309 s build step at about 100% ccache hits | under 1 s: one view sweep, one lookup per root | F2 |
| bytes published per main commit | 6.3 GB of whole snapshots | one delta layer, proportional to the change | F2 |
| GUI.Forms one commit later from the previous commit's cache | 1367–1692 s | the changed work only | F2 |
| tests for one gui_forms pin | 2423 s wall; about 2,340 test objects recompiled per platform | only the test objects whose observations changed | F2 |
| contributor bootstrap from nothing | 284 s macOS, 349 s Windows, 535 s Linux | the seed and a consume distillate attached, then the first order answered with no producer run, inside the Linux row on the NUC's clean namespace | F2 on Linux, M6 elsewhere |
| an outsider's app against the SDK | 32–228 s | the app's own units only | F2 on Linux |
| a GUI.Forms pull request to green | 8,249 s wall, 2,847 s of it waiting for the NUC | GUI.Forms' CI orders the factory; the NUC's queue is the factory's | M6 |

Measurements run under `slot --measure` on an idle factory, are stated before they are taken, and are kept when they lose (13.03).

## 9. The order of work

The spine and the components are built at once, by separate integrators, and meet when the first fine component replaces a step of the seed's (FOUNDATION ruling 40). The programs 6 to 23 keep their waves; what moves is the spine, which now starts in waves 1 to 3 and stands before any of them answers. The specification's own first step after the spine is "import the current system first" (08.04), and it is step 2 here.

### 9.1 The admission sequence, verbatim

1. **Repository before compiler.** Establish J1, SUSHIP01, immutable roots, selectors, work orders, crash recovery and direct two-server exchange. Make a disposable third worker reconstruct the same selected result from transported files with networking prohibited.
2. **Existing toolchain as a supplier.** Ingest the current locks, tools and test caches. Replay an installed consumer, a generated form, a headless test, a checked build and a numerical kernel. Account for every input and side output. Reproduce failures as well as successes.
3. **Observation before suppression.** Explain rebuilds in shadow mode. Trace successful and failed lookups. Repeat broad header edits, private body edits and cross-target requests. Enable suppression only at boundaries whose complete dependencies are observable.
4. **One independently solved question.** Own the GUI.Forms minimum-size comparison. Trace the `PropertyCell` write, `same_value<Size>`, the concept and the hidden friend. Remove the friend in a fixture and reintroduce it. Require the negative lookup to wake, the stored signs of zero and write epoch to agree with the reference, and the unrelated answers to survive.
5. **Own meaning.** Extend through C conformance, the form compiler, headless controls, the installed SDK and native gallery. Keep independently verified LLVM emission while replacing parsing, semantics, diagnostics and required plugins. Exercise language features used by dependency headers even when excluded from house source.
6. **Own realization.** Admit mixed objects, allocation, linking and delivery separately. Start native comparisons on Linux x86-64 and AArch64 leaf bodies. Require Windows, macOS, Linux and the selected web profiles to pass their own runtime, format and capability checks before removing the corresponding fallback.
7. **Own the closure.** Bootstrap from empty storage, replicate through the peer route, restore from release assets and migrate a retained earlier baseline. Prove that each advertised product can be rebuilt using only its declared dependencies.

### 9.2 Mapped

Agent time is coding time summed over seats; build-host minutes are the NUC's, extrapolated where said from the corpus's measured rate (432 to 626 units in 79 to 238 s at four jobs, 0.13 to 0.55 s per unit) and from the baseline's ≈1,030 compiles of a cold GUI.Forms tree.

| Step | Exists today | Built for it | By | Proved by (13.02 where it applies) | Agent time | Host |
|---|---|---|---|---|---|---|
| 1, spine (J1 and SUSHIP01 as Base frames and Cache layers; direct exchange as the file route) | the yard; the pinned, proven seed; seedbuild with its keyed object directory; the format-1 reader (uncompiled, waiting on R16 to R18); MIR.Core building to identical bytes on both Linux targets | MIR.Order (`task`, `schedule`, `process`); MIR.Factory first form (`line`, `serve`, `work`, `coarse`, `client`, row 31 `mir`); MIR.Base; MIR.Cache with `remote` and `loadout`; MIR.Factory `register`, `intake`, `plan`, `install`, `mcp` | Order's, Factory's, Base's, Cache's integrators, at once | a crash at every storage operation reopens at a committed generation; an interrupted fetch or push, a full disk or a removed file leaves the prior stack attached ("stop a receiver halfway…"); a flipped byte is `corrupt` and two answers for one trace mark the kind unreusable ("corrupt a frame…"); the four-row fixture of 03.04 gives three answers for four feature sets ("change target ABI…"); equal bytes through different observations share the payload; a branch moved during an order completes the pinned commit and a stale `activate` is `conflict` ("move the branch…"); results equal at 1, 2, 4 and 8 workers ("race worker completion…"); a fresh store in a network namespace with no network, given a layer directory by rsync, answers the order with no producer run (the disposable third worker) | Order 2–3 h; Factory first form 4–6 h; Base 8–12 h; Cache 5–7 h; Factory rest 4–6 h | builds of 1–5 min each; Base's model check and crash tests under 15 min |
| 2, supplier | the seed's tools pinned per target; the corpus's recorded commands, generated files and expanded link lines for STXlib, stx and GUI.Forms configurations; `gui_forms.lock` pinning the test caches | components `repo_build` (F1), then `cmake`, `clang`, `lld`, `llvm-ar`, `test`; MIR.Build `component`, `source`, `import` (CMake's Ninja graph and the existing archives), `execute`, `test`; the five replays: an installed consumer (the template harness's example app against the SDK), a generated form (GUI.Forms' form compiler and its generated header), a headless test (gui_forms_tests), a checked build (the address and undefined-behaviour configuration), a numerical kernel (STXlib's mathematical suite with its frozen hashes) | Factory's (`repo_build`), Build's (the rest) | each replay's products, diagnostics and exit status equal the same build run outside the factory, failing builds included; an order with the seed's `clang` withheld (`with=` excluding it) or the network denied names exactly that capability as `unavailable` ("omit a required check, remove the inherited compiler…"); an imported archive is delivered byte for byte and never reused below its pinned grain ("hold the payload without its selector") | `repo_build` 1–2 h; Build first part 8–12 h | a cold GUI.Forms tree with the seed, about 2–10 min by the corpus rate; its tests, about 5 min |
| 3, explanation | depfiles parsed by seedbuild only to refuse undeclared reads | MIR.Build `explain`; MIR.Factory `why`; a shadow run of one GUI.Forms commit range through Ninja and through the factory, comparing what each recompiled | Build's | a broad header edit, a private body edit, an added earlier header in the search path and a changed target each reopen exactly what `why` names ("introduce an earlier header…", at the grain of files); suppression is on only for actions whose observations are complete | 1–2 h | one shadow run, under 20 min |
| 4, one question | nothing | the minimum-size fixture as a done-when of MIR.Sema and MIR.Template: `MinimumSizeCapability`'s `PropertyCell` write, `same_value<Size>`, the concept, the hidden friend removed and reintroduced | Sema's integrator, with Template's | the negative lookup wakes when the friend returns, the stored signs of zero and write epoch agree with the seed, and unrelated answers survive ("introduce … a previously absent overload…", at the grain of declarations) | 1–2 h once Sema and Template answer | minutes |
| 5, meaning | none of the language components | programs 9 to 16 and 18 as planned; the first fine component in the factory is MIR.Prep's `prep.preprocessed`, compiled by the seed's `clang` (F3); each further kind enters the same way | their integrators | each program's done-when; every GUI.Forms order with `with=` naming the MIR component gives the products the seed gives, as `mir check gui_forms_tests` | about 60–90 h over 8 programs, from their module counts | GUI.Forms orders per commit, the changed work only after F2 |
| 6, realization | none | programs 6 to 8 and 17 to 23 as planned; the web profiles are out of scope | their integrators | the plan's done-whens; MIR.Forensics `swap` as a factory order (one unit's object from the seed's `clang` and the rest from MIR's) finds the smallest change of behaviour | about 70–105 h over 11 programs | as above |
| 7, closure (the peer route dropped) | seedbuild building from manifests | stage builds as orders: `build stx_build rev=<commit> store=fresh with=component.clang`, then the same with `component.mir-stage1` and `component.mir-stage2`, the factory reporting each image's identity; `update cache.remote.stable` on a clean namespace; `migrate cache.store` after a schema change | Boot's (stages as orders), Cache's, Factory's | stages 2 and 3 identical; with every Clang and LLVM program removed, stage 2 rebuilds MIR, STXlib, stx and GUI.Forms and their tests pass ("remove the inherited compiler"); a baseline with an added slot or a changed rule converts only equal answers ("upgrade a baseline…") | 2–4 h | three builds of MIR and STXlib's part, each about 5–15 min by the corpus rate |

### 9.3 Milestones

| | Milestone | Reached when |
|---|---|---|
| F1 | Orders run | `mir-factory.service` stands on the NUC; `check core source=yard-core` builds and tests MIR.Core through `seedbuild`, and the integrators' builds are such orders; `check gui_forms_tests profile=linux-x64` builds GUI.Forms and its tests through `repo_build` and runs them; `show`, `follow`, `stop`, `why` (at the order's grain) and `help` behave as in section 5; a yard timer checks GUI.Forms after every GUI.Forms and every MIR commit |
| F2 | Answers kept | Base, Cache and Build's first part stand; GUI.Forms is built edge by edge from its Ninja graph through the seed's tools; a no-change order of GUI.Forms answers in under a second; `export cache.remote.live` after a one-file change pushes one delta layer; a clean namespace with no network attaches it and answers with no producer run; a contributor bootstrap on the NUC's clean namespace is inside the 535 s row; the five replays of step 2 pass; `why` names the first differing observation; the MCP binding and the Clang-style translator, with the seed's `clang` behind it, serve the same orders |
| F3 | A fine component supplies | MIR.Prep's preprocessed text, compiled by the seed's `clang`, gives GUI.Forms' tests the results the seed alone gives, and `swap` finds a planted fault in it |
| M1 | A program runs on MIR's components | an `invocation` order takes a C program through MIR's components at tier 0 with no seed component permitted, and it runs on the NUC |
| M3 | The libraries | libc++ as used, STXlib and stx build through MIR's components and pass their tests |
| M2 | MIR builds MIR | stage orders 2 and 3 give identical images on Linux x86-64 |
| M4 | GUI.Forms on MIR's components | GUI.Forms and its tests build with no seed component permitted and pass, after every MIR commit |
| | Then, in the owner's order | documentation (4.30); STX.Build's own repository onto STX.Build; continual improvement |
| M5 | Good and fast | output no worse than the seed's by the judges; the rows of 8.3 not reached at F2 are beaten |
| M6 | Everywhere | AArch64 Linux, macOS and Windows as targets; the factory on macOS and Windows hosts; a GitHub worker bootstraps from a stable release; GUI.Forms' CI orders the factory |
| M7 | Independent | the finish line, `planning/MIR.md` section 8 |

## 10. Changes to the present plan and its briefs

### 10.1 `planning/MIR.md`

- **Header.** Draft 4; add `planning/FACTORY.md` to the sources and to what governs.
- **Section 1.** Replace the first paragraph by section 2 of this document, keeping the licence sentence and "Priroda is one of its programs". In the table of the owner's needs: "work-order execution and scheduling systems" → MIR.Order, with the order record, planning and the order table in MIR.Factory; "a build configuration and execution engine" → MIR.Build, started in wave 3 on MIR.Base and MIR.Cache. Add the line: "The standing system is MIR.Factory (row 24): its process, its order table, its commands (`planning/FACTORY.md`)."
- **Section 2, W78.** Replace "A request made where no resident runs is answered in the client's own process" by "On a host with no service unit the first `mir` line starts the factory there; no request is answered in a client's process (FACTORY.md 3.1)."
- **Section 3, rule 10.** Add: "seedbuild's object directory is stage 0's working state and the `seedbuild` component's until MIR.Build `describe` reads format 1."
- **Section 3, rule 11.** Replace by: "**The seed is a component and an oracle.** The seed's tools are registered components of the factory from F1 and are retired per kind of product as MIR's components answer it; tests compare against the seed wherever it can answer. The finish line removes them."
- **Section 3, rule 9.** Replace "filled once by MIR.Driver" by "filled once by MIR.Factory `register`".
- **Table.** Row 2 Boot: holds "the yard on the NUC, the seed, manifests and the policy table, the seed list and the seed builder, the corpus and its oracles"; parents 1 for nothing (stages removed). Row 4 Base: `share` is one writer and readers at committed generations; `order` is removed and Base keeps the evaluation modes. Row 5 Cache: add `remote` and `loadout`. Row 9: MIR.Prep. Row 24: "Factory | the standing system: `kinds`, `line`, `serve`, `work`, `coarse`, `client`, `register`, `intake`, `plan`, `install`, `mcp`; the Clang-style translator `cc`, `compose`, `render` | 1, 2 (`manifest`), 3, 4, 5; per module as FACTORY.md 10.3 states; of 6 to 23 their registration headers and `kinds` modules alone; `build.kinds` admitted (T9)". Row 25 Build: "component, source, import, execute, test, describe, configure, graph, export, query, explain | 1, 2 (`manifest`), 3, 4, 5". Row 28 Forensics: `export` → `llvm_text`; remove the port on `stxlib::mcp`. Row 29 Port: remove "the commands of the yard's publishing and dogfood jobs"; add "the manifests that retire `cmake` and `repo_build` per repository". Row 31 `mir`: parents "24, and each of 25 to 28 as it builds"; `main` passes the registration entries of every program that builds and starts in wave 1.
- **Section 4.2 Boot.** Remove `stages` from the modules and from "Done when (last)"; the yard "keeps the resident up" → "runs `mir-factory.service` (FACTORY.md 3.1)"; the publishing job → "the yard's timers send factory lines".
- **Section 4.4 Base.** Module 4 `share` and module 14 `order` as above; done-when "two processes writing at once lose nothing" → "a reader at generation g while the writer commits g+1 sees g whole".
- **Section 4.5 Cache.** Add `remote` (FACTORY.md 8.2) and `loadout` (named components and loadouts, 05.04 and 14.01, members by exact identity); the publishing job sentence → "`export cache.remote.live` and `export cache.remote.stable` are factory commands; a yard timer may send them"; done-when "a distillate attached on a clean machine answers a build order with no producer run" is met on GUI.Forms at F2.
- **Section 4.9.** Renamed MIR.Prep; "the first dogfood loop runs: every GUI.Forms unit through `prep` against the seed" → "every GUI.Forms order the yard sends after each commit also runs with `with=component.prep` from F3".
- **Section 4.24.** Replace by the Factory row's modules with their content from FACTORY.md sections 3 to 7; done-when (first) is F1; done-when (second) is F2's rows that are the Factory's; done-when (last) is the present Driver's: every recorded command line accepted unchanged.
- **Section 4.25.** Parents as the new row 25; add `component`, `source`, `import` of archives (08.04); done-when (first) is F2's rows that are Build's; done-when (last) stands.
- **Section 4.28.** `differ` runs as a factory order; `swap` from F3; `export` → `llvm_text`, and the sentence "a test path only, under rule 11" → "a component the factory may schedule with the seed's back end while the seed exists"; remove "after the command line, a port on `stxlib::mcp`".
- **Section 4.31.** As row 31 above; `stages` no longer runs it.
- **Section 5.** Replace by FACTORY.md 9.3.
- **Section 6.** Wave 0: add MIR.Factory `line`. Wave 1: add MIR.Factory `serve`, `work`, `coarse`, `client` and row 31 `mir`. Wave 2: as now. Wave 3: replace "Driver" by "MIR.Factory `register`, `intake`, `plan`, `install`, `mcp`, `cc`, `compose`, `render`" and add "MIR.Build (`component`, `source`, `import`, `execute`, `test`, `explain` first; `describe` when R17 is on the integration branch)". Wave 5: remove "Build", "its port on `stxlib::mcp`" and "`mir` (row 31) when 24 to 28 build".
- **Section 8.** Item 1: "one order of the factory builds stage 1, stage 2 and stage 3, each on a fresh store (`store=fresh`)".
- **Section 9.** Add "Amendments of 2026-12-24, from `planning/FACTORY.md`" listing this section.

### 10.2 The twenty briefs

| Brief | Change |
|---|---|
| `driver.md` | Becomes `factory.md`, MIR.Factory. Its section 1's first paragraph is replaced by FACTORY.md section 2 and its object stated as the standing system and its doors. 2.0 `kinds` → `factory.kinds`. 2.1 `command_core` and 2.2 `command` → `cc`; 2.3 `pipeline` → `compose`, a producer of `invocation.outputs` among others; 2.5 `render` stands; 2.6 `register` stands. 2.7 `resident` is withdrawn and replaced by `line`, `serve`, `work`, `coarse`, `client`, `intake`, `plan`, `install` and `mcp` from FACTORY.md sections 3 to 6; the MIRQ binary protocol is withdrawn and the translator sends its canonical invocation as one line whose value is a JSON object. In section 1 the refusals of "routing a job through another compiler, a launcher mode" are withdrawn (FACTORY.md 7) and "No product path runs any program but `mir` itself" becomes "an external component runs only as a registered component". 2.8: `mir` subcommands are the verbs of FACTORY.md 5.2 plus `serve` and `mcp`; `drain` and `describe` are withdrawn (`stop factory`, `show factory`); `mir-driver` → `mir-factory`. Section 3: the first done-when is F1, then F2's Factory rows; hello.c is milestone M1, and the CMake identification harness runs through the factory with the seed's `clang` behind the translator. Section 4: the system modules come before the translator. Section 5, item 1 is removed (answered, W78). |
| `boot.md` | Section 1's framing per FACTORY.md section 2; "until MIR's own build engine exists" → "until the factory builds MIR's programs through MIR.Build". 3.1: the yard installs and enables `mir-factory.service` in `mir.slice`; the factory takes slots through the lock files (FACTORY.md 3.1); a row of `jobs.toml` holds a factory line in place of an argument vector, and the publishing job becomes the line `export cache.remote.live`; Forensics' `differ` row is the line `check … with=…` per commit as X22 orders. 3.4: seedbuild stays stage 0 and is registered as the component `seedbuild`, run as a child per order with an output directory of its own per order and one shared object directory; it gains no table of file facts and no reuse of views (MIR.Base `view` holds those). 3.5: once MIR.Base stands, oracle answers are stored as answers of oracle kinds through the factory, and the corpus's two stores stop growing. 3.6: `stages` and `witness` are removed; the stage builds are factory orders (FACTORY.md 9.2, step 7); `mir.lock` is written by the factory from stage 1's image. 4: the wave-0 done-when stands. |
| `order.md` | Framing per FACTORY.md section 2. 2.2 `schedule` gains service shares for three classes of order (interactive lines, foreground builds, background work sent by timers), aging of deferred work (04.05), and cancellation by order. Its users include MIR.Factory `work`. |
| `base.md` | Framing stands ("It knows nothing of compilers" is kept). 2.4 `share`: one writer holds the store's write lock and merges in batches; readers open at a committed generation; the lease, the presence files and the adoption of other processes' staging are withdrawn; the factory's restart adopts its own staging. 3.1 `feature`: add the catalog (profiles, defaults, aliases, implications, exclusions) in the manifest's TOML subset and the four values false, absent, inapplicable and unresolved (02.02); W7 reads "MIR.Factory alone sets slots, from a profile or a command line". 3.2: "MIR.Driver's resident" → "the factory". 4.4 `order` → removed; `evaluate` takes the mode {load only, permitted producers, tier}. 4.3: "filled once by MIR.Driver" → "MIR.Factory". 5: done-when as 10.1. |
| `cache.md` | Add 2.7 `remote` (FACTORY.md 8.2: the live branch and the stable release, update and export, through the components `git`, `rsync` and `release`, with the publication order of 2.4) and 2.8 `loadout` (component and loadout records of 05.04 by exact identity; groups assembled without rebuilding, 14.01). 3: "on GUI.Forms it is MIR.Build's and MIR.Port's" → "on GUI.Forms at F2, through the seed's components". |
| `core.md` | Framing only. |
| `object.md`, `insn.md`, `link.md`, `mach.md`, `emit.md`, `ir.md`, `tree.md`, `parse.md`, `sema.md`, `abi.md`, `priroda.md` | Section 1's first sentence "MIR is a compiler system …" → "MIR is a standing system of components (`planning/FACTORY.md`, section 2); this program is one of its components." References to rule 11 read as its oracle clause. "MIR.Driver" → "MIR.Factory" wherever Driver fills a table or asks a question. `front.*` → `prep.*`. Priroda's yard jobs are factory lines. `sema.md` gains the minimum-size fixture of FACTORY.md 9.2, step 4, as part of its last done-when, with `template` at its side. |
| `front.md`, `front-2.md` | Renamed `prep.md`, `prep-2.md`, MIR.Prep; every `front.` kind → `prep.`, `mir/front/` → `mir/prep/`; the dogfood loop as in 10.1. |
| `forensics.md` | `export` → `llvm_text`, a component the factory may schedule while the seed exists; `differ`, `swap` and `withhold` run as factory orders choosing components per unit through `with=`; `swap` starts at F3; the port on `stxlib::mcp` (W89) is withdrawn, the factory's `mcp` serving every command. |

A brief for MIR.Build does not exist yet; it is written from `planning/MIR.md` 4.25 and FACTORY.md sections 3.3, 8 and 9, its first part first.

### 10.3 MIR.Factory's modules and their parents

| Module | Parents | Wave |
|---|---|---|
| `kinds` | MIR.Base headers, MIR.Core, `ids.hpp` | 3 |
| `line` | STXlib (text, JSON reader and writer); MIR.Core `test` | 0 |
| `serve` | `line`; STXlib `io.hpp`, `files.hpp`, `threads.hpp` | 1 |
| `work` | `line`; MIR.Order `task`, `schedule`, `process` | 1 |
| `coarse` | `work` (the components `seedbuild` and `repo_build`) | 1 |
| `client` | `line`; STXlib `io.hpp` | 1 |
| `register` | MIR.Base `question`, `evaluate`, `demand`; MIR.Cache `resolve` | 3 |
| `intake` | `line`; MIR.Base `feature`, `root_names`, `view` | 3 |
| `plan` | `intake`; MIR.Base `evaluate`; MIR.Cache `resolve` | 3 |
| `install` | `work`; MIR.Cache `loadout`; `build.kinds` | 3 |
| `mcp` | `line`; STXlib `mcp.hpp` | 3 |
| `cc` | MIR.Core `cli`, `finding`; MIR.Boot `manifest` (the policy table); `line` | 3 |
| `compose` | `register`; `prep.kinds`, `insn.kinds`, `link.kinds`, `tree.kinds`, `ir.kinds` | 3 |
| `render` | `compose` | 3 |

### 10.4 What stands unchanged

`planning/FOUNDATION.md` whole; `planning/MANIFEST.md` and format 1; the requests of STXlib and their order of work; plan rules 1 to 9 and 12; programs 1, 3 and 6 to 23 in content, inheritance and done-whens, apart from the framing sentence and names of 10.2; MIR.Base's storage, trie, root, history, view, questions, evaluation, validation and epochs; MIR.Cache's selector, layers, distillates and retention; MIR.Order's tasks on threads and its processes with deadlines; MIR.Boot's yard, seed, manifest, seed list and corpus; Driver's option table, census scanning, canonical invocation, roots, rendering and their tests, now MIR.Factory `cc` and `render`; the rulings W1 to W92, M1 to M15, T1 to T11, X1 to X35 and S0 except W7, W78, W89 and the sentences of 10.1 and 10.2; milestones M2, M3, M5's judges, M7; the finish line's items 2 and 3; Docs (4.30) and its trigger.

## 11. Departures from the owner's specification

| Specification | Here | Ruling or reason |
|---|---|---|
| 01.02 a repository for every kind of product; 01.05 the Repository server; 14.01 versioned repositories | sources are Git repositories; products live in the store and in cache layers | the commission: "You do not need … A versioned, content-addressable repository and package manager … we work on top of GIT/rsync/cron type archeology" |
| 06 direct replication; 01.06 two cache servers exchanging; 04.01 `replicate`; 04.03 Mirror; 13.01 steps 1 and 7, the two-server exchange and the peer route; 13.02 the filtered-peer row | the file route: layers by Git branch, release assets, rsync or a carried directory | the commission: "You do not need to configure Direct network replication between cache servers" |
| 01.05 Validator; 02.05 W, witnesses; 06.03 approvals and provenance; 08.02 approval files; 13.03 fresh-versus-retained equivalence | none; identity and touched mark are the trust model | the commission: such validation is "mainly ceremony"; "common hash metadata and touched records … sufficient" |
| 05.01 J1 with SHA-256 over `sushi/1/`; detached signatures | BLAKE3 identities over canonical bytes; a file that travels ends in a plain trailer of its own digest; no keys or signatures | the owner, 2026-12-23 (FOUNDATION rule 6) |
| 05.03 SUSHIP01 packs of 256 MiB with Zstandard frames | sealed segments of at most 64 MiB in layers, no codec | GitHub refuses a pushed file over 100 MB, so a 256 MiB pack cannot ride the live branch; STXlib has no codec and none is requested (X10) |
| 09.02 a CMake evaluator replayed until retired | format-1 manifests for the owner's repositories (MIR.Port); CMake run as an opaque component only for imported projects and until a repository's manifest lands | the owner: "something … philosophically similar to cargo", never a script language |
| 12.01 and 13.01 step 5, verified LLVM emission kept | MIR's own back end from the start; LLVM text only as `llvm_text` beside the seed's back end | the owner's "Accept." of the first end-to-end path |
| 12.01 Objective-C++; 12.05 WebAssembly; 13.01 step 6 web profiles | none | the owner's "Accept." on Objective-C++; the commission's scope, C and C++ on x86-64 and AArch64 |
| 02.03 the catalog's slot numbering (checked borrows, lexical profile, …) | MIR.Base's slots, taken from the invocation census | the slots must be what the owner's builds vary; numbering is the registry's |
| 01.04 and 04.04 servers in separate processes with leased spans, `lease` and `release` | one factory process; MIR's components in it; external tools as children | the specification itself allows "a process containing several locally bound services" and asks to avoid serialization between colocated stages; leases across processes are machinery with no second process to serve |
| 06.01 an HTTP and TLS API between machines | a local socket; ssh for another machine | the owner's uci: authority is the operating system's user; nothing is exported to a network |
| 04.06 durable receipts as authority for a repeated request | order records kept as the system's state for `show` and `why`; a repeated request answered by lookup of its sealed root | the commission's trust model; the record is information, not a licence |
| 03.03 `((requested XOR recorded) AND M) == 0` over a Boolean word | the selector path's observed values, compared by identity | slots are typed and compound; the mask is the path (MIR.Cache 1) |
| 13.01 the steps in series | steps 1 and 2 at once; step 4 when Sema and Template stand; steps 5 and 6 running from wave 1 beside the spine | the owner: "c" (both at once), FOUNDATION ruling 40 |

## 12. Not built now

The capacity the owner names for later, a component that digests a recipe of existing functions and turns it into files to be built, is not built, and nothing is reserved for it: no address of a function, no field in the grammar, no form of the store's keys made for it; when it comes it is one more component (FOUNDATION ruling 41). Not built either: a repository or package manager, replication between caches, a validator, signatures or keys, a network endpoint, Objective-C++, WebAssembly and web profiles, and any target or host the commission does not name.

## 13. Questions for the owner

None. The specification, the commission and the owner's rulings answer every point this document settles. The cache repository and branch shown in 5.4 are settings of `factory.toml`; the owner moves them by editing that file.
