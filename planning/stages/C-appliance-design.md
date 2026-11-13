# C: appliance design questions (FORWARD_PROGRAMME section 7)

Seat sb2, 2026-11-13. Each question has numbered options, the recommended
one first. Recommendations are this seat's, not decisions. The column
"whose" says who should answer: the owner, or the coordinator (with the
GUI.Forms coordinator where GUI.Forms is involved). Citations are
`S:path:line` at freebsd-src `fb9033d2876d` (`releng/15.2`, BETA2;
`A0-freebsd-pin.md`). Facts the answers rest on are in `A0-boot-path.md`
and `A0-drivers.md`.

The owner's framing (decisions record, 2026-11-13): the appliance and its
formal verification are GUI.Forms 2.0; STXlib's work on them proceeds now,
nothing is asked of GUI.Forms before 1.0, and phase I has priority on the
integrator and the M4.

| # | Question | Whose | Recommendation in one line |
|---|---|---|---|
| 1 | Init and the supervisor's death | owner | a tiny verified PID 1 of ours that only starts, reaps and respawns the supervisor |
| 2 | GUI.Forms host on the appliance | coordinator with GUI.Forms coordinator | STXlib offers display and input capabilities (section 2.1); the host adapter is GUI.Forms 2.0 work |
| 3 | Contention immunity | owner (what "terminate" covers); seat (mechanism) | real-time priority, locked and OOM-protected memory, shim-owned display and chord; terminate = kill all but PID 1 and supervisor, then sync |
| 4 | Init script language | owner | the config format with a small, terminating command set; anything else runs as a hosted program |
| 5 | File systems | owner | FAT32 boot partition (read-only in use) and FAT32 user part by default; UFS2 selectable per partition |
| 6 | Web interface | owner | a separate hosted web service talking to the supervisor through a narrow local protocol; our own HTML; password login, sessions, self-signed TLS shown on the local console |
| 7 | Wi-Fi | owner | no onboard Pi Wi-Fi at the pin: a supported USB dongle on the Pi; Intel Wi-Fi on x86 |
| 8 | Reference hardware and the 3 s budget | owner (purchase, budget) | Raspberry Pi 4 B and an x86-64 mini PC with Intel Ethernet and Intel Wi-Fi; a proposed per-stage budget |

---

## 1. Init and the supervisor's death

Facts. The kernel runs the first program found in `init_path`, by default
`/sbin/init:/sbin/oinit:/sbin/init.bak:/rescue/init`
(`S:sys/kern/init_main.c:705-709`), overridable by the loader variable
`init_path` (759-762). If PID 1 exits while the system is not rebooting,
the kernel panics: "Going nowhere without my init!"
(`S:sys/kern/kern_exit.c:289-291`). `kill(-1, ...)` from a process spares
PID 1, system processes and the caller (`S:sys/kern/kern_sig.c:1810-1811`).
A process can become the reaper of its descendants with
`procctl(PROC_REAP_ACQUIRE)` and kill them all with `PROC_REAP_KILL`
(`S:sys/kern/kern_procctl.c:145`, 556, 1027, 1053).

Options:
1. **A minimal PID 1 of ours (recommended).** A few hundred lines, house
   style, on STXlib's own runtime from C2 (hosted on FreeBSD libc in C1). It
   does four things: start the supervisor; reap zombies; respawn the
   supervisor when it dies (with a bounded back-off and a counter shown on
   the next start); carry out reboot and power-off. It reads no
   configuration and runs no scripts, so it is small enough to prove
   completely early. The supervisor acquires the reaper role for the
   services it starts. The shim watches the supervisor too, as a second
   path that does not depend on PID 1 (question 3).
2. **The supervisor is PID 1.** Fewer processes, but any supervisor crash
   panics the kernel, which contradicts the escape the owner asked for
   ("even if everything else short of the kernel crashes, you can always get
   out"). A panic-reboot is a slow and lossy recovery.
3. **The shim takes over init's role.** The panic in `kern_exit.c` is not a
   hook a module can change; this needs a patched kernel, which puts more of
   FreeBSD's code in our verification scope and in every re-pin.
4. **FreeBSD's `/sbin/init`** running the supervisor from `/etc/ttys`
   (init respawns ttys entries). Stock and quick for a first boot, but init
   runs the rc system and is not ours or verified. Usable as a one-day
   scaffold in C1 only.

## 2. GUI.Forms on the appliance: a framebuffer and input host

Facts. The loader passes the GOP framebuffer to the kernel
(`MODINFOMD_EFI_FB`, `S:stand/efi/loader/bootinfo.c:184-208`), and
`vt_efifb` picks it up (`S:sys/dev/vt/hw/efifb/efifb.c:76-93`). Userspace
can map a framebuffer through `/dev/fbN` (`S:sys/dev/fb/fbd.c:163`,
191-192) or through the console device (`S:sys/dev/vt/hw/fb/vt_fb.c:155`).
Input reaches userspace through evdev, `/dev/input/eventN`
(`S:sys/dev/evdev/cdev.c:781`), with an exclusive grab (`EVIOCGRAB`, 542).
There is no GPU path and none is needed. The loader rejects GOP modes that
have no linear framebuffer (`S:stand/efi/loader/framebuffer.c:630-631`).

GUI.Forms' hosts live in GUI.Forms (`src/host/<platform>/`); the adapter is
GUI.Forms work, agreed with its coordinator, and taken up at GUI.Forms 2.0.
STXlib's part is the two capabilities below, in phase I's vocabulary
(owned types with a layout we define, error records, each capability
reporting whether it is supported).

Options for what sits under the capabilities:
1. **A shim-owned display and input device (recommended for the
   appliance).** The shim takes the framebuffer from the boot metadata,
   gives each client a surface, and alone decides which surface is on
   screen; it reads keyboards below the console, removes the reserved chord,
   and hands the rest on. This is what makes question 3's guarantees hold.
2. **The stock interfaces** (`/dev/fbN` or the console mapping, a dedicated
   VT in graphics mode, evdev with a grab). Enough for C1 and C2's first
   frames and for a FreeBSD workstation host; not contention-immune (see
   question 3). The capability interface is the same, so moving from 2 to 1
   does not touch GUI.Forms.

### 2.1 The capabilities STXlib offers (proposed)

**Display.**
- `display` query: one record per output with width and height in pixels,
  stride in bytes, pixel format from a fixed set we define (32-bit with
  8 bits per channel in either byte order, and 16-bit 5-6-5 if a board
  needs it; derived from the GOP masks, `S:stand/efi/loader/framebuffer.c:113-145`),
  and physical size when the display reports EDID (509-553). The mode is the
  firmware's: no mode setting in the first version.
- `display_surface`, an owning handle. It owns a back buffer in ordinary
  memory, sized stride times height and checked against a stated limit
  before allocation. The client draws into a borrowed view of it, valid
  while the handle lives.
- `present(damage rectangles)` copies the damaged rows to the scanout
  buffer when the surface is on screen, and returns one of: presented;
  inactive (another surface, for instance the supervisor's, holds the
  screen; nothing was copied); or a failure record (display lost).
- Events: `surface_activated` (repaint everything) and
  `surface_deactivated`.
- Stated absences: no vertical sync on a firmware framebuffer, no GPU, no
  hardware cursor, no rotation in the first version.

**Input.**
- Events as owned records, each with a monotonic timestamp in nanoseconds:
  key (a key code from an enumeration we define, based on USB HID usage
  codes; pressed, released or repeated; modifier state; and the UTF-8 text
  the active keymap produces, possibly empty); pointer (relative motion or
  absolute position in display pixels, button state, wheel); touch (contact
  identity, position, down, move or up); device added or removed.
- A bounded queue per client. Overflow is reported as a `dropped(count)`
  event, never silently.
- The reserved chord (Ctrl+Alt+F4) is never delivered to a client.
- Keymaps are data loaded by STXlib; GUI.Forms receives both the key code
  and the text, so its own shortcuts do not depend on the layout.

What GUI.Forms would need to confirm with its coordinator: the pixel
formats it can render, whether it wants damage-based presenting (proposed)
or whole frames, and how it maps our key codes to its own.

## 3. Contention immunity

Facts.
- **CPU:** `rtprio(2)` gives real-time scheduling classes
  (`S:sys/kern/kern_resource.c:396`, 490-495).
- **Memory:** `mlockall(2)` (`S:sys/vm/vm_mmap.c:1146`);
  `procctl(PROC_SPROTECT)` marks a process `P_PROTECTED`
  (`S:sys/kern/kern_procctl.c:56-67`, 1021), and the out-of-memory killer
  skips protected processes (`S:sys/vm/vm_pageout.c:1985`).
- **Display switching:** the stock console asks a process that holds a VT
  in `VT_PROCESS` mode for permission and waits for its answer
  (`S:sys/dev/vt/vt_core.c:545-557`), up to a 15 s dead-process timer
  (134). Switch keys are acted on only as translated key codes
  (`S:sys/dev/vt/vt_core.c:917-923`), so a process that puts the keyboard
  in raw mode keeps them from the console. The stock path is therefore not
  an uninterruptible escape; the shim must read the chord below the console
  and switch without asking.

Mechanism (seat's proposal, not a choice for the owner): the supervisor and
PID 1 run real-time, with all memory locked and protected, and allocate
everything they need at start (the own runtime's fixed arena), so they
never allocate under pressure. The shim holds the supervisor's surface and
switches to it on the chord unconditionally. If the supervisor does not
answer within a bounded time after the chord, the shim kills it and PID 1
respawns it. Whether to reserve a CPU core as well is left to measurement:
on a four-core Pi a dedicated core costs a quarter of the machine.

What "forcibly terminate userspace" covers (the owner's choice):
1. **Every process except PID 1 and the supervisor receives SIGTERM, then
   SIGKILL after a short grace period; then file systems are synced; nothing
   is unmounted; services restart according to their registration
   (recommended).** Syncing after the kill means no killed writer is still
   writing; data already written reaches the disk. The grace period is a
   tuning value (proposed 1 s).
2. As 1, but SIGKILL at once, no grace. Faster; services lose any chance to
   save state.
3. As 1, then unmount and check the user partition before restarting
   services. Safest for FAT (no journal), slowest.
4. A full reboot. Simplest; loses the "always get out without rebooting"
   property.

A second, separate action, "restart the machine", is proposed alongside
whichever is chosen.

## 4. The init script language

The owner asked for a user-editable config file that runs a scriptable init
section at boot and bootstraps several processes, "very rapidly and
concisely".

Options:
1. **The config format with a small command set (recommended).** One text
   file: sections of key-value settings (network, storage, display, the web
   interface's port) and an ordered `init` section of commands such as
   `mount`, `wait-for device`, `set`, `start service`, `run program`, with
   at most a presence test (`if-present device|file`). No loops and no
   user-defined functions, so every script terminates in a number of steps
   bounded by its length, a property the verified parser and executor can
   state and prove. Anything more elaborate is a `run` of a hosted program
   (a shell script included), outside the supervisor.
2. **Lua.** FreeBSD already embeds Lua in its loader and ships it in base,
   and users know it. It brings a general interpreter into the verified
   supervisor, and scripts need not terminate.
3. **`/bin/sh` scripts** run by the supervisor. Familiar, but the shell is
   foreign code and start-up costs a process per script.
4. **A language of our own.** Most control, most design and documentation
   work, and nothing users already know.

The file lives on the FAT boot partition, so it can be edited on another
computer by taking out the SD card (question 5).

## 5. File systems

Facts. The pinned kernel has FAT (`msdosfs`) and UFS; there is no exFAT in
the kernel (`sys/fs/` at the pin lists autofs, cd9660, cuse, devfs, ext2fs,
fdescfs, fifofs, fuse, msdosfs, nfs, p9fs, procfs, smbfs, tarfs, tmpfs,
udf, unionfs and others, no exfat); exFAT is available only through FUSE
from ports (**unconfirmed** which port and version). `newfs_msdos` is in
base (`sbin/newfs_msdos`). On the Pi the firmware needs a FAT partition on
an MBR disk (FreeBSD's image: FAT16, 50 MB, MBR;
`S:release/arm64/RPI.conf:13-14`, 20).

Options:
1. **FAT32 boot partition (the EFI system partition, or the Pi's firmware
   partition), mounted read-only in operation; FAT32 user part by default;
   UFS2 selectable per partition in the config (recommended).** The owner's
   SD-card and config-file requirements point to FAT: readable and writable
   on any computer. Read-only boot means a crash cannot damage what boots.
   UFS2 (soft updates with journaling) is there for service folders that
   need permissions, files over 4 GiB, or crash consistency.
2. FAT32 everywhere. Simplest; services get no permissions, and an unclean
   stop needs `fsck_msdosfs`.
3. UFS2 for the user part. Robust, but the card is unreadable on Windows
   and macOS, which defeats editing files on another machine.
4. exFAT for the user part. Large files and broad interoperability, but
   only through FUSE in userspace: slower, and a foreign program in the
   storage path.

## 6. The web interface

Options for where it runs:
1. **A separate service, hosted on FreeBSD's libc with base OpenSSL
   (3.5.9 at the pin, `S:crypto/openssl/VERSION.dat:1-6`), talking to the
   supervisor through a local socket with a narrow command protocol that
   the supervisor validates and authorises command by command
   (recommended).** The web stack, TLS included, stays out of the protected
   process; if it crashes, the supervisor restarts it like any service.
2. Inside the supervisor. One process fewer, but an HTTP parser and TLS in
   the verified, protected process is the largest attack surface we could
   put there, and TLS on our own runtime is a large port.

Options for what it serves:
1. **HTML and a JSON interface of our own (recommended for C2).** Small,
   static, no build-time dependency on GUI.Forms before its 2.0.
2. GUI.Forms through its web target, so the local console and the web
   interface share one form definition. Worth revisiting when GUI.Forms
   takes up the appliance at 2.0.

"LuCI-style security", proposed content (LuCI's behaviour is taken from
OpenWrt's documentation and is **unconfirmed** at a pin):
- password login; no default password: it is set on the local console at
  first boot; stored as a salted, slow hash;
- a session token in a secure, HTTP-only cookie, idle and absolute
  time-outs, a CSRF token on every change, login rate limiting;
- HTTPS only on the designated port (HTTP redirects); listening address
  and permitted subnets in the config.

TLS certificate source:
1. **Self-signed, generated on first boot; its fingerprint shown on the
   local console so the user can check it on first connection; replaceable
   by an uploaded certificate (recommended).**
2. User-supplied only. No first-boot access until a certificate is
   installed.
3. ACME (Let's Encrypt). Needs a public name and reachability; not
   realistic for an appliance on a home or lab network.

## 7. Wi-Fi

Facts (`A0-drivers.md`): no onboard Wi-Fi on any Raspberry Pi at the pin
(`brcmfmac` SDIO switched off and not built:
`S:sys/modules/brcm80211/brcmfmac/Makefile:8`, 33-34); Intel Wi-Fi through
`iwlwifi` at 802.11a/b/g/n/ac (`S:share/man/man4/iwlwifi.4:328-333`);
Realtek PCIe Wi-Fi limited to 802.11a/b/g; Realtek USB dongles through
`rtwn` at 802.11n/ac (`S:share/man/man4/rtwn.4:27`, 54-98).

Options:
1. **On the Pi, a named USB Wi-Fi dongle from the `rtwn_usb` list as the
   reference; on x86, a machine with an Intel Wi-Fi card (recommended).**
   Works at the pin. The dongle model is chosen with the hardware
   (question 8).
2. Enable `brcmfmac` over SDIO for the Pi's onboard chip. Requires an
   MMCCAM kernel and finishing a port that upstream has not finished; large,
   and FreeBSD kernel work outside our scope.
3. Wait for upstream and ship the Pi without Wi-Fi until then.

The Wi-Fi client itself (`wpa_supplicant` in base) runs as a hosted
service, configured from the config file and the web interface.

## 8. Reference hardware and the 3-second budget

Options for the Pi (facts in `A0-drivers.md`):
1. **Raspberry Pi 4 Model B (recommended).** Supported Ethernet, USB 3 and
   SD at the pin, on the U-Boot path the owner chose.
2. Raspberry Pi 3 B+. Supported, slower, USB 2, Ethernet over USB.
3. Raspberry Pi 5. Not supported at the pin (no SoC, RP1, Ethernet or USB
   support in tree; needs EDK2 rather than U-Boot).

Options for x86-64:
1. **A small x86-64 machine whose Ethernet and Wi-Fi are both Intel
   (`igc` or `em`, and `iwlwifi`), chosen by checking its PCI IDs against
   the pinned driver lists before purchase (recommended).** Intel N-series
   mini PCs are the obvious class; the model is the owner's purchase.
2. A used business mini PC with Intel I219 Ethernet and Intel AX201 Wi-Fi.
   Same drivers, often cheaper; firmware boot speed varies by model.
3. The QEMU x86-64 VM only. No real firmware or devices; not a reference.

Proposed budget (tuning, not measurement), from power applied to the
GUI.Forms application's first presented frame, each stage timed on the
reference hardware:

| Stage | Proposed | Ours to change? |
|---|---|---|
| Firmware (Pi: EEPROM loader, `start4.elf`, U-Boot) | 1.5 s | Pi: `config.txt` and our U-Boot build only; x86: firmware fast-boot settings only |
| Loader | 0.15 s | yes (`A0-boot-path.md` section 3) |
| Kernel to `init` | 0.6 s | yes: minimal configuration, no USB root-mount wait |
| PID 1, shim, supervisor up | 0.25 s | yes |
| Application to first frame | 0.3 s | GUI.Forms' and the application's |
| Margin | 0.2 s | |
| **Total** | **3.0 s** | |

Firmware is the stage we control least and know least about. C1 measures
the VM's stages; C3 measures firmware first on each board, and if firmware
alone exceeds its share the goal is reported at risk with the measurement,
rather than taken out of the other stages silently.

## Owner decisions these notes ask for

1. Question 1: PID 1 design (recommend option 1).
2. Question 3: what "forcibly terminate userspace" covers (recommend 1).
3. Question 4: init script language (recommend 1).
4. Question 5: file systems (recommend 1).
5. Question 6: where the web interface runs and the certificate source
   (recommend 1 and 1).
6. Question 7: Pi Wi-Fi through a USB dongle (recommend 1).
7. Question 8: reference boards and the budget (recommend Pi 4 B and an
   Intel-only x86 machine); buying them is the owner's call.

Question 2 goes to the coordinator and, at the right time, the GUI.Forms
coordinator; nothing in it is asked of GUI.Forms before 1.0. The pin
proposal (`A0-freebsd-pin.md`) asks three more: the release (recommend
15.2-RELEASE), the toolchain for kernel, loader and shim (recommend LLVM
22.1.8 throughout), and libc++ for our hosted FreeBSD binaries (recommend
static libc++ 22.1.8, which changes the profile table).
