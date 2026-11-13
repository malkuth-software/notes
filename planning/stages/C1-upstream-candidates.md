# C1: candidate upstream reports (FreeBSD)

Faults found while building and booting FreeBSD `releng/15.2` at
`fb9033d2876dc3ca2a2c56b68d3ce698da1a6269` (15.2-BETA2) for arm64 with LLVM
22.1.8 on a macOS host. Recorded for a later decision; nothing is filed
(coordinator, 2026-11-13). We patch no FreeBSD source; each is worked
around in configuration.

## 1. `exterr_copyout` undeclared without `options KTRACE`

- `sys/kern/subr_syscall.c:213` calls `exterr_copyout(td)`.
- It is declared in `sys/sys/uio.h:87`, which `subr_syscall.c` includes
  only under `#ifdef KTRACE` (`sys/kern/subr_syscall.c:46-49`).
- `subr_syscall.c` is included by `sys/arm64/arm64/trap.c:172`, so an
  arm64 kernel configured without `KTRACE` fails with
  `-Wimplicit-function-declaration` (an error) at `trap.o`.
- Seen: second STXLIB-VM build, 2026-11-13. Workaround: keep `KTRACE`.
- Likely fix: include `<sys/uio.h>` unconditionally in `subr_syscall.c`.

## 2. `options TSLOG` hangs every arm64 kernel before the console

- On the boot CPU, locore does not set x18 (the per-CPU pointer) before
  `bl initarm` (`sys/arm64/arm64/locore.S:126-186`). Only the
  secondary-CPU path sets it (`locore.S:322-324`, `mpentry_common`).
- `initarm` logs its own entry safely with `TSRAW(&thread0, ...)`
  (`sys/arm64/arm64/machdep.c:789`). It then calls `link_elf_ireloc()`
  (`machdep.c:802`) before setting x18 (`machdep.c:805-813`).
- `link_elf_ireloc()` begins with `TSENTER()` (`sys/kern/link_elf.c:2085`).
  That is `TSRAW(curthread, ...)` (`sys/sys/tslog.h:41`), and arm64's
  `curthread` is `ldr %0, [x18]` (`sys/arm64/include/pcpu.h`,
  `get_curthread`). With x18 = 0, the load takes a data abort before the
  exception handlers can run, and the CPU loops in the vectors.
- Evidence, 2026-11-13, QEMU 10.1.3 virt with HVF on the M4. The register
  dump (`boot_timing --hang-dump`) shows: PC at `exception_vectors`
  (`exception.S:344`, el1h_sync); X30 at `initarm` `machdep.c:806` (the
  return from `link_elf_ireloc`); X12 = 0x96000005 (ESR: data abort,
  level-1 translation fault); x18 = 0. This held for both STXLIB-GENERIC
  (GENERIC plus TSLOG) and STXLIB-VM. GENERIC unchanged, from the same tree
  and toolchain, boots to login (5.35 s).
- Workaround: no `TSLOG` on arm64.
- Likely fixes: `TSRAW(&thread0, ...)` in `link_elf_ireloc`, or set x18 to
  a boot pcpu in locore before `initarm`, as `mpentry_common` already does.
