# CV: one canonical CONV for every program and library

Written by the GUI.Forms coordinator, 2026-11-21, for the STXlib
coordinator and the dedicated stx_conv worker the owner asked for. Status:
the owner's direction and the materials; the design is the worker's to
discuss with the owner.

## 1. The owner's direction (2026-11-21)

- Over the weekend Astra (Codex) reformulated CONV several times. The latest
  formulation is a reasonably efficient solution to resizing, although it
  changes pixels in a few places.
- **A dedicated stx_conv worker under the STXlib coordinator** discusses it
  with the owner.
- The aims:
  - **one canonical representation** of CONV for every use by every program
    and library;
  - **eradicate the old, inefficient surfaces**;
  - **one standard API for 1D and 2D**, with NEON, SSE and scalar versions, as
    STXlib's other SIMD work has;
  - **one unified call family for the tasks**: mesh warping, resizing,
    skewing, perspective warping, rotation;
  - the unified methods give a **two-pass formulation anyone can use**: a
    pixel preview first and live, then the full integration as the result.
    The conv teapot attempts this too; Astra's latest formulation should make
    the good result much more timely and efficient, if it integrates properly
    and the mathematics checks out.
- **Review the mathematics in the context of the paper**, to see whether the
  CONV paper needs an addendum or a revision.
- **Recover the "lost artifact"**: the WebAssembly form used on
  paymenottowork.com's CONV instrument page
  (`/instruments/compact-ordered-nodal-variation/`). Its timing and memory use
  may tell which generation of the code it is.
- Getting really good memory use and performance is a tremendous piece of
  work.

## 2. The materials

**Astra's latest work (2026-11-20).** `~/Documents/Codex/2026-11-20/go-x20/outputs/`
(the Codex thread "Assess PlanPaint convolution resizing"):
- `conv-field-and-memory.md`: the shared field (horizontal line, then the
  vertical line admitted at that horizontal phase, per premultiplied
  channel; open line, the paper's endpoint closure, no bubble; physical
  projection of alpha and colour), the area contract for resampling and
  meshes, the "rapid axis resize" with its own reference output (it differs
  from the historical resize because admitting an averaged line differs from
  averaging admissions: these are the changed pixels), a fused streaming
  kernel whose only whole rasters are source and destination (about 90 KB of
  hand-off storage per worker), an allocation table for every Plan Paint path,
  the surface API's history, and what tiling could buy the historical joint
  atlas;
- `conv-cpu/` (a CPU implementation: field, lanes, lines, mesh, rotate, with
  tests and a reference), `conv-edge-stream/`, `conv-current-study/` (lifts,
  jets, ridge, cross-checks), `shared_operator.cpp`, and
  `bounded-resize.patch` against Plan Paint `e3b2a09`;
- measurements on the M4 (`conv-revision-measurements.txt`,
  `m4-resize-measurements.txt`): at 2000 x 2000, mesh about 115 ms with a
  68 MB process peak, rotate and view about 102 ms with 67 MB, a 2500 x 1600 to
  2000 x 2000 resize about 79 ms with 63 MB; against the historical adapter's
  peaks of 220 to 540 MB.

**The paper.** *Compact Ordered Nodal Variation*, papers repository
`conv_paper_composed.tex` (Astra audited it at `a291b3c`); Astra notes that its
sections on conditioned two-dimensional factor banks, joint control
admission and compilation of geometry describe different constructions, and
that equating them would change the operator. The warp addendum is
`convstar_warp_addendum` in BFFT's `output/pdf/`.

**The current code.** STX's `stx_conv` (`include/stx_conv/conv.hpp`,
`stream.hpp`, `surface.hpp`, `src/detail/surface_kernel.hpp`), consumed by
GUI.Forms (`src/core/interpolation/`, the Skia map scale, 3D plots),
`stx_raster3d`, and Plan Paint (`src/conv.cpp`, `src/warp.cpp`); the conv
teapot (`malkuth-software/conv-teapot`). The known gaps (GUI.Forms week plan
3.4): Plan Paint's historical resize holds whole double-precision images
(about 60 times the picture's size) and works one axis at a time; GUI.Forms'
interpolation builds a profile and workspace per line.

**The lost artifact: found locally.** The site's source is in the owner's
`~/paymenottowork` checkout (remote `falseywinchnet/paymenottowork`):
- `web/exhibits/compact-ordered-nodal-variation/` and its built copy
  `public/instruments/compact-ordered-nodal-variation/`: `conv-kernel.wasm`
  (15 KB, 2026-10-04), `warp-kernel.wasm` (73 KB) and `view-kernel.wasm` (6 KB)
  (both 2026-10-16), their JavaScript workers, `paper.pdf` and
  `convstar-warp-addendum.pdf`;
- `provenance.json`: "BFFT direct joint CONV warp", reference commit
  `6e64386` in BFFT (present in `~/bfft`), the files it was built from
  (`experiments/conv_warp/joint_reference.py`, `warped_pixels.py`,
  `conv_distilled_core.py`, `output/pdf/conv_warp_appendix.tex`) with their
  SHA-256s, the WASI SDK 33.0 build flags and source and binary hashes, the
  quadrature it uses (geometry-selected positive triangle rules, degrees 10 to
  16) and the comparison filter (EWA, Jinc-windowed Jinc).
So the artifact's generation can be read from its provenance and confirmed
by rebuilding from BFFT `6e64386` and comparing hashes; the timing and memory
fingerprint is a cross-check. The deployed copy on the live site can be
compared with these by hash (fetching it needs the owner's go-ahead).
Note: this is the historical **joint atlas** operator, which Astra's notes
treat as a different construction from the November line-admission field.

## 3. What the worker works out with the owner

1. **The canonical representation:** which construction is canon (the
   November line-admission field, the joint atlas, or a reconciled form),
   stated against the paper, with the paper's addendum or revision if the
   operator differs from what it states.
2. **The API:** one family for 1D and 2D fields and for the tasks (resize,
   rotate, skew, perspective, mesh), each a map plus the shared field and an
   area contract; preview (point sampling) and full (area integration) as two
   passes of one call; scalar, SSE and NEON tiers under STXlib's dispatch,
   bit-identical where the tiers must agree.
3. **Memory and performance:** streaming with source and destination as the
   only whole rasters; measured on fixed workloads against the current
   paths before any claim (the perf-lab rule).
4. **The changed pixels:** where Astra's rapid resize differs from the
   historical output, why, and which becomes the reference; golden updates
   only with explained moves.
5. **Eradication:** the old surfaces and adapters each consumer drops
   (Plan Paint's historical resize and dense surfaces, GUI.Forms'
   per-line workspaces, duplicate kernels), and the order of the moves
   across STX, GUI.Forms and Plan Paint.
6. **House style:** Astra's code is mathematics, not house style; it is the
   reference the native implementation is measured against (owner,
   2026-11-19, for all Codex imports).
