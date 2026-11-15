# STXlib is the boundary: sideloading alongside the host (2026-11-15)

## The owner's words

"we are the boundary. what happens outside us, no matter what absurd or
weird libc or os situation, we provide consistency within. and we do not
offload, where possible, to the outside. and we use libc to provide our needs
that we do not provide ourself. someone else can use the host platform libc.
we merely coexist. so i would not say \"on musl\". i would say \"sideloading
alongside musl, libc, etc\""

## What it settles

- **Consistency within:** whatever the host C library or OS does, STXlib's
  behaviour inside is the same. A host difference that leaks inside is a
  boundary defect, on every host STXlib supports, musl included.
- **No offloading where possible:** STXlib owns what it can own rather than
  depending on host behaviour, and uses libc only for what it does not
  provide itself. (Owner's correction, same day: "libc", not "the host C
  library"; the host platform's libc is what others in the process use.)
- **The host platform's libc only for host behaviour** (owner, same day: "we
  only facilitate the host platform libc for what we must- the host
  behavior."): STXlib reaches the host platform's libc only where the thing
  needed is the host's own behaviour (its OS services and facilities), and
  nowhere else. Order of preference: STXlib's own implementation; then libc
  for what STXlib does not provide; the host platform's libc only for host
  behaviour.
- **Coexistence:** other code in the process may use the host C library;
  STXlib sideloads alongside it (glibc, musl, FreeBSD's libc, UCRT) and does
  not take it over.
- **Language:** STXlib "sideloads alongside" a host C library, never "runs
  on" one. Docs are worded that way.

## What it changes

- Supersedes the "musl CI advisory" reading in
  `2026-11-15-musl-supported-not-used.md`: musl is a host STXlib sideloads
  alongside like the others, and its CI job gates again.
- The musl stack-capture regression is fixed by owning the capability, not
  by a musl branch: STXlib records each thread's stack bounds itself on a
  non-failure path, and the reporter's frame walk uses those, with no host
  query at failure time, the same on every POSIX host.
