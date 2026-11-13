# The trust chain: trusting trust without trusting the compiler (STXlib)

The owner's approach, given on 2026-11-13, restated here in this document's
words, followed by this draft's analysis and a staged proposal. The analysis
and proposal are open to the owner (decision D17).

## 1. The problem

How do we trust the compiler, and the earlier compilers that built it? Ken
Thompson's "Reflections on Trusting Trust" (1984) showed that a compiler can
insert code into what it compiles, including into future compilers, with no
trace in any source. The usual answers are to bootstrap a compiler from a
minimal trusted seed, or David A. Wheeler's Diverse Double-Compiling (2009),
which checks a compiler binary against its source using a second, independent
compiler. Both put the trust in a compiler.

## 2. The owner's approach

The owner places the solution not in the compiler but in the compiled code.

1. **Correspondence exists.** For any compiled module, setting aside
   rearrangement within the module, the bits map to instructions, the
   instructions to routines, and the routines to modules, at every
   granularity from the whole image down to single instructions. A 1:1
   equivalence of source file to machine code is rarely established, but in a
   mathematical sense the correspondence is there, and it is clearer when the
   program is first compiled to assembly and each assembly file is assembled
   separately into machine-code sections.
2. **The assembly contains no routine that is not in the code.** It may hold
   instructions the source does not spell, because compilers optimise, but
   not routines. The assembly is itself formally verifiable, or at least
   interpretable against the same framework of rules as our C++: the same
   state-machine and behavioural contracts. So malicious uncertainty cannot be
   introduced at the assembly stage.
3. **Each assembly file becomes machine-code sections,** which cannot
   reasonably contain more instructions than the assembly holds, and which a
   trusted tool can turn back into the stripped equivalent of that assembly.
   None of this needs labels or knowledge of what the program does; it is not
   reverse engineering but a proof approach.
4. **Every executable section of the final image maps to sections of the
   program,** apart from some uncertainty around padding and alignment.

The owner's statement of the guarantee: our programs are reasonably certain to
work without the probability of error, and are compiled to a result that
carries a certified chain showing, with reasonable probability, that it holds
no malicious or unwanted code inserted by a compiler.

The owner's further points:

- The method applies to code compiled elsewhere, on GitHub's runners for
  example, because the same representations can be obtained there and
  compared.
- Where the result has been rearranged, even several times for better code,
  the chain or graph of assembled logic can still be mapped back to the source
  with no hidden module inserted.
- Some changes, such as layout for branch prediction, create deterministic,
  platform-specific differences. That is understood; the chain is still a far
  stronger measure than nothing.
- It is far cheaper than bootstrapping our own compiler.

## 3. Analysis

### What the chain rules out, as stated

- An inserted routine: an extra function, a hidden module, a payload in a
  section no source routine accounts for.
- Substitution by the assembler: step 3 compares its output with the
  assembly it was given.
- Tampering by the linker: step 4 accounts for every executable byte of the
  image.
- Untrusted build machines: the chain is re-derived from the same inputs and
  compared, so a CI binary is checked rather than trusted.

### The gap: insertion inside a routine

Thompson's own example did not add a routine. It added a branch inside an
existing one (the login program's password check). A check at the level of
routines passes that. Closing the gap needs correspondence inside each
routine, not only between routines. There is strong precedent that this is
feasible: Sewell, Myreen and Klein (PLDI 2013) proved that the gcc-compiled
seL4 binary refines the C semantics, for gcc at -O1 and most of seL4 at -O2,
by decompiling the binary into logic and checking it against the source with
an SMT-based process. That is the owner's step 2 carried to the instruction
level, for a whole kernel. The proposal below reaches it in tiers.

### Where routines legitimately change shape

The checker must know every way a compiler or linker legitimately creates,
merges or splits routines, so each is either enumerated or switched off in
certified builds:

- runtime helpers the compiler calls (`memcpy`, `memset`, 128-bit division,
  stack probes): a fixed, declared list, provided by our runtime in the
  freestanding form;
- inlining (a routine disappears into its callers): many-to-one, allowed;
- hot/cold splitting (`.cold` parts), partial inlining (`.part`), constant
  propagation clones: one-to-many, named by the compiler, allowed when
  declared;
- the machine outliner, which creates `OUTLINED_FUNCTION_N` routines that no
  source routine names: switched off in certified builds;
- identical code folding in the linker: many-to-one, allowed and recorded;
- linker-generated veneers, PLT and GOT stubs, thunks: enumerated by kind;
- link-time optimisation, which moves code across translation units: either
  off in certified builds, or the chain is checked at the level of the LTO
  unit instead of the file (D17);
- padding: only the canonical padding bytes for the target (NOP forms,
  `int3`/`brk`, zero) are allowed between routines.

### Trusting the checkers

The disassembler, the comparison tool and the verifier are compiled programs
too. Three mitigations, in order of cost:

1. **Small checkers.** The comparison and inventory tools are small and
   written in house style, so they are themselves in proof scope.
2. **Diversity.** Every disassembly is done by two independent disassemblers
   (for example LLVM's and GNU's or Capstone), built by different compilers;
   both must agree. This is Wheeler's diversity argument applied to the
   checkers instead of the compiler, where it is much cheaper.
3. **Self-application.** The checker's own binary is certified by the chain
   it implements, from a build by a different compiler.

### Determinism the chain needs

Reproducible builds: fixed flags, `-ffile-prefix-map`, no timestamps, a fixed
link order, recorded toolchain identity (the harness's
`compiler_identity.py` already records it). Without reproducibility the
"same representations can be obtained" step fails.

## 4. Proposed tiers

| Tier | Check | Catches | Cost |
|---|---|---|---|
| **T1 Routine inventory** (the owner's steps 1-4) | every routine in each assembly file maps to a source routine or a declared helper or compiler-named part; machine code round-trips to the same stripped assembly under two disassemblers; every executable byte of the image maps to an object section or an enumerated linker artefact | inserted routines and modules, assembler substitution, linker payloads | low; deterministic |
| **T2 Call-graph and system-call correspondence** | every call and jump target in a routine is a callee the source routine can reach, or a declared helper; indirect calls appear only where the source has them; system-call instructions (`svc`, `syscall`, `sysenter`, `int 0x80`) appear only in interface-module routines | most in-routine insertions that do anything: a backdoor has to call something or reach the kernel. House style's minimal polymorphism makes the source call graph tight, so this check is unusually sharp for our code | low to moderate |
| **T3 Translation validation** | per routine, the machine code refines the source semantics (seL4-style, starting with leaf routines of the proved core) | any semantic insertion, including a changed comparison inside a routine | high; a research pilot (stage T3) |

T2's system-call rule is where the trust chain and the boundary library meet:
because only interface modules may talk to the operating system, a
system-call instruction anywhere else in the image is a violation by
construction, checked on the binary.

Negative controls (stage B2 gate): a build with a planted extra routine, one
with a planted system call in a non-interface routine, and one with an
altered byte in a section must each fail the check. A check that has never
caught a planted defect is not evidence.

## 5. The certificate

One file per build artefact:

- source tree hash and the proof report's hash (`VERIFICATION_PROGRAMME.md`
  section 6);
- toolchain identity and every flag;
- per translation unit: assembly hash, object section hashes, the routine map;
- the image section map, with every enumerated linker artefact;
- each tier's result and the two disassemblers' versions;
- the negative-control results from the checker's own test suite.

The statement it supports is the owner's: the program is reasonably certain
to work, within the proofs' stated assumptions, and its image contains no
routine, and (with T2) no call or system call, that the source does not
account for. With T3 on a routine, that routine's instructions refine its
source. Hardware, firmware, the loader and the kernel remain trusted.
