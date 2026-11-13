# Owner decisions, 2026-11-13: appliance strip-down; ESBMC from its zip

Given in chat to the STXlib coordinator on 2026-11-13, after the C1 stock
boot baseline (11.66 s with the loader countdown skipped, about 6 s of it
in stock userland up to the login prompt). The quoted text is the owner's
words; the list under it is how the plan applies them, open to the owner's
correction.

> we'll want to strip down, compile the kernel smaller, strip down userland,
> theres no login in our context so its a non-issue. you can use the zip.

Applied:
- **Kernel:** compiled smaller. The minimal configuration (`STXLIB-VM`, and
  later one per reference board) is cut to what the appliance needs; size
  is measured and recorded with the boot time.
- **Userland:** stripped down to what the appliance runs: our PID 1 (Q1),
  the supervisor, and the services it is given. Stock rc and the login
  path go.
- **No login:** the appliance has no login prompt. The stock baseline's
  "userland to login" stage is not a target; the boot measurement ends at
  the supervisor's first frame (FORWARD_PROGRAMME deliverable 12).
- **ESBMC:** fetched as its standalone release, `esbmc-macos.zip`, v8.6,
  from github.com/esbmc/esbmc/releases (12,940,049 bytes), not from
  Homebrew, whose dependencies would upgrade `fmt` under GUI.Forms' ccache.
