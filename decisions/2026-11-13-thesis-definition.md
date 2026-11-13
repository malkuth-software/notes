# Owner decision, 2026-11-13: what "easier to verify" means

Given in chat to the STXlib coordinator on 2026-11-13, after the
coordinator explained B1-4 (musl 1.2.5's iconv defect as a known-defect
control) as checking that the tools "catch a real bug". The quoted text is
the owner's words; the list under it is how the plan applies them, open to
the owner's correction.

> "easier to verify" is not a premise about the ability to catch errors. it
> is a premise about the control flow being well matched to verifier tools
> which must be able to understand the logic. it is a question of the
> distance of our style to formally verifiable dialects.

Applied:
- **The house-style thesis** (FORWARD_PROGRAMME section 10;
  VERIFICATION_PROGRAMME; B1 section 5) is restated: house-style code sits
  closer to formally verifiable dialects than conventional code, so verifier
  tools can model its control flow and logic as written. B1 measures that
  distance. It does not measure how well tools catch defects.
- **The primary measures** become the distance itself: constructs outside
  named formally verifiable dialects (seat sb3 proposes the reference
  dialects with citations, for example the C subsets that seL4's and VST's
  verification accept, and the subsets the evaluated tools' front ends
  accept), constructs a tool rejects or models only approximately, and the
  annotations a proof needs beyond the stated contract. The proved fraction
  with zero annotations stays as the tool-side expression of the same
  distance.
- **Conventional code is the baseline, not a bug source.** libc++ remains
  the same-language baseline.
- **B1-4 is dropped:** a known-defect control measures defect detection,
  which the thesis is not about. Planted mutants and vacuity probes stay, as
  the check that a proof is not vacuous, not as a thesis measure.
- **The C baseline** (musl, FreeBSD libc, or none) is put to the owner
  again with this definition.

## No baseline (later the same day)

Asked which conventional code to measure against:

> there's no baseline. the question is the distance remaining.

Applied:
- B1 has no control or baseline code: no libc++, no FreeBSD libc, no musl.
  It measures, for STXlib's own code (stx_auxlib's until STXlib's exists),
  the distance remaining to the reference verifiable dialects: per function,
  the constructs outside them, the constructs each tool rejects or
  approximates, and the annotations a proof still needs; and what would
  close each gap.
- The B1 gate becomes "the distance remaining is recorded per function",
  replacing the thesis-supported/not-supported comparison.

Confirmed, after the coordinator explained that "baseline" meant comparing
against outside code (libc++ and musl):

> no outside comparisons needed.

## B1-5: the reference dialects (later the same day)

Asked which verifiable dialect B1 measures the distance against (sb3's
options in `planning/stages/B1.md` section 5.2):

> Clight + StrictC

Applied: B1-5 option 1. The Clight discipline (CompCert's C subset, with a
mechanised semantics) is the primary source-side dialect, applied to C++
constructs by analogy. StrictC's further exclusions (the seL4 C subset) form
a second column. The subsets that ESBMC, CBMC and cpp-verify accept are the
tool-side dialects. Floating-point code (row 21) is outside StrictC by
design, which the record states and does not count against the code.

## B1-6: GenMC rows 22-23 (later the same day)

GenMC cannot check rows 22 and 23 on macOS (its own C library and old
`<atomic>` clash with libc++ 22 and the macOS SDK). Asked where to run them:

> for genmc: can add a vm. yes.

Applied: an Ubuntu 24.04 arm64 VM on the M4, run in the installed QEMU with
HVF, its disk on `/Volumes/Storage`. The image download is approved:
`noble-server-cloudimg-arm64.img` from cloud-images.ubuntu.com
(616,522,752 bytes), checked against the release's SHA256SUMS. The packages
GenMC needs inside the VM (an LLVM 19-22 toolchain, libffi, CMake) are
listed with their total size and put to the owner before they are installed.

Inside the VM, asked whether to install GenMC's build packages (67 new
packages plus 1 upgrade from Ubuntu 24.04's archive, 253 MB to download,
1,467 MB on disk; LLVM 20, the newest Ubuntu 24.04 offers within GenMC's
19-22 range):

> Install them

Applied: installed in the Ubuntu GenMC VM only. GenMC v0.20.0 is built there
from the source already verified on the M4. Rows 22 and 23 run there under
LLVM 20, recorded as that row's toolchain.

## Stop the permutation grid (later the same day)

After phase B's 470 of 536 runs (most wall time in 25 ESBMC time-outs of
900 s each, on stx_auxlib code STXlib has replaced), the owner asked whether
this was "an exhausting permutational solver, for code that isnt optimal",
and on the coordinator's proposal answered:

> Stop and switch

Applied:
- Phase B stops: rows 20, 21 and 24 are not run. The 470 runs are recorded
  in the tool evaluation as they stand.
- Distance is measured by the census (static, seconds), on STXlib's own
  code, at every fold.
- Proofs are targeted: one primary tool per property class (ESBMC for C++
  control flow, GenMC for concurrency, exhaustive enumeration wherever the
  domain fits), short time limits, a second solver only on failure, the
  bounded-effect rule for arithmetic; on STXlib modules written to be
  provable (float_exact, the reduction order, the path conversion, the row
  index facade) first.
