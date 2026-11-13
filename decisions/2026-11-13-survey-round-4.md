# Owner decisions, 2026-11-13: survey round 4 (first seat hand-ins)

The owner's answers, given in chat to the STXlib coordinator on 2026-11-13,
to the questions raised by the seats' first hand-ins (`planning/stages/`).
The quoted text is the owner's words; the list under it is how the plan
applies them, open to the owner's correction.

> not understanding what S1 refers to. Q7 not needed at this time. I have a
> pi 4. we could repin on 23.1.3 if everyone is happy including CI. want to
> ask about B1-4. otherwise accepted. M5: accepted.

## Accepted as recommended

Boundary (sb1; `A0-migration.md`, `A1-shadowing.md`):
- **M1 = 1.** stx_auxlib's algorithms move into STXlib as modules: two
  targets, `stxlib::boundary` and `stxlib::algorithms`.
- **M2 = 1.** Copy with provenance (`PROVENANCE.md`), at the commit M5
  settles on.
- **M4 = 1.** stx_auxlib is archived read-only once nothing pins it.
- **M5 = 1.** stx_auxlib main takes `3d9bed2` (branch
  `claude/stx-btree-sequence-tree`) and freezes there; stx's and GUI.Forms'
  `stx_auxlib.lock` move to that main commit together. The merge and the
  stx bump are pushes, done when the owner gives the go-ahead for them.
  The GUI.Forms coordinator keeps the branch pin until then.
- **S3 = 1.** Before 1.0, the C++ public API is observed only: shadows are
  recorded, behaviour is unchanged.
- **S5 = 1.** Release builds carry no trace (type and frames are
  development-only).
- **R = 1.** The GitHub repository `stxlib` is created private when A1's
  first batch folds; nothing is pushed before then.
- (Recorded earlier: S2 = 1, the owner's "Record, fail fast",
  `2026-11-13-s2-callback-throw.md`. The GUI.Forms coordinator's calls: M3 =
  1, S4 = 1.)

Appliance (sb2; `A0-freebsd-pin.md`, `C-appliance-design.md`):
- **P1 = 1.** FreeBSD 15.2-RELEASE; `releng/15.2` at a recorded commit until
  the tag exists.
- **P2 = 1.** Kernel, loader and shim are built with our LLVM pin
  throughout (subject to the repin question below).
- **P3 = 1.** Our hosted FreeBSD binaries use FreeBSD libc with our pinned
  libc++ linked statically, as on Linux (FORWARD_PROGRAMME section 4
  changed).
- **Q1 = 1.** A minimal PID 1 of ours runs and respawns the supervisor.
- **Q3 = 1.** Forced termination: every process but PID 1 and the
  supervisor gets SIGTERM, then SIGKILL after a grace period.
- **Q4 = 1.** The init script is the config format with a small command
  set.
- **Q5 = 1.** FAT32 boot partition; the user part as recommended in
  `C-appliance-design.md` section 5.
- **Q6 = 1, 1, 1.** The web interface is a separate service; HTML and a
  JSON interface of our own; a self-signed certificate generated on first
  boot with its fingerprint shown on the console.
- **Q8 = 1.** Reference Pi: Raspberry Pi 4 Model B; the owner has one. The
  x86-64 reference is a small machine with Intel Ethernet and Wi-Fi, as
  recommended; acquiring it is the owner's call and not yet discussed.

Verification (sb3; `B1.md`, `B2.md`):
- **B1-1 = 1.** Proofs run on the M4 natively.
- **B1-2 = 1.** DIVINE is left out of B1, with the reason recorded.
- **B1-3 = 1.** cpp-verify is accepted and its LLVM 23.1.3 front end recorded
  in the trusted base. See the repin question below.
- **B2-1 = 1.** Certified macOS builds use the pinned `ld64.lld`.
- **B2-2 = 3** (the coordinator's recommendation). x86-64 is deferred; ELF is
  checked on arm64 in the M4's existing Linux VM; x86-64 moves to CI once
  the repository exists.

Downloads (D19; `B-downloads.md`, `C1-downloads.md`, as put in chat with
file, source and size): accepted. Bulky files go to `/Volumes/Storage` on
the M4 (`2026-11-13-m4-storage.md`). Held by the coordinator until the
questions below settle: `lld@22` and `llvm-project-22.1.8.src.tar.xz`
(pin-dependent), and `musl-1.2.5` (B1-4).

## Deferred

- **Q7 (Pi Wi-Fi):** not needed at this time.

## Still open

- **S1:** the owner asked what it refers to; to be explained in plain terms
  and asked again.
- **B1-4:** the owner wants to ask about it.
- **The toolchain repin:** the owner is open to repinning on LLVM 23.1.3 "if
  everyone is happy including CI". The STXlib coordinator asks the GUI.Forms
  coordinator (whose toolchain and CI share the pin) and brings the result
  back as options.

## The repin, resolved by the owner's condition (later the same day)

The owner's condition was "if everyone is happy including CI". The GUI.Forms
coordinator, whose toolchain, libc++ runtime, Windows MSYS2 toolchain, Linux
VM, CI images, prebuilt packages and caches share the pin, answered (a): stay
on LLVM 22.1.8 through GUI.Forms 1.0 and repin after it. Its reasons: a
repin rebuilds and re-verifies all of that on three hosts (Windows needs the
Windows host); new warnings would reopen the baseline just made green in
PR #482; and proof tools can carry their own LLVM.

Applied, open to the owner's correction: the product and CI pin stays LLVM
22.1.8 through 1.0; a repin to 23.x is planned after 1.0. cpp-verify keeps
its own LLVM 23.1.x front end as a tool pin, recorded in the trusted base
(as GenMC stays on llvm@22). The held `lld@22` and
`llvm-project-22.1.8.src.tar.xz` downloads are released.

## S1 and the M5 merge (later the same day)

After S1 was explained again in plain terms (a catch at each boundary; the
running list of what GUI.Forms is doing, plus a stack trace, copied by the
innermost entry as the exception passes; no unwinding into the client), and
after the coordinator asked whether to open and merge the M5 pull request:

> otherwise understood and accepted. as long as the unwind has reasonable
> visibility, then its okay.

Applied:
- **S1 = 1.** One catch gate per boundary. The logical stack and a native
  trace are captured by the innermost shadow-frame scope during unwinding,
  with no runtime hook. The owner's condition is "reasonable visibility";
  the A1 tests show what a shadow record contains for a planted throw per
  boundary kind.
- **M5 merge:** go-ahead. The STXlib coordinator opened
  malkuth-software/stx_auxlib#13 and merges it after the integrator has run
  stx_auxlib's verification at 3d9bed2.
- The owner asked why musl is relevant ("we dont use musl"); B1-4 and
  musl's role stay open until answered.

## M5 pushed (later the same day)

Asked whether to push the proved fix onto the PR branch and merge
malkuth-software/stx_auxlib#13:

> Push and merge

Done: the fix d93d169 was pushed onto `claude/stx-btree-sequence-tree`, and
#13 was merged. stx_auxlib main is `b6e330a73771253c87bf7afbe436476dbfc55cd2`
and freezes there. STXlib copies stx_auxlib from that commit (M2). The
GUI.Forms coordinator was told to move stx's and GUI.Forms' locks to it.

## R: the repository, public (later the same day)

After A1's first batch folded green, the coordinator asked whether to
create the private repository `malkuth-software/stxlib` and push main. The
owner:

> public.

Applied: R changed from private to public. `malkuth-software/stxlib` was
created public and main pushed at `a466f94` (A1 batches 1 and 2a, folded
green in seven builds). Licence: the repository's own LICENSE (MIT,
modified), as for GUI.Forms, a library others build on. Later pushes of
folded main still go through the coordinator with the owner's say.

## CI (later the same day)

Asked whether to add a GitHub CI workflow for Linux glibc, Linux musl and
Windows on malkuth-software/stxlib:

> Add CI

Applied: the integrator writes the workflow (Ubuntu glibc, an Alpine musl
container, Windows MSYS2 CLANG64 with static libc++ as GUI.Forms uses),
modelled on GUI.Forms' CI and pinned as closely to LLVM 22.1.8 as each
runner allows, with any deviation recorded. It runs the test suite on every
push to main. The workflow is folded and pushed to main, and its first run
is reported.

## Standing push approval (later the same day)

Asked whether the coordinator may push to malkuth-software/stxlib main
without asking each time, limited to folds that are green on the M4 and to
fixes that touch only the CI workflow:

> Yes, standing

Applied: standing approval, within that scope only. A push of main to
malkuth-software/stxlib is made without a further ask when (a) the fold is
green in all seven M4 builds, or (b) the change touches only the CI
workflow. Anything else (other repositories, the notes branch, the projects
desk, force-pushes, releases, settings) still goes to the owner.

## GUI.Forms moves straight to STXlib (later the same day, relayed)

The GUI.Forms coordinator relayed that the owner wants GUI.Forms to move
straight to STXlib rather than first realign on stx_auxlib main. Applied:
the M5 lock moves are skipped. stx_auxlib main still took the branch
(b6e330a, frozen); GUI.Forms stays on stx_auxlib 3d9bed2 and stx on 08c8132
until a pin of STXlib replaces both in one GUI.Forms fold. STXlib is
pinnable once batch 3c2 (stx_btree behind the RowHeightIndex facade) is
green on the M4 and in CI and its facade bench is within budget; the SIMD
level query (`stxlib::simd::selected_level()`) is already on main. Recorded
from the relay, so open to the owner's correction.

Confirmed by the owner in the STXlib session, quoting the GUI.Forms
coordinator's request ("move the btree, and the SIMD-level query stx uses,
early in its algorithm moves, and ... tell me when an STXlib pin can
replace stx_auxlib"):

> stxlib is supposed to have everything that is in the auxlib so yes.

Applied: STXlib carries everything stx_auxlib holds (M1, migration note
3.1), stx_btree in full included; the btree and the SIMD-level query come
first, and the coordinator tells GUI.Forms the pinnable commit.

## A2-4: the platform layer before 1.0 (later the same day, relayed)

The GUI.Forms coordinator relayed the owner's answer to A2-4 (the platform
layer's scope before GUI.Forms 1.0):

> narrow

Applied: before 1.0 the platform layer covers only the failure path
(fail-fast reporting, exit tasks, writing the record out) and the row
heights. Clocks, files and the rest move after 1.0, as internal changes that
do not touch GUI.Forms' public interface. STXlib still writes the rest now
(seat sc1), ready for after 1.0. A2-1 = 1 (112-byte frames, the GUI.Forms
coordinator's call), A2-2 = 1 and A2-3 = 1 (STXlib's) are recorded with it.
Recorded from the relay, so open to the owner's correction.
