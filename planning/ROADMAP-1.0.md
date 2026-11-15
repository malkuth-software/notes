# STXlib: roadmap to 1.0

Coordinator, 2026-11-15. Built from the owner's mission constraint
(`decisions/2026-11-15-mission-constraint.md`), the three audits
(`audits/A-house-style.md`, `audits/B-std-capabilities.md`,
`audits/C-platform-variance.md`), the appliance scope
(`planning/stages/C-minimal-host.md`) and the round-5 survey
(`planning/SURVEY-round-5.md`). Choices are the owner's; they are listed in
section 6, recommendation first. Nothing below that depends on an open
choice starts before it is answered.

## 1. The mission, constrained

- **STXlib governs the standard library for GUI.Forms and the programs on
  it**: not only today's divergences, but every facility where host
  variance, failure reporting, exceptions, allocation or determinism make the
  toolchain's version unsafe to rely on. Pure, exactly specified, invariant
  facilities stay with the toolchain.
- **The appliance image** is a hardened utility machine for field terminals
  and industrial programs: registered targets (one foreground program, any
  number of servers), started from the drive or downloaded and updated,
  OpenWRT-like configuration on a web page, fast like Windows CE.
- **Verification before 1.0 is the useful minimum**: exhaustive checks where
  the domain allows, the census at every fold, targeted proofs of the
  modules written for them, and the bit-identity test on every host. Full
  formal verification, the trust chain and the own runtime are after 1.0.
- **GUI.Forms 1.0 takes from STXlib only** the failure path and the row
  heights (A2-4 narrow), with shadowing in development builds.

## 2. Where it stands

- stxlib main `87ddedd`, public, CI green on glibc, musl and Windows, bit
  identity frozen across hosts. Ready to fold: `claude/interfaces-a2-body`
  (`cda6fb1`, A2's STXlib side, wanted early by GUI.Forms) and
  `claude/interfaces-a3-prep` (`cfa04bb`).
- GUI.Forms switches to STXlib `e6c7d5e` in its cp33 (stx and the row
  index); its A2 coder writes against `A2-swap-in.md` section 0.
- Appliance C1 passes in the VM (boot to PID 1 in 0.19 s, A/B with
  fallback, failsafe with SSH, shim terminate); the Pi 4 image is built and
  untested on hardware.
- WIP branches paused: platform-rest (sc1), appliance-c2 (sb2),
  appliance-web (sc2), verification-b2-and-d (sb3).
- The audits found 3 house-style defects, 15 deviations, 21 nits; 15 ranked
  standard-library items (R1-R15); 11 ranked variance items (C1-C11) and 3
  corrections to STXlib's own code (K-1 to K-3).

## 3. Milestones to 1.0

Each milestone is one body of code per seat, handed in once and folded once
(cadence decision). The M4 belongs to GUI.Forms until its cp32 and cp33
merge; folds before then are short and requested.

**M0. Land what is written** (sbi, now, short folds)
- Fold a2-body, then a3-prep (exceptions on and off). Send the folded API to
  GUI.Forms.

**M1. Correct what the audits found** (sb1)
- Audit A's ranked fix list, ranks 1-16: the three defects (iterative
  `chain_link`; checked products in `optimal_tree.hpp`; the path size check
  before escaping), then the deviations (ICU type from its header, the
  thread-pool contract, the thread-state budget, working-byte limits, bounded
  `remove_tree`, `Buffer` adoption, cloexec, state shapes, lenient inputs).
  Needs Q2-Q4 (section 6).
- Audit C's corrections K-1 to K-3 (Windows processor groups, wrong comments,
  Windows sleep precision) and the MinGW printf switch (C10).
- Then one M4 batch replaces the audit's sampled evidence: the census at
  parser level, the no-exceptions check, clang-tidy.

**M2. Govern the standard library: the 1.0 cut** (sb1, sm1, sc1)
- R1 math completions: `sin`, `cos` as single functions, `exp2`, `expm1`,
  `log1p`, with certificates (sm1, alongside its region kernels).
- R2 and C5 ASCII classes and case mapping; R15 and C5 public UTF-8/16/32
  and WTF-8 transcoding (sb1).
- R3 text search on `TextView` (two-way, linear, no allocation) (sb1).
- R4 the governance check: forbidden names and headers as a tool offered to
  consumers; lock-free asserts; randomised-stability test builds (sb1).
- R5 a public frozen ordered map (stx_btree's, already ported) and R6 a
  deterministic heap and priority queue (sb1).
- C1 time for UI (interval-clock ticks, monotonic waits, precise Windows
  sleeps) and C6 rounding to integers with a stated result (sb1).
- C2 files: an open-file handle with Durability, last-write time, a safe
  Windows `remove_tree` (sc1, with the platform layer).
- C3 confirm the fixed and precision forms in numeric text (sb1).
Estimated about 4,000 lines with tests.

**M3. The platform layer, everywhere** (sc1)
- Finish `claude/interfaces-platform-rest`: the rest of the platform layer
  and the FreeBSD hosted family; the FreeBSD fold aid then runs, making
  FreeBSD a fold host. Thread names and stop tokens if GUI.Forms needs them
  (C4).

**M4. The appliance image 1.0** (sb2, sc2), per `C-minimal-host.md` and the
owner's options
- Split sb2's WIP: finish `-min` (orphan fix, descriptor 3, sysctl,
  confinement parsing), park the rest.
- Ethernet and sshd in normal running; registered targets (one foreground,
  any number of servers); Ed25519-signed program packages with A/B slots per
  program; the jailed downloader and update service; the system updater
  over SSH.
- Hardening: a jail per target, rctl, pf with only declared ports, securelevel
  1, Capsicum for the web service, the updater and the verifier.
- The web configuration (sc2, whole): targets, program and system updates,
  network and access, settings, LuCI-style login.
- amd64 image beside the Pi 4 image; checklists for the owner's board
  sessions; the boot gate as chosen.

**M5. Verification, the useful minimum** (sb3)
- The census at every fold, as a CI job.
- Targeted proofs with short limits: float_exact, the reduction order, the
  WTF-8 path conversion, the row index facade, with the bounded-effect rule
  for arithmetic; math's exhaustive checks kept.
- B2 (trust chain) and the rest of phase D park until after 1.0.

**Experimental, off the critical path** (sm1)
- Region-specific math kernels, fast and flat; the aim is speed at today's
  accuracy (owner, 2026-11-15): they land when they are faster at today's
  bounds or better, with bit identity, never blocking 1.0. Adopted on the
  run list: pow(double), float logs, float hypot, region float pow (with a
  worst-case-search proof item); sin, cos and tan region work after R1.

## 4. After 1.0

R7-R15 (process counters, tasks over the pool, file locking, temporary
files, path completions, distributions, public reduction, fixed-capacity
vector) and C7-C11 (Unicode case folding, thread-exit cleanup, random
adoption, locale display formatting) as consumers ask; the owned vocabulary
at GUI.Forms' C++ surface (D15, 1.1); the own runtime (D5, D6); the
supervisor GUI, Ctrl+Alt+F4 and the shim's display parts; formal
verification, the "verified" label and the trust chain (D16, D17, B2); the
3 s from power-on gate; Wi-Fi; collation.

## 5. Seats when coders resume

| Seat | Body of work |
|---|---|
| sbi | M0 now; then each body as it is handed in |
| sb1 | M1, then M2 (its part) |
| sc1 | M3, then M2's file handle |
| sm1 | region kernels, then R1 |
| sb2 | M4 system side |
| sc2 | M4 web configuration |
| sb3 | M5 |

## 6. The owner's choices

Recommendation first in each. "As recommended" answers them all. Items the
mission constraint already settles are listed last for confirmation.

**STXlib core**
1. D8 allocation: exhaustion is a named result at the call (a, as coded).
   The own runtime's allocator part waits with the own runtime.
2. D9 numeric text: locale-free, as coded; `nan` whatever its sign.
3. D10 mathematics: correctly rounded float, proved; at most 0.51 ulp
   double, proved.
4. D14 errors: as coded; the foreign code is kept for diagnosis.
5. D15 owned containers and strings at GUI.Forms' C++ surface: in 1.1, not
   before 1.0 (B-d1).
6. Futures: a task-and-result facility over the pool, after 1.0 (B-d3 1).
7. The user's locale: stays with GUI.Forms' hosts; STXlib locale-free (B-d4,
   C-3 b).
8. GUI.Forms' Linux C++ library: move it to libc++ 22, like every other
   host (C-1 b). GUI.Forms' build, so put to its coordinator too.
9. Unicode case folding: defer past 1.0 (C-2). (sc1 recommends downloading
   the UCD now for simple folding; with the constrained mission the
   coordinator recommends deferring.)
10. Public result shapes: tagged unions behind named factories; private
    code may use std::variant (A-Q1 1).
11. The host allocator inside stxlib_state: an exception recorded in AGENTS
    (A-Q2 1).
12. Data outside stxlib_state: documented write-once memos allowed, mutable
    shared data never (A-Q3 1).
13. stx_btree fixes in place as listed adaptation points (A-Q4 1).
14. The kernel shim in C: house-style sections 1-10 bind, with a short C
    profile for section 11 (A-Q5 1).

**The appliance image**
15. Its own screen: the foreground target only; configuration and status on
    the web page (1a).
16. The supervisor's runtime for 1.0: FreeBSD libc with our libc++, as built
    (2a). This departs from the 2026-11-13 own-runtime answer, by the
    mission constraint.
17. Display and input: FreeBSD's stock interfaces, given to the foreground
    target's jail (3a).
18. Trusted keys: Ed25519 keys built into the read-only root (4a).
19. Boot gate: loader start to the foreground target's first frame within
    1 s on both boards; 3 s from power-on after 1.0 (5a).
20. The GUI.Forms gate: met by a test target; the coordinator asks GUI.Forms
    now for the framebuffer host adapter (6a).

**Settled by the mission constraint (confirm)**
21. D5 and D6, the own runtime: after 1.0.
22. D16, the "verified" label: none before 1.0; each claim names its
    properties.
23. D17, the trust chain: after 1.0.

**Facts the owner supplies** (not choices): the x86 machine's make or
Ethernet chip; one example server target and one foreground target; a time
for each board session.

## 7. As answered (2026-11-15, `decisions/2026-11-15-roadmap-choices.md`)

All choices went as recommended except these, which change the plan:
- **D15 before 1.0.** STXlib's own containers, strings and ownership
  pointers replace std::vector, std::string and std::shared_ptr at GUI.Forms'
  C++ surface before 1.0. New milestone **M2b, the owned vocabulary** (sb1):
  the types with failures as results, no exceptions, allocation through
  STXlib, plus the migration plan for GUI.Forms' surface, staged with its
  coordinator. It is the largest single item before 1.0.
- **Simple Unicode case folding before 1.0** (C7, sc1): needs one Unicode
  version's CaseFolding.txt, a download asked separately.
- **Boot gate: measure only** in 1.0.
- **D16:** no "verified" label; STXlib's claim is conformance to the house
  style, and each check names its own property and proof.
- **Hardening is surface minimisation**, not confinement: M4 drops jails,
  Capsicum and rctl, adds the surface inventory and its three exhaustive
  checks, and has no pf.
- **stx_btree:** STXlib's copy is the source; A1 and A2 are fixed as nits.
- **D5 = 1, D6 = 1** for the own runtime, after 1.0.

Seats on resume:

| Seat | Body of work |
|---|---|
| sbi | M0 now (a2-body, a3-prep), short folds yielding to GUI.Forms |
| sb1 | M2b the owned vocabulary, then M2's R2, R3, R5, R6, R15 |
| sb3 | M1 the audit fixes, then M5 (census in CI, targeted proofs) |
| sc1 | M3 the platform layer and FreeBSD, then C2 file handle, K-1 to K-3, R4, C1, C3, C6, C7 case folding |
| sm1 | region kernels, then R1 math completions |
| sb2 | M4 system side (-min, targets, signed packages, updater, surface inventory) |
| sc2 | M4 web configuration |

## 8. Added 2026-11-15 (`decisions/2026-11-15-web-and-surface.md`)

- **M3 gains the Emscripten family** (sc1, after the platform layer): clocks,
  a file system (MEMFS/IDBFS/OPFS) with a close hook, the pthread pool with
  limits as capabilities, allocator, entropy, environment, fail-fast,
  SIMD128, page protection, for GUI.Forms' web host. Built once emsdk is
  approved for the M4.
- **M4 gains the surface interface** (sb2): one surface, input events and
  present, matching GUI.Forms' SurfaceHost, so GUI.Forms' in-surface window
  manager drives the appliance screen at 1.0.

## 9. Added 2026-11-15 (`decisions/2026-11-15-c-code-ports.md`)

- In house before 1.0: house-style conversions of MD4C and SheenBidi (the
  last C code), then CSS and XML parsing for GUI.Forms (seat stx_text).
- After 1.0, a candidate: converting HarfBuzz and FreeType (about 200k lines);
  until then they stay vendored and locked down.
