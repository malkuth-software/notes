# Roll forward into GUI.Forms #483 (2026-11-16)

The owner: "483 hasnt landed, because we keep having to fix the CI. what lands
lands, but thats only for things that actually manage to *land*. therefore
we've rolled forward- *everything* being worked on will be officially folded
into 483 if 483 does not successfully land by the time the work is done."

For STXlib: every STXlib commit that turns green while #483 is still open goes
to GUI.Forms as #483's pin move, not to a later checkpoint. That covers the
quick round now building (cmap6, ink box, appliance, surface check), then sb3's
glyph audit fixes with the malformed-font fuzz, and the Fable worker's
stx_textlayout (bidi, line breaking, script runs), whichever finishes first.
