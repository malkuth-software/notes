# Replace HarfBuzz and FreeType entirely (2026-11-16)

## The owner's words

"ok. lets integrate the text rasterizer. lets coordinate with the gui.forms
head on this, dogfood it, and use it to replace harfbuzz entirely and then
lets entirely deprecate harfbuzz/freetype. that means the last bit of code we
cant control inside our perimeter is now replaced. i have given the
directions to the implementing model. prepare to shift to remove
harbuzz/freetype entirely. then the last code has transitioned to being c++"

## What it settles

- Supersedes "maybe after 1.0" and the font-digester direction for the product
  (`2026-11-15-c-code-ports.md`, `2026-11-15-font-digester-and-spec-text.md`):
  HarfBuzz and FreeType are replaced by STXlib's own text stack (the stx_gtraster
  seat's face, rasterizer, and the shaping that replaces HarfBuzz), then removed
  from GUI.Forms and the stx package.
- Order: fold the face into a STXlib pin; GUI.Forms adopts it at its four
  per-glyph FreeType loops (the one pixel-hash move, at the rasterizer swap);
  dogfood; STXlib's shaping replaces HarfBuzz; then HarfBuzz and FreeType are
  deleted from the build, the notices and the pinned sources.
- With MD4C and SheenBidi already being replaced, no third-party C code remains
  inside the perimeter afterwards.

## GUI.Forms' plan (its coordinator, same day)

- Step 2 (Face adoption): GUI.Forms' coder A (text), Pocket Library's
  conformance seat; first item of the checkpoint after #483 (cp32), from the
  layout-13 STXlib pin; every text pixel hash moves in that one checkpoint.
- Step 3 (shaper): parity with HarfBuzz on the bundled faces (glyph ids,
  clusters, unhinted advances) over a corpus GUI.Forms provides; impossible
  cases are batched into one deliberate second move.
- Step 4 (removal): after the shaper is dogfooded across GUI.Forms' suite, and
  after an inventory of every FreeType/HarfBuzz use (font pack validation,
  app-font loading and quarantine, hb-ft metrics, coverage and ink extents,
  the C drawing API, stx_skia's font manager, notices). stx_text::freetype and
  stx_text::harfbuzz are removed then; stx_text::sheenbidi and linebreak stay
  until STXlib's replacements land, under their own decision.

## Arabic and Indic faces (owner, same day)

GUI.Forms bundles Noto Sans Arabic, Bengali, Devanagari and Gurmukhi; STXlib's
shaper has no Arabic or Indic shaping (owner: "pretty keen on not supporting
them"). Options: drop the faces (recommended); keep them unshaped; keep them on
HarfBuzz until STXlib shapes them. **Answer: keep, unshaped.** The faces stay;
characters are drawn without joining or reordering. They are outside the
shaper's HarfBuzz parity corpus (an expected difference, not a defect), and
HarfBuzz is still removed entirely.

Also for GUI.Forms' inventory: HarfBuzz's glyph ink extents are the glyph's own
box; STXlib's `Face::fitted` gives the outline points' box (control points
included). If GUI.Forms needs HarfBuzz's exact numbers (GlyphInkCache), the
seat adds the exact box.

Line breaking (UAX #14, replacing libunibreak) goes to the stx_gtraster seat
after SheenBidi, written from the specification with libunibreak as oracle.

## Shaper and ink box (same day)

- Exact ink box built (Typeface::ink_box = hb-ft's glyph extents), equal to
  FreeType 2.14.2 on all 530,028 boxes of the 37 bundled fonts at nine sizes.
- Owner to the stx_gtraster seat: "we wont be using rustybuzz or harfbuzz, we
  will port their shaper. yes you may download". The seat downloaded harfrust
  0.16.0 (396,373 B, crates.io, MIT) to its research folder as the shaper's
  reference; the shaper is its next piece.
- The owner asked the seat whether Arabic and Indic could be shaped by a preset
  rule base instead of the font's tables; "keep, unshaped" may be revisited.
- Final (owner to the seat): "leave them. i have decreed. i do not care about
  arabic/vedic shaping." Keep, unshaped stands; the shaper is harfrust's
  generic lookup interpreter and default shaper only.
