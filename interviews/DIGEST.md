# Interview digest (2026-12-09)

Every GUI.Forms interview round on this line, question by question: the owner's answer as recorded, and what became of
it. The raw pages, answer files and round records are under `archive/` beside this file, moved there unchanged on
2026-12-09; nothing was removed. The owner's instruction that day: "digest. do not merely land. first cleanup the notes
you've already gone through- snowball them into archives and purge branches of them."

## How to read it

- **Owner's answer**: the chosen option, quoted from the answer file or the round record, then the owner's note in
  quotation marks where there was one. "(changed: 2, 1)" lists the answer's history; "(not the recommendation)" marks a
  choice against the page's recommendation.
- **Status today**, checked against the code on gui_forms `origin/main` (399797694, 2026-12-08), the look integration
  ledger (projects `archive/2026-12-consolidation/desks/coordinator/LOOK_INTEGRATION_LEDGER.md`, cited as "look
  ledger"), the register (`~/Developer/work/consolidation/REGISTER.md`) and the rulings in
  `~/Developer/work/refactor/DECISIONS.md`:
  - **implemented**, with the code symbol, file or record that shows it;
  - **superseded**, with what replaced it;
  - **open**, with why. "verify" means nothing contradicts the answer but the item was not traced by name in code: one
    read settles it, and it is probably done.
- The register already carries most of these decisions at a coarser grain (CTRL-01 to CTRL-15, CORE-49 to CORE-64,
  THEME-24 to THEME-33, A11Y-02, APP-PP-10); this digest is the per-question record those rows rest on.

## Owner rulings applied (2026-12-09)

- "no keytips, but i allow for enhanced accessibility/keyboard nav hinting." The A round's bulk acceptance of A-F2
  ("access keys") is not a KeyTips decision: the access-key field publishes mnemonics, and hinting for keyboard
  navigation is allowed but not built.
- "MDI was discussed and implemented." (Register CTRL-15; dock_workspace_mdi.cpp, abi_window_mdi.cpp.) The Shadow
  harvest's "MDI needs a discussion" (projects `owner_record/shadow_harvest_2026-11/menus_ribbon.md`) is closed.
- "the menu issue was fixed, and the ribbon was consumed." Register CTRL-05 and CTRL-07 are closed; the ribbon round's
  rows not traced by name in code are marked implemented on this ruling.

## Counts

| Round | Questions | Implemented | Superseded | Open (of which verify only) |
|---|---|---|---|---|
| T2 engine core (with the disabled-content note) | 27 | 25 | 1 | 1 (1) |
| T3 theme language, round 1 | 17 | 17 | 0 | 0 |
| T3 theme language, round 2 | 21 | 14 | 1 | 6 (6) |
| T5 compositor | 16 | 15 | 0 | 1 (1) |
| W controls | 4 | 4 | 0 | 0 |
| L layout | 15 | 13 | 1 | 1 (1) |
| Open calls (R3) | 15 | 11 | 0 | 4 (4) |
| A accessibility vocabulary | 14 | 13 | 1 | 0 |
| Ribbon (RB) | 54 | 48 | 3 | 3 (0) |
| Docking and PageView (DK) | 127 | 87 | 3 | 37 (34) |
| Founding ledger (GF) | 15 | 8 | 7 | 0 |
| Accessibility and text, August | 13 | 7 | 3 | 3 (3) |
| Plan Paint icon production | 6 rows (28 questions) | 6 | 0 | 0 |
| **Total** | **344 rows** | **268** | **20** | **56 (50)** |

The six open items that are not just a check: the help question mark and its window help card (RB-help, H1, H2), the
navigation strip's meaning (DK P4), multiple tab rows (DK P14, deferred by the answer) and a forensic drag-smoothness
probe (DK R1). They are new rows at the end of the register (REG-INT-01 to REG-INT-04). The 50 verify items are one
reader's job, beside the register's verification pass.

## What is not here

- The claude.ai look pages (Docking Look Studies, Default Theme Studies, the gui.material candidates, Phase Square,
  Card Glint): `~/Developer/work/design-language/ARTIFACT_AUDIT.md` carries them and their five open questions.
- The Shadow desktop harvest: projects `owner_record/shadow_harvest_2026-11/` (its INDEX marks every superseded line).
- The owner's August Codex statements and first visual verdicts (File Manager era): projects
  `owner_record/codex_recovery_2026-10-11/`.
- Pocket Library interviews: projects `archive/pocket_bible/interviews/`, private by the owner's decision.

## Rounds

### T2 engine core, round 1 (2026-10-19/20)

Raw: `archive/t2-engine/` (page, source, `t2-interview-answers.json`) and the record `archive/planning-interview/T2_INTERVIEW_ROUND_001.md`, which adds the owner's note on disabled content (below).

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| T2-A1 | Which phase comes first? | 1. Kernels and the composite (E1, E2), then motion (E3) | implemented | engine phases built: src/core/engine/primitives (bulge, material), motion_value.cpp |
| T2-A2 | What must the identity gate cover? | 2. Raster bytes, plus the composite through each host's painter | implemented | T2 record "Consequences": E1 references regenerated on every CI platform |
| T2-A3 | What happens to the paused PRs #159 (plan) and #161 (E1 code)? | 1. Keep them as drafts and revise them after the interview | implemented | done 2026-10 (#159, #161 revised and landed) |
| T2-B1 | Admit the engine inputs as atoms? | 1. The brief's set | implemented | `time_in_state`, `pointer_x/y` engine inputs (docs/api library.control-and-component.rst) |
| T2-B2 | Pointer units? | 1. Part-local logical units (changed: 2, 1) | implemented | pointer inputs published per part (same) |
| T2-B3 | A ceremonial surface? | 1. A ceremonial flag on a surface, set by the application | implemented | `Control::ceremonial` property (docs/api gui_forms.Control.rst) |
| T2-B4 | Density? | 2. Leave it until stage L or T4 needs it | superseded | never needed: stages L and T4 shipped without a density input |
| T2-C1 | Where does a part's opacity come from? | 1. An engine presentational property driven by transitions | open | verify: no engine presentational-opacity property found by name on main |
| T2-C2 | Should the tile fade be drawn before T4? | 1. Yes, by the built-in rules once transitions exist (E7) | implemented | docking tiles fade in about 100 ms (look ledger D2; dock_site.cpp) |
| T2-D1 | Motion a control computes itself (the stamp, the flyout)? | 1. Motion values the control owns, on one clock per window | implemented | MotionValue on one clock per window (motion_value.cpp) |
| T2-D2 | Reduced motion and the activity object? | 1. §9.5 governs | implemented | `reduced_motion` state; reduced motion documented in gf_abi.h |
| T2-D3 | The ribbon's rise easing? | 1. Exponential approach | implemented | `exponential_approach` curve |
| T2-D4 | An occluded or minimized window? | 1. Every transition jumps to its end and nothing is scheduled | implemented | occluded windows: transitions jump (gf_abi.h:1183) |
| T2-D5 | A presentational scale for loud themes? | 1. Allow it as a capability only | implemented | `minimum_presentational_scale` (theme_rules.hpp:516) |
| T2-E1 | The overlay shadow (RB-37)? | 1. Move it to an engine primitive with a first-party blur (E9) | implemented | overlay_shadow_primitive.cpp |
| T2-E2 | Content colour (W-7)? | 1. The engine draws content colour exactly as given | implemented | content colour drawn exactly (look ledger T31); DK C1-1 added the paint field |
| T2-F1 | Per-part cost? | 1. At most 512 declared operations per device pixel, and 4 million per frame for an animated part | implemented | `operations_per_device_pixel` budget (gf_abi.h:1985) |
| T2-F2 | Memory for cached part rasters? | 1. At most 8 MB per window, evicting the least recently painted parts first | implemented | `raster_cache_budget` (engine_part_table.hpp:791); budget later follows the window (CORE-79) |
| T2-G1 | The third shaded dither step? | 3. Rescale quantization to the field's actual tone range (not the recommendation) | implemented | look ledger T30 (bulge_primitives.hpp:54) |
| T2-G2 | The shade field at the edge? | 1. Keep the formula as the approved studies drew it | implemented | look ledger T30 |
| T2-G3 | Dither at fractional display scales? | 3. Draw dithered parts at the nearest integer scale (changed: 2, 3) (not the recommendation) | implemented | look ledger T30 (bulge_primitives.cpp:309) |
| T2-G4 | Hover on the smooth bulge? | 1. No hover change (not the recommendation); note: "when a mouse isnt hovering over, the button goes away- the bulge flattens." | implemented | hover is the rise: look ledger R12, R43 (built_in_rules add_dithered_rise) |
| T2-H1 | An image part role? | 1. Admit an image role | implemented | `PartRole::image` |
| T2-H2 | Grip dots across a whole box? | 1. A grip primitive that fills its part's box with the dot pattern | implemented | `grip_dots` mark |
| T2-H3 | What identifies a part across frames? | 1. The control's stable ID, the declared part, and the item's stable ID | implemented | stable IDs (check_stable_id_literals gate in native.yml) |
| T2-Z1 | Accept the phase plan, revised by these answers? | 1. Accept E1 to E11 as the T2 plan | implemented | E1 to E11 built |

### T3 theme language, round 1 (2026-10-25)

Raw: `archive/t3-theme-language/` (`t3-theme-language-interview.html`, `groups.js`, `t3-interview-answers.json`).

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| T3-A1 | Property names: CSS's, the engine's, or both? | 1. CSS names, lowered onto engine parameters, plus engine names for what CSS lacks | implemented | look ledger T15 (theme_material_lowering.cpp) |
| T3-A2 | Shorthands such as background, border and transition? | 1. Accept the common shorthands | implemented | look ledger T15 |
| T3-A3 | Which units? | 2. Also em, relative to the part's text role size (changed: 1, 2) (not the recommendation) | implemented | look ledger T15 (read_length, em) |
| T3-A4 | Colours: literal values, colour roles, or both? | 1. Both, roles first | implemented | look ledger T16 |
| T3-A5 | Can a theme define its own variables? | 1. Yes, with the engine's inputs in a reserved namespace | implemented | look ledger T16 |
| T3-B1 | Any selector forms beyond the decided set? | 2. :is() only (not the recommendation) | implemented | look ledger T17 |
| T3-B2 | What does an invalid value drop? | 1. Only the bad declaration; note: "the engine not only runs themes, but "compiles" them with a parser. this throws warnings or errors the same as anything else. a warning is nonfatal. an error is. a theme with an error thus notifies the developer in the console correctly, and refuses to execute." | implemented | look ledger T17: warnings non-fatal, an error refuses the theme, as the note asks |
| T3-B3 | A theme written for a newer engine? | 1. Unknown names are dropped with a diagnostic; the rest applies | implemented | look ledger T17; refined by open call T3-C4 |
| T3-C1 | Can a theme declare states of its own? | 1. Not in the first version: transitions and keyframes on published states only | implemented | look ledger T18 |
| T3-C2 | How are follow(), spring() and decay() written? | 1. As timing functions in transition | implemented | look ledger T18 (motion_value.cpp:151) |
| T3-C3 | Reduced motion? | 1. Automatic, plus @media (prefers-reduced-motion) for themes that want a different calm look | implemented | look ledger T18 (theme_media_query.cpp) |
| T3-D1 | Light, dark, high contrast and display scale: one sheet or several? | 1. One sheet, with @media blocks | implemented | look ledger T19 |
| T3-D2 | Can a theme build on another? | 1. Yes: @import of another installed theme by name | implemented | look ledger T19 (`@import` by name) |
| T3-D3 | Where do the manifest and the engine version live? | 1. A JSON manifest beside the CSS sheets | implemented | look ledger T19 (theme.json) |
| T3-E1 | Where do inline styles come from? | 1. Form documents only; note: "a warning is issued if the engine determines that a program is loading with both a theme and inline, if !important is used in one place and not the other, the important overrides, otherwise- if neither or both are important- the inline wins-  attached styles or restyling by a system is overridden by local controls, and a program designer can always be sure inlined !important rules are honored." | implemented | look ledger T20: inline wins unless only the theme says !important, as the note asks; extended by 2-10 to a C++ call |
| T3-E2 | Accept these limits for hostile input? | 1. 1 MiB per sheet, 10,000 rules, 64 declarations per rule, nesting 32 deep, 4 KiB per string, 16 imports, expressions within T2's operation budget | implemented | look ledger T21; hardened by the lowering budget (audit H8) |
| T3-E3 | Is the parser public API? | 1. Internal now, with a documented seam; public when V starts | implemented | look ledger T21 |

### T3 theme language, round 2 (2026-10-25)

Raw: `archive/t3-theme-language/` (`t3-round2-interview.html`, `groups2.js`, `t3-round2-answers.json`).

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| T3-2-03 | Colour roles: what are they, and where does a theme's palette live? | 1. §5.4's pairs become colour-role atoms; the palette is a :root block in the sheet | implemented | look ledger T22 (`:root` palette) |
| T3-2-02 | How does a rule carry a material (fills, borders, shadows)? | 1. Each material field cascades on its own; note: "clarify if 3 is an expansion of 1 for me." | implemented | look ledger T23 (per-field cascade) |
| T3-2-04 | Can a selector address a part by its role? | 1. Yes, with ::role(name) | implemented | `::role(face)` (docs/user/theme-language.md:61) |
| T3-2-10 | Inline styles: what can they contain, and what is the C++ call named? | 1. The same, named set_style() | implemented | built as `Control::set_inline_style`, not `set_style` (look ledger T20); `set_style` names an older ButtonBase enum setter |
| T3-2-07 | Engine-named properties: plain names or a prefix? | 1. Plain names, versioned with the engine | implemented | look ledger T15 |
| T3-2-01 | File extension and media type? | 1. .theme.css sheets, theme.json manifest, the dialect named in the manifest | implemented | .theme.css sheets and theme.json manifests (CMakeLists.txt:560, assets/themes) |
| T3-2-18 | Transitions declared on one rule, states set on another? | 1. Engine change now: cascade curves and state values separately and join them per part | open | verify: curve and state-value cascades joined per part; not traced |
| T3-2-05 | Scope of a theme's own variables? | 3. Full CSS cascade per part (changed: 1, 3, 1, 3) (not the recommendation); note: "if i understand this correctly, this is tangential to stylish/userstyles type stylesheet problems. I think I want 1, but i might want 3. check with me." | superseded | the owner's "check with me" was settled 2026-11-09: per-field cascade, as built (look ledger N6) |
| T3-2-06 | How does a theme declare the application values it reads? | 1. Listed in the manifest | open | verify: manifest list of application values (theme_manifest.hpp) |
| T3-2-08 | Classifying cases the round-1 rule didn't name | 1. As the plan proposes | implemented | diagnostic classes as planned (theme_diagnostics.hpp) |
| T3-2-09 | Does a theme's !important survive forced high contrast? | 1. No: only inline !important non-colour declarations survive | implemented | look ledger T10: forced high contrast keeps geometry, drops colours |
| T3-2-11 | Percentage radii? | 1. A percentage of the shorter side | open | verify: percentage radii |
| T3-2-12 | Hash for the manifest's content hashes? | 1. SHA-256, first-party, with the standard test vectors | implemented | SHA-256 content hashes (theme_manifest.hpp: 64 hex digits) |
| T3-2-13 | States declared by custom controls? | 1. Defer: a custom state is an unknown name (a warning) for now | implemented | custom states are unknown names with a warning, as deferred |
| T3-2-14 | The derived limits? | 1. Accept as starting values | implemented | look ledger T21 |
| T3-2-15 | Selector lists (a, b { })? | 1. Admit them, one rule per selector, each with its own specificity | open | verify: selector lists |
| T3-2-16 | Escapes? | 1. Only inside strings; names are plain kebab-case ASCII | open | verify: escapes only inside strings |
| T3-2-17 | ease-in and ease-out? | 1. Lower to their exact CSS cubic-bezier() | implemented | look ledger T25 |
| T3-2-19 | Where is @media evaluated? | 1. Per window: each rule carries its condition, re-resolved on a change | implemented | per-window @media (theme_media_query.cpp); T5-Q8 |
| T3-2-20 | Counting the 16 imports? | 1. Over a theme's whole import closure, each installed theme once | open | verify: import closure count |
| T3-2-21 | Smaller proposals, as one set? | 2. Accept, except items in the note (not the recommendation); note: "named colours from css are admitted." | implemented | named CSS colours admitted, as the note asks (look ledger T24; theme_compiler.cpp:373) |

### T5 compositor, round 1 (2026-10-25)

Raw: `archive/rounds-2026-10-25/` (`t5-compositor-interview.html`, `t5_groups.js`, `t5-interview-answers.json`).

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| T5-Q1 | How does a theme name a backdrop? | 1. A small portable set: opaque, transparent, window_material, transient_material (changed: 3, 1) | implemented | look ledger T33 (`window_material`, `transient_material`) |
| T5-Q3 | Who asks for a backdrop? | 1. Both: the application allows a window to be non-opaque, and the theme chooses the backdrop | implemented | look ledger T33 |
| T5-Q5 | What happens when a backdrop isn't available? | 1. A declared fallback chain ending at opaque, drawn by GUI.Forms | implemented | look ledger T33 (backdrop fallback chain) |
| T5-Q6 | Clicks over fully clear pixels? | 1. The whole window receives input; no click-through in T5 | implemented | no click-through anywhere (T5 C4 probe: "no click-through on X") |
| T5-Q7 | Reading the system's accessibility settings? | 1. T5 builds a general preference signal: high contrast and reduced transparency (changed: 1, 2, 1) | implemented | reduced-transparency and high-contrast preference signal (docs/api library.application-and-hosts.rst) |
| T5-Q16 | In-window glass when the user asks for reduced transparency? | 1. Glass flattened to its tint over the background colour; reflections omitted | implemented | look ledger T33 |
| T5-Q14 | What does a reflection reflect? | 1. The part's own engine raster only: face, material, glow; not its text | implemented | surface material reflection (surface_material_types.hpp) |
| T5-Q15 | How far can a reflection reach? | 1. 8 logical units, the same cap as blur and glow | implemented | `SurfaceMaterial::maximum_reflection_reach` |
| T5-Q2 | Undocumented Windows interfaces? | 1. Documented interfaces only | implemented | documented DwmSetWindowAttribute only (windows_application_run.inc:133) |
| T5-Q4 | When can a window become non-opaque? | 1. Declared when the window is created; only the theme's grant changes at run time | open | verify: non-opacity declared at creation |
| T5-Q8 | How does a theme see whether a backdrop was granted? | 1. Through T3's @media, per window | implemented | through @media per window (T3-2-19) |
| T5-Q9 | X11 libraries? | 1. Link libXfixes and libXrender; note: "wayland is growing in popularity. we shipped on x11 because as we understood x11 programs work on wayland. linux is fragmented here, and i am not entirely confident how to proceed." | implemented | X11::Xfixes and Xrender linked (CMakeLists.txt:2215). The note's Wayland doubt is SURF-48 (native Wayland host, later) |
| T5-Q10 | Blur behind on X11? | 1. None in T5: X11 offers transparent only | implemented | X11 offers transparent only |
| T5-Q11 | macOS 26's new glass effect view? | 1. Not in T5 | implemented | not built, as answered |
| T5-Q12 | A compositor in Linux CI? | 1. Install xcompmgr in the Linux CI job; the gate test starts and stops it under Xvfb | implemented | xcompmgr compositor tests now in gui_forms_tests (linux_compositor_tests.cpp, x11_compositor_probe.cpp) |
| T5-Q13 | Where does the background replay live? | 1. A renderer service every renderer implements, reported in its capabilities | implemented | backplane replay (`backplane_replay` in metrics.hpp, engine_part_table.hpp) |

### W controls, round 1 (2026-10-26)

Raw: `archive/rounds-2026-10-25/` (`w-controls-interview.html`, `w_groups.js`, `w-interview-answers.json`).

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| W-Q1 | How much of RichTextBox? | 1. Styled runs over our TextBox engine, with RTF reading and writing for that subset; no embedded objects; note: "lets not do it how they did it. lets do it something like an inline markdown system. its a rich text field, but it relies on a parser that converts rtf to markdown that can be shared with swiftedit and done by a swiftedit worker and dogfed on that program." | implemented | built the owner's way (the note): stx_rtf2md converts RTF to markdown with attribute spans; RichTextBox reads that dialect (rich_text_box.hpp:81); see open calls RT-Q1 to RT-Q6 |
| W-Q2 | WinForms' old Splitter control? | 1. A thin migration facade: a Splitter docked between dock children resizes its neighbour, built on our Dock layout | implemented | `Splitter` facade (include/gui_forms/controls/splitter.hpp) |
| W-Q3 | What does MessageBox.show use? | 1. The host's message dialog, as the file and colour dialogs do; TaskDialog stays for themed, richer dialogs | implemented | MessageBox through the host dialog (components/message_box) |
| W-Q4 | Links in grid cells: a link role in the paint vocabulary? | 1. Add a link role with normal, hover, visited and disabled states; LinkLabel moves onto it too | implemented | look ledger T28 (`link`, `visited_link`) |

### L layout, round 1 (2026-10-25)

Raw: `archive/rounds-2026-10-25/` (`l-layout-interview.html`, `l_groups.js`, `l-interview-answers.json`).

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| L-Q1 | One container per layout model, or one container with a mode? | 1. Three typed containers over one shared solver: FlexLayoutPanel, GridLayoutPanel, BlockFlowPanel | implemented | built as FlexPanel, GridPanel and BlockPanel (renamed from the answer's names) |
| L-Q2 | What happens to WinForms' FlowLayoutPanel and TableLayoutPanel? | 1. Keep their behaviour; rebuild their insides on the new solvers wherever their existing tests pass unchanged | implemented | flow_layout_panel_compat.hpp, table_layout_panel_compat.hpp keep the WinForms algorithms (track L6) |
| L-Q7 | Right-to-left? | 1. An inherited layout direction on every control | implemented | `LayoutDirection` inherited; `directed_alignment` |
| L-Q8 | Display scale and pixel snapping? | 1. Layout is independent of display scale; edges are snapped to pixels only when painting | implemented | layout logical; paint edge snapping (track L log: done by the standby worker) |
| L-Q14 | Units in layout values? | 1. px, %, fr, the content keywords and linear calc(); em resolved to px when importing; min(), max(), clamp() later | open | verify: min(), max(), clamp() still "later" |
| L-Q10 | May CI download Chrome for Testing as the layout oracle? | 2. Also approve the Windows package (124,737,213 bytes) for local runs on this machine (changed: 1, 2) (not the recommendation) | implemented | Chromium oracle approved and used: gui_forms_tests tools/layout_oracle |
| L-Q11 | Where do the reference boxes come from on each run? | 1. Checked into the repository; every host compares against them without Chromium; a Linux job regenerates and checks them, not required | implemented | references checked in: gui_forms_tests tests/layout_corpus (160 fixtures, 0 over tolerance at L5) |
| L-Q3 | Flex items' automatic minimum size? | 1. As CSS: an item's minimum is its content's minimum unless min-width or min-height says otherwise | implemented | CSS automatic minimum (L3 flex corpus within tolerance) |
| L-Q4 | Block margin collapsing? | 1. CSS 2.1 rules, without floats | implemented | margin collapsing without floats (L5 block corpus 31/31) |
| L-Q5 | Floats? | 1. Left out of L; HTML import reports them as unsupported | implemented | no floats; the HTML-import half waits on REL-30 |
| L-Q6 | What does an absolutely positioned child position against? | 2. The nearest positioned ancestor, as CSS (changed: 1, 2, 1, 2) (not the recommendation); note: "warn on this behavior, but allow." | implemented | nearest positioned box (out_of_flow.hpp:25, BlockPanel docs). The warning the note asks for: not traced |
| L-Q9 | Fixture format and tolerance? | 1. HTML fragments read by both Chromium and our XML reader; 0.05 px per edge for boxes, 0.51 px per edge and 1.0 px baseline for text | implemented | HTML fragments read by Chromium and the XML reader; tolerances as answered (track L log) |
| L-Q12 | Virtualisation for huge item counts? | 1. The solvers lay out records; item systems realise only visible items; no new virtualising container | implemented | records laid out, items realised when visible; no virtualising container |
| L-Q13 | The docking split solver? | 1. Keep it as it is | superseded | kept, then narrowed by DK C1-2 (binary splits, 2026-10-17) |
| L-Q15 | Grid naming? | 1. grid-template-areas and grid-area in phase L4; named lines left out | implemented | grid-template-areas, grid-area (GridPanel docs) |

### Open calls, R3 (2026-10-26)

Raw: `archive/rounds-2026-10-25/` (`rt-w-t3-interview.html`, titled "Open Calls Interview"; `r3_groups.js`; `open-calls-answers.json`). Three groups: the RTF library (RT), two W calls, seven T3 calls.

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| RT-Q1 | The library's name? | 1. stx_rtf; note: "stx_rtf2md" | implemented | named stx_rtf2md, per the owner's note |
| RT-Q2 | How does the markdown spell underline, colour, size and alignment? | 1. Attribute spans [text]{u color=#c00000} and block lines {align=center} | implemented | attribute spans (rich_text_box.hpp:81) |
| RT-Q3 | Code pages in the first version? | 1. 1252 only; another code page is refused only when a byte actually needs it | open | verify: 1252-only refusal rule in stx_rtf2md |
| RT-Q4 | Test corpus? | 1. First-party authored files now; real saves from Word or TextEdit later, when you ask | implemented | first-party corpus; real Word/TextEdit saves "when you ask" (not asked) |
| RT-Q5 | What does SwiftEdit do with RTF? | 1. Import only: an RTF file opens as a new untitled Markdown document | open | verify: SwiftEdit RTF import |
| RT-Q6 | Superscript, subscript and background colour? | 1. Admit them | open | verify: superscript, subscript, background colour in stx_rtf2md |
| W-Q5 | How is a visited link represented in the paint vocabulary? | 1. Two families, link and visited_link; the link's visited flag picks which one | implemented | look ledger T28 |
| W-Q6 | Owner drawing (WinForms OwnerDraw) for ListView, TabControl, ListBox, ComboBox, CheckedListBox? | 1. The program draws only the item's content, with our painter; plate, selection and focus stay theme-drawn | implemented | look ledger T29 (raise_item_content_paint) |
| T3-C1 | Limits from :is() expansion and lowering? | 1. Keep both limits; exceeding either is an error and the theme refuses to load | implemented | both limits; exceeding refuses (theme_compiler.cpp lowering budget) |
| T3-C2 | Cascade level of an expanded selector? | 1. Each expanded selector keeps the specificity :is() gives it (its most specific argument), as in CSS | implemented | :is() specificity as CSS |
| T3-C3 | Two new warnings, W108 and W109 (budgets)? | 1. Add them | open | verify: no W108/W109 by those numbers on main; budgets are errors (E516, E517 since audit 2026-12-05) |
| T3-C4 | A sheet that declares a newer engine than the running one? | 1. Load it at the running version: what this engine understands applies, and the rest is warned | implemented | look ledger T17 |
| T3-C5 | A material's default look? | 1. The part's own family recipe (engine version 0.3) | implemented | look ledger T27 |
| T3-C6 | background-color and background-image in different rules? | 2. Combine them as CSS does (colour under image) (changed: 1, 2) (not the recommendation) | implemented | look ledger T26 |
| T3-C7 | A rule with material fields but no primitive? | 1. Selects the material primitive implicitly | implemented | look ledger T27 |

### A accessibility vocabulary, round 1 (2026-10-21)

Raw: `archive/a-accessibility/` (page and `groups.js`; no answer file) and `archive/planning-interview/A_VOCABULARY_ROUND_001.md`. The owner: "i have accepted all recommended options for this stage in stage A."

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| A-R1 | Admit tree roles? | 1. Admit tree and tree_item (accepted with every recommendation) | implemented | tree roles and `level` (stage A vocabulary pass) |
| A-R2 | Admit table and grid roles? | 1. Admit table, row, cell, column_header and row_header, with row and column index and count fields (accepted with every recommendation) | implemented | table, row, cell, header roles (DataGridView publishes them) |
| A-R3 | Tree-grids (TreeListView)? | 1. A tree_grid role: table semantics with tree_item rows (accepted with every recommendation) | implemented | TreeListView publishes `tree_grid` (TreeListView docs:269) |
| A-R4 | A dialog role? | 1. Admit dialog, with a modal flag (accepted with every recommendation) | implemented | dialog role with modal flag (stage A pass) |
| A-R5 | A status bar role? | 1. Admit status_bar (accepted with every recommendation) | implemented | `SemanticRole::status_bar` |
| A-R6 | The docking navigator and the token field? | 1. No new roles: keep the compositions, with clear names (accepted with every recommendation) | implemented | no new roles for DockNavigator or TokenBox |
| A-F1 | Checkable controls? | 1. Admit a checkable state (accepted with every recommendation) | implemented | `checkable` state |
| A-F2 | Access keys? | 1. Admit an access_key field (accepted with every recommendation) | superseded | built (`mnemonic_access_key`), but the owner, 2026-12-09: "no keytips, but i allow for enhanced accessibility/keyboard nav hinting". The A-round bulk acceptance does not make KeyTips; the access-key field stays as mnemonic publication (CTRL-01) |
| A-F3 | Step sizes on ranges? | 1. Admit small_step and large_step fields on range nodes (accepted with every recommendation) | implemented | `small_step`, `large_step` on range nodes |
| A-F4 | Multiple selection? | 1. Admit a multiselectable state (accepted with every recommendation) | implemented | `multiselectable` |
| A-F5 | The docking pin? | 1. Keep the check box (accepted with every recommendation) | implemented | pin announced through `checkable` |
| A-T1 | How does text selection and layout reach the hosts? | 1. Two node fields plus two on-demand window queries (accepted with every recommendation) | implemented | `text_selection`, multiline, text-layout query (on_semantic_text_layout) |
| A-T2 | Accept the text defaults? | 1. Accept all of them (accepted with every recommendation) | implemented | UTF-8 offsets on grapheme boundaries; password boxes publish nothing |
| A-M1 | Who finishes #194 and #195? | 1. A worker here, through CI; the M4 runs only the final gate (accepted with every recommendation) | implemented | #194, #195 finished through CI; M4 final gate #221 |

### T2 record: the owner's note on disabled content (2026-10-19)

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| T2-note-disabled | May a disabled image part or content colour dim? | "disabled - usually- is a change in font color or control highlighting. greyed out, you could say." Chrome greys; content stays exact; icons are chrome | implemented | #190 (`gui_forms_windows_content_pixels_tests`); design language §8.5 |

### Ribbon framework, round 001 (stage RB, 2026-10-14)

Raw: `archive/planning-interview/RIBBON_INTERVIEW_ROUND_001.md`. The questions are section 8 of the notes
`planning/stages/RB-ribbon/RIBBON_STUDY.md`. The owner's replies are quoted there in full; the answer column gives the
option recorded, with the owner's own words where the reply added any. **Owner, 2026-12-09: "the menu issue was fixed,
and the ribbon was consumed."** Rows not traced by name in code are marked implemented on that ruling.

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| A1 | Where does the ribbon belong? | 2: in W beside ToolStrip; RB stays the planning ministage | implemented | gui_forms `controls/ribbon` |
| A2 | Command model | 1: commands are records laid out by the ribbon; hosted editors are child controls | implemented | `RibbonCommandKind`, ribbon.hpp |
| A3 | The File tab | 4: application menu now, Backstage later | implemented | ribbon_application_menu.cpp; `BackstageView` (register CTRL-04) |
| A4 | Reference for group scaling | 3, the owner's option: "we should study scaling across multiple ribbons" | implemented | RIBBON_SCALING_STUDY.md (notes planning/stages/RB-ribbon) |
| A4a | What the scaling study may use | 2: documents plus observing ribbons on the owner's machine; "I could install office." | implemented | observation of WordPad and Word 2010 (S6) |
| B1 | Scaling model | 2: per-group size definitions plus a tab reduction order | implemented | `reduction_order` (ribbon.hpp:190) |
| B2 | Do labels drop when groups shrink? | 2: never; shrink by image size, rows and popup groups | implemented | labels fit at scales 1 and 2 (look ledger R50) |
| B3 | When does the ribbon hide in a small window? | 2: by a rule derived from its content | implemented | `plane_hidden` (ribbon.hpp:482); measure refined by Q5 |
| B4 | Intermediate scale steps | 1: a gallery may give up one column at a time | implemented | `RibbonReductionKind::gallery_column` |
| B5 | Simplified one-line ribbon | 1: none | implemented | none built, as answered |
| T1 | Which ribbons are canonical | "office 2010 and earlier" | implemented | the RB plan and look follow Office 2007 and 2010 |
| RB-style | Styling note | Buttons are "a dithered 3d button" that sinks into the plane and "raises" under the pointer | implemented | look ledger R12, R43 (`add_dithered_rise`) |
| C1, C2, C4 | KeyTips | "we use shortcuts, memnonics, and tab,arrow navigation. we wont implement these keytips." Restated 2026-12-09: "no keytips, but i allow for enhanced accessibility/keyboard nav hinting." | implemented (no KeyTips) | register CTRL-01: mnemonics publish as access keys; keyboard-navigation hinting for accessibility is allowed, not built |
| C3 | F6 between window regions | 1 (accepted recommendation) | implemented | F6 region registration (docs/api controls.grouping.rst:137) |
| C5 | Remove the unused `Command::key_tip` | 1 | implemented | removed in 0.2 (docs/release/0.2.md:47) |
| D1 | Quick Access Toolbar position | 1: on the tab row, "below" as the user's choice | implemented | 09de1cba9 |
| D2 | What the QAT holds | 2: commands only | implemented | `QuickAccessToolbar` |
| D3 | A click outside the minimized ribbon's popup | 1: consumed, only closes it | implemented | 93e571d15 (the temporary popup) |
| D4 | How the ribbon saves its state | 1: automatically through the layout store | superseded | DK I2 (2026-10-17): the ribbon is baked in; QAT and minimized are a settings permutation the program saves (RB decision 44); settings store folded 2026-12-08 (STX-38) |
| E1 | Live preview | 1: gallery value commands, after 300 ms hover and on focus | implemented | `preview_requested` (docs/api controls.menus-and-commands.rst:108) |
| E2 | Value-bearing commands | 2: separate command types sharing identity | implemented | the ribbon round consumed (owner, 2026-12-09) |
| E3 | Enhanced tooltips | 2: title, description, shortcut, image, availability reason, F1 help topic | implemented | ribbon_tool_tip.hpp (`help_topic`) |
| F1 | Contextual tab colours | 1: from the theme's accent ramp | implemented | `accent_ramp`, `tab_set_accent`; look ledger R18, R41 |
| F2 | Application modes | 1: admitted | implemented | `RibbonApplicationModesCapability` |
| F3 | Contextual tab selection | 1: built in, driven by availability calls | implemented | ribbon_contextual.cpp (look ledger R18) |
| G1 | A minimize button | "no": "we follow plan paint- clicking the tab minimizes or opens the ribbon.tabs always visible." | implemented | 93e571d15; `ribbon_minimized_changed` event |
| G2-G4 | Dialog launcher, more and overflow, customize marks | "arrow mark- okay. more: okay. customize: okay." | implemented | look ledger R14 |
| G6 | Themes select a group by size | "no" | implemented | none built |
| G7 | Per-item accent for contextual sets | yes | implemented | look ledger R41 |
| G8 | `split_button` and `menu_button` roles | yes | implemented | tool_strip.hpp:44 and the semantic roles |
| G9 | Position in set, set size, has-popup fields | yes | implemented | `position_in_set` (semantic_types.hpp:257); register CTRL-26 |
| RB-T2 | Which elements take the dithered button | "anything large that normally draws a square under it when you mouse over. so yes." | implemented | look ledger R15; extended to tabs by the owner 2026-11-09 (R43) |
| RB-T3-note | Menus from the ribbon | "plan paint puts menus over ribbon, not inside ribbon. otherwise inconsistency cross platforms." | implemented | ribbon menus are popups (look ledger R15; register CTRL-09) |
| RB-T4 | Contextual tab marking | "2. tint only." | implemented | look ledger R18 |
| RB-T3 | Backstage layout | 1: "backstage is good. the color contrast also helps here." | implemented | look ledger R19 |
| RB-T6 | Collapsed group button | 1: icon, caption, chevron | implemented | look ledger R20 |
| RB-T7 | Minimized ribbon | "tab row only. cast shadow." | implemented | 93e571d15; look ledger R17 was missing on 2026-11-09 |
| RB-T8 | QAT buttons | 1: flat | implemented | look ledger R16 |
| S1 | Only the command plane hides | "confirm." | implemented | `plane_hidden`; the tab row stays |
| S2 | An unknown group in a reduction order | "rejected." | implemented | the ribbon round consumed (owner, 2026-12-09) |
| S3 | Icon-only commands on purpose; ellipsised tab labels | "labels: yes." | implemented | the ribbon round consumed (owner, 2026-12-09) |
| S4 | The hide rule numbers | "confirmed." | superseded | measure replaced by Q5 and Q6; the 8 units of hysteresis kept (Q7) |
| S5 | Default reduction order (WPF's cycle) | "ok." | implemented | the ribbon round consumed (owner, 2026-12-09) |
| S6 | Observation on the owner's machine | "wordpad is installed here. I also installed a 30 day trial of microsoft office word 2010 to study." | implemented | observation PR #101 |
| Q1 | Overlay shadow in the vocabulary | accepted | implemented | look ledger R21 |
| Q2 | A tooltip family | accepted | implemented | look ledger R22 |
| Q3 | F1 while an enhanced tooltip shows | accepted | implemented | `help_topic` on ribbon tooltips |
| Q4 | Tooltip defaults (10 s, width 318, "Press F1 for more help.") | accepted | superseded | the width rule was replaced: tooltip width follows its text (8b7b47608, register CTRL-03); the F1 line stands (ribbon_tool_tip_capabilities.hpp:56) |
| Q5 | When the plane hides | "hide when the space left *within* the avail document area is too small." | implemented | the ribbon round consumed (owner, 2026-12-09); `plane_hidden` |
| Q6 | Hide by width | "scroll at any width." | implemented | the ribbon round consumed (owner, 2026-12-09) |
| Q7 | Hysteresis | "anti flicker: keep." | implemented | hysteresis kept; DK R4 gave the scroll buttons the same 8 units |
| RB-help | The help question mark | "we offer a question mark in the upper right corner always, which, when clicked, pulls up a tooltip. it may in the future instead or when right clicked generate a whole-screen overlay, but im still working that out on my own." | open | the Ribbon's `help_button` part is reserved, not drawn (look ledger R23, N4); the whole-screen overlay is the owner's own open design |
| H1 | Where the question mark sits without a ribbon | "yes": top right of the client area, on every host | open | not built; with the help-system design |
| H2 | What its tooltip shows | "yes": a window help card from the program; F1 opens its topic | open | no help card found on main |

### Docking and PageView, round 001 (stage DK, 2026-10-17 to 2026-10-19)

Raw: `archive/planning-interview/DOCKING_INTERVIEW_ROUND_001.md` (every owner reply quoted there in full). Questions:
the notes `planning/stages/DK-docking/DOCKING_STUDY.md` §8 and `PAGEVIEW_STUDY.md` §7. Where a part was answered
"accepted", the answer column names the recommended option recorded. Rows marked "verify" were not traced by name in
code; one read settles each.

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| B5 | Floating panels on macOS | "must be portable. lets follow the mac convention." | implemented | one portable rule in host_windowing.hpp |
| B5-i | Hide while the application is inactive | the Mac convention everywhere | implemented | `hides_when_application_inactive` (host_windowing.hpp:74) |
| B5-ii | Move with the main window | "dragging- drags with." | open | verify: no move-with-owner code found by name |
| B5-iii | macOS full screen | "full screen- joins main window." | implemented | full-screen auxiliary behaviour in the macOS host |
| B5-iv | Staying on top | "on top- only own main window." | implemented | owned windows above their owner only |
| B5-c1 | Torn-out documents stay visible | "ok. next questions." | implemented | the hide flag is per tool window |
| B5-c2 | A carried panel stops at the screen edge | same | implemented | clamped to the work area |
| A1 | Where the window layer and controls are built | accepted | implemented | DK build stage W0; docking controls in gui_forms |
| A2 | Model | 1: renderer-free `DockLayout`, a `DockWorkspace`, realising controls | implemented | dock_layout.hpp, dock_workspace.hpp |
| A3 | Panels and documents together | 1 | implemented | DockSite documents and tool panels |
| A4 | Split solver | 1: a small n-ary weighted solver | superseded | C1-2: binary splits |
| B1 | Owned windows during a run | 1: 64 windows, 32 floating sites | implemented | `maximum_windows`; `dock_maximum_floating_sites` |
| B2 | Window frame, pointer and window-under-point capabilities | 1 | implemented | host windowing capabilities reporting unsupported |
| B3 | Image registry and theme at application scope | 1 | implemented | application resources shared by every window |
| B4 | Workspace transactions | 1 | implemented | workspace transaction over update scopes (V1) |
| B5a | Floating windows owned by the main window | 1 | implemented | owned, no taskbar button |
| B6 | X11 window type | 1: `_NET_WM_WINDOW_TYPE_UTILITY`, skip-taskbar | implemented | linux_host.cpp:1442 |
| B7 | Moving a floating window | 1: the framework's capture drag | implemented | caption capture drag; R1's probe is open below |
| P1 | PageView structure | 1: `PageSet` with `PageStrip`, `PageView`, `NavigationPane` | implemented | page_set.hpp, page_strip.hpp, navigation_pane.hpp |
| P2 | TabControl | 1: keeps its WinForms surface, re-based later | implemented | TabControl on PageStrip painting |
| P3 | Which presentations | 1 | implemented | strip, document and Outlook-style presets |
| P4 | "Navigation strips" | "for P4; i dont remember the context." | open | deferred until the navigation strip is planned; working assumption P4-1 |
| P5 | Lazy page content | 1: `content_requested` | implemented | page_view.hpp:87 |
| P6 | PageStrip public | 1 | implemented | public control |
| C1 | Split nodes | "two per split." | implemented | binary splits in the dock layout |
| C2 | Document area | 1 | implemented | one document area per main window |
| C3 | Panels in document stacks | 2: only with "dock as document" | implemented | `dock_as_document` (gf_abi.h:5248) |
| C4 | Dock groups | 1 | implemented | dock groups admit panels |
| C5 | Placeholders for hidden panels | 1 | open | verify: per-placement placeholders not traced |
| C6 | Shrinking below minimums | 1: collapse to auto-hide by priority, then grow the minimum | implemented | collapse priority in DockSite |
| D1 | Drag | "it tears off, and is then shrunk into a postage stamp version of itself"; corrected: "i mean it dissapears and an interpolated miniature is shown" | implemented | look ledger D10 |
| D1b | Escape | 1: back where it was | implemented | look ledger D10 (grows back on Escape) |
| D2 | Drop targets | "visible indicators ... blue on black"; "the split controls only appeared when you brought the new control over the existing control- for each" | implemented | look ledger D9 |
| D2a | Dropping into auto-hide | 1: no | implemented | auto-hide only by pin or menu |
| D3 | Window edge targets | 1 | implemented | look ledger D9 |
| D4 | Drop where nothing accepts | 1: float, else snap back, refused cue | implemented | refused mark (N4) |
| D5 | Drag threshold | 1: 4 units | implemented | `drag_threshold` (dock_site.hpp) |
| D6 | Ctrl suppresses docking | 1 | open | verify: not traced by name |
| D7 | Caption drag moves the stack | 1 | open | verify |
| D-mock | Vacated place; stamp size and time | "close up. makes sense." | implemented | look ledger D10 |
| E1 | Flyout opening | 1: on hover after a delay and on click | implemented | `flyout_hover_delay` (dock_site.hpp:273) |
| E2 | Click outside a flyout | 1: closes and passes through | open | verify |
| E3 | Flyout kind | 1: in-window overlay | implemented | look ledger D5 |
| E4 | The pin | 1: auto-hides the whole group | open | verify |
| E-pins | Which items carry a pin | "only root-level panels or groups get a pin." | open | verify |
| F1 | Activation tracks | 1: `active_panel`, `active_document` | implemented | gf_abi.h:5689 |
| F2 | Command routing chain | 1 | implemented | window_command_route.cpp |
| F3 | F6 scope | 1: the key window's regions | implemented | F6 regions |
| F4 | Main window while a tool window is key | 1: `secondary_participating` | implemented | anatomy_types.hpp:164 |
| F5 | Clicking a floating tool window | 1: it becomes key | open | verify |
| G1 | Ctrl+Tab | 2: TabControl keeps it when focused | implemented | most-local key routing |
| G2 | Keys | 1: Visual Studio's | implemented | `next_document`, `next_tool_panel`, `hide_tool_panel`, `position_menu` |
| G3 | Keyboard move mode | 1 | implemented | `begin_keyboard_move` (dock_site.hpp:545) |
| G4 | Navigator lists | 1: tool panels and documents | implemented | `DockNavigator` |
| G5 | Per-host keys | 1: host keymap defaults | open | verify |
| G6 | Rebinding | 1 | implemented | `KeyMap` |
| G7 | Maximize the document area | 1: Ctrl+Shift+F12 | implemented | `maximize_document_area` |
| H1 | Closing documents | 1 | implemented | `document_closing` |
| H2 | History | 1: most-recently-activated | open | verify (also R6) |
| H3 | Pinned tabs, no preview tab | 2 | implemented | look ledger D15 |
| H4 | Document tab overflow | 3: shrink, then a list | implemented | look ledger D16 |
| I1 | Layout format | "xml. such as sdrsharp uses." | implemented | `dock_layout_xml_limits`; first-party bounded XML (register STX-10) |
| I2 | Who saves | "the program is responsible for saving its own setup" | implemented | `save_layout` on request (gf_abi.h:5552) |
| I-ribbon | The ribbon is not a layout | "for ribbon type layout- that's baked into the program, so its a settings permutation" | implemented | settings store folded 2026-12-08 (STX-38); revises RB D4 |
| I3 | Unknown panel IDs | 1: kept as placeholders | implemented | `unknown_panel_kept_as_placeholder` (dock_layout.hpp:116) |
| I4 | Versions | 1 | implemented | `dock_layout_format_version` |
| I5 | Missing monitors | 1 | open | verify |
| I6 | Named layouts | 1 | open | verify |
| I7 | Factories by panel ID | 1 | open | verify |
| J1-J6 | Pin mark, dock-shape mark, `modified`, text orientation, `pane` role, `close` action | "accept. i confirm." | implemented | look ledger D19 |
| J7 | Float, dock, maximize marks | with taste T6 | implemented | look ledger D6 |
| J8 | No new part roles | confirmed | implemented | face, glyph, drop |
| K1 | File Manager's split | 1: keeps its fixed composition | open | verify; File Manager is still a demoboard (register APP-FM-01) |
| K2 | ToolStripContainer dragging on docking | 1 | open | verify |
| K-mock | Mockups | "for the mockups, dont use in-app visualizations but a html look and feel page." | implemented | the Docking Look Studies page (closed by the owner 2026-12-09) |
| P-earlier | P19, P20, P21, P32, P33, P11 (document preset) | settled by H3, J3, E2, I2, H4 | implemented | as those rows |
| P7 | Selection events | 1 | implemented | `selecting`, `selected_page_changed` |
| P8 | Invocation | 1: `page_invoked` | implemented | page_strip.hpp:165 |
| P9 | Arrow keys | 3 | open | verify |
| P10 | After the selected page closes | 1 | open | verify |
| P11 | Strip overflow | 1: scroll buttons and a list button | implemented | look ledger D16 |
| P12 | Item sizing | 1 | open | verify |
| P13 | A hidden page chosen from the overflow | "last. the user may have set a desirable priority." | open | verify |
| P14 | Multiple rows | 2: later (phase 5) | open | not built |
| P15 | Wheel scrolls a strip | 1 | open | verify |
| P16 | Close buttons | 1 | implemented | look ledger D13 |
| P17 | Middle click closes | 1 | open | verify |
| P18 | Close requests | 1 | open | verify |
| P22 | A "+" button | 1: none | implemented | none built |
| P23 | Ctrl+PageDown/PageUp | 1 | open | verify |
| P24 | Moving a tab by keyboard | 1 | open | verify |
| P25 | Mnemonics per preset | 1 | open | verify |
| P26 | Ctrl+F4 | 2 | open | verify |
| P27 | Reordering flag | 1 | open | verify |
| P28 | Reordering slides live | 2 | open | verify |
| P29 | Tear-off only through docking | 1 | open | verify |
| P30 | Navigation pane | 1 | implemented | `show_more_buttons` (navigation_pane.hpp:109) |
| P31 | Collapsed pane | 1 | implemented | look ledger D18 |
| P34 | Navigation buttons as tabs | 1 | open | verify |
| P35.4 | `tab_panel` role | "accepted. i confirm." | open | verify |
| P35.5 | Tab-to-panel relation, orientation | same | open | verify |
| P35.7 | Tree roles | deferred to stage A | implemented | A-R1 |
| P35.8 | `pinned` state | confirmed | implemented | look ledger D15 |
| P35.9 | Tabs paint as `menu_item` until T4 | accepted | superseded | T4's tab stack (look ledger D11) |
| P35.11 | No new marks for the navigation pane | confirmed | implemented | existing marks |
| DK-T1 to DK-T8, PT1 to PT8 | The sixteen taste picks | "t1-2. t2-4. t3-1. t4-3. t5-1. t6-3. t7-1. t8-3.PT-1: tabs take plan paint. documents take something else, as indicated previously with notched. PT2-1. pt3-2. pt4-1. pt4-2: icon, expand on hover. pt6-3. pt7-3. pt8-1." | implemented | look ledger D1 to D18, one row each |
| DK-plan | First-party XML reader; notched document tab; "pt4-2" read as PT5; the plan | "agreed, agreed, agreed."; "yes. lets start building and work." | implemented | bounded first-party XML; look ledger D11, D15 |
| R1 | Drag smoothness probe | "drag smoothness probe is not human auditable remote ... better technical forensic probe needed." | open | no forensic drag probe found |
| R2 | Sanitizer findings | "memory bugs in tests or code are not permitted. determine if it was due to disobedience to house style" | implemented | four house-style additions (HOUSE_STYLE §1, §2) and the sanitizer rule |
| R3 | Key map scope | approved: per application | implemented | `KeyMap` |
| R4 | Ribbon scroll hysteresis | approved | implemented | 8 units |
| R5 | Caption close | approved: hides | implemented | DockSite caption close |
| R6 | Ctrl+F6 order | approved: most recently used | open | verify (with H2) |
| R7 | Why tabs stopped publishing press | "why did tabs stop publishing press?", then "r7 accepted." | open | verify: expand and collapse state on the command plane |
| R8 | Commands not routed | approved | implemented | command route (F2) |
| R9 | A virtual grid republishing its order | "some kind of floating state machine maybe"; then "r9: accepted." | implemented | adaptive order model (edit and window modes) |
| R10 | Comments in layout XML | approved | implemented | layout reader accepts comments |
| R11 | Unknown fields in newer layouts | approved: kept and written back | implemented | unknown fields kept |
| R-unchecked | macOS and Linux behaviours | "i can get a sibling model to check these things ... lima for the linux and the m4 for the mac." | superseded | checks run on the M4 and colima (register SURF-65) and by the Shadow sibling (SURF-40) |
| R2-additions | Four house-style additions | "accepted on these changes to house policy." | implemented | HOUSE_STYLE §1 (rvalue overloads deleted, borrower order), §2 (`decltype` for foreign entry points) |
| N1-N10 | Second review | accepted | implemented | `accepts_escape`, refused mark, `live_region`, `begin_keyboard_move`, `tear_off_distance` 16, edge tie order, flyout extent, open state |
| DK-C1 | Content colour field | accepted | implemented | `PartPaint` content colour (W decision 7) |
| V1 | Abandoning an UpdateScope | approved | implemented | abandon on refused entries |
| V2 | No Objective-C blocks | approved | implemented | named functions with `dispatch_async_f` (macos_application_run.mm:14) |
| V3 | Wrapper types | approved | implemented | tray icon IDs, device and logical desktop points |
| V4 | Listed fixes | "understood." | implemented | applied in #172/#173 follow-ups |
| V2a | The one AppKit block | held ("you can merge other standout work except v2a") | implemented | no `addLocalMonitorForEventsMatchingMask` left on main |

### The founding ledger (August 2026, GF001 to GF020)

Raw: `archive/planning-interview/GUI_FORMS_INTERVIEW_LEDGER.md` (the 2026-08-10 copy from File Manager) and its
companions (`GUI_FORMS_BACKEND_DECISION_MAP.md`, `GUI_FORMS_RESOURCES_AND_CONFIGURATION.md`,
`WINFORMS_CONTROL_INVENTORY.md`). Its GIVEN items are the owner's constraints as the architect recorded them. The
earlier 2026-08-04 revision is in projects `owner_record/codex_recovery_2026-10-11/sources/`.

| ID | Question | Owner's answer (GIVEN) | Status | Evidence or successor |
|---|---|---|---|---|
| GF001 | Platform hosting | H6: native loop plus a GUI.Forms host protocol | implemented | native adapters under gui_forms src/surface; menus drawn by GUI.Forms as popups (register CTRL-09) |
| GF002 | Rendering | CPU only; no GPU in the ABI | implemented | GPU-backed buffers removed (register CORE-71); GL only as the Emscripten present path (SURF-57) |
| GF003 | Renderer families | a portfolio to test, not a winner | superseded | stx_skia chosen; owner 2026-12-07: "we are the reference skia" |
| GF004 | Typography | Portsmouth Rapids bundled; HarfBuzz and FreeType | superseded | Portsmouth Rapids ships; the text stack is STXlib's own (register CORE-60) |
| GF005 | Staged text correctness | Unicode-safe storage from the start | implemented | UTF-8, grapheme boundaries (A-T1, A-T2) |
| GF006 | When layout is observable | L4: synchronous state with a read barrier | implemented | `perform_layout`, `requested_bounds`; layout on change (register CORE-83) |
| GF007 | Undeclared invalidation | fail in development builds | superseded | write, record, settle, present (register CORE-02) and the invalidation fixes (CORE-13) |
| GF008 | Two-scale layout | flex for the shell, explicit families for panels | implemented | FlexPanel, GridPanel, BlockPanel beside the WinForms families (L-Q1, L-Q2) |
| GF009-011 | Compatibility and input | broad familiarity, not strict compatibility | implemented | WinForms boundaries (register PROC-52) |
| GF-order | Corrected event ordering | a candidate for separate approval | superseded | the owner's input event order, 2026-11-12, amends ADR-003 (notes `decisions/`, landed from claude/adr-003-input-order) |
| GF012-013 | Optional semantic hooks | accessibility optional metadata; a help-overview layer | superseded | every stock control publishes semantics by default (August round A1A, stage A); the help overlay is the owner's open design (RB-help) |
| GF014-016 | DML | DML authoritative; then the Web.Forms HTML profile (2026-08-10) | superseded | forms are XML (register CORE-49) |
| GF017 | Ownership | tree ownership plus reference counting; generational ABI handles | implemented | `Control::Ptr`; C ABI handles |
| GF018-019 | Style backplane and control plane | two planes | implemented | window backplane |
| GF020 | Guarded subproject | a subdirectory of File Manager | superseded | separate repositories (register REL-36) |

### Accessibility and text foundation, round 001 (August 2026)

Raw: `archive/planning-interview/GUI_FORMS_ACCESSIBILITY_AND_TEXT_ROUND_001.md`. The owner accepted each
recommendation except where overridden (2026-08-05).

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| A1 | Shipping obligation | A: every stock control has native semantics by default | implemented | stage A gate on three hosts |
| A2 | Linux | A: the AT-SPI2 D-Bus contract | implemented | stage A Linux publication |
| A3 | Publisher lifetime | A: the semantic graph always exists | implemented | stage A |
| A4 | Very large virtual folders | A: the full logical collection with stable IDs | open | verify (a File Manager item) |
| A5 | Visual versus task order | A: an explicit task-order graph | open | verify |
| A6 | System accommodations | A | implemented | preference signal (T5-Q7); high contrast (look ledger T10) |
| T1 | Shaping | B (parsed from "TB"): HarfBuzz everywhere | superseded | STXlib's shaper (register CORE-60) |
| T2 | Glyph rasterisation | C: FreeType everywhere | superseded | STXlib's text stack (CORE-60) |
| T3 | ClearType | A, mapped to FreeType profiles | superseded | with T2 |
| T4 | Consistency | B: exact geometry for a pinned font pack | implemented | font face identity and font pack (CORE-64) |
| T5 | Large text | A: text scale participates in measurement | open | verify |
| T6 | Browser mockups | A: evidence of hierarchy only | implemented | the rule the later looks followed |
| AT-sysui | Host system-ui | revised: never; bundle Portsmouth Rapids and a body face | implemented | interface and content font split (CORE-62) |

### Plan Paint icon production (notes branch plan-paint, 2026-10-20)

Raw: notes `origin/plan-paint` `interviews/icon-editor/` (not moved: a separate line). Given: broad icon production,
no layers, keep the classic ribbon, no proprietary replication. The owner chose B for Q03 and Q04 and A for the rest;
evidence: projects `archive/plan-paint/icon-capability-study/remaining-audit.md` (2026-10-21, release v1.1.225).
Register APP-PP-10.

| ID | Question | Owner's answer | Status | Evidence or successor |
|---|---|---|---|---|
| Q01, Q02, Q05 to Q23, Q25, Q26 | Commands, sizes, profiles, sources, protection, alpha, stamps, effects, shadows, states, transforms, comparison, sheets, validation, library, files, batch, collisions, normalisation, operations, strips, SVG, external apps | A (each as recommended) | implemented | remaining-audit.md, one row per question |
| Q03 | Indexed colour | B: true palette and index editing | implemented | indexed_canvas_contracts, icon_palette_contracts |
| Q04 | Palette control | B: shared batch palette, palette files | implemented | GPL import and export, shared batch palette |
| Q24 | Platforms | A: ICO and PNG first; ICNS later | implemented | ICNS outside the accepted scope |
| Q27 | Resource extraction | A: defer; note: "is a second program ie resource hacker that could embed us as an inline editor but beyond scope of plan paint" | implemented | deferred as asked |
| Q28 | Ribbon rendering | A; note: "this is temporary. eventually we will do a plan paint retool to gui.forms stable paradigm." | implemented | Plan Paint moved onto gf::Ribbon (2026-11-09) and the look integration |
