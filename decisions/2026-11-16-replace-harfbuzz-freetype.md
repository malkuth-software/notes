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
