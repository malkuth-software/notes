# STXlib: forward programme

STXlib, the Standard Trustworthy eXtended library (owner's name, 2026-11-13).
Revised the same day after the owner's first survey answers
(`decisions/2026-11-13-survey-round-1.md`). Where this file says "the owner"
it restates their brief or answers; where it says "proposed" it is this
plan's design, open to the owner. Open choices stay in `DECISION_SURVEY.md`.

## 1. What the owner asked for

- **Not our own standard library: an interfacing library** that protects
  GUI.Forms from the outside world. Every interface is foreign, and the
  library protects the client from us as well.
- **It replaces stx_auxlib,** built in the background and swapped in.
- **Before GUI.Forms 1.0** (one of the last steps before the handoff back to
  Windows to seal 1.0, and before PlaySuite and Plan Paint rebase as
  conformance consumers) it delivers three things to GUI.Forms: staged,
  seamless **exception frame shadowing**; the **C++ type boundary**; the
  **platform-specific layer**. The GUI.Forms coordinator is told in advance
  so it can prepare. That early version ships and is dogfed.
- **Exceptions:** for developers, every exception at every ABI boundary is
  shadowed so it is fully visible; in release code everything that is ours is
  built without exceptions. "We facilitate full visibility, while
  simultaneously cleaning up." For GUI.Forms, release builds without
  exceptions come after 1.0 (owner correction, same day).
- **GUI.Forms versions** (owner correction, same day): GUI.Forms reaches 1.0
  first; formal verification and the freestanding form are GUI.Forms 2.0.
- **Then the freestanding form,** grown "with taste": our own tiny FreeBSD
  based operating environment, booted from cold by a UEFI loader that hands
  off directly to the kernel (no GRUB, no Linux, no intermediate kernel), in
  the spirit of WinPE. Genode is studied, not used.
- **The appliance it must be** (owner's list): format an SD card; recognise
  and respect partitioning and boot partitions; boot from one part of a drive
  while writing, reading and deleting files on a user part; a user-editable
  config file that runs a scriptable init section at boot and bootstraps
  several processes; all of it fast and concise; a minimal userspace; x86 and
  arm, including a Raspberry Pi; USB, Ethernet and Wi-Fi; no GPU; cold boot
  to a running GUI.Forms application in under 3 seconds.
- **The supervisor:** the init and supervisor program is a GUI.Forms
  application in our industrial style, formally verified, reachable at any
  time by a kernel-level Ctrl+Alt+F4 as an uninterruptible escape: even if
  everything short of the kernel crashes, the user can get out, forcibly
  terminate userspace and restart it. It is also a primitive services
  manager (in the manner of Windows' services console): register a program
  such as a game or another server, with USB and network access and its own
  folder; start it; see it running. Like a router OS, it is also a web
  interface on a designated port with LuCI-style security; full machine
  configuration need not be possible on the machine itself.
- **Realised as** a small FreeBSD kernel shim plus a protected supervisor
  process. The supervisor runs on STXlib's own runtime ("lives inside the
  kernel in some sense"); everything else is hosted on FreeBSD's libraries.
- **Formal verification** grows bottom up from STXlib, through what it seals,
  up to GUI.Forms, through GUI.Forms, and to certification of GUI.Forms
  applications, at a point not bound to 1.0. Outside scope: operating-system
  code. The owner's thesis: house-style code is intrinsically easier to
  verify.
- **The trust chain** (owner's approach to trusting trust): `TRUST_CHAIN.md`.
- Performant and pragmatic: "not reinventing the wheel; adding a tire".

## 2. What exists

- **stx_auxlib** (main 08c8132): the owned platform seam (`src/hosted/`,
  platform-free public headers) and owned algorithms (math with a proved
  sin/cos/tan reduction, BLAKE2s, precedence chain, voting, stx_btree,
  random, locale-free text, calendar). Six-build verification and the 2x
  performance ceiling. STXlib takes over all of it; how the algorithms move
  (into STXlib as modules, or kept as a library STXlib re-exports) is an A0
  migration note. STXlib owns the succession and GUI.Forms owns the use
  (owner, `decisions/2026-11-13-succession-and-command.md`); no other thread
  is consulted.
- **The allocator ownership-boundary model** (owner, 2026-11-02).
- **The standard-library divergence audit** (18 findings plus 2) and the
  status-review thread's boundary design (2026-11-13): owned types at the
  boundary; failures cross as data; memory freed by its allocator.
- **GUI.Forms hosts** for Windows, macOS and Linux (X11, Wayland). There is
  no FreeBSD or bare-framebuffer host yet (section 7).

## 3. Phases

| Phase | What | Bound to |
|---|---|---|
| **I. Early version** | Exception shadowing in development builds, the type boundary, the platform layer, stx_auxlib's surface; dogfed by GUI.Forms | before GUI.Forms 1.0's handoff to Windows and before the PlaySuite and Plan Paint rebase |
| **I+. Release without exceptions** | GUI.Forms release builds stop using exceptions, staged with its coordinator | after GUI.Forms 1.0 |
| **II. Appliance** | FreeBSD appliance: loader, kernel shim, supervisor, services, web interface, hardware | GUI.Forms 2.0; STXlib's part may grow earlier, with taste |
| **III. Sealing** | Proofs bottom up: STXlib, shim and supervisor, GUI.Forms, applications | GUI.Forms 2.0; STXlib's tooling and own proofs start now |

All four seats start now (D18), so II and III begin in parallel with I, but
I has priority on the integrator and the M4.

## 4. Profiles

| Profile | Underneath | Phase |
|---|---|---|
| macOS 14+ | Apple libc, pinned LLVM 22 libc++ | I |
| Linux glibc, Linux musl | the distribution libc; libc++ inside our binaries | I |
| Windows | UCRT, static libc++ | I |
| FreeBSD, hosted | FreeBSD libc; our pinned libc++ linked statically inside our binaries (owner, P3, 2026-11-13); FreeBSD's libc++ stays the system library for foreign programs | II (services and applications on the appliance) |
| Appliance supervisor | STXlib's own runtime over FreeBSD's system-call interface; no FreeBSD libc | II |
| Own runtime on a test bed | the same runtime as an ordinary process in the FreeBSD VM | II, before the appliance boots |

## 5. Deliverables

**Phase I**
1. **Exception frame shadowing.** At every ABI boundary (the C ABI, the C#
   reflection layer, callback trampolines), development builds capture each
   exception's type, message, operation and trace into an error record we
   own and make it visible to the parent developer; the exception's meaning
   is rebuilt on the other side (status-review design: catch at the edge,
   record, carry as a value, rebuild). Whether shadowing needs unwinding is
   open (owner); sb1 writes the mechanism as a design note before code.
2. **Release builds without exceptions** for everything that is ours: in
   STXlib from the start; in GUI.Forms after its 1.0, staged with its
   coordinator (owner correction). Phase I only makes sure nothing in the
   boundary design stands in the way.
3. **The C++ type boundary.** Owned vocabulary types with a layout we
   define (views, owned buffers, UTF-8 strings, owning handles, identities,
   results, named callback targets with context) for everything crossing a
   boundary, so the standard library underneath stops mattering there.
4. **The platform layer.** stx_auxlib's hosted surface, reorganised into
   interface modules per family (POSIX: macOS, glibc, musl, FreeBSD;
   Windows: UCRT), each capability reporting whether it is supported.
5. **Swap-in.** GUI.Forms moves from stx_auxlib (and its own direct platform
   calls) to STXlib through its coordinator, before the 1.0 handoff.

**Phase II**
6. **Boot:** one `.efi` built from a customised FreeBSD `loader.efi` and
   early initialisation, at `EFI/BOOT/BOOTX64.EFI` (and `BOOTAA64.EFI`); on
   the Pi, firmware then U-Boot's UEFI then our loader.
7. **Kernel:** a pinned FreeBSD release, a minimal kernel configuration, and
   the STXlib shim module (Ctrl+Alt+F4, display ownership, memory
   reservation, forced termination and restart of userspace, supervisor
   respawn).
8. **The supervisor:** a GUI.Forms application in the industrial style, on
   STXlib's own runtime (the freestanding libc++ extraction lands here);
   the services registry and console; the boot config and init script.
9. **The web interface** on a designated port with LuCI-style
   authentication, covering the full machine configuration.
10. **Storage:** partition recognition, SD-card formatting, a read-only boot
    part and a writable user part.
11. **Hardware:** x86-64 and arm64 machines, Raspberry Pi; USB, Ethernet,
    Wi-Fi; no GPU.
12. **Boot time:** cold boot to a running GUI.Forms application under 3 s,
    measured per stage on named reference hardware.

**Phase III**
13. Proof reports per module (`VERIFICATION_PROGRAMME.md`) and trust
    certificates per build (`TRUST_CHAIN.md`), from STXlib up.

## 6. Architecture

```
Hosted (phase I)
  client ─▶ GUI.Forms ─▶ STXlib vocabulary · error records · call gates
                              └─ interface modules ─▶ host libc / libc++ / OS (foreign)

Appliance (phase II)
  UEFI firmware (Pi: firmware → U-Boot EFI)
    └─ BOOT*.EFI  (customised FreeBSD loader + early init; framebuffer up at once)
         └─ FreeBSD kernel (minimal config)
              ├─ STXlib shim module: Ctrl+Alt+F4, display ownership, reserved
              │  memory, terminate/restart userspace, supervisor respawn
              ├─ supervisor process (GUI.Forms app, industrial style)
              │    on STXlib's own runtime; services console; web interface
              └─ services and applications (hosted on FreeBSD libc/libc++
                   through STXlib's FreeBSD module), each in its own folder
                   with the capabilities it was registered with
```

Proposed rules:
- system calls only inside interface modules, the own runtime and the shim,
  checked on the binary by the trust chain;
- one error record format everywhere;
- capabilities, not ambient authority: a registered service receives exactly
  the devices and folders it was registered with, enforced by the kernel
  (FreeBSD jails and Capsicum are the obvious mechanisms; A0 confirms);
- no type erasure at the boundary.

## 7. Open design questions for phase II

Answered 2026-11-13 (`decisions/2026-11-13-survey-round-4.md`): 1, 3, 4, 5, 6
and 8 as recommended in `planning/stages/C-appliance-design.md`; 7 deferred;
2 stays with the GUI.Forms coordinator for 2.0. The text below is the
question list as first written.

To be written up as numbered options by the seat that owns them, then asked:

1. **Init and the supervisor's death.** FreeBSD panics if PID 1 exits. Either
   a minimal, verified PID 1 runs the supervisor as a child and respawns it,
   or the shim takes over init's role. (sb2)
2. **GUI.Forms on the appliance needs a host:** a bare framebuffer and
   input-device host for FreeBSD. GUI.Forms' hosts belong to GUI.Forms
   (`src/host/<platform>/`); STXlib can supply the display and input
   capabilities, the host adapter is GUI.Forms work. To agree with its
   coordinator. (sb2, coordinator)
3. **Contention immunity:** reserved CPU time and memory for the supervisor,
   kernel-owned display switching on Ctrl+Alt+F4, and what "forcibly
   terminate userspace" covers (every process but PID 1 and the supervisor;
   file systems synced or not). (sb2)
4. **The init script language:** an existing small language, the config
   format with a few commands, or one of ours. (sb2)
5. **File systems:** FAT32 for the EFI system partition; for the user part,
   FAT32 or exFAT (readable by other machines), or UFS2. (sb2)
6. **The web interface:** served by the supervisor or a separate service;
   HTML of our own or GUI.Forms through its web target; what "LuCI-style
   security" includes (password login, sessions, TLS certificate source).
   (sb2)
7. **Wi-Fi:** FreeBSD's Wi-Fi driver coverage is narrower than Linux's,
   notably on the Pi (to confirm per board at the pin). (sb2)
8. **Reference hardware and the 3-second budget:** which Pi, which x86
   machine, and the per-stage budget (firmware, loader, kernel, shim,
   supervisor, first frame). (sb2)

## 8. Stages and gates

Each stage starts when its dependencies' gates are recorded in `results/`.
Effort is bounded in work units, not wall-clock.

| Stage | Seat | Work | Gate |
|---|---|---|---|
| **A0 Pins and facts** | all | Pin FreeBSD (release, toolchain); confirm survey facts with citations; stx_auxlib migration note (STXlib's own record, sent to the GUI.Forms coordinator); GUI.Forms outward-call inventory | pins recorded; each fact cited or struck |
| **A1 Boundary early version** | sb1 | vocabulary, error record, shadowing design then code, call gates, trampolines, ownership tags, interface modules from stx_auxlib | GUI.Forms builds and passes on an integration branch with STXlib for all three deliverables; six-mode matrix; Linux CI; 2x ceiling |
| **A2 Swap-in** | sb1, integrator, GUI.Forms coordinator | GUI.Forms moves to STXlib (boundary types, platform layer, development-build shadowing) | GUI.Forms main on STXlib before its 1.0 handoff |
| **A3 Release without exceptions** | sb1, GUI.Forms coordinator | GUI.Forms release builds without exceptions, staged | after GUI.Forms 1.0 |
| **B1 Verification pipeline** | sb3 | tool evaluation, proof report format, the distance remaining from house-style code to formally verifiable dialects (owner, `decisions/2026-11-13-thesis-definition.md`; no baseline), first module at P0-P1 | distance remaining recorded per function, whatever it shows |
| **B2 Trust chain T1-T2** | sb3 | routine inventory, two-disassembler round trip, section map, call-graph and system-call correspondence | certificates for STXlib; planted negative controls all caught |
| **C1 Appliance bring-up** | sb2 | FreeBSD arm64 VM on the M4; minimal kernel; customised loader; per-stage boot timing; partitions; config and init script; services registry; the shim | VM boots to a running (non-GUI) supervisor; boot stages timed |
| **C2 Own runtime and supervisor** | sb2 | STXlib's own runtime over system calls (C subset and libc++ slice, D5-D6); supervisor GUI on a framebuffer host; Ctrl+Alt+F4; services console; web interface | supervisor GUI survives a userspace crash test; escape and restart work |
| **C3 Hardware** | sb2 | x86-64 machine, Pi via U-Boot EFI; USB, Ethernet, Wi-Fi | cold boot to a GUI.Forms app on reference hardware, time recorded against the 3 s goal |
| **D Sealing** | sb3 | P0-P2 bottom up: STXlib, runtime, shim, supervisor; then the GUI.Forms plan | proof report complete for each layer, assumptions listed |
| **T3 Translation validation** | sb3 | pilot on leaf routines | validated routines listed |

## 9. House style

The eleven sections apply in full, tests and the kernel shim included.
Sections 1 (memory) and 2 (failure and foreign interfaces) are this library's
purpose. Proposed additions for verification, raised against `HOUSE_STYLE.md`
on notes main rather than assumed: every loop states its maximum or its
invariant; recursion only with a stated depth bound; function pointers only
in named capability tables; inline assembly and `volatile` only in interface
modules, the own runtime and the shim.

## 10. Epistemic rules

- Prove, do not sample (owner, 2026-11-02). Exhaustive enumeration of a
  whole input domain against a correct reference is a proof; a random subset
  is not.
- The owner's choices are stated as choices; this plan's tuning as tuning.
- No measurement, no claim: "fast", "verified", "under 3 seconds" each name
  the measurement and the hardware.
- The house-style thesis is about distance: how far house-style code
  remains from formally verifiable dialects (owner, 2026-11-13). B1 measures
  the distance remaining, with no baseline, and records it whatever it is.
- Negative results are kept in `results/`.

## 11. Seats

| Seat | Role | Track (projects) | Stages |
|---|---|---|---|
| coordinator | the session in `~/Developer/stxlib_workers` | `desks/stxlib/STATE.md` | all |
| `sb1` | boundary: shadowing, type boundary, platform layer, swap-in | `tracks/stxlib/interfaces.md` | A1, A2 |
| `sb2` | appliance: loader, kernel, shim, own runtime, supervisor, hardware | `tracks/stxlib/freestanding.md` | C1-C3 |
| `sb3` | verification and trust chain | `tracks/stxlib/verification.md` | B1, B2, D, T3 |
| `sbi` | integrator and standby; the only seat that builds | `tracks/stxlib/integrator.md` | every batch |
