# Owner decision, 2026-11-13: STXlib runs everywhere; musl stays

Given in chat to the STXlib coordinator on 2026-11-13. The coordinator had
asked whether to drop the Linux musl profile, and reported that GUI.Forms'
Linux test VM on the M4 is Alpine (musl). The quoted text is the owner's
words; the list under it is how the plan applies them, open to the owner's
correction.

> so, yes. we do run on musl. we run everywhere, and because we are the
> sanitary barrier, care about nothing. immune. in our own lane.
> flourishing. the bsd actually also facilitates one more boundary- the
> claim we can run on bsd. that's a rare claim for a windowing toolkit.
> sure. we can install that.

Applied:
- **Run everywhere.** STXlib supports every host its families cover: macOS,
  Linux with glibc, Linux with musl, Windows (UCRT) and FreeBSD (hosted). It
  is the sanitary barrier, so what lies underneath does not leak through to
  GUI.Forms. The musl profile stays (FORWARD_PROGRAMME section 4, unchanged).
- **FreeBSD hosted is a claim for GUI.Forms.** STXlib's FreeBSD interface
  module lets GUI.Forms claim to run on BSD, which is rare for a windowing
  toolkit. GUI.Forms' window-system hosts on FreeBSD (X11, Wayland) remain
  GUI.Forms work; the claim is passed to its coordinator as a proposal.
  Phasing is unchanged (FreeBSD hosted is phase II in section 4) until the
  owner says otherwise.
- **llvm@21** (Homebrew, 21.1.8, keg-only, 321,735,174 bytes) is installed
  on the M4 so that the ESBMC 8.6 release runs.
