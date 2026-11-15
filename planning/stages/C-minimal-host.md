# C: the appliance image, scoped for 1.0

Seat sb2, 2026-11-15, revision 2. A scoping note for the roadmap to 1.0.
Revision 2 measures the scope against the owner's description of the
appliance image (`notes/decisions/2026-11-15-mission-constraint.md`, second
section) as well as the mission constraint (first section).

Nothing here was built or run: no M4 runs, no VMs. Measured figures come
from the C1 runs recorded in the track file (`tracks/stxlib/freestanding.md`).
Every size below is an estimate unless it says measured.

## 1. The test for keeping an item

The decision describes the image as:
- a hardened, locked-down utility machine for field terminals and industrial
  programs, a minimal server and fat-client host;
- running one or more registered targets, each started by the supervisor as
  a foreground program or as a server, from the drive or downloaded from the
  web, with update services for those programs;
- able to host minimal servers;
- fast, in the manner of Windows CE;
- configured with OpenWRT-like ease, but not a router.

An item is kept for 1.0 when the owner's Raspberry Pi 4 B and an x86-64
machine need it to be that image. In practice, both boards must:
1. boot quickly into a foreground target and any server targets;
2. take targets from the drive or from the web, verify them, update them and
   roll them back;
3. confine every target;
4. be configured through a web interface, with SSH (key login only) beside it;
5. keep C1's system A/B update and failsafe.

Everything else is deferred past 1.0 or dropped. Verification before 1.0 is
what the constraint allows: exhaustive checks where the domain allows, the
census, and targeted proofs. Full formal verification comes after 1.0.

Sizes:
- **S**: up to about 300 lines, one M4 batch;
- **M**: about 300 to 1,500 lines, two to four batches;
- **L**: more than 1,500 lines, or a hardware campaign.

## 2. What exists

| Item | State | Evidence |
|---|---|---|
| C1 bring-up: stxinit as PID 1, the supervisor, config and init section, registry with restart policy, read-only root, A/B slots, failsafe, SSH in the failsafe, forced termination | done in the arm64 VM | S3: all exhaustive suites 0 failed; S4: root 26,140 KB of 64 MB, slot B failed 3 times then A was good, SSH login once; S5: terminate 1,427 ms; boot to PID 1 0.177-0.190 s, against 11.66 s for the stock image |
| Pi 4 SD image | built, not booted | 402,653,184 B; STXLIB-PI4 kernel 8.47 MB |
| x86-64 | nothing | no amd64 kernel configuration, sysroot, image or VM scenario |
| `claude/appliance-c2` at b57f926 (sb2) | WIP, does not build | 28 files, +4,568/-106 from 4a350c3: shim C2, confinement parsing, sysctl command |
| `claude/appliance-web` at b454772 (sc2) | WIP, unbuilt | 23 files, +7,370/-44 from 4a350c3: control channel, JSON, HTTP, authentication, API; details in sc2's resume note |
| Own runtime (D5, D6) | not started; survey questions open | `DECISION_SURVEY.md` D5, D6 |
| Supervisor GUI on a framebuffer host | not started; GUI.Forms has no FreeBSD or framebuffer host | FORWARD_PROGRAMME §2, §7 item 2 |
| Program packages, downloads, program updates | nothing | new with the owner's description |

## 3. Classification

### 3.1 Keep for 1.0

**The host**

| # | Item | Why | Size |
|---|---|---|---|
| K1 | C1 as built | the base; done and tested in the VM | done |
| K2 | From b57f926: one registration per file, only on a file PID 1 opened (the orphan fix), and stxinit passing the shim file to the supervisor as descriptor 3 | without it the S5 guarantees (forced termination, the protected supervisor, death watch) end at the first supervisor restart | S (written; the `stxshim.c` part is interleaved with D3 code and must be separated by hand) |
| K3 | From b57f926: the `sysctl` init command | lets the init section harden the kernel without a stock program (§3.1, K6); written, with exhaustive tests (496,452 syntax and 1,680,012 range cases against strtoll/strtoull) | S (needs `SystemActions::set_sysctl` and the build lists) |
| K4 | Ethernet (DHCP or static) and `sshd` in normal running, as services; key login only, keys on the user partition | SSH is in the test, and it is the second way in when the web interface fails | S |
| K5 | The system updater `stxupdate`. It takes a signed root image from the web interface or over SSH, writes it to the inactive slot, reads it back to check it, sets `try`, and reboots. It reuses `boot_slots.cpp` | the A/B update, as LAYOUT.md specifies; nothing is written. The signature is new, under option 4 | M (about 600 lines with exhaustive tests of the slot transitions; VM scenario: a good update, a bad image, a wrong signature, and the VM killed while writing) |
| K6 | Hardening of the image: securelevel 1 once the init section is done (no module loading, no `/dev/mem`, immutable flags hold); console VT switching and keyboard debug, halt and reboot keys off through K3; `pf` built into the kernel, refusing all inbound traffic except the web port, SSH and the ports each server target declares; no login, as decided | "hardened and tightened down". Securelevel 2 is not used, because it forbids writing to disk devices, and the A/B updater writes raw slot sectors. The `kern.vt.kbd_*` names are to be checked against the pinned source | M (kernel configuration, init commands, a pf rule set generated from the config; VM scenario probing each closed port and each refused action) |
| K7 | x86-64: an `STXLIB-AMD64` kernel cut from GENERIC by subsystem, keeping the A0 drivers (`em`, `igc`, `ix`, `xhci`, `vt_efifb`); amd64 sysroot, programs and image with the stock `BOOTX64.EFI`; a QEMU x86-64 scenario repeating S4 | one of the two machines | M (about 600 lines; 3 to 5 M4 runs; one download, the pinned FreeBSD amd64 base, asked first with its size) |
| K8 | Display and input capabilities in STXlib over the stock interfaces (option 3a): `/dev/fbN`, one VT in graphics mode, evdev with an exclusive grab. The interface is C-appliance-design §2.1 | the foreground target must draw and read input. `fbd` and `evdev` are in the built STXLIB-VM kernel (`fbd.o`, `evdev.o` in the S5 link); evdev also gives pointer input | M (about 1,000 lines with tests; VM scenario checked against a screen dump pixel by pixel) |
| K9 | Boot-time gate on the stages we own (option 5a) | "fast, Windows CE style". The foreground target starts first; servers start in parallel; no download is ever on the boot path | S to measure; the work is in the items |
| K10 | Pi 4 and x86 machine sessions by written checklist: boot, foreground and server targets, web configuration, program install and rollback, system update and fallback, failsafe, SSH | the two boards | S for the seat; owner sessions |

**Targets**

| # | Item | Why | Size |
|---|---|---|---|
| K11 | Targets in the config: a foreground target (at most one holds the screen in 1.0) and any number of server targets; enable at boot; restart policy; declared ports, devices, data folder and resource limits | the core of the owner's description. The registry and restart policy exist; foreground versus server and the declarations are new | M |
| K12 | Confinement of every target. Each runs in its own jail: tmpfs root; nullfs read-only for the system directories and its own program slot; its data folder read-write at `/srv`; a devfs ruleset that hides everything but the basics and its declared devices (the foreground target gets the framebuffer, its VT and the input devices); its own network setting; `children.max = 0`; an unprivileged user. `rctl` limits for memory, processes and open files | "hardened"; a target must not reach another target, the system or the user partition outside its folder. The parsing side is written in b57f926 (folder below `/user`, at most 8 device patterns, network none or inherit, SpawnRequest); the system side (`jail_set`, mounts, rulesets) is not written. `RACCT` and `RCTL` are to be checked in both kernel configurations | M (about 800 lines; VM scenario: a test target tries each forbidden action from a stated list and each must be refused) |
| K13 | Program packages: one archive per program with a manifest (name, version, file list with sizes and SHA-256) signed with Ed25519, which libcrypto in the root already provides; a host-side signing tool; verification at install and again at every start, because the user partition is FAT32 and can be edited with the card out | "downloaded from the web or included on the drive", on a hardened machine. Checking at start costs a hash of the program (estimate: tens of milliseconds for a 10 MB program on the Pi 4, whose cores have no SHA instructions; to be measured) | M |
| K14 | Program A/B: two slots per target on the user partition; a new version is installed into the inactive slot, tried, and kept when it has run for the target's stated healthy time; after 3 failed starts the target returns to the last good slot. This is the same rule as the system slots, tested exhaustively the same way | "update services for said program" without a broken update leaving a field unit dead | M |
| K15 | Program downloads and update service. A downloader process takes a package from a configured URL over HTTPS (base `libfetch` with OpenSSL), runs unprivileged in its own jail, and writes only into the target's staging area; the supervisor verifies the signature before the slot changes. Each target can poll its update URL on a stated interval, or be updated by hand from the web interface or by an upload | the same; downloads are never trusted for anything but bytes to verify | M |
| K16 | Capsicum for the programs we write that face the network or parse input: `stxweb` after it binds its socket and loads its certificate and assets; `stxupdate` once its slot device is open; the package verifier | "tightened down": a flaw in those parsers then reaches only their open descriptors. The supervisor itself cannot enter capability mode (it execs, mounts and creates jails); it relies on its small surface and on the control channel's checks | S to M, inside K5, K13 and the web items |

**Web configuration (from sc2's branch)**

| # | Item | Why | Size |
|---|---|---|---|
| K17 | All of b454772: the control protocol, server and channels; the supervisor's kqueue loop; the `control = none\|read\|operate` setting; registry stop and restart; JSON, HTTP, authentication (sessions, lockout, password records, setup code); the API | "OpenWRT configuration and ease of use". None of it is surplus at 1.0 | written, unbuilt |
| K18 | What sc2's note lists as still to write: checking `api.cpp` against the other headers; the control client; the TLS server (OpenSSL TLS 1.3, ECDSA P-256 self-signed certificate, fingerprint on the console); the password store (Argon2id if the pinned OpenSSL has it, otherwise scrypt); `stxweb.cpp`; static assets; tests; build; the VM scenario | the same; Q6 decided a separate service with its own HTML and JSON and a self-signed certificate. libcrypto is already in the root for `sshd`, so TLS adds only libssl | L (estimate 3,000 to 4,000 lines) |
| K19 | API and pages beyond sc2's current set, for 1.0: targets (register from the drive or a URL, start, stop, restart, enable, declarations); program updates (check, install, roll back, upload a package); system update (upload an image to K5); network (DHCP or static, host name); access (password, SSH keys); status and the tail of each target's log | the owner's description, item for item | M to L |
| K20 | Persistent configuration from the web. The root keeps the factory configuration; the web service writes the running configuration to two files on the user partition by turns, each with a sequence number, and fsyncs. At boot the supervisor takes the newest that parses, then the older one, then the factory configuration, then the failsafe | sc2's open question 1. A rename on msdosfs does not survive a crash atomically; two files by turns do, the same A/B idea once more | S to M |

### 3.2 Defer past 1.0

| # | Item | Why it can wait | Size when taken up |
|---|---|---|---|
| D1 | Own runtime: D5 (C subset), D6 (libc++ slice) | the supervisor runs on FreeBSD libc linked statically with our libc++ and passed S3 to S5 that way; nothing in §1 needs it to run without libc. This departs from the owner's 2026-11-13 answer, so it is option 2, not assumed | L |
| D2 | Local supervisor GUI on a framebuffer host, Ctrl+Alt+F4 | the web interface carries configuration and the services console in 1.0; a locked-down field terminal gains little from a local escape that its users should not have (option 1) | L |
| D3 | From b57f926: the shim's display surfaces, keyboard read below the console, chord, chord-answer watchdog, per-file event queues, memory reserve | they serve D2 and several foreground targets taking turns on the screen. In 1.0 one foreground target holds the screen through the stock interfaces (option 3), and a runaway target is held by `rctl` (K12) rather than by the reserve. Pure rules and exhaustive tests are written | M |
| D4 | Several foreground targets switching the screen | follows D3 | M |
| D5 | Capsicum hooks for third-party programs built on STXlib (an opt-in capability-mode entry in STXlib) | foreign programs cannot be put in capability mode from outside; the jail confines them in 1.0 | M |
| D6 | Formal verification of the shim and the supervisor | beyond 1.0 by the owner's decision | L |
| D7 | The 3 s from power-on as a gate (deliverable 12) | the firmware's share on the Pi 4 is not ours to cut without X1; 1.0 gates the stages we own and reports the firmware's (option 5) | M |
| D8 | Wi-Fi | already deferred by the owner (Q7) | M |
| D9 | Web extras: several users or roles, configuration backup and restore, firewall rules beyond the declared ports, log export | not in the description's minimum | M |

### 3.3 Drop

| # | Item | Why |
|---|---|---|
| X1 | A customised boot `.efi` with early framebuffer and early init | the stock loader and `local.lua` already select the slot and fall back (S4). It returns only if the measured loader stage turns out to be the cost against D7 |
| X2 | A general freestanding runtime beyond the appliance | the mission constraint |
| X3 | Router functions (routing, NAT, DHCP server, Wi-Fi access point) | "not a router" |

## 4. The two WIP branches: what to finish, and in what order

All of this follows the audit and the roadmap; none starts before the coders
resume. Two seats can work in parallel: the host (sb2) and the web (sc2).

**b57f926 (`claude/appliance-c2`): split it, and finish the larger half now.**
1. Split it with git on Neo, without a build:
   - `claude/appliance-c2-min` takes K2, K3, the confinement parsing,
     SpawnRequest and `options NULLFS`;
   - `claude/appliance-c2-park` keeps the whole commit unchanged for D3.

   The register fix in `stxshim.c` is separated from the D3 code by hand.
2. Fix what is known to be broken, on the -min half:
   - `SystemServiceActions::spawn` takes SpawnRequest;
   - `SystemActions` gains `set_sysctl`;
   - the build lists name `sysctl_value.cpp`.

   The CHORD event fix stays with -park.
3. One M4 batch: the host suites, the register test, and S5 again with a
   supervisor restart. Then hand it in to fold. **S.**

**b454772 (`claude/appliance-web`): finish all of it.**
1. sc2's next steps 1 to 9, as written.
2. Then K19 and K20, once K11, K13 and K14 have fixed the API they call.
3. sc2's four open questions, with recommendations, for the coordinator to
   batch:
   - (1) configuration writes go to the user partition, as K20 describes;
   - (2) a stop by request counts as healthy;
   - (3) a provisioning file on the user partition, prepared when the unit is
     imaged, with the console setup code only when no such file is present
     (field units often have no keyboard);
   - (4) the supervisor restarts `stxweb` with itself rather than adopting it.
     Sessions are lost, nothing else.

**Order after the audit** (host seat; the web seat in parallel from step 2):
1. b57f926 -min (above). S.
2. K4 and K6: normal-mode network, SSH, securelevel, console keys, pf. M.
3. K11 and K12: targets and their jails. M.
4. K13 and K14: signed packages and program A/B. M.
5. K5 with the signature: the system updater. M.
6. K15: downloads and the update service. M.
7. K7: x86-64. M; one download asked first.
8. K8: display and input capabilities. M.
9. The web seat joins K19 and K20 to steps 3 to 6 as each lands.
10. K10: both boards. The Pi can start after step 2, since its image exists.
11. A GUI.Forms foreground target, when the GUI.Forms adapter exists (option 6).

Estimate for 1.0 on top of what is written: about 7,000 to 10,000 lines
across the two seats, 20 to 30 M4 batches, and two owner hardware sessions
per board.

## 5. Options for the owner

Each option is asked once; the recommendation is listed first.

**Option 1. What the 1.0 image offers on its own screen**
- **1a (recommended).** The foreground target only. Configuration, the
  services console and status are on the web interface. A crashed target is
  restarted by the supervisor; a hung one is ended from the web or over SSH.
  Ctrl+Alt+F4 and the local supervisor GUI come after 1.0.
- **1b.** 1a, plus a Ctrl+Alt+F4 escape without a GUI: the shim ends the
  foreground target and the supervisor restarts it. Status goes to the text
  console. It brings back the chord, the watchdog and the keyboard read from
  D3. M, with tests on real USB keyboards on both boards.
- **1c.** The 2026-11-13 vision whole, with the local supervisor GUI: D2 to D4.

**Option 2. The supervisor's runtime for 1.0**
- **2a (recommended).** FreeBSD libc linked statically with our libc++, as
  built and tested in C1. D5 and D6 stay open until after 1.0.
- **2b.** Our own runtime for the supervisor in 1.0 (D5a, D6a). L, and it
  comes before every step after 1 in the order.

**Option 3. What lies under the display and input capabilities in 1.0**
- **3a (recommended).** The stock interfaces (`fbd`, a VT in graphics mode,
  evdev with a grab), given to the foreground target's jail alone by its
  devfs ruleset. There is no new kernel code, and pointer input is included;
  the interface stays the same if the shim replaces them later.
- **3b.** The shim's own surfaces (D3), kernel-enforced, ready for several
  foreground targets. Keyboard only, so pointer input still comes from evdev.

**Option 4. Whose keys the image trusts for programs and system updates**
- **4a (recommended).** Ed25519 public keys built into the read-only root
  when the image is made. A program or system image installs only if one of
  those keys signed it. Changing the keys takes a system update signed by a
  key the unit already trusts.
- **4b.** 4a, plus keys added on the user partition or from the web
  interface. Third-party vendors are easier to add, but anyone with the card
  out or the web password can add a key.
- **4c.** No signatures: a SHA-256 checked over an authenticated channel
  (SSH or a web login). Not hardened against a compromised download server.

**Option 5. The boot-time gate ("fast, Windows CE style")**
- **5a (recommended).** 1.0 gates the stages we own: from the loader's start
  to the foreground target's first frame within 1 s on both boards, servers
  started in parallel. The firmware's stages are measured and reported, and
  3 s from power-on is the gate after 1.0. The VM took 0.072 s from loader
  start to PID 1, measured: loader 0.016, kernel 0.044, root to PID 1 0.012.
- **5b.** Gate 1.0 on 3 s from power-on. This may bring back X1 and needs
  firmware and U-Boot tuning on the Pi 4.
- **5c.** Measure only, with no gate in 1.0.

**Option 6. When 1.0 counts as booting into a GUI.Forms application**

GUI.Forms has no FreeBSD or framebuffer host. The adapter belongs to
GUI.Forms, and the programme ties the appliance to GUI.Forms 2.0.
- **6a (recommended).** STXlib's 1.0 gate is met by a test foreground target
  drawing through K8. The coordinator asks GUI.Forms' coordinator now for
  the framebuffer host adapter, and the GUI.Forms gate closes when it lands.
- **6b.** STXlib 1.0 waits for the GUI.Forms adapter.

## 6. Facts the owner supplies (not choices)

- The x86 machine's make and model, or at least its Ethernet chip. K7's
  generic cut covers `em`, `igc` and `ix` either way.
- One example server target for the VM and board scenarios (the "program
  that hosts a radio" or a stand-in), and one foreground target.
- A time for each board's sessions, with an SD card, an HDMI display, a USB
  keyboard and an Ethernet cable.
