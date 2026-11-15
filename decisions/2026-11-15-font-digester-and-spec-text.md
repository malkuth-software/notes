# Font digester direction; CommonMark spec text in the repository (2026-11-15)

## CommonMark spec text

Asked whether third_party/commonmark-0.31.2/spec.txt (CC-BY-SA 4.0, test
data for stxlib::markdown) lives in the public repository. **Answer: in the
repo, attributed** (recommended): licence and attribution in PROVENANCE and
the notices; STXlib's own code keeps its licence; the test runs in CI.

## Fonts: a digester instead of sandboxing

The owner, after the question of whether a HarfBuzz/FreeType crash is
contained (it is not; they run in process): "basically, harfbuzz digests
fonts on demand or in advance at boot, and then we use a custom rasterizer
and a custom intermediate representation of sorts that's reliable, and we
rasterize the text ourselves. thus we dont have to worry about all the
possible crap that the fonts contain- and we also dont have to worry about
IPC costs on the fly. i'll have the other worker right now working on those c
libraries implement it later."

- HarfBuzz and FreeType become a digester that turns a font into a reliable
  intermediate representation, ahead of time (bundled fonts) or on demand
  (any other font); GUI.Forms reads only that representation and STXlib's
  own rasterizer draws it.
- No conversion of HarfBuzz or FreeType (owner: "no conversion").
- The design is being worked out and audited by the owner with a forked
  coordinator session; the stx_text seat implements it later, after its
  MD4C, SheenBidi, CSS and XML work.

## Glyph rasterizer first (owner, same day, in the stx_text thread)

The seat moves to the glyph rasterizer (stx_gtraster, design revision 3:
no Arabic or Indic, so no HarfBuzz or FreeType in the product; Hebrew kept)
ahead of SheenBidi, CSS and XML.
- Pixel identity: the text hashes "may move once, but we should carefully
  examine when they do".
- The one move happens "At the rasterizer swap": GUI.Forms keeps FreeType for
  outlines and hinting at first and hands the hinted outline to STXlib's
  rasterizer; every later stage (parser, hinter, shaper) is gated on hashes
  unchanged.
