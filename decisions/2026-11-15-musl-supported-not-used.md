# musl: supported, not used (2026-11-15)

The owner: "so, we run on musl. but we do not run on musl. figure out what i
mean by this." (Following "we run everywhere ... because we are the sanitary
barrier" on 2026-11-13, and today's priority on GUI.Forms.)

Coordinator's reading, stated to the owner for correction:
- **We run on musl:** STXlib is portable to musl. It must build and work there;
  a musl defect is a real defect and gets fixed. musl stays in CI.
- **We do not run on musl:** neither STXlib's own work nor GUI.Forms lives on
  musl. It is not a platform we develop on, ship GUI.Forms on, or schedule
  around. So musl never drives a dedicated round, never blocks a push or
  GUI.Forms' pin, and its fixes ride the next ordinary round.
- In practice: the linux-musl CI job is advisory. The gating hosts are macOS
  (the M4), glibc, Windows, FreeBSD and the web.
- First application: sb1's musl stack fix (claude/musl-stack 23576ed) waits
  for the next ordinary round instead of a build of its own.

## The owner's follow-up: "who is inside stx? who is outside stx?"

- **Inside:** GUI.Forms and the programs built on it, which run on STXlib's
  owned vocabulary, failure records and platform layer, and STXlib's own
  core (vocabulary, algorithms, math, state).
- **Outside:** every host STXlib faces: the C libraries (glibc, musl,
  FreeBSD's libc, Windows' UCRT), the kernels, the C++ runtimes (libc++,
  libcxxrt), the toolchains, and vendored code.

So: STXlib runs on musl (its hosted layer faces musl as one more outside
host), and the inside does not run on musl: nothing inside sees which C
library is underneath. A musl defect is the hosted layer's business, fixed
in `src/hosted/` and never reaching GUI.Forms; musl work never sets
GUI.Forms' schedule. The musl CI job stays advisory, as above.

**Superseded** the same day by `2026-11-15-boundary-sideloading.md`: musl CI
gates again; STXlib sideloads alongside musl like any host C library.
