# C1: cutting the kernel (batches 1 and 2)

FreeBSD `releng/15.2` at `fb9033d2876d` (BETA2) for arm64, built on the M4
with LLVM 22.1.8 and lld 22.1.8 through `tools/build/make.py`
(`appliance/kernel/build_kernel.sh`). Every kernel was booted in QEMU 10.1.3
`virt` with HVF (2 vCPUs, 2 GiB), edk2-stable202408 with no boot-menu wait
(`-boot menu=on,splash-time=0`), and the loader with no countdown and no
menu. Times are host-observed from QEMU's start, medians of 3 boots unless
stated. Sizes come from `kernel.size`: the stripped `kernel` file, its
`llvm-size` text and data, and the PT_LOAD file size (what the loader
reads).

## Method

The owner asked for a smaller kernel and a stripped userland with no login
(decisions/2026-11-13-appliance-strip-and-esbmc.md). The coordinator chose
to subtract from GENERIC: `STXLIB-VM` is `include "GENERIC"` followed by
`nodevice`, `nooptions` and `nomakeoptions` lines, in batches, each line
with its reason. Before each build, `check_config.py` (via
`check_round.sh`) checks the cut statically for generated `*_if.h` headers
it would lose, against `STXLIB-GENERIC-NOTSLOG`. Batch 2 ran as 15 rounds,
one theme each, applied by the tedium helper (sb2 `dev/tedium/cut_loop.md`).
A round that failed its check, build or boot would have been reverted; none
was.

`TSLOG` is unusable on arm64 at this pin: it hangs every kernel before the
console (upstream candidate 2 in `C1-upstream-candidates.md`). In-guest
timing comes instead from our PID 1's marker (`runtime/init/stxinit.cpp`):
`pid1_uptime` is the kernel clock at PID 1's start (FreeBSD's uptime starts
at 1 s, `sys/kern/kern_tc.c:91`, which the report subtracts), and
`pid1_counter` is the generic timer's virtual count over its frequency
(assumed to start with the VM; not checked).

## Baselines and batch 1

| Kernel | File B | Text B | PT_LOAD file B | firmware | loader | kernel→root | after root | end | total s |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| stock 15.2-BETA1 GENERIC, stock userland | | | | 0.111 | 0.024 | 0.066 | 5.196 | login | 5.397 |
| STXLIB-GENERIC-NOTSLOG (GENERIC, our toolchain) | 19,429,816 | 14,072,159 | 15,578,528 | 0.109 | 0.018 | 0.068 | 5.041 | login | 5.254 |
| STXLIB-VM batch 1 | 12,209,048 | 8,809,335 | 9,703,480 | 0.111 | 0.015 | 0.043 | 0.905 | login | 1.082 |
| STXLIB-VM batch 1 + stxinit | 12,209,048 | 8,809,335 | 9,703,480 | 0.116 | 0.016 | 0.044 | 0.012 | PID 1 | 0.189 |

"After root" is root mount to the end stage: the stock rc path, or
`root_to_pid1`. Batch 1 removed SoC support down to FreeBSD's own VIRT set
(keeping `pl031` and `uart_ns8250`), the VMware and unattached virtio
devices, AHCI/CAM/NVMe, I2C/SPI/PWM, em/ix/iflib, MII, OHCI/UHCI/EHCI, sound,
MMC, TPM, INET6, and the USB/HID/802.11 debug options. About 4.1 s of
userland went with INET6: rc's IPv6 duplicate-address wait
(`libexec/rc/rc.d/netif:225-229`), plus `rtsol` (likely; not separately
measured).

## Batch 2, per round (STXLIB-VM booted to stxinit's marker)

| Round | Cut | File B | Text B | PT_LOAD file B | firmware | loader | kernel→root | root→PID 1 | total s | pid1_uptime | pid1_counter |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | KDTRACE_HOOKS, KDTRACE_FRAME, DDB_CTF | 11,247,064 | 8,434,706 | 9,138,432 | 0.119 | 0.016 | 0.045 | 0.008 | 0.189 | 0.013 | 0.160 |
| 2 | makeoptions WITH_CTF | 37,150,920 (see below) | 8,434,683 | 9,138,440 | 0.119 | 0.016 | 0.045 | 0.008 | 0.190 | 0.013 | 0.162 |
| 3 | COMPAT_FREEBSD32, 11-14 | 10,679,800 | 8,331,348 | 9,005,160 | 0.120 | 0.016 | 0.044 | 0.009 | 0.189 | 0.012 | 0.160 |
| 4 | NFSCL, NFSD, NFSLOCKD, NFS_ROOT | 9,669,432 | 7,470,803 | 8,110,952 | 0.119 | 0.016 | 0.045 | 0.009 | 0.188 | 0.013 | 0.159 |
| 5 | CD9660, PROCFS, PSEUDOFS, UFS_GJOURNAL, QUOTA, UFS_ACL, GEOM_RAID, MD_ROOT | 9,377,080 | 7,215,698 | 7,838,672 | 0.120 | 0.016 | 0.044 | 0.005 | 0.183 | 0.009 | 0.155 |
| 6 | VIMAGE, IPSEC_SUPPORT, IPSEC_OFFLOAD, SCTP_SUPPORT, KERN_TLS, TCP_OFFLOAD, TCP_BLACKBOX, TCP_HHOOK, TCP_RFC7413, ROUTE_MPATH, FIB_ALGO | 8,842,336 | 6,903,575 | 7,451,464 | 0.121 | 0.015 | 0.044 | 0.005 | 0.184 | 0.009 | 0.155 |
| 7 | SYSVSHM, SYSVMSG, SYSVSEM | 8,819,776 | 6,854,606 | 7,396,568 | 0.120 | 0.016 | 0.045 | 0.005 | 0.187 | 0.010 | 0.158 |
| 8 | GZIO, ZSTDIO, EKCD, DEBUGNET, NETDUMP | 8,285,096 | 6,393,997 | 6,932,792 | 0.120 | 0.015 | 0.044 | 0.005 | 0.184 | 0.008 | 0.156 |
| 9 | virtio_mmio | 8,275,960 | 6,384,314 | 6,922,048 | 0.120 | 0.015 | 0.044 | 0.005 | 0.185 | 0.009 | 0.156 |
| 10 | vlan, tuntap, gif, md, netmap, uinput, firmware | 7,974,472 | 6,145,387 | 6,671,912 | 0.122 | 0.016 | 0.045 | 0.005 | 0.188 | 0.009 | 0.159 |
| 11 | NUMA | 7,973,744 | 6,135,808 | 6,661,136 | 0.118 | 0.015 | 0.044 | 0.005 | 0.181 | 0.010 | 0.154 |
| 12 | cpufreq | 7,967,376 | 6,128,237 | 6,653,056 | 0.121 | 0.015 | 0.043 | 0.005 | 0.190 | 0.009 | 0.161 |
| 13 | PCI_HP, PCI_IOV | 7,959,128 | 6,096,354 | 6,620,152 | 0.119 | 0.015 | 0.044 | 0.005 | 0.183 | 0.010 | 0.154 |
| 14 | LINUX_BOOT_ABI | 7,959,056 | 6,096,075 | 6,619,776 | 0.115 | 0.014 | 0.042 | 0.006 | 0.177 | 0.010 | 0.149 |
| 15 | IEEE80211_SUPPORT_MESH | 7,959,056 | 6,096,044 | 6,619,776 | 0.118 | 0.015 | 0.042 | 0.005 | 0.180 | 0.008 | 0.152 |

Head after round 15: `517bbe0` on `claude/appliance-c1-vm`.

## What the numbers say

- Size: the PT_LOAD file size went from 15,578,528 B (GENERIC) to
  9,703,480 B after batch 1 and 6,619,776 B after batch 2: 58 % less.
  Text went from 14.07 MB to 6.10 MB. The largest single steps were batch 1
  (SoC and hardware), NFS (-0.89 MB load), file system extras and crash-dump
  compression (-0.46 MB each).
- Time: boot to PID 1 is flat at 0.177-0.190 s through batch 2. In this VM
  the kernel's share is already small. Kernel to root is 0.042-0.045 s, and
  the kernel clock reads 8-13 ms when PID 1 starts. Root to PID 1 dropped
  from 0.008-0.009 s to 0.005 s at round 5, when the file system extras
  went. The remaining 0.12 s is firmware, which is QEMU and edk2, not us.
  The loader adds 0.015 s. On real hardware the balance will differ, since
  reading the kernel from an SD card scales with its size.
- Round-to-round differences of 0.01 s in the totals are within the spread
  of three boots. They are not effects of the cuts.

## Anomaly, round 2

The round-2 `kernel` file measured 37,150,920 B, close to the size of
`kernel.debug`, while its text and PT_LOAD sizes were unchanged. Round 3
was back to 10.7 MB. The build log shows the usual
`objcopy --strip-debug ... kernel.full kernel` step, and the build took 7 s
(incremental). The load size, which is what boots, is unaffected. The
cause is not yet explained. The next build that touches makeoptions should
check the `kernel` file's sections (`llvm-readelf -S`).

## Kept on purpose after batch 2

KTRACE (`kern/subr_syscall.c` needs `sys/uio.h`, upstream candidate 1),
HWPMC_HOOKS (`sys/arm/arm/pmu.c`), KDB/KDB_TRACE and `DEBUG=-g` (hang
diagnosis: `kernel.debug` feeds `diag_hang.sh`), MAC, AUDIT, Capsicum and
RACCT/RCTL (the supervisor's protections: design questions 3 and 6),
smbios (`initarm` calls `identify_hypervisor_smbios`), xhci/usb/HID (C3,
the Pi 4's VL805), the std.dev SoC frameworks (clk, phy, hwreset, nvmem,
regulator, syscon), which `pci_dw_mv.c` needs.
