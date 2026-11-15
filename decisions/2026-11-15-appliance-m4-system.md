# Appliance M4 system side: owner choices and downloads (2026-11-15)

From sb2's hand-in (`claude/appliance-m4-system` da43c8d,
`claude/appliance-surface` d2f89ab).

## Owner

- **Package signing key:** options were the owner holding the Ed25519 private
  key offline (recommended) or the key on the M4 with the integrator signing
  builds. **Answer: on the M4.** The key is generated on the M4, kept off the
  synced trees (under `/Volumes/Storage/stxlib_workers/keys/`, mode 0600),
  never committed or copied off the M4; its public half goes into the
  read-only root. The trade (anyone with access to the M4 can sign updates
  every appliance accepts) was stated in the question.
- **Download approved:** FreeBSD 15.2-BETA1 amd64 `base.txz` (166,373,148 B,
  Last-Modified 2026-11-06 04:49:11 GMT) and `MANIFEST` (1,043 B) from
  <https://download.freebsd.org/releases/amd64/amd64/15.2-BETA1/>, to the M4's
  `/Volumes/Storage/stxlib_workers/appliance/amd64/`, checked against
  MANIFEST's SHA-256.

## Coordinator (technical, within the C2 design)

- `/data` grows to the medium at first boot (sb2's recommendation).
- Root slot size comes from measurements in the granted M4 block (64 MiB
  until then).
- Whether Homebrew's x86 OVMF firmware is on the M4 is checked by the
  integrator in that block, not assumed.
- vm.overcommit is left at FreeBSD's default 0; mimalloc reads it backwards
  (smi's audit B4), handled on the mimalloc side.
