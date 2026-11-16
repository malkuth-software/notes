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

## Owner's further rulings (same day, to the stx_gtraster seat)

"that font_set should be one universal api and not app specific. lets clean
out the pocket library. its capabilities we must have. build synthetic bold.
the store should be program, not window."
- **The store is per program** (overrides point 3 above): one `Typeface` per
  font face for the whole program (shared, read behind a lock); one `Face`
  per thread or executor, opened over a typeface.
- Synthesized bold built as `DrawStyle::thicken` (`RunStyle` renamed
  `DrawStyle`), STXlib's own integer rule; limits in bytes (`bytes_held`,
  `bytes_peak`, `reset_peak`). Branch claude/stx-gtraster 9dd9586.
- Pocket Library's FontSet becomes one universal STXlib API: STXlib has every
  capability but shaping. The clean-out of Pocket Library itself is in
  Playsuite's repositories (GUI.Forms' side); it keeps HarfBuzz for shape()
  until STXlib's shaper lands.
