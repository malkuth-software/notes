# C: the appliance image, scoped for 1.0

Seat sb2, 2026-11-15, revision 3. A scoping note for the roadmap to 1.0,
measured against `notes/decisions/2026-11-15-mission-constraint.md` in full:
- the mission constraint;
- the owner's description of the appliance image;
- what "hardened" means: the image's surface made as small as possible, by
  subtraction.

Revision 3 removes the jails, Capsicum and rctl that revision 2 kept, and
adds a surface inventory (§3).

Nothing here was built or run: no M4 runs, no VMs. Measured figures come
from the C1 runs recorded in the track file (`tracks/stxlib/freestanding.md`)
and `stages/C1-kernel-cuts.md`. Every size is an estimate unless it says
measured.

## 1. The test for keeping an item

The image is a utility machine for field terminals and industrial programs,
a minimal server and fat-client host. It runs one or more registered
targets, each started by the supervisor as a foreground program or as a
server, from the drive or downloaded from the web, with update services for
those programs. It is fast in the manner of Windows CE, and configured with
OpenWRT-like ease, but it is not a router.

**Hardening is subtraction.** The image holds as little code, and as few
components, services, daemons, devices, open ports, accounts and
configuration knobs, as that machine needs, and nothing else. No confinement
machinery is added as a means of hardening: no jails, no Capsicum, no rctl.

An item is kept for 1.0 when both boards (the owner's Raspberry Pi 4 B and an
x86-64 machine) need it to be that machine. In practice, both must:
1. boot quickly into a foreground target and any server targets;
2. take targets from the drive or the web, verify them, update them and
   roll them back;
3. be configured through a web interface, with SSH beside it;
4. keep C1's system A/B update and failsafe.

Each piece of the image must be named in the inventory (§3) with the item it
serves. Verification before 1.0 is what the constraint allows: exhaustive
checks where the domain allows, the census, and targeted proofs.

Sizes:
- **S**: up to about 300 lines, one M4 batch;
- **M**: about 300 to 1,500 lines, two to four batches;
- **L**: more than 1,500 lines, or a hardware campaign.

## 2. What exists

| Item | State | Evidence |
|---|---|---|
| C1 bring-up: stxinit as PID 1, the supervisor, config and init section, registry with restart policy, read-only root, A/B slots, failsafe, SSH in the failsafe, forced termination | done in the arm64 VM | S3: all exhaustive suites 0 failed; S4: root 26,140 KB of 64 MB, slot B failed 3 times then A was good, SSH login once; S5: terminate 1,427 ms; boot to PID 1 0.177-0.190 s, against 11.66 s for the stock image |
| Kernel cuts | 15 rounds in the VM, none reverted | PT_LOAD 15,578,528 B to 6,619,776 B (58 % less) |
| Pi 4 SD image | built, not booted | 402,653,184 B; STXLIB-PI4 kernel 8.47 MB |
| x86-64 | nothing | no amd64 configuration, sysroot, image or VM scenario |
| `claude/appliance-c2` at b57f926 (sb2) | WIP, does not build | 28 files, +4,568/-106: shim C2, confinement parsing, sysctl command |
| `claude/appliance-web` at b454772 (sc2) | WIP, unbuilt | 23 files, +7,370/-44: control channel, JSON, HTTP, authentication, API |
| Own runtime (D5, D6) | not started; open in the survey | `DECISION_SURVEY.md` |
| Program packages, downloads, program updates | nothing | new with the owner's description |

## 3. Surface inventory

What the 1.0 image keeps, and why each piece is needed. Anything absent from
these tables is absent from the image. The image build checks this
exhaustively, not by sample (K6):
- every file in the root is compared with the manifest;
- every setuid or setgid bit fails the build;
- every listening socket in the VM is compared with §3.4.

### 3.1 What the image removes from what C1 carries

| Removed | Now in C1's image or kernel | Why it can go |
|---|---|---|
| Stock account files | `/etc/master.passwd`, `passwd`, `group`, `pwd.db`, `spwd.db` copied whole from base (about 25 accounts: toor, daemon, operator, bin, tty, kmem, games, news, man, smmsp, mailnull, bind, unbound, proxy, _pflogd, uucp, pop, www, ntpd, hast, tests, nobody and others) | replaced by a generated file with the accounts in §3.3 only |
| `/etc/services`, `/etc/protocols` as base ships them | copied whole | cut to the entries sshd, dhclient and our programs look up; to be confirmed by tracing their lookups |
| `/etc/login.conf` as base ships it | copied whole | one default class, which sshd needs |
| Kernel options kept in C1 for the supervisor's protection | MAC, AUDIT, RACCT, RCTL | nothing in the image uses them: no MAC policy, no auditd, no rctl |
| Kernel debugger in the release kernel | KDB, KDB_TRACE, DDB | kept only in a diagnosis kernel built separately (`diag_hang.sh`), never in the image |
| Loadable modules | `/boot/kernel/*.ko` that a stock build installs | the kernel is built with no modules; whatever is needed is compiled in, and securelevel 1 forbids loading in any case |
| Kernel devices not used by the board | per board: everything but its boot disk, Ethernet, USB host, keyboard, mouse, framebuffer, console UART | a per-board cut after batch 2. The Pi keeps `sdhci`/`genet`/`xhci`; x86 keeps its disk driver, `em`/`igc`/`ix`, `xhci` |
| 802.11 stack | `wlan` and the IEEE80211 options still in GENERIC | Wi-Fi is deferred (Q7) |
| UFS extras on a read-only root | SOFTUPDATES, SUIDDIR, UFS_DIRHASH | a read-only root never writes; to be checked with a boot |
| Kernel crypto drivers not used by the kernel | `cryptodev`, the armv8 crypto glue when nothing in the kernel uses it | userspace crypto (sshd, TLS) is in libcrypto; to be checked against the kernel's own users |
| `options NULLFS` | added by b57f926 | served only the jails |
| Device nodes | everything devfs creates for the kept drivers | hidden by one devfs ruleset at boot except §3.3's list; the supervisor applies it through devfs's ioctl, so `/sbin/devfs` stays out |

Base daemons stay out entirely: syslogd, cron, devd, moused, ntpd, inetd,
sendmail and the rc system. None is in C1's image now. Neither is any setuid
or setgid file: no setuid program is in `root_manifest.txt`, and K6 makes
that a build failure rather than a fact checked once.

### 3.2 Programs and libraries that remain

| Piece | Why it is needed | Item |
|---|---|---|
| Kernel (one per board, cut) | | K1, K7 |
| `stxinit` (PID 1) | FreeBSD panics without PID 1; it starts the supervisor and restarts it | K1 |
| `stxsupervisor` | config, init section, targets, slots, failsafe | K1, K11 |
| `/dev/stxshim` (S5 part only) | forced termination of userspace, the protected supervisor, death watch; openable only by a file PID 1 opened | K1, K2 |
| `stxweb` | the web configuration; one listener | K15-K18 |
| `stxupdate` | the system A/B update | K5 |
| package verifier and downloader (in the supervisor or one small program) | targets from the web, signed | K12-K14 |
| `ld-elf.so.1`, libc, libcrypto, libssl, libz and whatever `ldd` names for the kept programs | run-time linking; libcrypto for sshd and signatures, libssl for stxweb and HTTPS downloads (option 8) | K4, K12, K16 |
| `sshd`, `sshd-session`, `sshd-auth`, `ssh-keygen`, `/etc/ssh/moduli` | SSH, key login only; host keys made once | K4 |
| `dhclient`, `dhclient-script`, `ifconfig`, `route`, `arp`, `hostname` | DHCP on Ethernet | K4 |
| `/bin/sh` and `cat`, `chmod`, `cp`, `mkdir`, `mv`, `rm`, `sleep`, `pkill`, `sed`, `logger` | `dhclient-script` is a shell script and calls them; root's SSH session needs a shell for recovery | K4 |
| `mount`, `sysctl` | the failsafe section, and diagnosis over SSH | K1 |
| `/boot/lua`, `/boot/defaults`, stock loader | slot selection and fallback (S4) | K1 |

A later subtraction, not for 1.0 (D10): a DHCP client of our own in the
supervisor would remove `dhclient-script` and most of the shell utilities
from the boot path. The shell would stay only for SSH recovery.

### 3.3 Accounts and device nodes that remain

| Kind | Entries | Why |
|---|---|---|
| Accounts | `root` (password locked, SSH key only); `sshd` (privilege separation); `_dhcp` (dhclient drops to it); `stxweb` | each is used by a kept program |
| Target identities | numeric uid and gid per target from a reserved range, with no passwd entry | targets are registered at run time and the root is read-only; separate uids keep one target's files from another's with the stock permission bits, and add no account and no machinery |
| Device nodes | `null`, `zero`, `random`, `urandom`, `fd/*`, `stdin`/`stdout`/`stderr`, `console`, `ptmx` and `pts/*` (sshd), `bpf` (dhclient), the boot disk's partitions and labels (mount, `stxupdate`), `stxshim`, and for the foreground target only `fb0`, its VT and `input/event*`, by group | each is opened by a kept program; the foreground target's devices carry its gid |

### 3.4 Listeners that remain

| Listener | Mode | Why |
|---|---|---|
| sshd, TCP 22 | normal and failsafe | administration and recovery |
| stxweb, TCP 443 | normal | the web configuration |
| dhclient, BPF and UDP 68 | normal and failsafe | Ethernet address |
| each server target's declared ports | normal | the owner's minimal servers |

Nothing else listens. The VM scenario reads the kernel's full socket lists
(`net.inet.tcp.pcblist`, `net.inet.udp.pcblist`) from a test program and
compares them with this table, so the claim covers every socket.

## 4. Classification

### 4.1 Keep for 1.0

**The host**

| # | Item | Why | Size |
|---|---|---|---|
| K1 | C1 as built | the base; done and tested in the VM | done |
| K2 | From b57f926: one registration per file, only on a file PID 1 opened (the orphan fix), and stxinit passing the shim file as descriptor 3 | without it the S5 guarantees end at the first supervisor restart | S (written; the `stxshim.c` part is separated from D3 code by hand) |
| K3 | From b57f926: the `sysctl` init command | sets the kernel's knobs from the init section without a stock program; written, with exhaustive tests (496,452 syntax and 1,680,012 range cases against strtoll/strtoull) | S |
| K4 | Ethernet (DHCP or static) and `sshd` in normal running, key login only, keys on the user partition | SSH is in the test | S |
| K5 | `stxupdate`: a signed root image from the web or over SSH; written to the inactive slot, read back to check it, `try` set, reboot; reuses `boot_slots.cpp` | the A/B update, as LAYOUT.md specifies; not written | M (about 600 lines with exhaustive slot-transition tests; VM: good image, bad image, wrong signature, VM killed while writing) |
| K6 | Subtraction, and the checks that keep it. Everything in §3.1. A generated account file. A no-module kernel per board. Securelevel 1 once the init section is done: it removes module loading and `/dev/mem` and is a single knob, but securelevel 2 is not used, because it forbids the raw slot writes K5 needs. Console VT switching and the keyboard debug, halt and reboot keys off through K3 (the `kern.vt.kbd_*` names to be checked against the pinned source). And the three exhaustive checks: the root against the manifest, no setuid or setgid file, the listeners against §3.4 | "hardened": the inventory made true and kept true | M |
| K7 | x86-64: `STXLIB-AMD64` cut from GENERIC by subsystem and to the A0 drivers; amd64 sysroot, programs and image with the stock `BOOTX64.EFI`; QEMU x86-64 scenario repeating S4 | the second board | M (about 600 lines; 3 to 5 runs; one download, the pinned amd64 base, asked first with its size) |
| K8 | Display and input capabilities in STXlib over the stock interfaces (option 3a): `/dev/fb0`, one VT in graphics mode, evdev with an exclusive grab; interface as in C-appliance-design §2.1 | the foreground target draws and reads input; `fbd` and `evdev` are already in the built kernel (`fbd.o`, `evdev.o` in the S5 link), and evdev gives pointer input | M (about 1,000 lines with tests; VM scenario checked against a screen dump pixel by pixel) |
| K9 | Boot-time gate on the stages we own (option 5) | "fast, Windows CE style". The foreground target starts first, servers in parallel, and no download is on the boot path. Every subtraction above also shortens the boot | S to measure |
| K10 | Pi 4 and x86 sessions by checklist: boot, targets, web configuration, program install and rollback, system update and fallback, failsafe, SSH, the listener check | the two boards | S for the seat; owner sessions |

**Targets**

| # | Item | Why | Size |
|---|---|---|---|
| K11 | Targets in the config: at most one foreground target holding the screen; any number of servers; enable at boot; restart policy; the target's folder (its working and data directory, under `/user`), its uid, its declared ports and, for the foreground one, its devices | the owner's description. The registry and restart policy exist; the rest is new or comes from b57f926's parsing (§5) | M |
| K12 | Program packages: an archive with a manifest (name, version, files with sizes and SHA-256) signed with Ed25519 through libcrypto, which is already in the root; a host-side signing tool; verification at install and again at every start, because the FAT32 user partition can be edited with the card out; versions only move forward | programs from the web or the drive, on a machine that runs only what its keys allow (option 4). Checking at every start costs a hash of the program; my estimate is tens of milliseconds for 10 MB on the Pi 4, whose cores lack SHA instructions, to be measured | M |
| K13 | Program A/B: two slots per target on the user partition; a new version is tried and kept after the target's stated healthy time; 3 failed starts return the target to its last good slot. The rule is the system slots' rule, tested the same way | updates that cannot leave a field unit dead | M |
| K14 | Downloads and the update service: a GET client built on the HTTP code from sc2's branch, so neither `libfetch` nor `fetch` enters the image. It runs as its own uid and writes only into the target's staging area. Each target polls its update URL on a stated interval, or is updated by hand from the web or by an upload | "downloaded from the web", with update services. Transport is option 8 | M |

**Web configuration (sc2's branch)**

| # | Item | Why | Size |
|---|---|---|---|
| K15 | All of b454772: control protocol, server and channels; the kqueue loop; the `control = none\|read\|operate` setting; registry stop and restart; JSON, HTTP, authentication; the API | OpenWRT-like ease; none of it is surplus | written, unbuilt |
| K16 | sc2's remaining list: check `api.cpp`; the control client; the TLS server (TLS 1.3 only, ECDSA P-256 self-signed, fingerprint on the console); the password store (Argon2id if the pinned OpenSSL has it, otherwise scrypt); `stxweb.cpp`; assets; tests; build; the VM scenario | the same; Q6 decided a separate service, our own HTML and JSON, a self-signed certificate | L (estimate 3,000 to 4,000 lines) |
| K17 | Pages and API for 1.0: targets (register from the drive or a URL, start, stop, restart, enable, folder, ports, devices); program updates (check, install, roll back, upload); system update (upload to K5); network (DHCP or static, host name); access (password, SSH keys); status and each target's log tail | the description, item by item. Each page is a configuration knob, so the list stays at what the machine needs | M to L |
| K18 | Persistent configuration: the factory configuration in the root; the running configuration in two files on the user partition, written by turns with a sequence number and fsynced. At boot the supervisor takes the newest that parses, then the older, then the factory one, then the failsafe | sc2's open question 1. A rename on msdosfs does not survive a crash atomically; two files by turns do | S to M |

### 4.2 Defer past 1.0

| # | Item | Why it can wait | Size later |
|---|---|---|---|
| D1 | Own runtime: D5 (C subset), D6 (libc++ slice) | the supervisor runs on FreeBSD libc linked statically with our libc++ and passed S3 to S5 that way. It departs from the owner's 2026-11-13 answer, so it is option 2, not assumed | L |
| D2 | Local supervisor GUI, Ctrl+Alt+F4 | the web interface carries configuration and the services console; a locked-down terminal gains little from a local escape (option 1) | L |
| D3 | From b57f926: the shim's display surfaces, keyboard read below the console, chord, chord-answer watchdog, per-file event queues, memory reserve | they serve D2 and several foreground targets taking turns, and they are about 1,000 lines of kernel code. Under subtraction they enter the image only with a need. Pure rules and exhaustive tests are written | M |
| D4 | Several foreground targets switching the screen | follows D3 | M |
| D5 | Formal verification of the shim and the supervisor | beyond 1.0 by the owner's decision | L |
| D6 | 3 s from power-on as a gate (deliverable 12) | the Pi 4's firmware share is not ours to cut without X1 (option 5) | M |
| D7 | Wi-Fi | deferred by the owner (Q7) | M |
| D8 | Web extras: users and roles, backup and restore, log export | not in the minimum; each is another knob | M |
| D9 | USB mass storage as a program source | "included on the drive" is met by the boot drive; `umass` and CAM come in only if the owner wants USB sticks | S |
| D10 | Own DHCP client, removing `dhclient-script` and most shell utilities | a further subtraction (§3.2) | M |

### 4.3 Drop

| # | Item | Why |
|---|---|---|
| X1 | A customised boot `.efi` | the stock loader and `local.lua` select the slot and fall back (S4). It returns only if the measured loader stage is the cost against D6 |
| X2 | A general freestanding runtime | the mission constraint |
| X3 | Router functions: routing, NAT, a DHCP server, an access point | "not a router" |
| X4 | Jails, nullfs, per-target devfs rulesets, Capsicum work of ours, rctl, and the kernel options kept for them | the owner's definition of hardening. Base sshd and dhclient sandbox themselves with Capsicum when the kernel has it; whether `CAPABILITIES` and `CAPABILITY_MODE` stay in the kernel for them is part of K6's check (both programs run without it, losing only their own sandbox) |

## 5. What b57f926's confinement parsing becomes

| In b57f926 | Becomes |
|---|---|
| `folder` (strict path below `/user`; errors `folder_malformed`, `folder_outside_user`, `folder_with_directory`) | kept: the target's working and data directory, created by the supervisor and owned by the target's uid. No mount, no `/srv` (`confined_working_directory` goes) |
| `devices` (at most 8 devfs patterns, each at most 199 bytes; `device_pattern_malformed`, `too_many_devices`) | kept for the foreground target only: the device nodes the boot ruleset unhides and gives to its gid. A server target that declares devices is refused |
| `network = none\|inherit` (`service_network_unknown`) | removed: without jails there is no per-target network. Its place goes to `ports`, the declared listeners that §3.4 checks |
| `confinement_without_folder` | removed |
| `SpawnConfinement` inside SpawnRequest | replaced by the target's uid, gid, folder and, for the foreground target, its devices |
| `options NULLFS` in both kernels | removed |
| `test_exhaustive_folders` (46,655 values), the other refusal tests | kept for `folder` and `devices`; the network and confinement cases go |

Size: S. It is part of step 2 of the order below.

## 6. The two WIP branches: what to finish, and in what order

All of it follows the audit and the roadmap. Two seats can work in
parallel: the host (sb2) and the web (sc2).

**b57f926: split it, and finish the -min half.**
1. Split it with git, without a build:
   - `claude/appliance-c2-min` takes K2, K3, the parsing of §5, and SpawnRequest;
   - `claude/appliance-c2-park` keeps the commit unchanged for D3.
2. On -min:
   - rework §5;
   - give `SystemServiceActions::spawn` SpawnRequest (uid, gid, folder);
   - give `SystemActions` its `set_sysctl`;
   - add `sysctl_value.cpp` to the build lists;
   - drop `options NULLFS`.
3. One M4 batch: the host suites, the register test, S5 again with a
   supervisor restart. Then the hand-in. **S.**

**b454772: finish all of it** (K15-K18).
1. sc2's steps 1 to 9.
2. Then K17 and K18, once K11 to K13 have fixed the API they call. Nothing
   in sc2's branch depended on jails, so this part is unchanged from
   revision 2.
3. sc2's open questions, with recommendations for the coordinator to batch:
   - (1) configuration writes as K18 describes;
   - (2) a stop by request counts as healthy;
   - (3) a provisioning file on the user partition when the unit is imaged,
     with the console setup code only when it is absent;
   - (4) the supervisor restarts `stxweb` with itself rather than adopting it.

**Order after the audit** (host seat; the web seat in parallel):
1. b57f926 -min. S.
2. K4 and K6: normal-mode network and SSH, the subtraction of §3.1 and its
   three checks, securelevel 1, console keys. M.
3. K11: targets, folders, uids, ports, the foreground target's devices. M.
4. K12 and K13: signed packages and program A/B. M.
5. K5: the system updater with signatures. M.
6. K14: downloads and the update service. M.
7. K7: x86-64. M; one download asked first.
8. K8: display and input. M.
9. The web seat joins K17 and K18 to steps 3 to 6 as each lands.
10. K10: both boards. The Pi can start after step 2.
11. A GUI.Forms foreground target, when the GUI.Forms adapter exists (option 6).

Estimate for 1.0 on top of what is written: about 6,000 to 9,000 lines
across the two seats, which is less than revision 2 because the jail and
Capsicum work is gone. Add 20 to 30 M4 batches, and two owner sessions per
board.

## 7. Options for the owner

Each option is asked once; the recommendation is listed first.

**Option 1. What the image offers on its own screen**
- **1a (recommended).** The foreground target only. Configuration, the
  services console and status are on the web. A crashed target is
  restarted; a hung one is ended from the web or over SSH. Ctrl+Alt+F4 and
  the local supervisor GUI come after 1.0.
- **1b.** 1a, plus Ctrl+Alt+F4 without a GUI: the shim ends the foreground
  target and the supervisor restarts it. It brings in the chord, the
  watchdog and the keyboard read from D3, about 600 lines of kernel code. M.
- **1c.** The 2026-11-13 vision whole, with the local supervisor GUI (D2 to D4).

**Option 2. The supervisor's runtime for 1.0**
- **2a (recommended).** FreeBSD libc linked statically with our libc++, as in
  C1. D5 and D6 stay open until after 1.0.
- **2b.** Our own runtime for the supervisor in 1.0 (D5a, D6a). L, before
  step 2 of the order.

**Option 3. What lies under the display and input capabilities in 1.0**
- **3a (recommended).** The stock interfaces: `fbd`, one VT in graphics
  mode, evdev with a grab. Only the foreground target can open them: the
  boot ruleset unhides `fb0`, its VT and the input devices for that
  target's group, and no other target or program has those nodes. There is
  no new kernel code, and pointer input is included. The interface stays the
  same if the shim replaces them later.
- **3b.** The shim's own surfaces (D3): kernel-enforced, ready for several
  foreground targets, but about 1,000 lines of kernel code in the image.
  Keyboard only, so pointer input still comes from evdev.

**Option 4. Whose keys the image trusts for programs and system updates**
- **4a (recommended).** Ed25519 public keys built into the read-only root
  when the image is made. Changing them takes a system update signed by a
  key the unit already trusts.
- **4b.** 4a, plus keys added from the user partition or the web. Third-party
  vendors are easier to add, but anyone with the card out or the web
  password can add a key.
- **4c.** No signatures: a SHA-256 checked over an authenticated channel.
  This is less code, but the unit then runs whatever a compromised download
  server sends.

**Option 5. The boot-time gate**
- **5a (recommended).** 1.0 gates the stages we own: from the loader's start
  to the foreground target's first frame within 1 s on both boards. The
  firmware's stages are measured and reported, and 3 s from power-on is the
  gate after 1.0. The VM took 0.072 s from loader start to PID 1, measured:
  loader 0.016, kernel 0.044, root to PID 1 0.012.
- **5b.** Gate 1.0 on 3 s from power-on. This may bring back X1 and needs
  firmware and U-Boot tuning on the Pi 4.
- **5c.** Measure only, with no gate in 1.0.

**Option 6. When 1.0 counts as booting into a GUI.Forms application**
- **6a (recommended).** STXlib's gate is met by a test foreground target
  drawing through K8. The coordinator asks GUI.Forms' coordinator now for
  the framebuffer host adapter (GUI.Forms work), and the GUI.Forms gate
  closes when it lands.
- **6b.** STXlib 1.0 waits for the adapter.

**Option 7. A packet filter**
- **7a (recommended).** No packet filter. Nothing listens beyond §3.4, which
  is true by construction and checked over every socket in the VM. A filter
  would add the kernel's `pf` (a packet parser in the kernel, with its own
  rule language) and a rule file to keep in step with the listeners: more
  surface, guarding ports where nothing answers.
- **7b.** `pf` compiled in, refusing all inbound traffic except §3.4,
  generated from the config. It guards against a target opening a port it
  did not declare, at the cost of the code above. M.

**Option 8. How the image fetches packages and updates**
- **8a (recommended).** HTTPS with certificate checks, through libssl, which
  stxweb already brings in. The clock comes from one SNTP query at network
  up (about 150 lines of ours), because the Pi 4 has no real-time clock, and
  certificate dates need one.
- **8b.** Plain HTTP. The Ed25519 signature (option 4a) and forward-only
  versions already decide what installs. That means no TLS client and no
  clock, but the transfer is visible on the network, and an attacker on the
  path can withhold updates.

## 8. Facts the owner supplies (not choices)

- The x86 machine's make and model, or at least its Ethernet chip and disk
  type, for its kernel cut.
- One example server target (the "program that hosts a radio" or a stand-in)
  and one foreground target, for the VM and board scenarios.
- A time for each board's sessions, with an SD card, an HDMI display, a USB
  keyboard and an Ethernet cable.
