# A0: the boot path from firmware to init, and where the time goes

Seat sb2, 2026-11-13. Citations are `S:path:line` at freebsd-src
`fb9033d2876dc3ca2a2c56b68d3ce698da1a6269` (`releng/15.2`, BETA2; see
`A0-freebsd-pin.md`). `U` is U-Boot at tag `v2026.10`, `P` is freebsd-ports `main` at `1cf3a436a19c`. Read online; nothing
measured. Every time figure below is either cited as a configured value or
marked unmeasured: the per-stage numbers come from C1's timing, not from
reading.

## 1. What `loader.efi` does, in order

### 1.1 Firmware to `main()`

1. Firmware loads `EFI/BOOT/BOOTX64.EFI` or `BOOTAA64.EFI` (or a boot
   manager entry) and calls `efi_main` (`S:stand/efi/loader/efi_main.c:73-74`).
2. It allocates a 64 MiB heap from boot services
   (`S:stand/efi/loader/efi_main.c:96-104`) and starts the loader's
   timestamp log, tslog (`S:stand/efi/loader/efi_main.c:106-107`;
   `S:stand/common/tslog.c:39-49`).
3. It builds `argv` from the image's load options and calls `main`
   (`S:stand/efi/loader/efi_main.c:192`).

### 1.2 `main()` (`S:stand/efi/loader/main.c:1204-1482`)

| Step | Line | What it does | Time risk |
|---|---|---|---|
| SMBIOS | 1219 | finds SMBIOS tables, exports them as hints | small |
| ACPI | 1226 | finds the RSDP, exports `acpi.*` | small |
| Console | 1236-1245 | sets `console=efi`, reads UEFI `ConOut` and the ACPI SPCR table (`parse_uefi_con_out`, 951), probes consoles | small |
| Time | 1254 | `efi_time_init` | small |
| Block cache | 1259 | `bcache_init(32768, 512)` | small |
| Disks | 1265 | `efipart_inithandles`: every Block I/O handle the firmware knows (`S:stand/efi/libefi/efipart.c:347-367`) | grows with the number of disks and partitions; firmware dependent |
| Arguments | 1275-1280 | keyboard presence, command line | small |
| Devices | 1285 | `devinit`: every device switch probes, including the ZFS pool probe (`arch_zfs_probe`, 83) | grows with disks; ZFS tasting reads labels |
| Environment file | 1302-1303 | reads `LoaderEnv` (`/efi/freebsd/loader.env`) and `NextLoaderEnv` | one file read |
| Staging area | 1353 | `efi_copy_init`: allocates the kernel staging area (`S:stand/efi/loader/copy.c:310-319`; default 32 or 64 MiB by architecture, 173-178) | small |
| Watchdog | 1451 | disables the firmware watchdog | none |
| Boot device | 1471 | `find_currdev`: picks the boot partition from the image's device path, may probe ZFS and UFS (508-675) | probing |
| Font and environment | 1476-1477 | `autoload_font`, `efi_init_environment` | font file read |
| Interpreter | 1479 | `interact()`, which does not return | see 1.3 |

### 1.3 The interpreter, configuration and the countdown

1. `interact` (`S:stand/common/interp.c:49-71`) starts the interpreter and
   then tries to autoboot (`autoboot_maybe`, 71). Each interpreter command
   is timestamped (`S:stand/common/interp.c:193-195`).
2. The default interpreter is Lua (`S:stand/defs.mk:199-205`); the build
   also offers Forth and a "simple" interpreter with no scripting
   (`S:stand/loader.mk:87-101`). The Lua state is created and
   `/boot/lua/loader.lua` runs (`S:stand/common/interp_lua.c:60`, 139).
3. `loader.lua` loads configuration (`S:stand/lua/loader.lua:40`): each file
   in `loader_conf_files`, by default `/boot/device.hints /boot/loader.conf`
   (`S:stand/defaults/loader.conf:16`; `S:stand/lua/config.lua:624-710`).
   Every `*_load="YES"` line is a further module file to read.
4. On a UEFI boot it runs `efi-autoresizecons`
   (`S:stand/lua/loader.lua:42-44`), which walks every GOP mode with
   `QueryMode` and may call `SetMode` (`S:stand/efi/loader/framebuffer.c:767-799`).
   The default `efi_max_resolution="1x1"` (`S:stand/defaults/loader.conf:107`)
   appears to leave the firmware's mode in place; **unconfirmed** until C1
   observes it. A mode change on real hardware can make a monitor resync
   (unmeasured).
5. Unless `beastie_disable` is `YES` (`S:stand/lua/core.lua:511-512`), the
   boot menu runs with its own countdown (`S:stand/lua/loader.lua:52-56`;
   `S:stand/lua/menu.lua:500-570`).
6. Otherwise the kernel is loaded (`config.loadelf`) and `autoboot` counts
   down: **10 seconds by default** when `autoboot_delay` is unset
   (`S:stand/common/boot.c:185-191`; commented default at
   `S:stand/defaults/loader.conf:98`). This is the largest single delay in a
   stock boot, and it is configuration, not work.

### 1.4 Loading the kernel and modules

`file_load` reads the kernel ELF and each module through the firmware's
Block I/O protocol and the block cache (`S:stand/common/module.c:558`, 840).
Cost is proportional to the bytes read: kernel, symbol tables, modules,
font. A minimal kernel with the shim built in, and no modules, reads one
file.

### 1.5 Handoff

1. `boot` publishes the loader's tslog buffer to the kernel as a preloaded
   module (`S:stand/common/boot.c:114-115`) and calls the format's exec
   handler (`S:stand/common/boot.c:118`).
2. amd64: `elf64_exec` (`S:stand/efi/loader/arch/amd64/elf64_freebsd.c:86`)
   allocates a trampoline page and page tables (103-170), calls
   `dev_cleanup` and `bi_load` (183-186), then jumps through the trampoline,
   which copies the staged kernel to its final address.
   arm64: `elf64_exec` (`S:stand/efi/loader/arch/arm64/exec.c:56`) calls
   `dev_cleanup` (75) and `bi_load` (78), flushes the data cache and
   invalidates the instruction cache (90-91), and calls the kernel entry
   with the metadata pointer (93).
3. `bi_load` (`S:stand/efi/loader/bootinfo.c:340`) builds the kernel's
   metadata: boot flags and environment (451-452), device tree pointer
   (455), kernel end (460), firmware system table (467), and the EFI data
   (478): the GOP framebuffer description, `MODINFOMD_EFI_FB`
   (184-208), and the memory map.
4. It reads the memory map and calls `ExitBootServices`, retrying once if
   the map changed (`S:stand/efi/loader/bootinfo.c:256-305`; the call is at
   295), then sets the runtime services' virtual map unless
   `efi_disable_vmap` is set (`efi_do_vmap`, 142-165, called at 312).

### 1.6 Kernel entry to `init`

1. `mi_startup` sorts and runs the SYSINIT list
   (`S:sys/kern/init_main.c:259`; sort timed at 196-226).
2. Devices probe and attach. USB controllers hold root mount until their
   buses are explored, unless `hw.usb.no_boot_wait=1`
   (`S:sys/dev/usb/controller/usb_controller.c:95-96`, 179-181).
3. Root mount waits for every holder and prints "Root mount waiting for"
   (`S:sys/kern/vfs_mountroot.c:980-1006`); if the root device is missing it
   retries for `vfs.mountroot.timeout`, 3 seconds by default (132-133).
4. `start_init` (`S:sys/kern/init_main.c:731`) executes the first program
   found in `init_path`, by default
   `/sbin/init:/sbin/oinit:/sbin/init.bak:/rescue/init` (705-709); the
   loader variable `init_path` overrides it (759-762). This is where our
   PID 1 enters (design question 1).

### 1.7 Measuring it

The kernel option `TSLOG` (`S:sys/conf/NOTES:641-642`) records kernel
timestamps; `sysctl debug.tslog` dumps them together with the loader's
published buffer (`S:sys/kern/kern_tslog.c:135-137`), and
`debug.tslog_user` covers early userspace (219). C1's per-stage timing uses
this, plus a serial-console timestamp in QEMU, so loader, kernel and
userspace stages come from one clock where possible. Reported elsewhere:
FreeBSD's kernel boot in a Firecracker VM was brought under 20 ms in 2023
(FreeBSD status report, 2023 Q2, "Boot Performance Improvements"); that is
a VM with no real devices and is not evidence for real hardware.

## 2. Where boot time goes, from the source

In decreasing order of what the source makes likely; none is measured yet.

1. **Configured waits.** Autoboot countdown, 10 s default (1.3.6); the boot
   menu (1.3.5); U-Boot's own `bootdelay`, 2 s by default (`U:boot/Kconfig:1601-1603`).
   All removable by configuration.
2. **Probing.** Every Block I/O handle and every device switch in the loader
   (1.2), ZFS tasting, and in the kernel the USB root-mount hold (1.6.2) and
   driver probe delays. Removable by limiting the loader to the boot device,
   leaving ZFS out, and a minimal kernel configuration.
3. **Reading files through firmware.** Proportional to bytes; firmware
   Block I/O speed varies by machine (unmeasured). One small kernel file
   with the shim built in is the floor.
4. **The interpreter.** Lua start-up and configuration parsing (1.3.2-3).
   Removable by building our loader with the "simple" interpreter, or none.
5. **Display mode changes.** Any `SetMode` (1.3.4). Avoidable by keeping the
   firmware's GOP mode.
6. **Handoff.** Memory map, `ExitBootServices`, virtual map, staging copy:
   small, unavoidable (1.5).

## 3. The customised loader (proposal for C1)

Built from `stand/efi/loader` at the pin, keeping FreeBSD's handoff code
(1.5) unchanged:
- no interpreter, menu or countdown; configuration fixed at build time plus
  one small key-value file on the boot partition;
- probe only the device the image was loaded from (the loaded image's
  device path), no ZFS;
- keep the firmware's GOP mode, pass `MODINFOMD_EFI_FB` as today, so the
  kernel's `vt_efifb` and the shim inherit a live framebuffer;
- load one kernel file (shim built in); optionally embed the kernel in the
  `.efi` image itself (the owner's "single .efi") so no file system is read
  at all: a C1 experiment, measured both ways;
- keep tslog, so the loader's own stages are measured.

Changes to FreeBSD's loader are ours and in verification scope
(`VERIFICATION_PROGRAMME.md`, scope section); the stock loader code we keep
is not.

## 4. The Raspberry Pi path

1. **Pi firmware.** On a Pi 4, the EEPROM boot loader reads the FAT boot
   partition and runs `start4.elf`, which reads `config.txt` and loads the
   ARM stub and `u-boot.bin` (FreeBSD's image copies `armstub8.bin`,
   `start4.elf`, `fixup4*.dat`, the device trees and `config_arm64.txt` as
   `config.txt`: `S:release/arm64/RPI.conf:24-56`). The FAT partition is
   50 MB FAT16 on an MBR disk (`S:release/arm64/RPI.conf:13-14`, 20). Its
   duration is firmware's and **unmeasured**; Raspberry Pi documents
   `config.txt` options that affect it (for example `boot_delay`,
   `disable_splash`), to be measured in C3.
2. **U-Boot with UEFI.** Built from `rpi_arm64_defconfig`
   (`P:sysutils/u-boot-rpi-arm64/Makefile:6`). Its pre-boot command is
   `pci enum; usb start;` (`U:configs/rpi_arm64_defconfig:18-19`): USB
   enumeration in U-Boot before the loader, which our build can drop, since
   the kernel enumerates USB again. `bootdelay` defaults to 2 s
   (`U:boot/Kconfig:1601-1603`). U-Boot's EFI boot manager then runs
   `EFI/BOOT/BOOTAA64.EFI` from the same FAT partition.
3. **Our loader**, as in section 3, with the device tree passed from U-Boot
   (`MODINFOMD_DTBP`, `S:stand/efi/loader/bootinfo.c:455`). The framebuffer
   the loader sees is the one U-Boot exposes through GOP.

The device trees FreeBSD ships for the Pi cover Pi 2 (bcm2710), 3, 3B+,
CM3, Zero 2 W, 4B, CM4 and CM4 IO (`S:release/arm64/RPI.conf:6-8`); there is
none for the Pi 5 (see `A0-drivers.md`).

## Unconfirmed

- Whether `efi_max_resolution="1x1"` leaves the firmware's mode untouched.
- Pi firmware and U-Boot stage durations; firmware Block I/O read speeds.
- That the loader's tslog buffer reaches `debug.tslog` on arm64 as on amd64
  (read for the common code only).
