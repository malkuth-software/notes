# A1: floating-point discipline (draft)

Draft by sb1, 2026-11-13, for the owner, through the coordinator. It covers
the rules as house-style text, the primitives STXlib would own, the
evaluation and reduction order, and where the code stands. Nothing here is
adopted: house-style text goes to notes main as a proposal; the choices are
numbered with a recommendation first.

## What the owner has decided

From notes `decisions/2026-11-13-locals-float-mutability.md`:

- **Floating point is allowed and well bounded; leaking is forbidden.**
- **No subnormals.** STXlib's numeric code neither accepts nor produces
  subnormal values. This is done in software; the FTZ and DAZ modes are
  never set. Batch 3c8 applies it to the math.
- **Disciplined IEEE.** Hardware float and double run at full speed and are
  made reproducible by discipline, not by software floating point.
- **Types stay float and double.**
- **Other people's math is not our concern.** That covers what foreign code
  passes us, and what it does with the values we return.

This draft writes those decisions out; it adds no rule the decisions do not
imply. Where it has to choose something, it says so.

## 1. The rules, as house-style text

Proposed for HOUSE_STYLE.md, under a new heading "Floating point" (ours; to
be offered on notes main):

> **Floating point.** Floating point is IEEE 754 binary32 and binary64
> (`float`, `double`) on the hardware, at full speed; results we promise are
> reproducible bit for bit on every target we build, by these rules.
>
> 1. **No contraction, no fast-math.** Every target we build compiles with
>    `-ffp-contract=off -fno-fast-math` (and `-fno-math-errno`, which
>    `-fno-fast-math` turns back on for GNU and MinGW). Never `-ffast-math`,
>    `-Ofast`, `-funsafe-math-optimizations`, `-fassociative-math` or
>    `-freciprocal-math`. A fused multiply-add appears only where we write
>    one, and only where it is exact (an error-free transformation) or where
>    the result is certified to be the same with and without it.
> 2. **Our own math for every result we promise.** Transcendental and other
>    library functions come from `stxlib::math`, never from the host's
>    libm, wherever a result crosses our contract. Host functions whose
>    results IEEE 754 or the C++ standard fixes exactly are allowed:
>    `sqrt`, `fabs`, `copysign`, `ldexp`, `ilogb`, comparison and
>    classification, `std::to_chars` and `std::from_chars` (see option F2).
> 3. **Never change the floating-point environment.** No `fesetround`, no
>    `fesetenv`, no MXCSR or FPCR writes, no flush-to-zero or
>    denormals-are-zero modes. We may assume round-to-nearest-even, the
>    default; code that reads flags restores nothing because it changed
>    nothing.
> 4. **No subnormals.** Our numeric code neither accepts nor produces
>    subnormal values. A subnormal argument is read as zero of its sign; a
>    result that would be subnormal is returned as zero of its sign. The
>    rule is applied in software, in our functions, on the values (never by
>    the environment's FTZ/DAZ modes, which rule 3 forbids), and each
>    function's contract says so and lists the outcomes it implies.
> 5. **No extended precision.** Every intermediate is evaluated in its own
>    type: `FLT_EVAL_METHOD == 0`, no x87, no `long double` in computation.
>    A target without SSE2-class or NEON scalar floating point is not one
>    we build.
> 6. **Evaluation as written.** Expressions are evaluated as written, with
>    C++'s left-to-right grouping. A reduction runs in a stated, fixed order
>    that depends neither on the SIMD level nor on the thread count, or
>    through an exact or compensated accumulator whose contract permits its
>    order to vary (section 3).
> 7. **At a foreign boundary, nothing more.** The rules bind our code.
>    A value a foreign caller passes us is read by our contract, subnormal
>    rule included. What foreign code does with values we return, and the
>    flags it builds with, are its own concern. One consequence for us:
>    floating-point code inlined from our public headers compiles under the
>    consumer's flags, so a public header holds only floating-point
>    operations that are exact in any mode (a single exactly representable
>    operation, a comparison). Anything else is out of line.

This would replace one sentence of the current house style. HOUSE_STYLE.md
("Then the mechanics") lets code "State the numerical freedoms taken
(reassociation, partial accumulators, fused operations, reciprocal
substitution...) and hold them to the reference's error bound; never blanket
fast-math". Rules 1 and 6 narrow that for results we promise bit for bit.

**F1. Scope of rules 1 and 6:**
1. **(Recommended)** They bind every result STXlib promises; code whose
   output is never promised (benchmarks, test references) may take the
   stated freedoms.
2. They bind all of STXlib's code without exception.
3. Keep the current house-style sentence, and apply disciplined IEEE only
   to modules that promise bit-identity.

**F2. Exactly specified host functions:**
1. **(Recommended)** Allow those whose results the standard fixes exactly
   (the list in rule 2), and test them.
2. Own them too (our own `sqrt` and character conversion). This costs
   speed for `sqrt` and a large body of code for the conversions.

## 2. The primitives STXlib would own

Today `src/algorithms/math/kernel_support.hpp` holds `two_sum`,
`fast_two_sum`, `two_product` (double only), `veltkamp_split` and
`two_product_split`, private to the math. The proposal is one home for all
the error-free and exact primitives, in float and double. Each entry below
gives its contract, preconditions, proof route, cost and source.

Precondition shared by every primitive here: arguments are finite, and
zero or normal (rule 4). The exactness of an error term also needs the
operation to stay clear of underflow and overflow. That limit is stated per
primitive (option F3).

**TwoSum** (Møller; Knuth's form). Contract: `s = fl(a + b)` and
`e = (a + b) - s` exactly, so `a + b == s + e`.
- Preconditions: no overflow in `a + b` or in the intermediates.
- Proof route:
  - Knuth, TAOCP vol. 2, 3rd ed., section 4.2.2, Theorem B;
  - the Coq/Flocq proofs (Boldo and Melquiond, ARITH 2011);
  - robustness near overflow: Boldo, Graillat and Muller, ACM TOMS 44(1),
    2017;
  - ESBMC (pinned version, VERIFICATION_PROGRAMME.md) on the bit-level
    identity, in float (checked exactly in double) and in double.
  - Exhaustive enumeration of float pairs (2^64) is not feasible.
- Cost: 6 flops, no branch.

**FastTwoSum** (Dekker 1971). Contract: as TwoSum.
- Preconditions: `exponent(a) >= exponent(b)`, or `a == 0`, and no
  overflow. The caller states why the order holds, as `fast_two_sum`'s
  comment already requires.
- Proof route: Dekker, Numerische Mathematik 18 (1971) 224-242; Flocq;
  ESBMC with the precondition assumed.
- Cost: 3 flops.

**TwoProduct.** Contract: `p = fl(a * b)` and `e = a * b - p` exactly. Two
forms:
- FMA form: `e = fma(a, b, -p)`, used where the target has a correctly
  rounded hardware fused multiply-add (IEEE 754-2008 fusedMultiplyAdd).
  Today that is chosen at compile time (`STXLIB_MATH_FMA`, `__builtin_fma`)
  or per dispatch variant (avx2_fma).
- Dekker form: the Veltkamp split into 26-bit halves (2^27 + 1 for double;
  2^12 + 1 for float) and four partial products.

Both give identical bits, because the error term is exact and unique. The
math's Dekker test build already checks this (stxlib_math_dekker_tests
against the frozen hashes).
- Preconditions:
  - no overflow in `a * b`, and for the split, `|a|, |b| <= 2^995` (double)
    or `2^115` (float);
  - for `e` to be representable, `exponent(a) + exponent(b) >= emin + p - 1`
    (Handbook of Floating-Point Arithmetic, 2nd ed., 2018, chapter 4).
    With rule 4 this becomes: no exact error term below the smallest normal.
- Never call the library `std::fma` on a target without hardware FMA. The
  software emulation is slow, and some C runtimes have shipped incorrect
  ones; use the Dekker form there.
- Proof route:
  - Dekker 1971; the formal Veltkamp/Dekker proof (Boldo, IJCAR 2006);
  - ESBMC on the identity in both forms;
  - an exhaustive float check of the split identity `hi + lo == a` over
    every float (2^32), which is feasible;
  - the two forms compared bit for bit in the Dekker build.
- Cost: FMA form 2 operations; Dekker form 17 flops (10 with one factor's
  split precomputed, as `two_product_split` does).

**Expansion arithmetic** (Shewchuk). Contract: a value held exactly as a
nonoverlapping sum of doubles. The operations:
- Grow-Expansion and Fast-Expansion-Sum, exact sums;
- Scale-Expansion, an exact product by a double;
- Compress, the same value in fewer components;
- an approximation by the largest component.

- Preconditions: no overflow or underflow in any component (rule 4 makes
  underflow a stated limit). Fast-Expansion-Sum needs round-to-nearest-even
  with ties to even, which rule 3 guarantees.
- Proof route:
  - Shewchuk, "Adaptive Precision Floating-Point Arithmetic and Fast Robust
    Geometric Predicates", Discrete & Computational Geometry 18 (1997)
    305-363 (its theorems for each operation);
  - ESBMC on fixed small lengths (2+2, 4+2);
  - differential tests against exact rationals (the test reference's wide
    integers).
- Cost: O(m + n) TwoSums per sum; Scale-Expansion 2m TwoProducts.

**Compensated summation.**
- Kahan (CACM 8(1), 1965, 40) carries the running error.
- Neumaier (ZAMM 54, 1974, 39-51) also handles a term larger than the
  running sum.

Contract: the sum of n terms with error at most `(2u + O(nu^2)) sum|x_i|`
(Kahan), or `u|S| + O(nu^2) sum|x_i|` (Neumaier), against about
`(n - 1)u sum|x_i|` for the plain loop (Higham, below). Its result
depends on the order, so it is used in a fixed order (section 3).
- Preconditions: no overflow.
- Proof route: Higham, Accuracy and Stability of Numerical Algorithms, 2nd
  ed., SIAM 2002, section 4.3; tests against an exact expansion sum.
- Cost: Kahan 4 flops per term; Neumaier 4 flops and a compare per term, or
  one TwoSum per term (Ogita, Rump and Oishi, SIAM J. Sci. Comput. 26(6),
  2005, "Sum2").

**Adaptive exact predicates** (Shewchuk). `orient2d` and `incircle`, plus
`orient3d` and `insphere` if wanted. Contract: the exact sign of the
determinant. A floating-point filter with a proved error bound answers
almost every call; exact expansion stages run only when the filter cannot
decide.
- Preconditions: coordinates finite, normal or zero, and within the range
  where Shewchuk's error bounds hold (no overflow in the products; rule 4
  for underflow).
- Proof route: Shewchuk 1997 (the error bounds of each stage); ESBMC on the
  filter's bound for small cases; differential tests against exact integer
  determinants on random and degenerate inputs (collinear and cocircular,
  built exactly).
- Cost: the filter is a few flops more than the plain determinant
  (Shewchuk's measurements put the adaptive orient2d within a small factor
  of the non-robust one on ordinary inputs); the exact stages are rare and
  cost tens to hundreds of flops.
- Source: Shewchuk's `predicates.c` is in the public domain. Taking it
  would be a download, to be asked first with its file, source and size. It
  needs adaptation: it initialises its constants at run time with
  `exactinit()`, and its splitter assumes round-to-nearest. Our rules give
  both.

**F3. Underflow in error terms (rule 4 against exactness).** An error term
or expansion component can be subnormal even when every input is normal.
Flushing it would break the identity that makes the primitive exact.
1. **(Recommended)** State a range precondition: every input zero or of
   magnitude at least 2^(emin + p) (double 2^-969, float 2^-102), so that
   no intermediate or error term can be subnormal. Check it in debug
   builds. Geometry and summation inputs are far inside this range.
2. Exempt internal error terms from rule 4, as values never returned alone.
   Only results crossing a contract are flushed.
3. Flush every error term. The primitives are then exact only away from the
   bottom of the range, and option 1's precondition is still needed to say
   where.

**F4. Where the primitives live:**
1. **(Recommended)** A private header, `src/core/float_exact.hpp`, used by
   the math and by later STXlib code, with no public interface until a
   consumer needs one (the policy already applied to stx_btree).
2. A public header now (`include/stxlib/exact.hpp`). Rule 7 then makes
   every primitive out of line, because consumer flags (fast-math
   reassociation turns TwoSum's error into zero) would break inline copies.
   That costs a call per primitive.
3. A public header with inline bodies guarded by
   `#if defined(__FAST_MATH__) #error`. This is cheaper, but it does not
   catch `-ffp-contract=fast` alone, which has no macro on GCC or Clang.

## 3. Evaluation and reduction order

**The rule.**
- Expressions are evaluated as written. C++ groups `a + b + c` as
  `(a + b) + c`; with rule 1 the compiler may not reassociate or contract
  it, and with rule 5 it evaluates every intermediate in its own type.
- A reduction (sum, dot product, norm, extremum with ties) states its
  order in its contract. The order is either:
  - a fixed index order (sequential, or a fixed tree of fixed width, below),
    or
  - an exact accumulator (expansion), whose result is order-independent, or
    a compensated one used in a fixed order.

**SIMD lanes.** Vector code changes the order of a reduction unless the
order is defined with the lanes in mind. The math already gives the same
bits at every SIMD level, because its kernels evaluate lane by lane
(element-wise), not across lanes.

**F5. Reductions across lanes:**
1. **(Recommended)** Fix the shape in the contract: W = 8 partial
   accumulators (element i goes to accumulator i mod 8), combined by a fixed
   pairwise tree ((0+1)+(2+3))+((4+5)+(6+7)), then the tail in index order.
   Every SIMD level, and the scalar path, computes exactly that. AVX2 holds
   8 floats or 2 x 4 doubles; SSE2 and NEON hold 4 floats or 2 doubles, and
   run 2 or 4 registers to make 8. The bits are the same everywhere, at
   close to full vector speed.
2. Strictly sequential order. This is reproducible but loses the vector
   speed of the reduction.
3. Exact or compensated accumulators for every reduction. Exact is order-
   free but costs several times the plain sum.

**Thread pool.** Parallel reductions partition by a fixed chunk size (for
example 4096 elements), never by thread count. Each chunk reduces in the
F5 order, and chunk results combine in chunk-index order (or an exact
accumulator takes them). The thread count then changes the speed, never
the bits. The pool (`include/stxlib/thread_pool.hpp`) has no reductions
today; the rule is for the first that arrives.

**How it is checked:**
- **Build-flag check:**
  - a CMake test that reads every STXlib target's compile options and fails
    without `-ffp-contract=off` or with any fast-math flag;
  - a private header included by every source with floating point, which
    stops the build on `FLT_EVAL_METHOD != 0` or `__FAST_MATH__`.
  - `-ffp-contract` has no macro, so the CMake check is the only guard for
    contraction.
- **Cross-host bit identity in CI.** This generalises the math tests'
  frozen output hashes. Each module with promised floating-point results
  hashes its outputs over fixed inputs. CI runs it on macOS arm64, Linux
  x86-64 (GCC and Clang), Windows MinGW x86-64, every SIMD level, and the
  Dekker build, against one frozen value per module. A mismatch on any
  host fails.

## 4. What complies, and the gaps, by file

Read at sb1's heads `abcf91e` (3c7) and `b76e7c7` (3c8).

**Complies:**

| File | How |
|---|---|
| `CMakeLists.txt` (`stxlib_math_options`, line 369) | `-ffp-contract=off -fno-fast-math -fno-math-errno` on `stxlib_algorithms` (which covers math, random, numeric text and the stx_btree code), on the avx2_fma objects, on the math tests and on the generators |
| `src/algorithms/math/` | owned kernels for every promised function; identical bits at the v128 and avx2_fma levels and native; no environment change |
| `src/algorithms/math/kernel_support.hpp` | `two_product` is the FMA or Dekker form, with identical bits (checked by the Dekker build); `two_sum` and `fast_two_sum` as in section 2 |
| `src/algorithms/math/` (double-double) | the kernels carry double-double intermediates through these primitives. `multiply_add` is fused or unfused only on paths whose result is certified identical, which rule 1 allows by name |
| `src/algorithms/math/flush.cpp` (3c8) | the subnormal rule on every public math function, in software |
| `include/stxlib/row_height_index.hpp`, `src/algorithms/stx_btree/` | no floating point: heights are `i64` units, 26.6 fixed point (1/64 logical pixel), so every sum is exact integer arithmetic |
| `include/stxlib/random.hpp` (`uniform_unit`, `uniform_unit_float`) | inline in a public header, but each is a single multiplication of exact values by a power of two, which is exact in any mode (rule 7) |
| `src/algorithms/random.cpp` (`scale_into`) | out of line and compiled with the flags; evaluation as written |

**Gaps:**

| File | Gap | Proposed fix |
|---|---|---|
| `CMakeLists.txt` | `stxlib_boundary`, `stxlib_state` and the non-math test targets do not get the floating-point flags. No floating point is there today, so the gap is latent | one `stxlib_fp_options` on every STXlib target, tests included, and the CMake flag check of section 3 |
| (none yet) | no `FLT_EVAL_METHOD` or `__FAST_MATH__` guard anywhere | the private guard header of section 3 |
| `src/algorithms/numeric_text.cpp` | `std::from_chars` returns subnormals; `format_real` accepts them (rule 4) | batch 3c9, if the coordinator chooses it (3c8 hand-in, decision 1) |
| `src/algorithms/numeric_text.cpp` | `std::to_chars`, `std::from_chars` and `std::ilogb` come from the host library | allowed under rule 2 if F2 option 1 is chosen. Their results are exactly specified ([charconv]; `ilogb` is exact). Covered by the cross-host hash |
| `src/algorithms/random.cpp` (`scale_into`) | can return a subnormal for subnormal bounds (rule 4) | batch 3c9, with numeric text |
| `src/algorithms/math/kernel_support.hpp` | the primitives are double only and private to the math | move them to the F4 home and add float forms |
| (none yet) | no TwoProduct split check, no expansion arithmetic, no compensated sum, no predicates | section 2, as a batch after F3 and F4 are chosen |
| `include/stxlib/thread_pool.hpp` | no reduction rule stated | section 3's thread-pool rule, written into the pool's contract when the first reduction arrives |
| CI (`.github/workflows`, integrator's) | the frozen hashes run per host, but no job compares hosts for modules other than math | the cross-host job of section 3 |

## Citations

- IEEE 754-2019, Standard for Floating-Point Arithmetic (round-to-nearest-
  even default; fusedMultiplyAdd; subnormal numbers).
- ISO/IEC 9899:2018 (C17) 5.2.4.2.2 (`FLT_EVAL_METHOD`) and 6.5p8
  (contraction); C++20 [expr.pre] (excess precision) and [charconv]
  (`to_chars` and `from_chars`).
- GCC and Clang manuals: `-ffp-contract`, `-ffast-math` and its
  components, `-fexcess-precision`.
- D. E. Knuth, The Art of Computer Programming, vol. 2, 3rd ed., 1997,
  section 4.2.2.
- T. J. Dekker, "A floating-point technique for extending the available
  precision", Numerische Mathematik 18 (1971) 224-242.
- W. Kahan, "Further remarks on reducing truncation errors", CACM 8(1)
  (1965) 40.
- A. Neumaier, "Rundungsfehleranalyse einiger Verfahren zur Summation
  endlicher Summen", ZAMM 54 (1974) 39-51.
- J. R. Shewchuk, "Adaptive Precision Floating-Point Arithmetic and Fast
  Robust Geometric Predicates", Discrete & Computational Geometry 18 (1997)
  305-363; `predicates.c` (public domain).
- T. Ogita, S. M. Rump, S. Oishi, "Accurate sum and dot product", SIAM J.
  Sci. Comput. 26(6) (2005) 1955-1988.
- N. J. Higham, Accuracy and Stability of Numerical Algorithms, 2nd ed.,
  SIAM 2002, chapter 4.
- J.-M. Muller et al., Handbook of Floating-Point Arithmetic, 2nd ed.,
  Birkhauser 2018, chapter 4 (error-free transformations and their
  underflow conditions).
- S. Boldo, G. Melquiond, "Flocq: A Unified Library for Proving
  Floating-point Algorithms in Coq", ARITH 2011; S. Boldo, "Pitfalls of a
  full floating-point proof: example on the formal proof of the
  Veltkamp/Dekker algorithms", IJCAR 2006.
- S. Boldo, S. Graillat, J.-M. Muller, "On the robustness of the 2Sum and
  Fast2Sum algorithms", ACM TOMS 44(1) (2017).
- STXlib: `notes/decisions/2026-11-13-locals-float-mutability.md`;
  `notes/planning/VERIFICATION_PROGRAMME.md` (ESBMC); batch 3c5 and 3c8
  entries in PROVENANCE.md and proofs/REPORT.md.
