# Brief: MIR.Boot

Program 2 of MIR (`planning/MIR.md`, section 4.2). Parents: MIR.Core, and only for the later modules. Tree: `mir/boot/` in malkuth-software/stx_build. Integrator branch: `mir/boot`.

The owner's direction for every instruction given to a coder, to be carried word for word in each piece the integrator hands out:

> Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system.

## 1. What to construct

MIR is a compiler system that replaces the whole Clang pipeline and must finally be reconstructed from a specified seed: built by the seed, then by itself, then by itself again to identical bytes, with no Clang or LLVM program left in the path. Construct the means of that reconstruction and, until MIR's own build engine exists, the means by which all thirty programs of MIR are built and tested every day: the pinned seed; the manifest format in which each program declares itself; the seed builder; the build yard on the build host; the corpus of inputs and seed-made reference answers against which every program is judged; and, later, the stage builds and their comparison.

Everything here is infrastructure that other integrators depend on from their first hour. Deliver in this order: the yard, the pinned seed, the manifest format, the seed builder, the corpus. The stage and witness modules begin when MIR.Driver can compile a file.

## 2. The build host and its rules

The build host is the owner's Intel NUC, reached from the laptop with `ssh linux_build` (user `fable`, non-interactive `sudo`): four cores and eight threads, 61 GiB of memory, x86-64 Linux, and AVX-512, which MIR must never use. Its eight logical processors are also pinned by two continuous-integration runner slots belonging to another project. These rules are absolute there. Never print or read a process's command line (no `ps` with arguments, no `/proc/*/cmdline`, no `systemctl status` on any `gf-*` unit), because a runner's command line carries credentials. Stop only processes this program started. Touch nothing under `/srv/gf-cache`, `/srv/gf-mirror`, `/home/gfci`, `~/tapeout` or any `gf-*` unit, except to read. Compile nothing on the laptop.

## 3. The modules

### 3.1 `yard`

Lay out `~/mir/` on the build host: `seed/` (the pinned seed, read-only once written), `<program>/src/` (a mirror of that program's integrator tree), `<program>/out/` (its build outputs), `corpus/`, `bin/` (the yard's own tools), `run/` (locks and state), `log/`.

All work of MIR on the host runs inside one systemd user slice, `mir.slice`, configured with a low CPU weight and IO weight and a memory ceiling, so that the runner slots always win contention. Provide three tools in `~/mir/bin/`. `slot` runs a command inside the slice after taking one of two build slots (an exclusive lock on one of two files, waiting in arrival order), exports the job count a slot may use, and releases the slot when the command ends; `slot --measure` takes both slots, so that no measurement ever runs beside a build. `pause` freezes the slice through the control-group freezer and `resume` thaws it; neither inspects any process. `mirror`, run on the laptop, copies an integrator's tree to its `src/` on the host comparing by content, never by time, and deleting what the tree no longer has. The owner's other sessions may ask for a pause at any moment; the integrator of this program executes it at once and resumes only when told.

Record the run hosts for programs the build host cannot execute: AArch64 Linux programs run on the build host under user-mode emulation with the loader prefix set to the AArch64 sysroot, as functional evidence only; Mach-O programs run on the M4 (`ssh m4mini`); Windows AArch64 programs run on RAVEN (`ssh raven-win`); Windows x86-64 programs wait for a connected host. Provide `run-on <host>` that copies one program and its inputs, runs it, and returns its output and exit code.

Document the yard in `mir/boot/YARD.md` for the other integrators: every path, every tool, every rule of section 2.

### 3.2 `seed`

The seed is the owner's own build of Clang 23.1.7, cut gf2, with its static C++ runtimes for x86-64 and AArch64 Linux and its Ubuntu 24.04 sysroots, all presently under `~/tapeout` on the build host and published nowhere. Copy it, never link to it, into `~/mir/seed/`, and write `mir/boot/seed.lock`: the name, size and SHA-256 of every file, the toolchain's own patch-set identity, and the date. The compiler binary loads the host's C++ library and unwinder at run time; make the seed self-contained by placing the exact shared objects it loads inside `seed/` and launching it through a wrapper that names them, and add them to the lock. Prove self-containment by running the wrapper in an environment in which the host's own copies are unreachable.

State in `seed.lock` the exact command prefix for each target the seed compiles for now (x86-64 Linux, AArch64 Linux) and later (macOS on both architectures, Windows on both), with sysroot and resource directory spelled out and nothing inherited from the environment. Prepare, but do not perform, the seed's publication as release assets with the lock; publication is the owner's decision and goes to the Coordinator.

Install the host's packaged GNU C++ compiler as the witness compiler, pin it by package version and file hashes in `mir/boot/witness.lock`, and do nothing else with it yet.

### 3.3 `manifest`

Define the format in which every program of MIR declares itself, in `mir/<program>/mir.manifest`, and document it completely in `mir/boot/MANIFEST.md` with a grammar and one worked example. It is line-oriented UTF-8 text; a line is a keyword followed by arguments separated by single spaces; `#` begins a comment; paths are relative to the manifest and may not leave the program's folder; there are no patterns, variables, conditionals other than the two below, or computation of any kind.

A manifest declares, in order: the program's name; its modules in inheritance order, each with its public headers, its sources, and its parents, a parent being an earlier module of the same program or a named module of another program; its tests, each with sources and the modules it exercises; its tools; and generator steps. A source line may end with `when os <linux|macos|windows>` or `when arch <x86_64|aarch64>` or both. A generator step names a tool declared earlier in the same or a parent manifest, its input files and its output files; the builder builds the tool for the machine it runs on, runs it, and treats the outputs as sources of the module that lists them. The format must make the lower triangle mechanical: from the manifests alone the builder knows exactly which include directories a source may see.

### 3.4 `seedbuild`

Construct `mir/boot/seedbuild.cpp`: one C++ source file in the MIR dialect, compiled by one seed command, that builds any module, program, test or tool of MIR and everything it inherits, from the manifests. It is stage 0 of the bootstrap and remains so for the life of the project; it runs only on x86-64 Linux, cross-compiling for every other host, so it may bind the dozen POSIX entry points it needs by its own declarations and must include no header at all, MIR.Core's included.

Read the manifests of the requested programs and their parents; reject any cycle, any parent declared after its user, and any path outside its folder. For each source derive one compile command for the requested target from `seed.lock`'s prefix, the dialect's flags (`-std=c++20 -fno-exceptions -fno-rtti -fno-threadsafe-statics -nostdinc -nostdinc++ -ffp-contract=off -fno-fast-math -fvisibility=hidden -Wall -Wextra -Werror`, with no processor selection), and include directories for exactly the module's declared parents and its own program, so that an include outside the declared inheritance fails to compile. Make every output independent of where and when it was built: map the source root to a fixed name in every embedded path, emit no time and no build identifier, archive members in manifest order with zeroed metadata, link in manifest order.

Key each object by a 128-bit digest of the compiler's identity from `seed.lock`, the full command, the source's bytes and the bytes of every header in the include directories the command names; store objects under their keys and reuse them. Run compile commands in parallel up to the slot's job count, as child processes whose output is captured and replayed in manifest order. Report the first failure of each source with its command. Build static libraries per program, test programs and tools. `seedbuild test` runs test programs, under emulation with the loader prefix for AArch64, and reports per test. `--sanitize` adds the address and undefined-behaviour sanitizers into a separate output tree. `--clean` ignores stored objects. `seedbuild epochs` writes, for every module, the digest of its own sources and headers and of the modules it inherits, transitively; MIR.Base will take each rule's epoch from this file.

Commands: `seedbuild build <program-or-module>...`, `seedbuild test <program>...`, `seedbuild list`, `seedbuild epochs`, each with `--target`, `--jobs`, `--sanitize`, `--clean`, `--out`.

### 3.5 `corpus`

Every program of MIR is judged against the seed on the same pinned inputs. Assemble them under `~/mir/corpus/` and describe them in `mir/boot/corpus.lock`.

The inputs are: every translation unit of STXlib, stx, GUI.Forms, gui_forms_tests and the devkit at pinned commits, taken from the read-only mirrors under `/srv/gf-mirror/current/`, each with every build configuration the invocation census records (`studies/mir-invocation-census.md`) and the exact seed command line that compiles it, taken from an existing compilation database where one exists on the host and otherwise produced by configuring that project in an output directory of the yard; the libc++ headers as those units include them; a set of C conformance programs under a licence the repository can carry, chosen with a research agent and reported with its licence before it is admitted; MIR's own sources as they appear; and the twelve judge files of the earlier Priroda work.

The oracle harness runs the seed over an input and stores the reference answer by the digest of the input and command: first, for every unit, the token sequence after preprocessing, in a normal form that drops line markers and keeps token spelling and order; later, on request from the programs that need them, tree dumps, record layouts, mangled names, objects, and the output and exit code of linked programs. Each kind of answer has one documented normal form and one command that produces it. Run oracle production through `slot` at the lowest priority; it is hours of work and must never contend with a build.

### 3.6 `stages` and `witness`

Begin these when MIR.Driver compiles a file. Stage 1 is MIR built by the seed with `seedbuild`, on the build host, for every host by cross-compilation. Stage 2 is MIR built by stage 1 and stage 3 is MIR built by stage 2, each run natively on its host through the `mir` program. Each stage starts from an empty store with no layer attached and discards it afterwards. A measured call-count profile is a declared, hashed input of a stage build, or function layout from counts is off. Stages 2 and 3 must be identical bytes. The witness is a second stage 1 built by the pinned GNU compiler; its stage 2 must equal the first stage 2.

## 4. The done-when

For wave 0: the yard exists and `slot`, `pause`, `resume`, `mirror` and `run-on` behave as specified, shown by a pause that freezes a running build and a resume that completes it; the seed is pinned, self-contained and proven so; `MANIFEST.md` is published and MIR.Core's integrator has confirmed it can express Core; `seedbuild`, compiled by one seed command, builds MIR.Core from a clean directory twice to identical bytes for x86-64 and AArch64 Linux and runs its tests; the corpus is pinned in `corpus.lock` and its preprocessing answers exist for every unit. For the program as a whole: section 8 of the plan.

## 5. Order of work

Run three lines side by side. First: `yard`, then `seed`; the other integrators are blocked until `YARD.md` and the pinned seed exist, so these come before everything. Second: `manifest`, then `seedbuild`; agree the manifest with MIR.Core's integrator before freezing it. Third: `corpus`. Give each coder one module at a time with its section of this brief, section 2 and the owner's direction above. Coders write code and scripts and do not run them on the build host; the integrator alone installs, builds and runs there.

Send requests to other integrators directly. Contact the Coordinator for three reasons only: a need that requires design beyond what is written here; a successful build of a done-when; a tie over whether something belongs in Boot or in another program. Two matters go to the Coordinator by their nature: publication of the seed, and any request from the owner's other sessions that conflicts with a pause.
