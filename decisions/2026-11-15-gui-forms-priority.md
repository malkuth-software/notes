# Mission priority: support for GUI.Forms; C mimalloc dropped (2026-11-15)

## The owner's words

"the pi4 first boot will come later. ive decided our mission priority is
support for gui.forms. since we no longer use the c mimalloc, and we will no
longer incorporate it, i dont think it applies." (The last sentence answered
the open mimalloc items: the nine further hardening candidates and the four
drafted upstream reports.)

## How the coordinator applies it

- **Priority:** STXlib's work is ordered by what GUI.Forms needs. The
  coordinator asks the GUI.Forms coordinator for its needs, ranked, and
  schedules seats from that list.
- **Pi 4 first boot:** deferred; `PI4_FIRST_BOOT.txt` stays for later.
- **Appliance:** sb2 finishes and hands in the body it is building now (it
  carries the surface interface GUI.Forms asked for); further appliance work
  waits until GUI.Forms needs it.
- **C mimalloc:** no longer used and no longer incorporated. stx_minmallocpp
  is the allocator; the host backend stays for sanitizer and integer-check
  builds. The vendored `third_party/mimalloc`, its patch series and check,
  the mimalloc backend and its build option, its PROVENANCE entries, and the
  AGENTS.md mimalloc exception are removed in the next round. The nine
  hardening candidates and the upstream reports lapse.
