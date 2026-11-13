# STXlib: verification programme

Draft of 2026-11-13. The owner's goal: outside operating-system code, which
cannot meaningfully be sanitized, everything is formally verified, starting
with the support libraries and then GUI.Forms. The owner's thesis: house-style
C++, with minimal polymorphism and uncertainty, is intrinsically easier for an
engine to verify than most projects' code. The owner also notes that
verification of C++ is not a sure thing the way it is in Lean, and that some
behaviour cannot be planned for perfectly. This file proposes how to make the
goal concrete and how to test the thesis. Tool choice is decision D16.

## 1. What "verified" will mean

A function is verified at a level, under stated assumptions, by a named tool
at a named version. The levels:

| Level | Property | Typical tool |
|---|---|---|
| **P0** | No undefined behaviour for every input meeting the precondition: memory safety, initialisation, integer overflow, shifts, division, aliasing rules the compiler relies on | bounded model checker with unwinding assertions, or k-induction |
| **P1** | The contract: preconditions, postconditions, ownership (every allocation released once, by its owner; no foreign release) and the failure contract (what a failure leaves behind) | model checker with function contracts |
| **P2** | Functional correctness against a specification, or **equivalence with the kept reference implementation** | equivalence checking in the same engine; theorem prover for algorithms |
| **P3** | Concurrency: no data race, the stated memory-model guarantees, progress where claimed (thread pool, atomics, allocator) | weak-memory model checkers |
| **P4** | Numeric bounds: proved error bounds for the math kernels (the stx_auxlib sincos certificate is the pattern) | interval and floating-point error tools; exhaustive enumeration for float32 unary functions |

P2's equivalence route matters: house style section 8 already keeps a
reference implementation for every replacement, with a conformance test run
against both. Proving the two equivalent over the whole input domain turns
that sampled conformance test into a proof, without writing a separate
specification.

**Bounded versus unbounded.** A bounded model checker's result is a proof
only when every loop is fully unwound and the unwinding assertions pass, or
when the loop is discharged by an invariant or k-induction. House style
already asks for array shape and capacity to be stated; the proposed rule
(FORWARD_PROGRAMME section 7) that every loop states its maximum or its
invariant is what lets most functions be proved outright rather than up to a
bound. A result that holds only up to a bound is reported with the bound,
never as "verified".

## 2. The trusted base, stated

Every proof rests on things not proved here. Each proof report lists them:

- the verifier's C++ front end (in practice Clang) and its reading of the
  source;
- the verifier itself and its SMT or SAT solvers (mitigation: discharge each
  obligation with two solvers from different code bases where the tool
  allows; record both);
- the specifications and contracts we write (reviewed like code);
- the compiler, assembler and linker (addressed separately by
  `TRUST_CHAIN.md`);
- operating-system and kernel code: outside scope by the owner's definition.
  On the appliance that is the FreeBSD kernel and loader as pinned. Our own
  kernel shim module and our loader changes are ours, and are in scope;
- hardware.

## 3. Candidate tools (D16 chooses)

Facts below are from the projects' own pages as of 2026-11-13 and are to be
re-checked at the pinned versions in B1.

| Tool | Approach | C++ coverage | Fit |
|---|---|---|---|
| **ESBMC** | SMT bounded model checking; k-induction for unbounded proofs | Clang-based C++ front end since v7.6, operational models for much of the STL, C++11+ exceptions (v7.6 paper, revised 2025) | primary candidate for C++ bodies at P0-P1 |
| **CBMC** | SAT/SMT bounded model checking; function contracts and loop invariants for modular unbounded proofs | strongest on C; C++ partial | the C runtime subset (C2) and contract-based modular proofs |
| **DIVINE** | explicit-state model checking of LLVM IR, with its own small OS (DiOS), PDCLib and libc++ inside the model | real C++ through Clang; threads; x86-TSO | concurrency and runtime-library checks; project activity to confirm |
| **GenMC** | stateless model checking under weak memory models (RC11, IMM) | C/C++ atomics via LLVM | P3 for the thread pool, allocator and wait/notify |
| **cpp-verify** (SwayamInSync) | a Clang fork with contract constructs, Z3/cvc5, bounded loops, Lean 4 proof export | contracts, `constexpr`, loops; full subset not documented | evaluate; early (versioned releases, small community) |
| **Frama-Clang** | translates C++ to Frama-C's C model; ACSL++ | partial STL, templates; the authors call it early-stage; last documented compatibility Clang 12 | low priority |
| **Lean 4** | theorem proving | not a C++ verifier; algorithm-level proofs (btree invariants, voting, reduction bounds), and the target of cpp-verify's export | P2 for algorithms; P4 certificates |
| **Gappa, Sollya** | floating-point error and approximation bounds | n/a | P4 for the math kernels |

Proposed B1 evaluation: one fixed benchmark set of about 20 functions spanning
the vocabulary types, the error record, the UTF-8 path, the allocation tags,
a container, one call gate and one math kernel, run through ESBMC, CBMC,
cpp-verify and (for the concurrent ones) GenMC and DIVINE at the same bounds.
Record per tool: proved, refuted (with the counterexample), timed out,
unsupported construct. Choose from the numbers.

## 4. Measuring the house-style thesis

The thesis is measurable, so B1 measures it rather than assuming it:

- **Treatment:** the house-style implementations in the benchmark set.
- **Control:** the corresponding functions of musl (C) and libc++ (C++), at
  pinned versions, under the same tool, bounds and properties (P0, plus P2
  equivalence with each other where the behaviours coincide).
- **Measures:** fraction proved with no manual annotation beyond the
  contract; annotations needed per function; solver time; constructs the tool
  rejected.
- **Report:** whatever it shows. A null or negative result is kept and would
  change the plan (for example toward more contracts, or toward C for the
  runtime subset), not be argued away.

## 5. Order of work

1. The C runtime subset and the vocabulary types (small, leaf, no
   concurrency): P0-P1, then P2 by equivalence with musl and libc++
   references.
2. The foreign-interface discipline (call gates, trampolines, tags): P0-P1,
   with the "failure leaves behind" contracts made explicit.
3. stx_auxlib algorithms: P0 everywhere, P2 for text formatting by
   equivalence with a reference, P4 for math (extending the existing
   certificate work).
4. Concurrency: the thread pool, allocator front end and wait/notify at P3.
5. Interface modules: P0-P1 for our side of each call; the foreign side is
   an assumption written as the foreign interface's contract (types, counts,
   ownership, errors: house style section 2), which is exactly the
   documentation house style already demands.
6. The appliance: the own runtime, the kernel shim and the supervisor
   (the owner requires the supervisor to be formally verified).
7. GUI.Forms core modules, in dependency order, with the GUI.Forms
   coordinator, then GUI.Forms application certification (owner, D1).

## 6. Proof report

One machine-readable file per module, `proofs/report.json`, generated by the
integrator's proof run, listing for each function: level reached, tool and
version, solver(s), bounds, assumptions, harness path, and the hash of the
source it proved. A source change invalidates the entry by hash. The report
is part of the trust certificate (`TRUST_CHAIN.md` section 5).

## 7. What stays outside

- Operating-system and kernel code (by the owner's definition): FreeBSD's
  kernel, loader and, for hosted services, its libc and libc++. The
  supervisor's own runtime replaces FreeBSD's libraries for the supervisor,
  so that path is in scope.
- Third-party code we link but do not own (mimalloc today; HarfBuzz and
  FreeType in GUI.Forms): each is either proved, replaced, or listed as an
  assumption. For the freestanding form D8 asks whether mimalloc stays.
- Inline assembly and hardware-specific instructions, unless covered by a
  semantics the tool supports.
