# The C code ports: MD4C and SheenBidi now; HarfBuzz and FreeType after 1.0 (2026-11-15)

## The owner's words

"on the ports:, its the only c code anywhere in our project. the only thing
we dont own at this point is harfbuzz / freetype, which we locked down for
our use. there have proven to be quite a few vulnerabilities in it, but its up
to 200k lines of code, and all of gui.forms is about a million. the profit to
cost ratio is not great. maybe after 1.0."

## What it settles

- MD4C and SheenBidi, the last C code in the project, are converted in house
  to house-style C++ in STXlib (seat stx_text, ordered in its own thread),
  followed by CSS and XML parsing for GUI.Forms.
- HarfBuzz and FreeType stay vendored and locked down for GUI.Forms' use.
  Their conversion (about 200k lines against GUI.Forms' million) is not worth
  it before 1.0; it is a candidate after 1.0. Known vulnerabilities there are
  handled by the lock-down and by updates, not by a rewrite.

## Replace, not replicate (owner, same day, in the stx_text thread)

"you're replacing md4c, not replicating it ... same thing for bidi." The
conversions follow the specifications (CommonMark 0.31.2; UAX #9 for bidi),
not the old libraries' behaviour. The seven MD4C differences found by
comparison are settled in favour of CommonMark.
