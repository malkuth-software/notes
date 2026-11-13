# A0: moving stx_auxlib into STXlib

Draft of 2026-11-13 by seat sb1 (boundary), STXlib's own record (STXlib owns the succession,
GUI.Forms owns the use: owner, 2026-11-13), sent to the GUI.Forms
coordinator. It stands alone: every fact names the commit it was read at.
Recommendations are this draft's; nothing here is decided until the owner,
or, for M3, the GUI.Forms coordinator, answers.

## 1. Why

The owner decided on 2026-11-13 that STXlib (the Standard Trustworthy
eXtended library, `stxlib`) **replaces** stx_auxlib: built in the
background, then swapped in (STXlib notes, `decisions/2026-11-13-survey-round-1.md`,
D1). Before GUI.Forms 1.0, STXlib delivers three things to GUI.Forms: the
owned boundary types, the platform layer, and exception shadowing in
development builds. This note says what of stx_auxlib moves, how, how the
pins change, and what stays where it is.

## 2. Facts

Sources, all read through git without touching a working tree:

| Repository | Commit | Date | Read from |
|---|---|---|---|
| stx_auxlib | `08c8132d41a8b210dd8dfda34b13d8da81b09e79` (main) | 2026-11-02 | the STXlib workspace's read-only reference clone |
| GUI.Forms | `b1313f3896f407cba7dd31e867901fc6d9301aa0` (origin/main as fetched in `~/Developer/gui_forms`) | 2026-11-11 | git objects only |
| stx | `1f5c6f54ef474c3abfc2db2aa4331aaf1ba807f6` (GUI.Forms' `stx.lock`) | 2026-11-08 | a GUI.Forms worker's clone (`gui_forms_workers/w8/stx`), git objects only |

**Snapshot note.** The commit named for this work, GUI.Forms `2fe87fd9b`
(2026-10-29), is the local `main` branch of `~/Developer/gui_forms`, which is
893 commits behind origin/main. It predates GUI.Forms' first stx_auxlib pin
(`76aeb9b0b`, 2026-11-02) and the move of the stx libraries out
(`38f888862`, 2026-11-03), so it cannot answer how the pin changes. This note
and the inventory use `b1313f389`; the inventory also reports `2fe87fd9b` for
comparison. Origin/main may itself have moved since the clone last fetched.

### 2.1 What stx_auxlib holds (08c8132)

- **Host services**, `src/hosted/` behind platform-free headers: memory
  (mimalloc v3.5.3 behind named calls, host malloc under sanitizers, a tag
  check mode), threads, thread pool, clocks, calendar's local-zone reading,
  files, environment, process exit and the fault handler, console, entropy,
  and the desktop capabilities (children, desktop opening, raw terminal,
  signal and console events). One backend per host family: `posix` or
  `windows`.
- **Owned algorithms**, host-free: transcendental math (with the proved
  sin/cos/tan reduction), BLAKE2s, the precedence chain, Preference Ranked
  Voting, random generators and distributions, locale-free numeric text,
  civil calendar arithmetic, UTF-8 handling, UTF-8 paths, the process SIMD
  level, and stx_btree (vendored from malkuth-software/stx_btree `461dda6`).
- **Verification**: six builds per change (plain, mimalloc secure, UBSan,
  ASan with UBSan, TSan, integer checks), the 2x performance bench,
  ownership death tests, conformance references (the thread pool's C
  original, PRV's JavaScript original, Python references), the sin/cos
  certificate.
- **Its public headers use `std::` types**: `std::string`, `std::vector`,
  `std::span`, `std::variant`, `std::unique_ptr`, `std::chrono` and
  `std::source_location` appear in 19 of its 21 headers (only `math.hpp` has
  none, `desktop.hpp` and `simd.hpp` one each). STXlib's guardrail forbids
  any `std::` type in a public header, so every signature changes on the way
  in, while most implementation bodies can stay.

### 2.2 How GUI.Forms consumes stx_auxlib today (b1313f389)

- **GUI.Forms has no stx_auxlib pin of its own.** Its only external pin for
  libraries is `stx.lock` (malkuth-software/stx `1f5c6f54`), built once into
  the stx package by `cmake/Stx.cmake` and linked.
- **stx pins stx_auxlib** in its own `stx_auxlib.lock` (`08c8132`), and its
  `cmake/StxAuxlib.cmake` compiles six stx_auxlib sources (`src/simd.cpp`,
  `src/unicode.cpp`, `src/hosted/clocks.cpp`, `src/hosted/environment.cpp`,
  `src/hosted/environment_<host>.cpp`, `src/hosted/threads.cpp`) into one
  target, `stx_auxlib::simd`, and installs only `simd.hpp`. stx_auxlib's own
  CMake build is never run.
- **The one live caller** is stx_conv's lane dispatch
  (`stx_conv/src/lane_dispatch.cpp`), which reads
  `stx_auxlib::simd::selected_level()`. stx_skia's `simd.hpp` follows the
  same tiers by comment only.
- **GUI.Forms' own code calls the host directly.** Two comments
  (`src/runtime/user_themes/theme_files.hpp:13`, `theme_files.cpp:175`)
  anticipate moving onto stx_auxlib; nothing else names it. The A0 inventory
  (`planning/stages/A0-inventory.md`) lists those direct calls.
- History: GUI.Forms carried `stx_auxlib.lock` and `cmake/StxAuxlib.cmake`
  from `76aeb9b0b` until `38f888862` moved them into stx with the stx
  libraries (both ancestors of `b1313f389`).
- No `stx_auxlib` reference was found in the lock files or CMake of the local
  clones of plan-paint (`1f56e91`), swiftedit (`ebc8b77`), pocket-bible
  (`5c2b5f3`) or template_harness (`629efdc`). PlaySuite was not checked.

**Consequence.** No program depends on stx_auxlib's API beyond the SIMD
level. The migration has no compatibility burden: GUI.Forms' adoption of
STXlib (A2) is a move from direct host calls, not from stx_auxlib.

## 3. What moves, and how

### 3.1 Everything moves; two targets inside STXlib

STXlib takes all of stx_auxlib's content, split by kind into two targets of
one repository:

| Target | Holds | Depends on |
|---|---|---|
| `stxlib::boundary` | the owned vocabulary, the error record, call gates and trampolines, allocation ownership tags, and the interface modules under `src/hosted/<family>/` (ported from stx_auxlib's `src/hosted/`) | the host, through its interface modules only |
| `stxlib::algorithms` | math, BLAKE2s, precedence, voting, random generators and distributions, numeric text, civil calendar, UTF-8 and paths, SIMD level selection, stx_btree | `stxlib::boundary`'s vocabulary only; no host call |

The SIMD level reads an environment variable (`STX_SIMD_LEVEL`) and the CPU's
features; in STXlib both reads go through the boundary's interface modules,
and the choice itself is in `algorithms`.

mimalloc v3.5.3 moves to STXlib's `third_party/` with its PROVENANCE entry
and hashes unchanged. The conformance references move beside the modules
that use them.

### 3.2 Options for how the algorithms move (decision M1)

1. **Into STXlib as modules (the two targets above). Recommended.** One
   repository, one verification matrix, one pin. The algorithms target is
   host-free, so it is the first proof target (stage B1) and the
   freestanding form links it unchanged. It matches the owner's "replace".
2. **stx_auxlib kept as an algorithms library that STXlib re-exports.**
   stx_auxlib loses its hosted half and builds on STXlib's vocabulary;
   STXlib pins it. Two repositories in lockstep, a dependency in both
   directions (stx_auxlib needs STXlib's vocabulary, STXlib re-exports
   stx_auxlib), and two pins for GUI.Forms' build to keep equal. Closer to
   the survey's original D1 option a ("split"), which the owner's "replace"
   superseded.
3. **As 1, but staged:** the hosted half moves now; the algorithms stay in
   stx_auxlib until GUI.Forms 1.0 has shipped, then move. Keeps stx_auxlib
   alive through 1.0 for a part GUI.Forms does not call.

### 3.3 Options for history (decision M2)

1. **Copy at `08c8132` with provenance. Recommended.** Each moved file is
   recorded in STXlib's `PROVENANCE.md` with its source path, commit and
   SHA-256; stx_auxlib's history stays readable in stx_auxlib, which is
   archived, not deleted. Needs no new tool.
2. **Import with history** (git filter-repo, as stx was made from GUI.Forms).
   Keeps blame across the move; filter-repo is a download, asked first.

### 3.4 What changes on the way in

- Public signatures move to STXlib's owned vocabulary (no `std::` in
  `include/stxlib/`). Implementations keep using the standard library
  inside.
- Host failures become the one error record (survey D14, still open; the
  recommendation stands provisionally).
- Each host capability reports whether it is supported (the platform layer
  deliverable); stx_auxlib's `CapabilityStatus::unsupported` is the model.
- The host families split further: POSIX into macOS, glibc, musl and
  (phase II) FreeBSD; Windows stays one family over UCRT.
- stx_btree's three "stx_auxlib adaptation" points (yield, mutex, fault) are
  re-pointed to STXlib.
- The six-build matrix, the 2x bench, the death tests and the math
  certificate become STXlib's gates (stage A1's gate already names the
  six-mode matrix and the 2x ceiling).

## 4. How the pins change

Staged so nothing in GUI.Forms or stx changes until STXlib can be pinned:

| Stage | GUI.Forms | stx | stx_auxlib |
|---|---|---|---|
| **P0, now** | unchanged | unchanged (`stx_auxlib.lock` at `08c8132`) | frozen for features at `08c8132`; fixes still land and are mirrored into STXlib |
| **P1, STXlib is pinnable** | unchanged | unchanged | unchanged |
| **P2, stx moves** | bumps `stx.lock` to the stx commit below (lockstep) | `stx_auxlib.lock` becomes `stxlib.lock`; `cmake/StxAuxlib.cmake` becomes `cmake/Stxlib.cmake` and builds STXlib's SIMD level; `lane_dispatch.cpp` includes `<stxlib/simd.hpp>` | no consumer left |
| **P3, A2 swap-in** (before the 1.0 handoff) | links STXlib's boundary and platform targets (decision M3) and moves its direct host calls onto them, staged with its coordinator | carries STXlib if M3 is option 1 | archived read-only, README pointing at STXlib (decision M4) |

P1 needs a GitHub repository for STXlib that the stx and GUI.Forms builds
can fetch at a commit; STXlib is a local repository today, and creating
`malkuth-software/stxlib` is an open owner decision in the STXlib desk.

### 4.1 Options for how GUI.Forms gets STXlib (decision M3, the GUI.Forms coordinator's with the owner's lockstep ruling)

1. **Through the stx package. Recommended.** stx pins STXlib, builds it into
   the stx package, and GUI.Forms links the `stxlib::` targets from there.
   One pin (`stx.lock`) decides every library under GUI.Forms, so STXlib
   under stx_conv and STXlib under GUI.Forms cannot differ, and the CI cache
   key already covers it. Cost: a STXlib change reaches GUI.Forms through an
   stx bump; during the swap-in, `FETCHCONTENT_SOURCE_DIR_GUI_FORMS_STX` and
   an stx-side local override give lockstep development without commits.
2. **A GUI.Forms pin of its own** (`stxlib.lock` and `cmake/Stxlib.cmake`,
   as GUI.Forms had for stx_auxlib from `76aeb9b0b`), checked equal to stx's
   pin. Faster iteration, but two pins that a check must keep equal, and two
   builds of STXlib in one process unless one is suppressed.

## 5. What stays

- **With the toolchain**, as stx_auxlib already scopes it: exact
  `<cmath>` operations, `<cstring>` primitives, `<bit>`, `<numeric>`,
  `<algorithm>`, `std::atomic` and `std::chrono` arithmetic, inside
  implementations.
- **With GUI.Forms**: its host adapters, `src/host/<platform>/` (owner,
  2026-10-31, restated in stx_auxlib's AGENTS.md): windowing, input, the
  compositor, accessibility, clipboard and drag formats. STXlib's platform
  layer supplies the operating-system services those hosts and the rest of
  GUI.Forms call (files, paths, threads, clocks, environment, process,
  console, entropy, dynamic loading, executable location), not the window
  system. The inventory marks each direct call as one or the other.
- **With stx**: the stx libraries (stx_zlib, stx_png, stx_conv, stx_rtf2md,
  stx_vorbis, stx_skia) and the third-party text stack. Their own outward
  calls are outside this note; a later inventory of stx at its pin can add
  them.
- **The owner's earlier stx_auxlib decisions** (2026-10-31: mimalloc behind
  named calls, locale-free text, owned transcendental math, the frozen
  random algorithms, entropy failing closed, desktop services as
  capabilities) carry over as STXlib's.

## 6. Decisions asked

| # | Question | Options | Recommendation | Whose |
|---|---|---|---|---|
| M1 | How the algorithms move | 1 modules in STXlib; 2 stx_auxlib re-exported; 3 staged after 1.0 | **1** | the owner (STXlib owns the succession, `decisions/2026-11-13-succession-and-command.md`) |
| M2 | History | 1 copy with provenance; 2 filter-repo import | **1** | the owner (STXlib owns the succession) |
| M3 | How GUI.Forms gets STXlib | 1 through the stx package; 2 its own pin | **1** | the GUI.Forms coordinator, under the owner's lockstep ruling |
| M4 | stx_auxlib after P2 | 1 archived read-only; 2 kept for other consumers | **1**, once no consumer pins it | the owner |

Also needed, already open on the STXlib desk: the GitHub repository for
STXlib (gates P1).

## 7. Risks

- **Signature churn.** Every stx_auxlib header changes (section 2.1); only
  stx_conv's SIMD call has a consumer today, so the churn is internal.
- **Lockstep drift.** Until P2, stx_auxlib fixes must be mirrored into
  STXlib by hand; freezing features at `08c8132` keeps that small.
- **Stale snapshot.** Section 2's GUI.Forms facts are at `b1313f389`; the
  swap-in proposal (A2) must re-read GUI.Forms main when it is written.
