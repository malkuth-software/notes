# Proposal for HOUSE_STYLE.md (notes main): floating point, subnormals, locals, immutability

Proposed by the STXlib programme (seat sb1's draft, through the STXlib
coordinator). The owner settled these points for STXlib on 2026-11-13
(notes branch `stxlib`, `decisions/2026-11-13-locals-float-mutability.md`);
that record says they are house-style matters, to be raised as a proposal
against HOUSE_STYLE.md on notes main rather than edited there by the
programme. This file offers the text. Nothing in it is adopted on notes main
until notes main takes it.

It supersedes `HOUSE_STYLE-floating-point.md` (same folder), which covered
the floating-point part only. Changes from that draft: the rules sit in §3
instead of a new numbered section, so the importance order of the sections
is untouched; rule 6 no longer points at a section of the STXlib note; locals
and immutability are added.

The four changes are independent; each can be taken or left alone.

## Change 1: floating point and subnormals (§3 "Types and values")

Insert after the paragraph "Choose numerical precision once. ..." (it stays
as written):

> Floating point is IEEE 754 `float` and `double` on the hardware, at full
> speed. It is allowed and well bounded: what is forbidden is a leak, a
> value outside a function's stated domain, an environment left changed, or
> a promised result that differs between targets. Results we promise are
> reproducible bit for bit on every target we build, by these rules.
>
> 1. No contraction, no fast-math. Build with `-ffp-contract=off
>    -fno-fast-math -fno-math-errno` (the last because `-fno-fast-math`
>    turns math-errno back on for GNU and MinGW targets). Never
>    `-ffast-math`, `-Ofast`, `-funsafe-math-optimizations`,
>    `-fassociative-math` or `-freciprocal-math`. A fused multiply-add
>    appears only where we write one, and only where it is exact (an
>    error-free transformation) or the result is shown to be the same with
>    and without it.
> 2. Our own math for every promised result. Transcendental and other
>    library functions come from our own math library, never the host's
>    libm, wherever a result crosses our contract. Host functions whose
>    results IEEE 754 or the C++ standard fixes exactly are allowed and
>    tested: `sqrt`, `fabs`, `copysign`, `ldexp`, `ilogb`, comparison and
>    classification, `std::to_chars`, `std::from_chars`.
> 3. Never change the floating-point environment: no `fesetround`, no
>    `fesetenv`, no MXCSR or FPCR writes, no flush-to-zero or
>    denormals-are-zero modes. Assume round-to-nearest-even, the default.
> 4. No subnormals. Our numeric code neither accepts nor produces subnormal
>    values: a subnormal argument is read as zero of its sign, and a result
>    that would be subnormal is returned as zero of its sign. The rule is
>    applied in software, on the values, never by the environment's modes
>    (rule 3). Each function's contract says so, and its tests check the
>    flush exactly over the subnormal range instead of measuring error
>    there.
> 5. No extended precision. Every intermediate is evaluated in its own
>    type (`FLT_EVAL_METHOD == 0`, no x87, no `long double` in
>    computation). A target without SSE2-class or NEON scalar floating
>    point is not one we build.
> 6. Evaluation as written, with C++'s left-to-right grouping. A reduction
>    runs in a stated, fixed order that depends neither on the SIMD level
>    nor on the thread count, or through an exact or compensated
>    accumulator whose contract permits its order to vary.
> 7. At a foreign boundary, nothing more. The rules bind our code. A value
>    a foreign caller passes us is read by our contract, the subnormal rule
>    included; what foreign code does with our values, and the flags it
>    builds with, are its own. Because code inlined from a public header
>    compiles under the consumer's flags, a public header holds only
>    floating-point operations that are exact in any mode (a single exactly
>    representable operation, a comparison); anything else is out of line.
>
> Rules 1 and 6 bind every result we promise. Code whose output is never
> promised (benchmarks, test references) may take the freedoms §8 lists,
> stated and held to the reference's error bound. Types stay `float` and
> `double`; there are no house floating-point types.

## Change 2: the freedoms paragraph (§8 "Repeated kernels")

Current last sentence of the "Then the mechanics" paragraph: "State the
numerical freedoms taken (reassociation, partial accumulators, fused
operations, reciprocal substitution, NaN and signed-zero behaviour) and hold
them to the reference's error bound; never blanket fast-math."

Proposed: the same sentence, then "Results promised bit for bit take none of
these freedoms (§3)."

## Change 3: locals (§1 "Memory use")

Current paragraph: "Keep small temporaries local. Put persistent state and
reusable workspaces on their owner. ..."

Proposed: insert at its start:

> Local variables and static locals are allowed, mutable ones included. A
> pointer or reference to a local never outlives the local: it is not
> returned, not stored in an object, callback or deferred work that outlasts
> the scope, and not left in a foreign structure after the call that used
> it.

Reason, for the reviewer: some verification profiles ban locals that are
mutable, static locals, or taking a local's address. The owner's decision
keeps locals and static locals and forbids only the escaping address,
which is the part that causes defects (a dangling borrow, §1's lifetime
rules). The existing rule on borrows of temporaries ("A function that
returns a borrow of an argument refuses temporaries ...") is the same rule
for arguments and stays as written.

## Change 4: intended immutability (§11 "C++ spelling")

Current first sentence: "Mark read-only inputs `const`."

Proposed: replace it with:

> Mark read-only inputs `const`. State immutability where it is intended,
> for key inputs and data expected not to change, through the type: views
> and borrows are read-only by default, writing through one needs an
> explicitly mutable type, and key inputs cross interfaces as read-only
> types, so the signature carries the intent. Immutability is not
> mandatory elsewhere: a mutable local or field is ordinary code. An
> advisory check (clang-tidy `misc-const-correctness`) reports locals and
> parameters that are never written but not declared `const`; it informs
> and never fails the build, and it never asks for mutable code to become
> immutable.

Reason, for the reviewer: the owner rejected mandatory immutability as an
inherently difficult style and chose enforcement where immutability is
intended, with minimal intrusion (option 1 of three put: read-only by type
plus an advisory check; the others were read-only by type only, and proofs
only). In STXlib this is `View<T>` (read-only) against `MutableView<T>`,
and the repository's `.clang-tidy` runs `misc-const-correctness`, reported
by the integrator with each fold.

## Not proposed

- The STXlib build check that every target carries `-ffp-contract=off`, and
  the compile-time stop on a fast-math build: these are STXlib mechanisms,
  not style. Rule 1 states the requirement they enforce.
- The exact primitives (TwoSum, TwoProduct, expansions) and their range
  precondition: a library's interface, documented in STXlib
  (`src/core/float_exact.hpp`).

## Sources

- STXlib notes branch: `decisions/2026-11-13-locals-float-mutability.md`
  (the owner's words and how the plan applies them: floating point, locals,
  "Enforcing intended immutability", "Subnormals", "Disciplined IEEE
  floating point", "The floating-point discipline options").
- `planning/stages/A1-float-discipline.md`: the reasoning and citations
  behind each floating-point rule.
- STXlib code that already follows the text: `CMakeLists.txt` (the options
  and their check), `src/core/float_discipline.hpp`, `src/core/subnormal.hpp`,
  `src/core/float_reduce.hpp`, `.clang-tidy`; the bit-identity file,
  reproduced on the M4 and on glibc, musl and Windows CI (main `87ddedd`).
