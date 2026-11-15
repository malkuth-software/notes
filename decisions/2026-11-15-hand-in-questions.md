# Owner questions from the 2026-11-15 hand-ins

Asked by dialog, one question each, recommendation first. Answers as given.

## M2b, the owned vocabulary (sb1; plan `M2b-owned-vocabulary-migration.md`)

- **Q1, failure at GUI.Forms' surface before A3:** return Status/Result from
  every surface operation that allocates, from stage V3 on (recommended).
- **Q2, scope:** the named families plus `std::optional`, `std::string_view`
  and `std::span` (recommended).
- **Q4, std::function, unordered_map, chrono:** stay until 1.1 (recommended).
- **R5, the public frozen ordered map:** a compiled facade, `FrozenMap`, on
  the RowHeightIndex precedent (recommended).
- Q3 (the programs during the stages) is GUI.Forms' fold process; put to its
  coordinator with the plan.
- Q3, answered by the GUI.Forms coordinator (2026-11-15): option 1 with one
  change. Each stage keeps the old std:: overloads as deprecated inline
  wrappers for one stage, for GUI.Forms' own tests, examples and tools. The
  products do not move per stage: they migrate once, onto the finished
  vocabulary after V6, at their conformance rebase. After V6 no wrappers
  remain. GUI.Forms also adopts R4's `tools/check_std_rules.py` beside its
  house-style checks (`--host-path` for `src/host/*`), folded with the
  migration stages.

## Region math kernels (sm1)

- **Adoption:** "Adopt all": pow(double), the float logs, float hypot and the
  region float pow, where the M4 run list confirms the cost.
- **Float pow:** adopt the region float pow and open a proof item, a
  worst-case search over float pairs for near-midpoints (recommended).
- **sin, cos and tan region work:** "the point isnt better accuracy. the point
  is better speed, current accuracy."
  Coordinator's reading, for the plan: the region work goes ahead after R1;
  its aim is speed at today's accuracy bounds (with bit identity), not
  tighter bounds. The roadmap's landing test for region kernels becomes:
  faster than today, at today's accuracy or better.

## Audit A follow-ups (sb3)

- **S3, shadow records in release:** release keeps 1 shadow record, frames
  only, no native trace array; development keeps 4 with traces
  (recommended). Release and development modules do not mix (the layout
  check refuses it).
- **The shim's C profile:** keep `p->member` in the kernel shim, per style(9)
  and the existing stxshim.c (recommended). House style for C++ unchanged.

## Appliance web (sc2)

- **Q5, per-target uids on FAT32 `/user`:** one owner (the supervisor), no
  per-target uids, no extra partition, for 1.0 (recommended).
- Q2-Q4 (stop by request counts as healthy; the first password by a host
  provisioning file with the console setup code as fallback; the web service
  exits and is restarted with the supervisor) were built as recommended and
  taken by the coordinator as technical choices within the C2 design.

## Coordinator calls (technical, within recorded decisions)

sc1's six (`queue/claude__interfaces-platform-rest.md`): 1a system font bytes
are GUI.Forms host work; 2a `ForeignFamily::mach` (D14 keeps the foreign code
for diagnosis); 3a signal wake deferred past 1.0; 4a no std::chrono adapter in
include/stxlib; 5a audit C corrected (notes be1bd15); 6a R4 offered to the
GUI.Forms coordinator as a proposal.

## Correction: STXDATA (asked again, 2026-11-15)

The /user question above was asked without the fact that sb2's M4 body
already has a UFS2 data partition, STXDATA at /data (the signed program
store with A/B slots per program, and a folder per target, each target its
own uid; the package check verifies owner, mode and SHA-256 before each
start). Asked again with that fact: **keep STXDATA with per-target uids**
(recommended). The earlier answer governs `/user` only: FAT32, one owner
(the supervisor).

## Float pow (owner, same day, after the explanation of regions)

"dont worry about pow. if it doesnt apply to pow, then we use the approach
that is more conservative instead of switching kernels- whatever bounds
effort and precision efficiently."

Coordinator's reading for the plan: float pow does not use region switching
for correctness. It uses the conservative path, round, test, decide (sm1's
R2 note section 2.1): the fast kernel, a test against the proved error, and
an accurate stage only when the result is too near a midpoint. The accurate
stage has a fixed, stated precision and a bounded cost (no open-ended
precision loop), set from a cited worst-case bound where one exists (for
example published binary32 pow hard-case results), otherwise sized by the
bounded-effect rule with the claim in math.hpp naming exactly what is
proved. The region-kernel speed work continues elsewhere.
