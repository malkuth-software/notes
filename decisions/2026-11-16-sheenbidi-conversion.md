# SheenBidi conversion (2026-11-16)

Owner: a worker in Opus, using our performance study knowledge and our house
styles, does a SheenBidi conversion in house style; "that's our last thing we
need to do." Assigned to sb1 (claude/stx-bidi from
23a0025): UAX #9 in house style, the specification wins over SheenBidi's
behaviour (SheenBidi is the oracle), fast forms by house style section 8 and
the private performance study from the first version.

Downloads approved (owner): Unicode 18.0.0 BidiBrackets.txt (~9 KB) and
BidiMirroring.txt (~40 KB) into third_party/unicode-18.0.0; BidiTest.txt
(~7.8 MB) and BidiCharacterTest.txt (~6.5 MB) kept off the repository, read by
the test from a path. From https://www.unicode.org/Public/18.0.0/ucd/.

Also approved (owner, same day): DerivedBidiClass.txt (~130 KB) from
https://www.unicode.org/Public/18.0.0/ucd/extracted/, into
third_party/unicode-18.0.0, for unassigned code points' default classes.

## libunibreak too (owner, same day)

"yes, and you/sb1 can download those." libunibreak 8.0 (UAX #14 line breaking,
GUI.Forms' stx_text::linebreak) is replaced by sc1 (a separate worker, owner), in parallel with bidi, on the same
terms (spec first, libunibreak as oracle, fast forms). Downloads approved:
Unicode 18.0.0 LineBreak.txt and EastAsianWidth.txt (in tree),
auxiliary/LineBreakTest.txt (off repo), and emoji/emoji-data.txt if UAX #14
needs it. With these two, no third-party right-to-left or line-breaking code
remains.

Owner: "you can have another worker for that. using house style, using
performance guideline, using fable's approach to proving it is locked down"
-> sc1, claude/stx-linebreak from 23a0025; proof by the representation-as-graph
method (exit tables, object checks, per-node facts, exhaustive small domains).

## One library: stx_textlayout (owner, same day)

Bidi and line breaking are used together on the same text, so they become one
STXlib module, "stx_textlayout" (owner's name): one shared property table (one
lookup per code point, bidi and line-break properties packed), one analysis
pass per paragraph returning embedding levels and break opportunities, and a
separate per-line reordering entry (UAX #9 L1-L2) after layout chooses the
breaks. Each rule engine passes its own conformance suite. Assigned to the
one-shot Fable worker, which also took over sb1's bidi first version.

sb1's bidi (claude/stx-bidi 179de09): BidiTest 770,241/770,241,
BidiCharacterTest 91,707/91,707, 0 differences from SheenBidi on
BidiCharacterTest, 2.1x to 7.9x faster than SheenBidi; folded into
stx_textlayout by the Fable worker.

Script itemisation (owner, same day): stx_textlayout also replaces SheenBidi's
SBScriptLocator (UAX #24 script runs), so SheenBidi goes entirely. Downloads
approved: Unicode 18.0.0 Scripts.txt and ScriptExtensions.txt, in tree.
