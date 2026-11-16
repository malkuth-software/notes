# Owned vocabulary: ordinary copies (2026-11-16)

Owner (relayed by the GUI.Forms coordinator, recorded in its
DECISIONS_2026-11-16.md): "copying is simply creating a new string and setting
its contents to the content of the old string" and "well thats an allocation
problem. not a copy poblem."

Utf8String and the owned containers whose copy was deleted (Vector and the
rest) get ordinary noexcept copy operations; an allocation a copy cannot have
is handled by the allocator's policy (fail fast), not reported by the copy.
copy() and copy_of() keep returning Result for callers that handle exhaustion.
Q1 (Status/Result from public allocating operations) still applies. Assigned
to sb1 (claude/vocab-copy). Unblocks GUI.Forms D15 V3.
