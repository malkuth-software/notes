# Owner answers in the mimalloc thread, 2026-11-15

Recorded by the seat smi. Each entry gives the option the owner picked or
their words quoted exactly. Text outside quotation marks is the seat's
summary, not the owner's words. The coordinator records these in
`notes/decisions/`.

1. **Download.** Picked "Release source tarball (Recommended)":
   `mimalloc-v3.6.1-source.tar.gz`, 1,579,209 bytes, from GitHub releases.
2. **Q1, environment.** Picked "MI_NO_GETENV (Recommended)".
3. **Q2, TLS model.** First answer: "explain this and these options
   better." After the explanation, picked "local-dynamic always
   (Recommended)".
4. **Q3, cancellation.** Picked "Block cancellation (Recommended)":
   `pthread_setcancelstate` around the allocator calls in `allocator.cpp`
   (sb3), `-fno-exceptions` kept on mimalloc, and an upstream report
   asking for `sched_yield()`.
5. **Q4, memory settings.** Picked "Defect-avoiding set (Recommended)":
   - `MI_DEFAULT_PAGEMAP_COMMIT=1`;
   - `MI_DEFAULT_ARENA_MAX_OBJECT_SIZE=32768`;
   - `MI_NO_ALIGNED_HINT`;
   - `MI_DEFAULT_ARENA_EAGER_COMMIT=0` on FreeBSD;
   - `purge_delay` 0 at start-up;
   - THP left at upstream's default.
6. **Q5, large alignments.** Answered: "this is where we talk about
   changing mimalloc to support 4." Then, asked how to support alignments
   of 4 MiB and above, answered: "we edit our own mimalloc copy ourselves
   to harden it anyway. i would hope.  we adjust it with our own patchset.
   we use our own patched version."
7. **Patch form.** Picked "Patched tree + patch series (Recommended)":
   - `third_party/mimalloc` holds v3.6.1 with the patches applied;
   - numbered diffs live in `third_party/mimalloc-patches/`;
   - PROVENANCE records upstream's hashes, each patch's hash and the
     patched files' hashes;
   - a CI check reverse-applies the series and confirms the result is
     exactly upstream.
8. **First patch set.** Answered: "ask me in chat with more of an
   explanation". Pending; the question is asked in chat.
9. **First patch set**, after the explanation in chat: "I want to fix the
   three unfixed patches. I also want to close A4,C2.  its important that
   our allocator be rock-hard, so those five are not necessarily
   everything. if necessary, we could rewrite in house style our own
   entire copy of mimalloc to get the certainty we want on exactly what it
   is doing." Seat's reading: patches S1, E1, B4 and A4/C2 (one defect,
   upstream 66b6fd4c2) now. Further hardening is open, and an in-house
   rewrite is raised as a possibility, not ordered.
