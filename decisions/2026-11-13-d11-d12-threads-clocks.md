# Owner decisions, 2026-11-13: D11 threads, D12 clocks and time zones

Asked after A1 batch 2c ported stx_auxlib's current thread and local-time
behaviour (`planning/DECISION_SURVEY.md`, D11 and D12):

> accepted and accepted. default stack size for us is 4MB.

Applied:
- **D11 = b, with a 4 MiB default.** Every thread gets a guard page. Callers
  may state a stack size; those who do not get STXlib's documented default
  of 4 MiB (4,194,304 bytes), stated in the API, on every host. No
  thread-local storage with a non-trivial destructor in our code; per-thread
  state is an explicit context. Recursive locking is a defect, trapped in
  check builds. Waits take a named predicate (no lambdas).
- **D12 = a.** Two named clocks: "interval" (stops during suspend) and
  "elapsed" (continues), each reporting whether this host supports it. Time
  zones come from an IANA database compiled into STXlib; the host supplies
  only the zone's name, so local times are identical on every host and in
  the freestanding form. The database is a download, asked separately with
  file, source and size, and it needs an update policy.

## The tzdata download (later the same day)

Asked to download IANA tzdata 2026f (the current release,
`tzdata2026f.tar.gz` from data.iana.org/time-zones/releases/, 483,310
bytes):

> Download it

Done by the coordinator onto the laptop, into its own new folder
`research/tzdata-2026f/` (archive and unpacked source), with its `.asc`
signature (833 bytes). SHA-256 of the archive:
01b4a91cec5167ed48c11e8ab78f2048cead78ce94b0cafcad0ae8c5a3044d3d. The
signature is unchecked (no gpg on the laptop). tzdata is in the public
domain (its LICENSE). STXlib takes it with provenance; the update policy is
still to be proposed.

## The tzdata update policy (later the same day)

Asked whether to adopt sb1's proposal `tools/TZDATA_POLICY.md` (batch 3b):

> Adopt it

Applied: the policy is adopted as written. A new IANA release is taken only
when its NEWS changes a zone's readings within WallTime's range; each one is
a download asked of the owner (files, source, sizes); it is unpacked
read-only in `research/`, copied unmodified with SHA-256s in PROVENANCE.md,
compiled by `tools/tzcompile.py` (which refuses tables that disagree with
the full expansion), checked by `tools/tzvectors.py` exhaustively at every
change point and against zic where available, built on every host family,
and pinned in one commit titled with the release. The file stops calling
itself a proposal.
