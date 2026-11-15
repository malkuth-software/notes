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

## sb2 builds the appliance itself (owner, same day)

Asked whether sb2 may build and test the appliance on the M4 itself, as the
stx_minmallocpp seat did, instead of each fix waiting for an integrator round.
**Answer: yes.** sb2 uses `bin/m4sbrun sb2` through the shared slot and GUI
locks, merges sc2's web fixes into its own branch, and hands in an appliance
body that already builds and passes c2_m4, c2_web and the images; the
integrator then folds it once. The signing key stays on the M4, never copied
off or printed.

## Target ids (coordinator, technical)

sc2 found that nothing issues target ids, so the owner typed them and an id
could be reused after a delete; each target runs as uid 30000+id, so a reused
id would inherit the old target's files. Decision: the supervisor issues ids
(the lowest never used, recorded on /data, never reused); deleting a target
removes its /data/targets/<name> folder; the web form shows the id read-only.
