# Owner decision, 2026-11-13: D13, files and paths

Asked after A1 batch 2b (files and paths) ported stx_auxlib's current
behaviour, which rejects host names that are not valid Unicode and has one
durability level (`planning/DECISION_SURVEY.md`, D13):

> Carry losslessly

Applied: D13 option a.
- Binary I/O only.
- Named durability levels: none, ordered, durable (the last including the
  directory's own flush after a rename; `F_FULLFSYNC` on macOS,
  `FlushFileBuffers` on Windows).
- Atomic replace is a capability that reports whether it is atomic on this
  host.
- Paths stay the owned UTF-8 type. Host names that are not valid Unicode are
  carried losslessly: WTF-8 for Windows' unpaired surrogates, and an escape
  for invalid POSIX bytes. No real file is unreachable.
- Batch 2b's rejection of such names and its single durability level are
  replaced in sb1's next batch.
