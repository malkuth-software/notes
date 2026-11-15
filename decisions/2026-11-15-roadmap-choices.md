# Owner decisions, 2026-11-15: the 1.0 roadmap's choices

Asked one by one from `planning/ROADMAP-1.0.md` section 6, in chat on
2026-11-15. Each line gives the option the owner chose (their selection in
the question dialog); free-text answers are quoted.

STXlib core:
1. D8, allocation: a named result at the call (out_of_memory, nothing
   changed), as coded. (recommended)
2. D9, numeric text: locale-free, as coded; NaN spelled `nan` whatever its
   sign. (recommended)
3. D10, mathematics: float correctly rounded, proved; double within 0.51
   ulp, proved. (recommended)
4. D14, errors: our failure kind plus the host's original code kept for
   diagnosis. (recommended)
5. D15, owned containers and strings at GUI.Forms' C++ surface: **before
   1.0** (not the recommendation, which was 1.1). STXlib's own containers,
   strings and ownership pointers replace std::vector, std::string and
   std::shared_ptr at GUI.Forms' C++ surface before 1.0. This widens the
   roadmap substantially and changes the A2-4 "narrow" scope for those types;
   to be planned with the GUI.Forms coordinator.
6. Futures: a task-and-result facility over the pool, after 1.0.
   (recommended)
7. The user's locale: stays with GUI.Forms' hosts; STXlib locale-free.
   (recommended)
8. GUI.Forms' Linux C++ library: move to libc++ 22 like every other host.
   (recommended; GUI.Forms' build, so its coordinator carries it out)
9. Unicode case folding: **simple folding before 1.0** (not the
   recommendation, which was to defer). Needs a download of one Unicode
   version's tables, asked separately with file, source and size.
10. Public result and state shapes: tagged unions behind named factories and
    queries; private code may use std::variant. (recommended)
11. The host allocator in stxlib_state: recorded as an exception in AGENTS.
    (recommended)
12. Data outside stxlib_state: documented write-once memos only; mutable
    shared data never. (recommended)
13. stx_btree's audit findings: the owner answered "we are the source??
    where else is it living? it lives with us. we fix it. i am not sure
    those are defects. discuss them with me." Applied so far: STXlib's copy
    is stx_btree's source; PROVENANCE records its origin only. Whether the
    findings are defects is being discussed.
14. The C kernel shim: house-style sections 1-10 bind, with a short C
    profile for section 11. (recommended)

The appliance image:
15. Its own screen: the foreground target only; configuration and status on
    the web page. (recommended)
16. The supervisor's runtime for 1.0: FreeBSD libc with our libc++, as built;
    the own runtime after 1.0. (recommended; departs from 2026-11-13 by the
    mission constraint)

13, settled after discussion: the coordinator explained that `chain_link`'s
recursion depth reaches about n/2 only for large, heavily skewed weights (a
house-style rule break with a remote stack overflow), and that the size
products overflow only beyond about 4 billion keys on 64-bit targets, where
memory runs out first and is reported as a named result. The owner:

> Fix both, as nits

Applied: both are fixed in STXlib (the source): `chain_link` iterative with
an explicit stack, the products checked, and a stated maximum key count or
working size refused before allocating. Audit A reclassifies A1 and A2 as
nits.

The appliance image, continued:
17. Display and input: FreeBSD's stock framebuffer, VT and evdev, opened at
    boot only to the foreground target's group. (recommended)
18. Trusted keys: Ed25519 public keys built into the read-only root.
    (recommended)
19. Boot gate: **measure only** in 1.0, times recorded, no gate (not the
    recommendation, which was loader start to first frame within 1 s).
20. The GUI.Forms gate: met by a test foreground target drawing through
    STXlib's display interface; the coordinator asks GUI.Forms' coordinator
    now for the FreeBSD framebuffer host adapter. (recommended)
24. No pf: nothing listens beyond the declared set, checked at build.
    (recommended; new from sb2's surface revision)
25. Transport: HTTPS, with one SNTP query at boot to set the clock (the Pi
    has no RTC); packages signed either way. (recommended; new from sb2)

Settled by the mission constraint, as answered:
21. The own runtime: the owner chose to decide now, for after 1.0:
    - D5 = 1: our own minimal C runtime in house-style C++;
    - D6 = 1: libc++'s header-only slice only.
22. D16, the label "verified": "none. it conforms to house styles." STXlib
    makes no "verified" claim before 1.0; its claim is conformance to the
    house style (and each specific check names its own property and proof).
23. D17, the trust chain: after 1.0. (recommended)

The Unicode tables for simple case folding (choice 9): asked to download
Unicode 18.0.0's `CaseFolding.txt` from
https://www.unicode.org/Public/18.0.0/ucd/CaseFolding.txt (size unconfirmed
at the time; the server reported a compressed transfer):

> Download it

Done by the coordinator into its own new folder
`research/unicode-18.0.0/CaseFolding.txt`: 88,776 bytes, SHA-256
a004797658a457bec4dc11683e39f69249ea3b595b752dbea6721c4c9f587b0d, header
"CaseFolding-18.0.0.txt, Date: 2026-02-03", 1,533 simple (C and S) mappings.
Unicode publishes no signature for it. The Unicode data files' licence (the
Unicode License v3) is recorded in PROVENANCE when STXlib takes it.
