# Brief: MIR.Link

Program 8 of MIR (`planning/MIR.md`, section 4.8). Parents: MIR.Core, MIR.Object, MIR.Insn. Tree: `mir/link/` in malkuth-software/stx_build. Integrator branch: `mir/link`. Starts when MIR.Object reads and writes ELF in the yard.

The owner's direction for every instruction given to a coder, to be carried word for word in each piece the integrator hands out:

> Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system.

## 1. What to construct

MIR is a compiler system that replaces the whole Clang pipeline, its three linkers and its binary utilities included, for x86-64 and AArch64 on Linux, macOS and Windows. Construct the linker: from relocatable objects, archives and the interfaces of shared libraries to executables and shared libraries in ELF, Mach-O and PE, and the utilities that today's builds invoke beside it. Because MIR keeps Clang's binary conventions, this program is testable on its first day against objects the seed compiled, long before MIR compiles anything; that is also the earliest dogfood the owner asked for: GUI.Forms' own test programs, compiled by the seed and linked by this program, run in a loop after every commit.

The properties to preserve: the output is a pure function of the inputs in the order given and the options, byte for byte, on every host and at every worker count; a program linked here behaves as the same inputs linked by the seed's linker behave; every decision that changes the output (which definition prevailed, why a section was kept, where each was placed) is recorded and can be printed. The objective: link time proportional to the bytes of live input, with symbol resolution over all inputs in parallel and section contents copied once, from mapped inputs to their final place.

Three faults the owner's own patches corrected in LLVM's Mach-O linker are invariants here by construction and permanent tests: chained fixups are emitted correctly for every pointer format in use, and no two functions share a compact-unwind entry that the unwinder would then misattribute (`studies/mir-runtime-demands.md`, section 1.3, patches 0001 to 0006).

Write in the MIR dialect and under the conventions of section 2 of `briefs/core.md`. Modules in inheritance order: `resolve`, `live`, `layout`, `elf`, `macho`, `pe`, `tools`.

## 2. The modules

### 2.1 `resolve`

One resolution core serves the three formats, parameterized by each format's rules. Read every input through MIR.Object into its model. Build the global symbol table in parallel over inputs and settle each name deterministically by the command-line order of its candidates and their strength: a definition over an undefined reference; a strong definition over a weak one over a common one; among members of a group with one signature, the copy the format's selection rule keeps; an archive member drawn in when it defines a name still undefined, or unconditionally under the whole-archive options the census records; a shared library's definition satisfying a reference without contributing content; visibility combined to the most restrictive; symbol versions honoured. Apply each format's particulars: ELF versioned and default-versioned names; Mach-O's two-level namespace and coalescing of weak definitions; COFF's weak externals with their defaults, alternate names and include directives from directive sections, and import symbols. Record for every name the definition that prevailed, the rule that chose it and the candidates it displaced. Two strong definitions of one name, and a reference with no definition, are diagnostics that name every input involved.

### 2.2 `live`

Compute what survives: the roots are the entry point, every exported symbol under the export control the invocation gives (a version script, an exported-symbols list, a definition file), initializer and finalizer arrays, sections marked retained, sections whose bounds are named by generated start and stop symbols that something references, and whatever the unwind and exception data of live code refers to. Mark through relocations with an explicit work stack. Keep, for each live section, one reason: the root or the referring section. Identical-code folding is not performed; the owner's builds turn it off deliberately.

### 2.3 `layout`

Assign every live section to an output section and segment in a fixed canonical order per format, and every symbol its address. Order functions within the code section by an optional order list of symbols, on every format, which is how a function order from measured call counts is applied. Insert range-extension stubs where an AArch64 branch cannot reach, iterating to a fixed point from no stubs. Apply relocations with MIR.Object's kind table, each checked for overflow; perform the relaxations whose result is fixed by the output kind: thread-local sequences of the general and local dynamic models to the initial-exec and local-exec forms where the symbol's residence allows, and indirect references to directly computed ones where the definition is local.

### 2.4 `elf`

In this order. First, the dynamically linked position-independent executable against the sysroot's glibc, which is what the seed's objects expect and what ships today: the program headers, the interpreter, the dynamic section, the dynamic symbol and string tables with their hash table, version requirements, needed libraries in order, global offset and procedure linkage entries bound eagerly, relative relocations for the image's own pointers, the thread-local segment, the exception frame index built over decoded frame records, the non-executable stack mark, and the startup objects and library search of the invocation. Second, shared objects, with version scripts, which the one shipped shared library `gui_forms_abi` needs. Third, static position-independent executables on llvm-libc, in which no dynamic thread-local resolver exists, so every dynamic thread-local sequence is relaxed to the local form and the startup code applies the relative relocations. Fourth, static non-position-independent executables.

### 2.5 `macho`

Executables and dynamic libraries for both architectures: load commands, segments and sections in canonical order, chained fixups, the export trie, the symbol and indirect symbol tables, stubs and the lazy-binding-free pointer sections, the compact-unwind table built over decoded records with one entry per function, the fall-back frame section, initializer pointers, thread-local variable descriptors, forced loading of archives, dead stripping, the exported-symbols list, and the ad-hoc code signature every AArch64 image must carry. Bind references to system libraries by name with no Apple file: the table from symbol to install name comes from the generated declarations STXlib's tools produce today (`tools/macos_api`, `tools/macos_runtimes`), read here as a plain record per SDK floor.

### 2.6 `pe`

Executables and dynamic libraries for both architectures under STXlib's own Windows target, with no vendor library: the headers and section table, import tables from import libraries, and the generation of import libraries from definition files; the export table; base relocations; the thread-local directory; exception data for both architectures over decoded records; resources and manifests; whole-archive inclusion; group selection including associative sections; the options the census records, the map file among them.

### 2.7 `tools`

The roles the census found invoked beside the linkers, as subcommands of `mir-link` over MIR.Object and MIR.Insn: creating and listing archives of each format with deterministic members; import libraries from definition files; symbol listing; stripping; the section copying and symbol renaming actually used; resource compilation and manifest embedding for Windows; and, for MIR.Forensics, a dump of an image's sections, symbols, relocations and disassembly.

## 3. Tests and the done-when

The oracle is the seed's linker on the same inputs, through MIR.Boot's oracle harness. For each route of each format, link the corpus's seed-compiled objects both ways and require: the same exit code, output and observable behaviour of the linked program on its run host over the C conformance programs and STXlib's tests; equal exported and imported symbol sets, needed libraries and segment permissions; and, from this program alone, identical bytes across repeated links, across worker counts and across permutations of work that the inputs' order does not fix. Generate adversarial inputs for the classes of fault: every pair of definition strengths and visibilities for one name; archives whose members define each other's references in both orders; groups with each selection rule; relocations at and beyond every kind's range; thread-local accesses of every model against local and external definitions; branches beyond reach; malformed objects, which must end in a diagnostic naming the input and never in a wrong image. Keep the Mach-O invariants of section 1 as tests built from the patches' own reproductions.

Begin the dogfood loop as soon as the first ELF route links: take the seed-compiled objects and archives of GUI.Forms' headless test programs from the corpus, link each with this program, run it, and compare its result with the same program linked by the seed's linker. Run the loop after every merge to `mir/link` and report a divergence to the Coordinator only when it shows a need for design.

Link is done for its first route when, in the yard, built by the seed: `resolve`, `live`, `layout` and the first ELF route pass every test above for x86-64 and AArch64 Linux with and without sanitizers, two clean builds give identical bytes, and the dogfood loop is green. Continue without waiting through the other ELF routes, `tools`, `macho` and `pe`; the program is done when every route passes, with Mach-O and PE runs on the M4 and RAVEN once the Coordinator says the owner has released those hosts. Report link time and peak memory for GUI.Forms' largest test program against the seed's linker.

## 4. Order of work

Four lines once MIR.Object's model is in hand: `resolve` with `live`; `layout` with relocation application and relaxation for both architectures; the ELF dynamic-executable writer; `tools`, the archive roles first, since tests need them. The Mach-O and PE lines begin as these finish. Give each coder one piece at a time with the sections of this brief it needs, section 2 of `briefs/core.md` and the owner's direction above.

The integrator alone builds, in the yard on the NUC through the slot queue (`mir/boot/YARD.md`). Nothing is compiled on the laptop. Contact the Coordinator for three reasons only: a need that requires design beyond what is written here; a successful build of a done-when; a tie over whether something belongs in Link or in another program.
