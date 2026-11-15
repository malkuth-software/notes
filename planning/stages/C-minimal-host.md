# C: the minimal custom host, scoped for 1.0

Seat sb2, 2026-11-15. A scoping note for the roadmap to 1.0, written under
the mission constraint (`notes/decisions/2026-11-15-mission-constraint.md`).
Nothing here was built or run: no M4 runs, no VMs. Measured figures come from
the C1 runs recorded in the track file (`tracks/stxlib/freestanding.md`).
Every size below is an estimate unless it says measured.

## 1. The test for keeping an item

An item is kept for 1.0 only if a minimal custom host needs it to boot the
owner's Raspberry Pi 4 B and an x86-64 machine into one GUI.Forms
application, with:
- the **failsafe**: when the appliance cannot come up, a logged reason, Ethernet and SSH;
- the **A/B update**: a new root written to the inactive slot, tried, and
  undone after three failed boots;
- **SSH**: key login only, in normal running as well as in the failsafe.

Everything else is deferred past 1.0 or dropped. Verification before 1.0 is
what the constraint allows: exhaustive checks where the domain allows, the
census, and targeted proofs.

Sizes:
- **S**: up to about 300 lines, one M4 batch;
- **M**: about 300 to 1,500 lines, two to four batches;
- **L**: more than 1,500 lines, or a hardware campaign.

## 2. What exists

| Item | State | Evidence |
|---|---|---|
| C1 bring-up (stxinit PID 1, supervisor, config and init section, registry, read-only root, A/B slots, failsafe, SSH in the failsafe, forced termination) | done in the arm64 VM | S3: 3 checks, all exhaustive suites 0 failed; S4: root 26,140 KB of 64 MB, slot B failed 3 times then A good, SSH login once; S5: terminate 1,427 ms; boot to PID 1 0.177-0.190 s (the stock image took 11.66 s) |
| Pi 4 SD image | built, not booted | 402,653,184 B; STXLIB-PI4 kernel 8.47 MB; needs the owner's board |
| x86-64 | nothing | no amd64 kernel configuration, sysroot, image or VM scenario |
| `claude/appliance-c2` at b57f926 (sb2) | WIP, does not build | 28 files, +4,568/-106 from 4a350c3 |
| `claude/appliance-web` at b454772 (sc2) | WIP, unbuilt | 23 files, +7,370/-44 from 4a350c3 |
| Own runtime (D5, D6) | not started; survey questions open | `DECISION_SURVEY.md` D5, D6 |
| Supervisor GUI on a framebuffer host | not started; GUI.Forms has no FreeBSD or framebuffer host | FORWARD_PROGRAMME §2, §7 item 2 |
| Formal verification of the supervisor | beyond 1.0 (mission constraint) | the 2026-11-15 decision |

## 3. Classification

### 3.1 Keep for 1.0

| # | Item | Why the minimal host needs it | Size |
|---|---|---|---|
| K1 | C1 as built: stxinit, the supervisor, config and init section, registry, A/B slot logic, failsafe, read-only root, S5 forced termination and death watch | the base of the host; done and tested in the VM | done |
| K2 | From b57f926: one registration per file, only on a file PID 1 opened (the orphan fix, `stxshim_register.h` and its test), and stxinit passing the shim file to the supervisor as descriptor 3 | without it, a supervisor restarted by stxinit cannot register again, so the S5 guarantees end at the first restart | S (written; finishing is the build fixes in §4) |
| K3 | From b57f926: the `sysctl` init command (`sysctl_value.h/.cpp`, the executor hook) | lets the init section set kernel tunables without a stock program in the root; written, with exhaustive syntax and range tests (496,452 and 1,680,012 cases against strtoll/strtoull) | S (written; needs `SystemActions::set_sysctl` and the build lists) |
| K4 | Ethernet with DHCP and `sshd` in normal running, as supervisor services, reusing the failsafe's configuration (key login only, host keys and `authorized_keys` on the user partition) | SSH is part of the test, and the update arrives over it | S |
| K5 | The updater: `stxupdate`, run over SSH, reads a root image on standard input, writes it to the inactive slot's sectors, checks its SHA-256 by reading it back against the hash given, sets `try` and `tries=0` in the slot file, and asks PID 1 to reboot. It reuses `boot_slots.cpp` (254 lines) for the slot file | the A/B update. LAYOUT.md specifies it ("later in C2"); nothing is written | M (about 500 lines with exhaustive tests of the slot-file transitions; one VM scenario: a good update, a bad image that falls back after 3 tries, and the VM killed while writing, which must leave `good` unchanged) |
| K6 | x86-64: an `STXLIB-AMD64` kernel cut from GENERIC by subsystem, keeping the drivers in A0-drivers (`em`, `igc`, `ix`, `xhci`, `vt_efifb`); an amd64 sysroot and program build; an amd64 disk image with the stock `BOOTX64.EFI`; a QEMU x86-64 scenario repeating S4 | one of the two machines | M (configuration and scripts about 600 lines; 3 to 5 M4 runs; one download, the pinned FreeBSD amd64 base, asked first with size) |
| K7 | Pi 4 on the owner's board: boot the built image, then run the failsafe, the update and the fallback by a written checklist | the other machine | S for the seat; one hardware session for the owner |
| K8 | Display and input capabilities in STXlib for hosted FreeBSD, over the stock interfaces: `/dev/fbN` (`fbd`), one VT switched to graphics mode, and evdev with an exclusive grab. The interface is the one in C-appliance-design §2.1, so a shim-owned device can replace what lies under it later without touching GUI.Forms | the GUI.Forms application must draw and read input. `fbd` and `evdev` are already in the built STXLIB-VM kernel (`fbd.o`, `evdev.o` in the S5 kernel link); the stock path also gives pointer input, which the shim does not | M (about 1,000 lines with tests; one VM scenario on a QEMU display, checked by comparing a screen dump with the expected pixels, not by eye) |
| K9 | The GUI.Forms application as a supervisor service: an unprivileged user, devfs rules for the framebuffer and input devices, the registry's restart policy | the application the host boots into | S on the STXlib side. The GUI.Forms host adapter is GUI.Forms work (`src/host/<platform>/`), size not mine to state; see option 6 |
| K10 | Pre-1.0 verification of the host: the exhaustive host suites already written (config, registry, shim rules, sysctl), the same for the updater, and targeted proofs of the slot-file and updater transitions | the constraint's verification for 1.0 | S to M, inside the items above |

### 3.2 Defer past 1.0

| # | Item | Why it can wait | Size when taken up |
|---|---|---|---|
| D1 | Own runtime: D5 (C subset) and D6 (libc++ slice) | the supervisor runs today on FreeBSD libc, linked statically with our libc++, and passed S3 to S5 that way. Running it without libc is not needed to boot an application with the failsafe, the update and SSH. This departs from the owner's 2026-11-13 answer that the supervisor runs on our own runtime, so it is option 2, not assumed | L |
| D2 | Supervisor GUI on a framebuffer host, Ctrl+Alt+F4 | not in the test; it also needs the GUI.Forms framebuffer host first | L |
| D3 | From b57f926: the shim's display surfaces, the keyboard read below the console, the chord, the chord-answer watchdog, the per-file event queues, the memory reserve | they serve D2; with K8 on the stock interfaces nothing in 1.0 calls them. Their pure rules and exhaustive tests are written | M to finish (kernel code is about 1,000 lines of the 1,212 in `stxshim.c`; the headers and tests are written) |
| D4 | Service confinement: jails, nullfs, devfs rulesets, the `folder`, `devices` and `network` settings (b57f926's boot_config and SpawnRequest changes, `options NULLFS`) | the 1.0 host runs one known application, not registered third-party servers | M |
| D5 | Services console (register, start and watch a game or server) | the same as D4 | M, after D2 and D4 |
| D6 | Web interface, and the control channel under it (sc2's branch) | SSH meets the remote-administration part of the test; the web service adds TLS, a password store and OpenSSL in the root | L (sc2's note: TLS server, password store, `stxweb.cpp`, assets, tests, build, VM scenario still to write) |
| D7 | Formal verification of the shim and the supervisor | beyond 1.0 by the owner's decision | L |
| D8 | The 3 s cold-boot gate (deliverable 12) | the VM already reaches PID 1 in under 0.2 s; on hardware the firmware's share is not ours to cut without D9. 1.0 measures and reports each stage on both machines instead (option 5) | M |
| D9 | Wi-Fi | already deferred by the owner (Q7) | M |
| D10 | Contention immunity beyond S5: CPU reservation, locked memory, the reserve | serves D2 | S to M |

### 3.3 Drop

| # | Item | Why |
|---|---|---|
| X1 | A customised boot `.efi` with early framebuffer and early init | the stock loader with `local.lua` already selects the slot and falls back (S4). A custom loader would serve only the 3 s budget and an early first frame; if D8 later shows the loader is the cost, it returns as a new item |
| X2 | A general freestanding runtime beyond the appliance | the mission constraint |
| X3 | A machine-specific x86 kernel cut before a machine is named | K6's generic cut boots any UEFI x86-64 with the A0 driver set; a per-machine cut is a later size optimisation, not a 1.0 need |

## 4. What of the two WIP branches to finish, and in what order

All steps follow the audit and the roadmap; none starts before the coders
resume.

**b57f926 (`claude/appliance-c2`): split it, finish the small half.**
1. Split it on Neo with git, with no build: `claude/appliance-c2-min` takes K2
   and K3, and the SpawnRequest refactor without the confinement field.
   `claude/appliance-c2-park` keeps the whole commit unchanged for D3 and D4.
2. Fix what is known to be broken, on the minimal half only:
   - `SystemServiceActions::spawn` takes the new SpawnRequest;
   - `SystemActions` gains `set_sysctl`;
   - `run_host_tests.sh` and `build_programs.sh` list `sysctl_value.cpp`.

   The CHORD event's surface field fix belongs to the parked half.
3. One M4 batch: the host suites, the shim register test, and S5 run again
   with a supervisor restart, to show that registration survives it. Then
   hand it in to fold. **S.**

**b454772 (`claude/appliance-web`, sc2): park it whole.** Nothing in it is
needed by the test above. Its parts are generic (JSON, HTTP, an
authentication module, a control protocol with a kqueue loop, registry
stop and restart), so they keep their value for D6, but finishing any of
them before 1.0 adds code the host does not call. sc2's four open questions
stay open with the branch. If option 4b is chosen, the control channel and a
command-line client over SSH are the part to finish, after step 3 of the
order below.

**Order for the minimal host after the audit:**
1. b57f926 minimal half (above). S.
2. K4: Ethernet and `sshd` in normal running; extend S4's VM scenario. S.
3. K5: the updater, with its VM scenario. M.
4. K6: x86-64 kernel, sysroot, image and QEMU scenario. M; one download asked first.
5. K8: display and input capabilities on the stock interfaces, with a test
   client and a screen-dump check in the VM. M.
6. K7: the Pi 4 on the owner's board, and the x86 machine, by one checklist
   per board: boot to the test client, failsafe, update, fallback, SSH. Owner sessions.
7. K9: the GUI.Forms application as the service, when the GUI.Forms
   adapter exists (option 6).

Steps 1 to 5 need no owner hardware. Step 6 can begin with step 4 done for
the Pi, since its image already exists.

## 5. Options for the owner

Each option is asked once; the recommendation is listed first.

**Option 1. What the 1.0 host includes**
- **1a (recommended).** The minimal host as in §1. The Ctrl+Alt+F4
  supervisor, the services console and the web interface come after 1.0.
- **1b.** 1a, plus a Ctrl+Alt+F4 escape without a GUI: the chord makes the
  shim terminate userspace and the supervisor restart the application, with
  status on the text console. It brings back the chord, the watchdog and the
  keyboard read from D3. M, and testing on real USB keyboards on both boards.
- **1c.** The 2026-11-13 vision whole in 1.0: D2 to D6.

**Option 2. The supervisor's runtime for 1.0**
- **2a (recommended).** FreeBSD libc linked statically with our libc++, as
  built and tested in C1. D5 and D6 stay open until after 1.0.
- **2b.** Our own runtime for the supervisor in 1.0 (D5a and D6a, as
  recommended in the survey). L, and it comes before K5 and K8 in the order.

**Option 3. What lies under the display and input capabilities in 1.0**
- **3a (recommended).** The stock interfaces: `fbd`, a VT in graphics mode,
  and evdev with a grab. There is no new kernel code, and pointer input is
  included. The interface is unchanged if the shim replaces them later.
- **3b.** The shim's own surfaces from b57f926. The pure rules are written
  and tested; the kernel side is unbuilt; keyboard only, so pointer input
  would still come from evdev.

**Option 4. sc2's web branch**
- **4a (recommended).** Park it unchanged at b454772, for D6 after 1.0.
- **4b.** Finish only the control channel and a command-line client used over
  SSH (status, start, stop, restart). M, about 1,000 to 1,500 more lines.
- **4c.** Finish the web interface for 1.0. L, and OpenSSL goes into the root.

**Option 5. The 3 s cold boot**
- **5a (recommended).** At 1.0, measure and report each boot stage on both
  boards against C-appliance-design §8's table; the gate itself comes after
  1.0.
- **5b.** Gate 1.0 on 3 s. This may bring back X1 and firmware tuning on the Pi.

**Option 6. When the 1.0 host counts as booting into a GUI.Forms application**

GUI.Forms has no FreeBSD or framebuffer host. Its adapter belongs to
GUI.Forms; the programme ties the appliance to GUI.Forms 2.0.
- **6a (recommended).** STXlib's host gate is met by a test client drawing
  through the K8 capabilities. The coordinator asks GUI.Forms' coordinator
  now for the framebuffer host adapter, and the GUI.Forms application gate
  closes when the adapter lands.
- **6b.** STXlib 1.0 waits for the GUI.Forms adapter.

## 6. Facts the owner supplies (not choices)

- The x86 machine's make and model, or at least its Ethernet chip. K6's
  generic cut covers `em`, `igc` and `ix` either way.
- A time for the hardware sessions in step 6, with the Pi 4, an SD card, an
  HDMI display, a USB keyboard and an Ethernet cable.
