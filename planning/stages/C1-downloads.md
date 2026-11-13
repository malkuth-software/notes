# C1: download list (for the owner's approval)

Seat sb2, 2026-11-13. Nothing here has been downloaded. Sizes are from the
servers' directory listings or response headers, read 2026-11-13, in bytes.
Every item is asked once, with file, source and size; the owner may approve
some and not others. All items go to the M4 (C1 runs there), not to Neo.

Before asking: the integrator can check, without downloading, whether the
M4 already has QEMU (`qemu-system-aarch64 --version`) and whether its LLVM
22.1.8 install includes `lld` and the FreeBSD targets. Either answer may
remove an item below.

## Needed for C1

| # | File | Source | Size | Why |
|---|---|---|---|---|
| 1 | Homebrew bottle `qemu` 11.1.3 (Apple Silicon; `arm64_tahoe` 113,321,684 bytes or `arm64_sequoia` 113,165,355, by the M4's macOS) | `ghcr.io/v2/homebrew/core/qemu/blobs/sha256:40e8e019...` (tahoe) or `...:a99cca44...` (sequoia), via `brew install qemu` | about 113 MB, plus any of its dependencies not already on the M4 (capstone, dtc, glib, gnutls, jpeg-turbo, libpng, libslirp, libssh, libusb, lzo, ncurses, pixman, snappy, vde, zstd; sizes not read) | The hypervisor (decision D2c: an M4 VM). Runs FreeBSD arm64 with Apple's hardware acceleration, boots it through UEFI firmware so our `loader.efi` path is exercised, and gives a scriptable serial console for per-stage timing. QEMU's source ships the edk2 aarch64 UEFI firmware; that the Homebrew build installs it is **unconfirmed** (expected under `share/qemu/`). |
| 2 | `FreeBSD-15.2-BETA1-arm64-aarch64-ufs.qcow2.xz`, with `CHECKSUM.SHA256` (1,514) | `https://download.freebsd.org/releases/VM-IMAGES/15.2-BETA1/aarch64/Latest/` | 599,146,240 | A ready FreeBSD arm64 system at the proposed pin to boot first, build in, and replace piece by piece (kernel, loader, init). If approved later, take the newest 15.2 image then (BETA2 builds began 13 November; RC1 27 November; RELEASE expected 8 December; each about 600 MB). |
| 3 | FreeBSD source at the pinned commit: a shallow clone of `releng/15.2` at `fb9033d2876d` (or the release's `src.txz`, 229,287,016 bytes for 15.2-BETA1, from `https://download.freebsd.org/releases/arm64/aarch64/15.2-BETA1/src.txz`) | `https://github.com/freebsd/freebsd-src` or `https://git.freebsd.org/src.git` | shallow clone **size unconfirmed** (the full repository is about 3.5 GB by GitHub's count); `src.txz` 229 MB | The kernel, loader and shim are built from source: minimal kernel configuration, customised loader, shim module. A clone at the exact commit matches every citation in the A0 notes; `src.txz` is smaller but is BETA1, one step behind the cited commit. Recommend the shallow clone. |

## Needed only on one branch of the toolchain decision

| # | File | Source | Size | Why |
|---|---|---|---|---|
| 4 | FreeBSD package `llvm22` (22.1.8) for FreeBSD 15 aarch64 | `https://pkg.freebsd.org/FreeBSD:15:aarch64/latest/` via `pkg install llvm22` inside the VM | **not read** (the index refused a listing; `pkg` reports it before installing) | Only if the kernel, loader and shim are built inside the VM rather than on the macOS host with the M4's existing LLVM 22.1.8 (`A0-freebsd-pin.md`, 3a). Building on the host with `tools/build/make.py` needs no download. |

## Alternatives to item 1, not recommended

| File | Source | Size | Why not |
|---|---|---|---|
| `qemu-11.1.3.tar.xz` | `https://download.qemu.org/qemu-11.1.3.tar.xz` | 141,819,712 | Same QEMU built from source on the M4; needs its build dependencies (more downloads) and an integrator build slot that phase I has priority on. |
| `UTM.dmg` 5.0.8 | `https://github.com/utmapp/UTM/releases/download/v5.0.8/UTM.dmg` | 304,304,581 | A graphical front end around QEMU; larger and less scriptable for timed, repeatable boots. |
| VMware Fusion | Broadcom (account required) | not read | Proprietary, needs an account, and its UEFI firmware is not ours to inspect. |

## Later (C3, not asked now)

- `FreeBSD-15.2-*-arm64-aarch64-RPI.img.xz` (BETA1: 592,451,824 bytes) from
  `https://download.freebsd.org/releases/arm64/aarch64/ISO-IMAGES/15.2/`,
  for the Pi's firmware, U-Boot and device trees as FreeBSD packages them.
- U-Boot 2026.10 source and the Pi firmware (ports version 1.20260521), if
  we build our own U-Boot without the USB pre-boot step and with
  `bootdelay=0` (`A0-boot-path.md`, section 4).
- An x86-64 FreeBSD 15.2 image for the x86 reference machine.
