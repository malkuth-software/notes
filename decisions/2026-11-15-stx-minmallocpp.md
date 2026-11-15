# stx_minmallocpp: STXlib's own allocator (2026-11-15)

stx_minmallocpp is the owner's house-style C++ conversion of mimalloc (seat
stx_minmallocpp, branch claude/stx-minmallocpp 5f72a3c; design and reviews in
`planning/stx_minmallocpp/`). Passed on the M4 (macOS arm64): whole suite
Debug/Release with it as backend, TSan, ASan+UBSan, integer sanitizers
accepted on macOS, exhaustive arithmetic tests, symbol check. Never compiled
on Linux, FreeBSD or Windows before this.

## Default backend (owner)

Asked when it becomes the default (recommended: decide after all hosts). The
owner: "it is our best work. it is also the only proven house style
allocator. we are working on small calls and churn. i propose using CI for
linux and windows. we have the freebsd locally on a vm. we can test this. we
should immediately love it and make it our own. the coordinating sibling is
improving performance and will handle integrating any discovered bugs."

Coordinator's reading: stx_minmallocpp becomes STXlib's default allocator
backend now, in the next integration build; patched mimalloc stays available
as an option. CI tests it on Linux and Windows, the FreeBSD VM on the M4
tests FreeBSD. The stx_minmallocpp seat keeps improving small-call and churn
performance and fixes any defects the builds find.

## Licence notice (owner)

stx_minmallocpp carries mimalloc's MIT notice and credits its design origin
(recommended).

## Open, investigate by measurement

The thread-local access model in a shared library (TLS descriptors
recommended), measured on Linux.
