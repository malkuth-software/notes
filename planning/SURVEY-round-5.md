# STXlib survey, round 5: the decisions still open

Written by sb1 for the coordinator, 2026-11-13, to be put to the owner in one go.
It restates the eight decisions the survey still leaves open (D5, D6, D8, D9,
D10, D14, D16 and D17). Each is restated against what STXlib is now, not what
it was when round 1 was written. The originals are in `DECISION_SURVEY.md` on
the notes branch. Round 1's Genode options are gone (D2: FreeBSD).

Each item gives four things:
- where STXlib stands now;
- what each answer changes in the code;
- numbered options, with **option 1 the recommendation** and the reason;
- facts marked *(confirm)*, which are this draft's understanding and are
  checked against the pinned sources before an answer that rests on them is
  recorded (the survey's rule).

Code citations are STXlib main `cda6fb1`. GUI.Forms citations are its integration
head `9d79318c9` (cp32 fold C).

**Three items are already coded as if their recommendation were the
answer.** These are D8, D9 and D14. Each header says so:
`include/stxlib/buffer.hpp:5`, `include/stxlib/numeric_text.hpp:1-28`,
`include/stxlib/error.hpp:5`. Answering them as recommended changes no code.
Answering them otherwise reopens the code named under each item.

---

## D5. The C runtime under STXlib's own runtime

**Now.** The C runtime question is narrower than in round 1. Everything on
the appliance except the supervisor and PID 1 is hosted on FreeBSD's
libraries (runtime split, round 1). Only those two programs run on STXlib's
own runtime (FORWARD_PROGRAMME, C2, seat sb2). So the question is which C
runtime sits under STXlib's own runtime. In C1 they are still hosted on
FreeBSD libc (`stages/C-appliance-design.md:44`).

Today STXlib's own code needs only a little from a C runtime:
- the memory and string primitives: memcpy (73 uses), memset, strlen;
- abort, for fail-fast;
- the entry points the compiler emits calls to;
- start-up.

The math needs nothing: every function is owned (`include/stxlib/math.hpp`).

**What it changes in the code.**
- Option 1 adds about a dozen house-style functions and a start-up routine
  over FreeBSD's system calls. These live in a new interface module beside
  `src/hosted/posix/`, and they fall in proof scope.
- Option 2 copies the same functions from the pinned FreeBSD source, with
  provenance, as STXlib did with stx_auxlib.
- Option 3 vendors llvm-libc's string and memory components.

In every option the system calls stay inside interface modules (T2's rule,
TRUST_CHAIN section 4).

**Options.**
1. **Our own minimal runtime, in house-style C++** (recommended). It holds
   exactly what the compiler, libc++'s header slice (D6) and our code call.
   Every line is ours to verify, and the surface is exactly what is used.
   It is small because the math is already owned.
2. **The same subset copied from FreeBSD's libc** at the pinned commit
   (BSD licence, provenance recorded). It is quicker to write, but it is C
   in a C++ proof scope, written to FreeBSD's style rather than ours.
3. **llvm-libc's components** (Apache-2.0 with the LLVM exception, the same
   toolchain). It has no FreeBSD system-call layer *(confirm)*, so only its
   string and memory parts would be used.

musl is not an option here. It implements Linux's system-call interface
only *(confirm)*. PDCLib (round 1's e) stays a reference, not a candidate.

---

## D6. How much of libc++ under STXlib's own runtime

**Now.** STXlib's public headers hold no `std::` type
(`tools/check_public_headers.py`), but its `.cpp` files use libc++ in four
ways:
- header-only parts: `<bit>`, `<atomic>`, `<limits>`, `<array>`, `<new>`;
- `std::to_chars` and `std::from_chars` for floating-point text
  (`src/algorithms/numeric_text.cpp`, `src/core/report.cpp`). Those live in
  libc++'s compiled library *(confirm at 22.1.8)*;
- `std::filesystem` in the file module, `std::chrono::system_clock` for the
  wall clock, and `std::vector` in parts of the algorithms. The first two
  are compiled-library code;
- `operator new`, called by those containers.

**What it changes in the code.**
- Option 1 makes STXlib replace each compiled-library use before it can link
  into the supervisor:
  - its own shortest round-trip formatting and exact parsing for floating
    point. This is the largest item, an algorithm port with an exhaustive
    float check;
  - the wall clock and the file calls through the FreeBSD module's system
    calls;
  - `std::vector` uses in linked code moved to `Buffer` or the growable
    array.

  None of this touches GUI.Forms.
- Option 2 changes no STXlib code. It adds the libc++ build, with its
  options off, to the own runtime and to its proof scope.

**Options.**
1. **The header-only slice** (recommended): `<type_traits>`, `<limits>`,
   `<bit>`, `<atomic>`, `<new>`, `<concepts>`, `<array>`, `<span>` and most
   of `<algorithm>`, with nothing from the compiled library. It is the
   smallest surface to verify, and the replacements are owned code that
   every host also gains: the same text bits whatever the C++ library.
2. **libc++ built with its optional features off** (filesystem, locale,
   threads, wide characters, exceptions, RTTI; the switches exist
   *(confirm at 22.1.8)*). This is faster to reach, but much more third-party
   code sits under the supervisor.
3. **No libc++ at all.** This rewrites `<atomic>` and `<bit>` for no
   verification gain.

---

## D8. Allocation semantics, and the own runtime's allocator

**Now.** The allocation semantics follow round 1's a, provisionally:
- `Buffer` (`include/stxlib/buffer.hpp`): a zero length allocates nothing;
  there is no reallocation; exhaustion returns `out_of_memory` from the
  call;
- the growable array (`src/core/growable.hpp`) reports failed growth
  instead of aborting;
- `memory::allocate` returns null on exhaustion and never throws. A
  zero-size request yields a unique block there (mimalloc's behaviour, below
  the `Buffer` contract).

The backend is mimalloc v3.5.3 when hosted, and the host's allocator under
sanitizers.

D8 also decides most of GUI.Forms' A3 work (`stages/A3-no-exceptions.md`).
GUI.Forms has 35 `throw std::bad_alloc` sites and allocates through `std::`
containers. In a build without exceptions a `std::` container cannot report
exhaustion at all: libc++ ends the process.

**What it changes in the code.**
- Option 1 changes nothing in STXlib. In GUI.Forms after 1.0:
  - owned or result-returning allocation where a site can recover;
  - STXlib's fail-fast report where it cannot (the `std::` containers).
- Option 2:
  - `Buffer::allocate_zeroed` and the growable array return their value
    directly;
  - every `out_of_memory` path and its tests are deleted;
  - GUI.Forms' A3 allocation stage shrinks to one fail-fast hook.
- Option 3 removes the guarantees STXlib now states and tests.

**Options (semantics).**
1. **a, as coded** (recommended). Exhaustion is a named result at the call.
   Only a site that states it cannot handle a failure fails fast, and a
   `std::` container in a build without exceptions is such a site. This is
   one contract, already written and tested, and it keeps recovery possible
   where GUI.Forms wants it (a large image or document).
2. **c: exhaustion always fails fast.** Contracts are simpler and there are
   no recovery paths to prove, but nothing can recover.
3. **b: follow the host.** This brings back every divergence in round 1's
   table.

**Options (the allocator under the supervisor and PID 1).**
1. **A fixed arena of ours** (recommended). Its size is set at start and
   locked, and it is in proof scope. The appliance design already has these
   two programs take everything at start
   (`stages/C-appliance-design.md:150-154`), so they need no general heap.
   mimalloc stays the hosted backend.
2. **mimalloc over a system-call layer of ours** (mimalloc's `prim/`
   layers). It is third-party, so it is outside proof scope and listed as an
   assumption.
3. **mimalloc first, our own later** (round 1's recommendation, made before
   the fixed-arena design existed).

---

## D9. Numeric text

**Now.** Round 1's a is coded (`include/stxlib/numeric_text.hpp`):
- locale-free;
- typed format records, with no format strings;
- shortest round-trip formatting, correct rounding, exact parsing;
- no `long double`;
- text in and out is well-formed UTF-8.

One detail differs from round 1's text. The code spells every NaN `nan`,
writing neither sign nor payload, where round 1 said `nan` and `-nan`.
Round-trip parsing of a NaN therefore gives a NaN, not its sign. The frozen
bit-identity hashes (58 items, `tests/bit_identity.cpp`) include the
numeric text.

**What it changes in the code.**
- Option 1 changes nothing.
- Option 2 also changes nothing now. GUI.Forms' translation work later asks
  STXlib for a separate, named locale-aware formatter.
- With option 1's `-nan` variant, one line changes in the formatter, and
  the frozen hash for the numeric-text item changes.
- Option 3 removes the bit-identity guarantee for text.

**Options.**
1. **a, as coded, NaN spelled `nan` whatever its sign** (recommended). The
   same text on every host and in every locale, with nothing to configure.
   The NaN sign is not meaningful in GUI.Forms' numbers.
2. **a now, plus a locale-aware formatter later**, as a separate capability,
   if GUI.Forms' translation work asks for localised number display.
   Compatible with option 1; it can be added at that time without a decision
   now.
3. **Follow the host.**

A smaller variant of option 1 writes `-nan` for a negative NaN, as round 1
said. Say so if wanted.

---

## D10. Mathematics contract

**Now.** Every function is owned and gives the same bits on every
architecture and compiler. There are no subnormals (owner decision), and
no errno or floating-point flags are part of the contract.

Accuracy today (`proofs/REPORT.md`, batches 3c5 and 3c8):

| Functions | Bound | How it is known |
|---|---|---|
| float sincos, exp, log, log2, log10 | correctly rounded | exhaustive (every float, rerun on STXlib's build) |
| float tan, inverse trigonometric, hyperbolic, cbrt | correctly rounded over stated ranges | exhaustive in stx_auxlib; not yet rerun on STXlib's build |
| float pow, hypot | correctly rounded | sampled (about 10^8 pairs); 2^64 pairs cannot be enumerated |
| double sin, cos, tan | at most 0.51 ulp for 2^-27 to 2^32 | proved by the interval certificate |
| double pow | 0.5 + 0.076 ulp | argued by analysis, not machine-checked |
| other doubles | about 0.50001 ulp | sampled |

**What it changes in the code.** All three options add proof work, not
kernel changes, unless a proof fails:
- option 1: certificates for each double function, a proof method for the
  three two-argument float functions, and the exhaustive reruns;
- option 2: the same certificates at a 0.51 bound, with the float
  enumeration kept as a check;
- option 3: new double kernels (CORE-MATH-style correct rounding), measured
  against the 2x speed ceiling. That changes the frozen hashes.

**Options.**
1. **Correctly rounded float, proved; at most 0.51 ulp double, proved**
   (recommended; round 1's c, made precise):
   - every one-argument float function by exhaustive enumeration, which is
     a proof;
   - pow, hypot and atan2 for float by a certificate in the style of the
     double ones;
   - every double function by a certificate.

   It is reachable with the kernels as they are, and float enumeration is
   real proof.
2. **At most 0.51 ulp, proved, for every function** (round 1's a). This is
   less than the float kernels already achieve.
3. **Correctly rounded everywhere** (round 1's b). This needs new double
   kernels; the speed cost is unmeasured.

Under every option, a bound that is sampled and not proved is reported as
sampled. This is the label rule of D16.

---

## D14. Error model and failure policy

**Now.** Round 1's a is coded, and GUI.Forms has built on it:
- `ErrorRecord` (`include/stxlib/error.hpp`) holds:
  - our closed set of kinds;
  - an optional code of ours;
  - the foreign code as a separately typed datum (family and value), never
    compared with ours;
  - the operation's static name;
  - a message for people, never parsed, cut at a whole UTF-8 sequence at
    200 bytes;
  - a sequence number and the shadow reference.
- Every STXlib failure is a `Status` or `Result` that carries this record.
- GUI.Forms' C ABI 1.2 maps the kinds to `gf_status` and keeps 512 bytes of
  message through the classifier's sink (A2-2 = 1).
- Exception types and native traces are in development builds only (S5).

**What it changes in the code.**
- Option 1 changes nothing.
- Option 2 adds a host-message field and makes reports depend on the host's
  language and C library.
- Option 3 deletes `ForeignCode`, and every interface module loses the
  host's code (68 references in 26 files under `src/`, by a lexical
  count).

**Options.**
1. **a, as coded** (recommended). The foreign code is kept for diagnosis,
   the text carries no host dependence, and GUI.Forms' A2 contract already
   rests on this record.
2. **b: as a, with the host's message text carried.** Diagnosis is easier
   for people, but the record's text then differs by host and locale.
3. **c: map foreign codes to ours and drop the originals.** Diagnosis is
   lost.

A question inside option 1: whether the record's own message capacity
should grow from 200 bytes to GUI.Forms' 512. The recommendation is no:
GUI.Forms' sink already keeps 512 bytes, and every copy of the record
(results, the recent ring, the C ABI's snapshot) would grow by 312 bytes.

---

## D16. Verification tools and the label "verified"

**Now.** The tool roles are mostly settled by owner decisions already made
(`decisions/2026-11-13-thesis-definition.md`, "Stop the permutation grid"):
- the census measures the distance to Clight and StrictC at every fold;
- proofs are targeted, one primary tool per property class:
  - ESBMC (8.6) for C++ control flow;
  - GenMC (0.20.0, in the Ubuntu VM) for concurrency;
  - exhaustive enumeration wherever the domain fits;
  - a second solver only on failure.

What is still open is the label, and the tools for P4 (numeric bounds) and
for algorithm proofs. Seat sb3 holds the harnesses
(`claude/verification-b2-and-d`, awaiting fold).

**What it changes in the code.**
- The label decides one column in `proofs/REPORT.md` and the wording rule
  for every claim: "verified" may appear only where the label's conditions
  hold.
- The P4 tool decides the form of the double certificates (D10). That is a
  Python interval tool as now (`tools/math/sincos_certificate.py`), or Gappa
  or Sollya scripts.

**Options.**
1. **"Verified" means P0 and P1 proved, with no unproved bound** (recommended):
   - P2-P4 are named separately ("verified, P4 proved to 0.51 ulp");
   - a bounded proof states its bound in the label;
   - P4 keeps the in-tree interval certificates, with Gappa as the second
     method where a certificate is disputed;
   - Lean 4 only if an algorithm proof needs it.

   This matches the targeted-proof decision and keeps one meaning for the
   word.
2. **"Verified" also requires P2** (equivalence or specification) for
   modules that have a reference. This is stronger, but it delays the label
   for most of the boundary.
3. **No single label.** Each claim names its properties only.

---

## D17. Trust chain scope

**Now.** TRUST_CHAIN defines three tiers:
- T1, routine inventory;
- T2, call graph and system-call correspondence;
- T3, translation validation.

Seat sb3 designed T1 and T2 assuming round 1's a (`stages/B2.md`); the
checker is written and awaits fold. The owner's round 4 settled the
platforms:
- B2-1 = 1: macOS links with `ld64.lld`;
- B2-2 = 3: Mach-O arm64 and ELF arm64 first, x86-64 deferred.

**What it changes in the code.**
- Option 1:
  - a certified build configuration (the outliner off with `-mno-outline`,
    which STXlib already passes to mimalloc; no LTO; identical-code folding
    recorded);
  - the checker's run in each release fold;
  - T2's rule that system calls appear only in interface modules, which
    every STXlib module already follows by layout.
- Option 3 changes the checker to work at the LTO unit, which B2 marks as
  unbuilt.
- Option 2 drops T2's system-call check.

**Options.**
1. **T1 and T2 for every STXlib release build**, and for GUI.Forms' once it
   adopts the chain (after its 1.0, through its coordinator), with T3 as a
   pilot; certified builds drop the outliner and LTO, and record folding
   (recommended). T2 is cheap and is what catches an insertion inside a
   routine.
2. **T1 only for now.** Cheaper, but it misses an insertion that keeps the
   routine's name.
3. **As 1, keeping LTO**, checked at the LTO unit once B2's checker handles
   it.

---

## What the owner is asked

One answer per item; "as recommended" answers all eight:
- D5: 1, 2 or 3;
- D6: 1, 2 or 3;
- D8: the semantics (1, 2 or 3) and the allocator (1, 2 or 3);
- D9: 1, 2 or 3, and the NaN spelling if not `nan`;
- D10: 1, 2 or 3;
- D14: 1, 2 or 3;
- D16: 1, 2 or 3;
- D17: 1, 2 or 3.
