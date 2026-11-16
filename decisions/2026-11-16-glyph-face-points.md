# The glyph face: GUI.Forms' answers and the owner's two choices (2026-11-16)

From the stx_gtraster face note (`stx_gtraster/dev/coordination/stx_gtraster-face-for-gui-forms.md`).

## Owner

1. **Synthesized bold:** a `RunStyle` member with STXlib's own integer rule,
   byte-identical on every host (recommended). Not FreeType's numbers; not
   dropped. Pocket Library's small capitals move once, in the hash move at the
   rasterizer swap.
4. **Limits in bytes** (recommended): GUI.Forms' text budgets move from points
   to bytes. The face reports `bytes_held`, and the peak since the last reset
   if that is cheap.

## GUI.Forms' coordinator (answers)

2. Monochrome stays as `Fit::monochrome` (public API, used by a product).
3. A shared read-only store between windows: wanted later, not now. `Face`'s
   interface must be able to sit over a shared immutable store; mutable state
   stays per executor.
5. Warming: nothing more for STXlib. GUI.Forms warms nothing by default and
   passes a list if its first-frame measurement shows a need.
8. Addition: the shaper replacement, when it comes, on the same determinism
   terms. Not urgent.
