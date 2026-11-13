# A0: moving stx_auxlib into STXlib

Draft of 2026-11-13 by seat sb1 (boundary), refreshed the same day against
GUI.Forms cp31. It is STXlib's own record: STXlib owns stx_auxlib's
succession and GUI.Forms owns the use (owner, 2026-11-13, STXlib notes
`decisions/2026-11-13-succession-and-command.md`). It is sent to the
GUI.Forms coordinator with the inventory and the shadowing design. It
stands alone: every fact names the commit it was read at. Recommendations
are this draft's; nothing here is decided until the owner answers, or, for
M3, the GUI.Forms coordinator (who has: section 6).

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
| stx_auxlib | `08c8132d41a8b210dd8dfda34b13d8da81b09e79` (main) and `3d9bed2b99db16fc16541a0ee9abf35b2523d5de` (branch `claude/stx-btree-sequence-tree`) | 2026-11-02; 2026-11-13 | the STXlib workspace's read-only reference clone |
| GUI.Forms | `491156eac71497fab7c0577187034ce010474eba` (PR #482 head: cp29, cp30, cp31) | 2026-11-13 | git objects only, in `~/Developer/gui_forms_workers/integration/gui_forms` |
| GUI.Forms | `b1313f3896f407cba7dd31e867901fc6d9301aa0` (origin/main, cp28), an ancestor of the above | 2026-11-11 | the same |
| stx | `1f5c6f54ef474c3abfc2db2aa4331aaf1ba807f6` (GUI.Forms' `stx.lock`, unchanged at cp31) | 2026-11-08 | a GUI.Forms worker's clone (`gui_forms_workers/w8/stx`), git objects only |

**Snapshot note.** The first draft read cp28 (`b1313f389`); the commit first
named for this work, `2fe87fd9b` (2026-10-29), was a stale local `main` and
predates every stx_auxlib pin. Section 2.2 is now at cp31; section 2.3 keeps
what cp28 showed, because the change between them is the finding.

### 2.1 What stx_auxlib holds (08c8132, and 3d9bed2 on top)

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
- **On the branch only** (`08c8132..3d9bed2`, two commits: `154fda1`, the
  sequence tree and RowHeightIndex with the proved invariants as tests, and
  `3d9bed2`, an O(1) measured-row count): `btree/include/stx_btree/sequence_tree.hpp`
  (2,312 lines), `btree/include/stx_btree/row_height_index.hpp` (198),
  `btree/tests/sequence_tree_test.cpp` and `sequence_tree_exhaustive_test.cpp`
  (the exhaustive small-scope check; `--scope full` by hand), the study
  `btree/docs/ORDER_STATISTIC_RESEARCH.md` (1,326 lines), and 15 lines of
  CMake for the two tests. The two headers include only stx_btree's
  `page_allocator.hpp` and standard headers; they call no host service
  beyond the global aligned `operator new` and `std::abort`. A further
  research commit, `51f05da` (branch `claude/btree-order-statistic-research`),
  runs the package's RowHeightIndex in the study's bench; GUI.Forms does not
  pin it.
- **Verification**: six builds per change (plain, mimalloc secure, UBSan,
  ASan with UBSan, TSan, integer checks), the 2x performance bench,
  ownership death tests, conformance references (the thread pool's C
  original, PRV's JavaScript original, Python references), the sin/cos
  certificate, and on the branch the sequence tree's exhaustive check.
- **Its public headers use `std::` types**: `std::string`, `std::vector`,
  `std::span`, `std::variant`, `std::unique_ptr`, `std::chrono` and
  `std::source_location` appear in 19 of its 21 headers at `08c8132` (only
  `math.hpp` has none, `desktop.hpp` and `simd.hpp` one each); the new
  `row_height_index.hpp` takes `std::span<const HeightUnits>`. STXlib's
  guardrail forbids any `std::` type in a public header, so every signature
  changes on the way in, while most implementation bodies can stay.

### 2.2 How GUI.Forms consumes stx_auxlib at cp31 (491156eac)

GUI.Forms now consumes stx_auxlib **twice, at two commits:**

1. **Directly, for stx_btree's row index.** GUI.Forms has its own
   `stx_auxlib.lock` again, at `3d9bed2` (added by `2110d82db`, "RowHeightIndex:
   adapt stx_btree's sequence tree from stx_auxlib"). The lock's comment says
   it is for "only stx_btree's header-only sequence tree and RowHeightIndex",
   that stx's lock "is kept equal to this one while both have one", and that
   stx stays at `08c8132` until stx_auxlib main takes `3d9bed2`.
   - **Build:** `cmake/StxAuxlib.cmake` (included from `CMakeLists.txt`
     195-198) fetches the commit with FetchContent and never runs
     stx_auxlib's CMake. It sets `GUI_FORMS_STX_BTREE_INCLUDE_DIR` and
     `GUI_FORMS_STX_AUXLIB_SOURCE_DIR`. A local checkout replaces the commit
     with `-DFETCHCONTENT_SOURCE_DIR_GUI_FORMS_STX_AUXLIB=<dir>`, which
     `cmake/Stx.cmake` also passes to the stx package.
   - **Target:** `gui_forms_controls` only, as a `SYSTEM PRIVATE` include
     directory (`CMakeLists.txt` about line 1164); also
     `gui_forms_row_height_index_tests` (4380-4383). The licence is installed
     beside GUI.Forms' (5994-5995). No library is linked: the code is header
     templates.
   - **Code:** one adapter, `src/controls/collections/row_height_index.hpp`
     and `.cpp`, over `stx_btree::RowHeightIndex<>`, using `HeightUnits`,
     `RowCount`, `RowIndex`, `RowState`, `RowExtent`, `extent_of`,
     `set_heights` (a `std::span`) and `check_invariants`. Its users are
     `src/controls/panel/tree_list_view/tree_list_view.cpp` and
     `src/controls/virtual_rows_view/virtual_rows_view.cpp`. No public header
     includes stx_btree; two comments name it
     (`include/gui_forms/controls/virtual_rows_view.hpp:178`,
     `src/core/collections/order_statistic_tree.hpp:18`).
2. **Through stx, for the SIMD level,** unchanged from cp28: `stx.lock`
   (`1f5c6f54`) builds the stx package; stx's own `stx_auxlib.lock`
   (`08c8132`) and `cmake/StxAuxlib.cmake` compile six stx_auxlib sources
   (`src/simd.cpp`, `src/unicode.cpp`, `src/hosted/clocks.cpp`,
   `src/hosted/environment.cpp`, `src/hosted/environment_<host>.cpp`,
   `src/hosted/threads.cpp`) into `stx_auxlib::simd`, read by stx_conv's
   lane dispatch (`stx_conv/src/lane_dispatch.cpp`,
   `stx_auxlib::simd::selected_level()`).

So one GUI.Forms build holds two stx_auxlib commits: `08c8132` compiled
inside the stx package, and `3d9bed2`'s headers inside `gui_forms_controls`.
They do not collide today (different files, no shared symbols: the btree
headers are templates and `3d9bed2` leaves the SIMD sources as they were),
but the lock's own rule, "kept equal", does not hold, and `3d9bed2` is not
on stx_auxlib main. The research clone shows it on the remote branch
`claude/stx-btree-sequence-tree`; whether that branch is still on GitHub,
which GUI.Forms' CI fetch needs, is unconfirmed here (the coordinator reports
it as not pushed).

GUI.Forms' other code still calls the host directly; the A0 inventory
(`planning/stages/A0-inventory.md`) lists those calls. No `stx_auxlib`
reference was found in the lock files or CMake of the local clones of
plan-paint (`1f56e91`), swiftedit (`ebc8b77`), pocket-bible (`5c2b5f3`) or
template_harness (`629efdc`). PlaySuite was not checked.

### 2.3 What changed since cp28

At cp28 (`b1313f389`) GUI.Forms had no stx_auxlib pin of its own: it carried
`stx_auxlib.lock` and `cmake/StxAuxlib.cmake` from `76aeb9b0b` until
`38f888862` moved them into stx with the stx libraries, and only the SIMD
level reached it, through stx. The first draft's conclusion, "no
compatibility burden", rested on that and **no longer holds**.

**Consequence.** Two APIs now have consumers: the SIMD level (stx_conv, one
call) and stx_btree's `RowHeightIndex` (GUI.Forms, one private adapter in
`gui_forms_controls`). The migration must carry the sequence tree and
RowHeightIndex with their proofs, and give GUI.Forms a way off its direct
stx_auxlib pin. The burden is small and private: one adapter's includes and
the `std::span` in `set_heights` change, and nothing in GUI.Forms' public
headers or C ABI moves. GUI.Forms' broader adoption of STXlib (A2) is still
a move from direct host calls, not from stx_auxlib.

## 3. What moves, and how

### 3.1 Everything moves; two targets inside STXlib

STXlib takes all of stx_auxlib's content, including the `3d9bed2` stx_btree
additions, split by kind into two targets of one repository:

| Target | Holds | Depends on |
|---|---|---|
| `stxlib::boundary` | the owned vocabulary, the error record, call gates and trampolines, allocation ownership tags, and the interface modules under `src/hosted/<family>/` (ported from stx_auxlib's `src/hosted/`) | the host, through its interface modules only |
| `stxlib::algorithms` | math, BLAKE2s, precedence, voting, random generators and distributions, numeric text, civil calendar, UTF-8 and paths, SIMD level selection, stx_btree with the sequence tree and RowHeightIndex | `stxlib::boundary`'s vocabulary only; no host call |

The SIMD level reads an environment variable (`STX_SIMD_LEVEL`) and the CPU's
features; in STXlib both reads go through the boundary's interface modules,
and the choice itself is in `algorithms`. The sequence tree's allocation
(`page_allocator.hpp`, global aligned `operator new`) moves onto STXlib's
allocator and ownership tags, and its `std::abort` onto the boundary's fault
path; both are stx_btree adaptation points already (section 3.4).

mimalloc v3.5.3 moves to STXlib's `third_party/` with its PROVENANCE entry
and hashes unchanged. The conformance references, the sequence tree's
exhaustive check and `ORDER_STATISTIC_RESEARCH.md` move beside the modules
that use them.

### 3.2 Options for how the algorithms move (decision M1)

Unchanged by cp31; the stx_btree consumer makes option 1 stronger, since
GUI.Forms then takes the row index from the same target as everything else.

1. **Into STXlib as modules (the two targets above). Recommended.** One
   repository, one verification matrix, one pin. The algorithms target is
   host-free, so it is the first proof target (stage B1) and the
   freestanding form links it unchanged. It matches the owner's "replace".
2. **stx_auxlib kept as an algorithms library that STXlib re-exports.**
   stx_auxlib loses its hosted half and builds on STXlib's vocabulary;
   STXlib pins it. Two repositories in lockstep, a dependency in both
   directions, and two pins for GUI.Forms' build to keep equal (three while
   GUI.Forms keeps its direct stx_btree pin). Closer to the survey's
   original D1 option a ("split"), which the owner's "replace" superseded.
3. **As 1, but staged:** the hosted half moves now; the algorithms stay in
   stx_auxlib until GUI.Forms 1.0 has shipped, then move. Since cp31 this
   keeps GUI.Forms' direct stx_auxlib pin alive through 1.0.

### 3.3 Options for history (decision M2)

The copy point now has to include the stx_btree additions; which commit that
is depends on M5.

1. **Copy with provenance, at stx_auxlib's final commit. Recommended.** Each
   moved file is recorded in STXlib's `PROVENANCE.md` with its source path,
   commit and SHA-256: `08c8132` for everything, and for the six files of
   section 2.1 the commit M5 settles on (`3d9bed2`, or the main commit that
   takes it). stx_auxlib's history stays readable in stx_auxlib, which is
   archived, not deleted. Needs no new tool.
2. **Import with history** (git filter-repo, as stx was made from GUI.Forms).
   Keeps blame across the move; filter-repo is a download, asked first. The
   branch commits come with it only if the import is taken from a ref that
   contains them.

### 3.4 What changes on the way in

- Public signatures move to STXlib's owned vocabulary (no `std::` in
  `include/stxlib/`), RowHeightIndex's `set_heights` span among them.
  Implementations keep using the standard library inside.
- Host failures become the one error record (survey D14, still open; the
  recommendation stands provisionally).
- Each host capability reports whether it is supported (the platform layer
  deliverable); stx_auxlib's `CapabilityStatus::unsupported` is the model.
- The host families split further: POSIX into macOS, glibc, musl and
  (phase II) FreeBSD; Windows stays one family over UCRT.
- stx_btree's three "stx_auxlib adaptation" points (yield, mutex, fault) are
  re-pointed to STXlib, and the sequence tree's page allocation joins them.
- The six-build matrix, the 2x bench, the death tests, the math certificate
  and the sequence tree's exhaustive check become STXlib's gates (stage A1's
  gate already names the six-mode matrix and the 2x ceiling).

## 4. How the pins change

Staged so nothing in GUI.Forms or stx changes until STXlib can be pinned.
M3 is decided as option 1 (through the stx package), so GUI.Forms' direct
stx_auxlib pin ends at P2, when stx can hand it the row index:

| Stage | GUI.Forms | stx | stx_auxlib |
|---|---|---|---|
| **P0, now** | `stx.lock` at `1f5c6f54`; its own `stx_auxlib.lock` at `3d9bed2` (headers only, `gui_forms_controls`) | `stx_auxlib.lock` at `08c8132` | per M5: main takes `3d9bed2` and freezes there, or stays frozen at `08c8132` with the branch kept; fixes still land and are mirrored into STXlib |
| **P1, STXlib is pinnable** | unchanged | unchanged, or (M5 option 1) its `stx_auxlib.lock` moves to the main commit that took `3d9bed2`, and GUI.Forms' lock to the same, so the two are equal | unchanged |
| **P2, stx moves** | bumps `stx.lock` to the stx commit below (lockstep); **drops `stx_auxlib.lock` and `cmake/StxAuxlib.cmake`**; `gui_forms_controls` gets the row index from the stx package's `stxlib::algorithms`, and the adapter includes STXlib's header and passes STXlib's span | `stx_auxlib.lock` becomes `stxlib.lock`; `cmake/StxAuxlib.cmake` becomes `cmake/Stxlib.cmake`, builds STXlib's algorithms target (SIMD level and stx_btree) into the package and installs its headers; `lane_dispatch.cpp` includes `<stxlib/simd.hpp>` | no consumer left |
| **P3, A2 swap-in** (before the 1.0 handoff) | links STXlib's boundary and platform targets from the stx package and moves its direct host calls onto them, staged with its coordinator | carries STXlib's boundary target too | archived read-only, README pointing at STXlib (decision M4) |

P1 needs a GitHub repository for STXlib that the stx and GUI.Forms builds
can fetch at a commit; STXlib is a local repository today, and creating
`malkuth-software/stxlib` is an open owner decision in the STXlib desk.
The local overrides already in place (`FETCHCONTENT_SOURCE_DIR_GUI_FORMS_STX`,
and `cmake/Stx.cmake` passing GUI.Forms' stx_auxlib override on to the stx
package) are the model for lockstep development during P2 without commits.

### 4.1 How GUI.Forms gets STXlib (decision M3: decided, option 1)

The GUI.Forms coordinator chose **option 1, through the stx package**
(reported by the STXlib coordinator, 2026-11-13): stx pins STXlib, builds it
into the stx package, and GUI.Forms links the `stxlib::` targets from there.
One pin (`stx.lock`) decides every library under GUI.Forms, so STXlib under
stx_conv and STXlib under GUI.Forms cannot differ, and the CI cache key
already covers it. The option not taken was a GUI.Forms pin of its own,
which is what GUI.Forms has for stx_btree at cp31; option 1 retires it at P2.

### 4.2 Options for the stx_btree interim (decision M5, new)

`3d9bed2` carries a GUI.Forms build but is on a stx_auxlib branch, not main,
and GUI.Forms' lock and stx's lock differ. Until P2:

1. **stx_auxlib main takes `3d9bed2`; both locks move to that main commit.
   Recommended.** The branch is merged as stx_auxlib's last feature, main
   freezes there, stx bumps its `stx_auxlib.lock` to it in lockstep with
   GUI.Forms (the SIMD sources are unchanged, so stx_conv sees no
   difference), and GUI.Forms' lock is set equal. One stx_auxlib commit per
   build again, reachable from main, and STXlib copies from it (M2). Cost:
   a merge into stx_auxlib main and an stx bump, both pushes the owner
   allows.
2. **stx_auxlib main stays at `08c8132`; GUI.Forms keeps its branch pin until
   P2.** Nothing is pushed now; STXlib copies the six files from `3d9bed2`
   directly. Cost: a GUI.Forms build depends on a branch commit that a
   branch deletion or force-push would strand, and two stx_auxlib commits
   stay in one build until P2.
3. **GUI.Forms vendors the two headers** into its own tree until P2, and
   drops its stx_auxlib pin now. No dependency on a branch, but GUI.Forms
   carries stx_auxlib code and a copy to retire, against the direction that
   GUI.Forms takes libraries through stx.

Whose: stx_auxlib main is the succession's, so the owner; how GUI.Forms pins
in the interim is the use's, so the GUI.Forms coordinator, who would make
the matching change.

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
  system. Also GUI.Forms': the row-index adapter and its controls; only the
  tree under it moves. The inventory marks each direct call as one or the
  other.
- **With stx**: the stx libraries (stx_zlib, stx_png, stx_conv, stx_rtf2md,
  stx_vorbis, stx_skia) and the third-party text stack. Their own outward
  calls are outside this note; a later inventory of stx at its pin can add
  them.
- **The owner's earlier stx_auxlib decisions** (2026-10-31: mimalloc behind
  named calls, locale-free text, owned transcendental math, the frozen
  random algorithms, entropy failing closed, desktop services as
  capabilities) carry over as STXlib's.

## 6. Decisions

| # | Question | Options | Recommendation | Whose | State |
|---|---|---|---|---|---|
| M1 | How the algorithms move | 1 modules in STXlib; 2 stx_auxlib re-exported; 3 staged after 1.0 | **1** | the owner (STXlib owns the succession, `decisions/2026-11-13-succession-and-command.md`) | open |
| M2 | History | 1 copy with provenance at the final commit; 2 filter-repo import | **1** | the owner (STXlib owns the succession) | open |
| M3 | How GUI.Forms gets STXlib | 1 through the stx package; 2 its own pin | 1 | the GUI.Forms coordinator, under the owner's lockstep ruling | **decided: 1** |
| M4 | stx_auxlib after P2 | 1 archived read-only; 2 kept for other consumers | **1**, once no consumer pins it | the owner | open |
| M5 | stx_btree interim until P2 | 1 main takes `3d9bed2`, both locks equal; 2 GUI.Forms keeps the branch pin; 3 GUI.Forms vendors the headers | **1** | the owner (stx_auxlib main), with the GUI.Forms coordinator for its lock | new, open |

Also needed, already open on the STXlib desk: the GitHub repository for
STXlib (gates P1).

## 7. Risks

- **Signature churn.** Every stx_auxlib header changes (section 2.1). Two
  consumers feel it: stx_conv's SIMD call and GUI.Forms' row-index adapter
  (one private file pair, `set_heights`'s span and the include path).
- **A branch commit in a release build.** Until M5 is settled, GUI.Forms
  builds with `3d9bed2`, which is not on stx_auxlib main.
- **Lockstep drift.** Until P2, stx_auxlib fixes, including any to the
  sequence tree, must be mirrored into STXlib by hand; freezing features
  (section 4, P0) keeps that small.
- **Stale snapshot.** Section 2's GUI.Forms facts are at `491156eac`, a PR
  head not yet on main; the swap-in proposal (A2) must re-read GUI.Forms
  main when it is written.
