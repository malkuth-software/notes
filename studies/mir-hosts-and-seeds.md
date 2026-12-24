# MIR: build hosts and bootstrap seeds

Observed 2026-12-24 03:24–03:33 UTC (2026-12-23 evening, US Central) by a read-only research agent. On the NUC only read commands ran (`lscpu`, `/proc/cpuinfo` flags, `df`, `findmnt`, `ls`, `du`, `--version`, `ps -eo pid,user,comm`, `grep` on unit and script files filtered for credential words). No process was stopped, nothing was installed, no file was written there, and no process command line was printed. The other hosts were not contacted; their entries come from the laptop's memory files and `~/.ssh/config`.

## 1. The NUC (`ssh linux_build`, host name `linuxbuild`)

### Hardware

| Item | Value |
|---|---|
| CPU | 11th Gen Intel Core i7-1165G7 @ 2.80 GHz (Tiger Lake), 1 socket, 4 cores, 2 threads per core, 8 logical CPUs, 1 NUMA node. CPU n and n+4 share a core |
| Clock | max 2801 MHz as reported by `lscpu` (turbo not shown), min 400 MHz |
| Caches | L1d 48 KiB per core (192 KiB total), L2 1.25 MiB per core (5 MiB total), L3 12 MiB shared |
| Memory | 61 GiB total; at observation 18 GiB used, 35 GiB buff/cache, 42 GiB available, 12 GiB shared (tmpfs). Swap 8 GiB, 3.4 GiB in use |
| Load at observation | 0.12 / 0.73 / 1.76, later 0.12 / 0.36 / 1.16; 285 processes; uptime 10 days 21 h |

### Instruction-set flags (`/proc/cpuinfo`, first CPU, sorted)

3dnowprefetch abm acpi adx aes aperfmperf apic arat arch_capabilities arch_perfmon art avx avx2 avx512_bitalg avx512_vbmi2 avx512_vnni avx512_vp2intersect avx512_vpopcntdq avx512bw avx512cd avx512dq avx512f avx512ifma avx512vbmi avx512vl bmi1 bmi2 bts cat_l2 cdp_l2 clflush clflushopt clwb cmov constant_tsc cpuid cpuid_fault cx16 cx8 de ds_cpl dtes64 dtherm dts epb ept ept_ad erms est f16c flexpriority flush_l1d fma fpu fsgsbase fsrm fxsr gfni ht ibpb ibrs ibrs_enhanced ibt ida intel_pt invpcid lahf_lm lm mca mce md_clear mmx monitor movbe movdir64b movdiri msr mtrr nonstop_tsc nopl nx ospke pae pat pbe pcid pclmulqdq pdcm pdpe1gb pebs pge pku pln pni popcnt pse pse36 pts rdpid rdrand rdseed rdt_a rdtscp rep_good sdbg sep sha_ni smap smep split_lock_detect ss ssbd sse sse2 sse4_1 sse4_2 ssse3 stibp syscall tm tm2 tpr_shadow tsc tsc_adjust tsc_deadline_timer tsc_known_freq umip user_shstk vaes vme vmx vnmi vpclmulqdq vpid x2apic xgetbv1 xsave xsavec xsaveopt xsaves xtopology xtpr

Consequences: the machine is x86-64-v4 capable (AVX-512F/BW/CD/DQ/VL present). The owner's commission forbids AVX-512 in MIR's output and its own SIMD, so nothing on this host may select instructions from host detection (`-march=native`, `cpuid`-driven defaults, a probe-derived target). Tests run here cannot detect an accidental AVX-512 instruction by faulting; a disassembly check is needed. `user_shstk` and `ibt` are present (CET); the owner refused CETCOMPAT (memory `trust-by-design-not-checks`). `sha_ni`, `vaes`, `vpclmulqdq`, `gfni` exist but are outside any declared baseline. `perf_event_paranoid` is 4, so `perf` (installed at `/usr/bin/perf`) needs sudo for hardware counters.

### Storage

| Mount | Type | Size | Free | Notes |
|---|---|---|---|---|
| `/` (`/dev/sda2`) | ext4 | 4.6 T | 4.0 T | 370 G used |
| `/boot/efi` | vfat | 1.1 G | 1.1 G | |
| `/home/fable/build-ram` | tmpfs | 24 G | 24 G | owned by fable, empty |
| `/tmp` | tmpfs | 30.7 G | 28 G… 31 G | `nosuid,nodev`, user quotas |
| `/dev/shm` | tmpfs | 30.7 G | 28 G | 3.5 G used |
| `/srv/gf-cache` | tmpfs | 16 G | 4.2 G | 75 % full; owned by gfci (uid 1001), mode 750 |
| `/run` | tmpfs | 12.3 G | 13 G | |
| `/run/user/1000`, `/run/user/1001` | tmpfs | 6.1 G each | | |

The four RAM-backed tmpfs mounts together may claim up to 101 G against 61 GiB of RAM plus 8 GiB swap; they are not simultaneously fillable.

`/srv/gf-cache` holds `actions/` (12 G: GitHub Actions cache entries and `index.sqlite3`, served by the gfci user unit `gf-cache-server.service`), `ccache/` (12 M) and an empty `toolchain/`. It is restored from `/var/lib/gf-cache` at boot and saved back by `gf-cache-persist.service` (rsync at stop) and `gf-cache-save.timer` (every 10 min). `/srv/gf-mirror` (800 M) holds bare mirrors of the 15 organisation repositories (books, file_manager, games, gui_forms, gui_forms_devkit, gui_forms_tests, plan-paint, pocket_reference, pyguiforms, stx, stx_skia, stxlib, swiftedit, template_harness, toolchain-cache) in generations under `gen/`, refreshed every 15 min by `gf-mirror-update.timer`, with per-slot pins and object alternates.

### Operating system

Ubuntu 26.04.1 LTS (Resolute Raccoon), kernel 7.0.0-48-generic (PREEMPT_DYNAMIC, built 2026-12-02), glibc 2.43-2ubuntu2.8. No `crontab` command is installed; scheduled work runs as systemd timers. The NUC clock read Thu 2026-12-24 03:27 UTC, consistent with the laptop.

### Users, runners and cgroups

- Users: `fable` (uid 1000; groups adm, sudo, lxd, kvm, …; passwordless `sudo -n`) and `gfci` (uid 1001, lingering, runs the CI).
- Runner slots: gfci user units `gf-runner@1` and `gf-runner@2` (`Restart=always`), each executing `/usr/local/bin/gf-runner-slot <slot>`, which mints a just-in-time runner configuration through a GitHub App and runs one job per rootless podman container. Read from the script (credential lines excluded): slot 1 `--cpuset-cpus 0,1,4,5`, slot 2 `--cpuset-cpus 2,3,6,7`, `--memory 24g`, `--pids-limit 8192`, `/srv/gf-cache/ccache` mounted at `/gf-cache/ccache`, `/srv/gf-mirror` read-only with `GIT_ALTERNATE_OBJECT_DIRECTORIES`. Container names are `nuc-<slot>-<timestamp>`. Memory records the job image under `/home/gfci/image` (Containerfile; rebuild order gf-ci, gf-ci-runner, gf-ci-runner-cache).
- **The two slots together pin all eight logical CPUs.** Any integrator build competes with CI on the same cores; there is no reserved core for MIR work. Memory `nuc-full-permission` asks for low CPU weight for local work.
- cgroup v2 with `cpuset cpu io memory pids` enabled at the root and delegated to user managers by `/etc/systemd/system/user@.service.d/delegate.conf` (`Delegate=cpu cpuset io memory pids`); fable's `user@1000.service` has the same controllers available, so fable can run its own work under a systemd user slice with `CPUWeight`, `AllowedCPUs` and `MemoryMax` without sudo.
- Other helpers in `/usr/local/bin` and `/usr/local/sbin`: `gf-app-token`, `gf-mirror-update`, `gf-mirror-cutover`, `gf-runner-idle-restart`, `wayland-run`. Other system units: `gf-cache-nft.service`.
- At observation a gfci job container was running (podman, conmon, podman-init), and a fable-owned rootless container (subuid 100000) was running seven `clang-tidy` processes and two `python3`; fable also had about 20 further `python3` processes outside containers. None of these were started by this agent.

### Podman images (user fable)

| Image | Size | Age |
|---|---|---|
| localhost/gf-dev-fix56:24.04 | 6.21 GB | 14 h |
| localhost/gf-dev-atspi:24.04 | 5.08 GB | 27 h |
| two untagged | 5.02 GB each | 27 h |
| localhost/gf-volume-builder:24.04 | 421 MB | 4 days |
| docker.io/library/ubuntu:24.04 | 103 MB | 9 days |
| localhost/gf-dev:24.04 | 4.99 GB | 10 days |
| localhost/gf-slim-current-apt:latest | 1.47 GB | 10 days |
| untagged | 4.76 GB | 10 days |
| docker.io/library/node:20 | 1.12 GB | 8 months |

Root podman has no images. Memory `m4-linux-is-colima` records the Linux build container convention: `gf-dev:24.04` with `--userns=keep-id:uid=1001,gid=1001`.

### Compilers, linkers and tools on the host

| Tool | Path (resolved) | Version |
|---|---|---|
| `cc`, `c++`, `clang`, `clang++` | `/usr/lib/llvm-21/bin/clang` | Ubuntu clang 21.1.8 (6ubuntu1); package `clang` 1:21.1.6-71, `clang-21` 1:21.1.8-6ubuntu1 |
| `ld.lld`, `lld`, `lld-link` | `/usr/lib/llvm-21/bin/lld` | Ubuntu LLD 21.1.8 |
| `ld`, `ld.bfd`, `as` | `/usr/bin/x86_64-linux-gnu-ld.bfd`, `/usr/bin/as` | GNU Binutils 2.46 |
| `ld.gold`, `mold` | absent | |
| `gcc`, `g++` (host) | **absent** | gcc-15-base, libgcc-15-dev and libstdc++-15-dev are installed without the gcc driver |
| `aarch64-linux-gnu-gcc`, `-g++` | `/usr/bin` | GCC 15.2.0 cross (15.2.0-16ubuntu1cross1), binutils-aarch64-linux-gnu 2.46 |
| also from llvm-21 | | clang-cl, clang-cpp, clang-scan-deps, lldb, lldb-server, llvm-ar |
| Emscripten's clang | `~/emsdk/upstream/bin` | clang 24.0.0git (llvm-project 3a13d53c), installed 2026-12-23 |
| CMake | `/usr/bin/cmake` | 4.2.3 |
| Ninja | `/usr/bin/ninja` | 1.13.2 |
| Python | `/usr/bin/python3` → 3.14 | 3.14.4 |
| git | `/usr/bin/git` | 2.53.0 |
| zstd | `/usr/bin/zstd` | 1.5.7 |
| rsync, make | `/usr/bin` | present |
| ccache, perf, lldb | `/usr/bin` | present; no sccache, distcc, gdb, valgrind or strace found on PATH |
| podman | `/usr/bin/podman` | 5.7.0 |
| qemu-user | `/usr/bin/qemu-aarch64` etc. | 10.2.1 (Debian 1:10.2.1+ds-1ubuntu3.4), static-pie; also qemu-system-x86_64 with the user in group kvm |

Details of the system compiler: `/usr/lib/llvm-21` is 455 M and dynamically links `libLLVM.so.21.1`, `libclang-cpp.so.21.1`, libstdc++.so.6 (from GCC 16's runtime package `libstdc++6 16-20260322`), libffi, libedit, libz, libzstd, libxml2, libtinfo, libbsd and libmd. Its resource directory `lib/clang/21/include` exists, but `lib/clang/21/lib` does not: **no compiler-rt, so no sanitizer or profile runtime and no clang_rt builtins** (it links libgcc). There is no libc++ for llvm-21; it compiles against libstdc++ 15 (`/usr/include/c++/15`, 15 M) with GCC 15's crt and libgcc in `/usr/lib/gcc/x86_64-linux-gnu/15` (31 M). Binfmt also registers `llvm-21-runtime.binfmt`.

### Our LLVM 23.1.7 cuts on the NUC

| Location | What |
|---|---|
| `~/tapeout/llvm/llvm-23.1.7-gf2-linux-x64-gnu` | the gf2 compiler: 253 M, 3828 files; `toolchain.json` schema 1, host linux-x64-gnu, vendor gf2, patchset `82210dda15bea72c766c0c214e709929705353979f0b039c8560089607554f85`. Binaries clang-23 (reports "gf2 clang version 23.1.7"), clang-tidy, clang-format, clang-scan-deps, ld.lld, ld64.lld, lld-link, wasm-ld, llvm-ar/nm/objcopy/objdump/readobj/dwarfdump/profdata/cov/rc/lib/dlltool/symbolizer. Dynamically linked against its own `lib/libLLVM.so.23.1` and `lib/libclang-cpp.so.23.1` plus the host's libstdc++.so.6, libgcc_s, libm, libc. compiler-rt present under `lib/clang/23/lib/x86_64-unknown-linux-gnu` |
| `~/tapeout/runtimes/linux-x64`, `linux-arm64` (21 M each) | libc++.a, libc++abi.a, libc++experimental.a, libunwind.a, `libc++.modules.json`; `runtime-release.json` names toolchain-cache tag `llvm-runtimes-23.1.7-rt1`, asset `llvm-23.1.7-linux-x86_64-glibc.tar.xz` |
| `~/tapeout/sysroots/linux-x64` (338 M), `linux-arm64` (139 M) | Ubuntu 24.04 package sets: libc6 / libc6-dev 2.39-0ubuntu8.13, libstdc++-13-dev 13.3.0, linux-libc-dev 6.8.0 |
| Duplicates | `~/gf2/chk/llvm-23.1.7-gf2-linux-x64-gnu` and `-windows-arm64`; `~/crossgal/llvm/…-gf2-linux-x64-gnu`; `~/slim/volume/llvm/llvm-23.1.7-linux-x64-bfee2ae6c504a259-37bc24dc2caf`; `~/fb/volume/llvm/…` (same id); runtimes for linux x86_64/aarch64 glibc and musl and FreeBSD x86_64/aarch64 under `~/slim/volume/runtimes`, `~/fb/volume/runtimes`, `~/crossgal/runtime`, `~/dev/llvm-runtime` |

Memory `equivalence-by-bytes` records that the cross-build equivalence test depends on toolchain-cache patch 0013 (LLVM operand order), which is not in the published gf2 compilers; whether the `~/tapeout` cut carries it was not determined (its patchset hash would have to be compared with the toolchain-cache recipe). A Priroda coder reported (coordinator session, 2026-12-23 07:45 UTC) a complete 23.1.7 build in container storage, mounted read-only, and a sanitizer runtime for LLVM 21 under `~/stx-analysis-01a2968f`.

### AArch64 Linux user-mode execution

The route exists. `qemu-user` and `qemu-user-binfmt` 10.2.1 are installed; `/usr/bin/qemu-aarch64` is a static-pie executable; `/proc/sys/fs/binfmt_misc/qemu-aarch64` is enabled with interpreter `/usr/bin/qemu-aarch64` and flags `POF`. The F (fix-binary) flag means the interpreter is opened at registration, so aarch64 ELF executables also run inside containers and chroots without qemu present there. Sysroots: `/usr/aarch64-linux-gnu` (libc6-arm64-cross 2.43, libstdc++-15 cross, crt files, `ld-linux-aarch64.so.1`) and `~/tapeout/sysroots/linux-arm64` (glibc 2.39). There is no `/lib/ld-linux-aarch64.so.1` on the host and no `/etc/qemu-binfmt`, so a dynamically linked aarch64 program needs `QEMU_LD_PREFIX` (or `qemu-aarch64 -L`) pointing at a sysroot; statically linked ones run directly. A coder report of 2026-12-23 states that 8 arm64 engine and test programs built with clang 23.1.7 ran under qemu with output equal to stock. qemu-user gives functional, not timing, evidence; hardware AArch64 timing needs the M4 or the Pi 4.

### Home directory of fable (sizes, `du --one-file-system`)

dev 117 G · fb-fold 23 G · fix56 22 G · fb-menu 16 G · tapeout 15 G · fb 13 G · fb-apps 9.8 G · priroda 8.6 G (compiler 4.2 G, gem5 2.7 G, sim 1.5 G, stalls 181 M, fences 89 M, verify 9 M) · slim 4.3 G · haiku 4.0 G · crossgal 3.5 G · stx-analysis-01a2968f 3.2 G · fb-devkit 1.9 G · emsdk 1.7 G · windows-stx 1.6 G · trees 1.3 G · gf2 1.2 G · livejobs 685 M · fb-ck 224 M · fold-chk 220 M · own-libc-inv 104 M · ci-stxlib 63 M · genmc 59 M · stx-trace 28 M · fix56-harness.new 6.6 M · display-investigation, diskless-recipe, fb-atspi, fb-ck-in (under 200 K each) · build-ram (empty tmpfs) · loose logs (apt-*.log, emsdk-install.log, wd.txt, restore-display-detection.sh). About 295 G in all. gfci's home holds r3 16 G, lfork 13 G, image 7.1 M.

### `~/hold_priroda.py`

Present, 27 lines, 1245 bytes, dated 2026-12-23 08:41. Usage `python3 hold_priroda.py <list|stop|cont>`. It scans `/proc` for processes of the calling uid whose command line contains `/home/fable/priroda` or whose working directory is under it, adds their descendants transitively, removes its own ancestors, prints pid, state, the first 110 characters of each command line and the cwd, and with `stop` or `cont` sends SIGSTOP or SIGCONT to all of them, then reports any not stopped. It exists so Priroda work can be paused while CI runs. **It reads `/proc/*/cmdline` and prints command lines.** It filters to fable's own processes, so runner (gfci) credentials are not in its reach, but its output must still be treated as sensitive and it must never be generalised to other users. This agent did not run it.

## 2. Other hosts (from laptop files only; none contacted)

| Host | Access | What is known | Role for MIR |
|---|---|---|---|
| M4 Mac mini | `ssh m4mini` (Bonjour `.local` name) and an `m4mini-awdl` alias via 127.0.0.1 | Apple M4, macOS; build trees on `/Volumes/Storage`, which is **case-insensitive** (memory `m4-storage-case-insensitive`); SDK 26 installed, builds pin the 15.x SDK (`sdk15-and-promise-at-lts`); **no Linux** since 2026-12-20 (colima deleted); laptop clock ran ~1 h behind it, so sync by content, not times (`clock-trap-m4-sync`); GenMC 0.20.0 native under `stxlib_workers/tools`; Sphinx/mkdocs under `/opt/homebrew/bin`; docs venv `/Volumes/Storage/gui_forms_integration/docs-venv`. Core count and memory are not recorded in memory | AArch64 hardware for timing and native runs; the owner's commission puts MIR documentation builds here. Priroda DESIGN.md names it the "better chip" for Arm64 |
| Pi 4 | `ssh stx-pi4` (root) | Cortex-A72, fanless, SD boot only, no SSD, one 1 GbE hop from the NUC; runs **FreeBSD** (memory `state-2026-12-17`); tests only, never compiles (`start-unblocked-roadmap-work`); its image must keep a local update path (`appliances-locally-updatable`); "hands off the pi is no longer in effect" (owner, 2026-12-21) | The "lesser chip" for Arm64 in Priroda's one-build rule; FreeBSD aarch64, so its runtime and object format are not Linux's |
| RAVEN | `ssh raven-win` (VM), `raven-host` (iMac; off limits) | iMac M3 running only a Windows 11 ARM64 VM (build 26100) in VMware Fusion; at setup 4 vCPU, 8 GB RAM, 5.4 GB free on C:; kernel-panicked once under a 93-min build (thermals); run long jobs detached with a log | windows-arm64 compile/test turns, one job at a time; only hardware/OS-justified CI jobs |
| Shadow PC | not connected; host name unknown | Windows x64 in the owner's Shadow account with a Claude session that can build | Windows-x64 build and dogfood via written handoffs (`desks/coordinator/handoffs/SHADOW_*.md`) |
| COLDSTONE | `ssh coldstone` | Windows Server 2022, AMD A6, 3.4 GB; **offline since 2026-12-14** (cable went to the NUC); runs programs only | none at present |
| OpenWrt router | `.150` on the LAN (owner, 2026-12-23) | ipq806x/generic (owner's reply 05:46 UTC); serves the NUC, M4 and Pi 4 | not a build host |

Owner rulings that bind host use: the NUC compiles, links, packages and signs every app for every target, macOS included; the M4 and RAVEN only start and check results; a GitHub macOS worker only assembles a package from a prepared artifact (memory `apps-inherit-one-tapeout`). Every repository's Linux x64 CI prefers the NUC; queueing is accepted (`nuc-first-ci-cascade`). Runs budget 30 min, over 50 is a problem, any test over 1 min is a problem (`sixty-minute-runs-too-large`). One mechanism on every OS or none (`no-single-os-features`).

## What an integrator may assume on the NUC

1. x86-64 Linux, Ubuntu 26.04.1, kernel 7.0, glibc 2.43; 4 cores / 8 threads of Tiger Lake; 61 GiB RAM; ext4 root with 4.0 T free; `~/build-ram` (24 G tmpfs) free for scratch; `/tmp` is tmpfs (31 G) and is shared with everything else.
2. The CPUs are shared with two CI slots that together pin all eight logical CPUs, 24 G of memory each. Integrator work must run under a fable user slice with low `CPUWeight` (and, when CI is active, a `MemoryMax`), and must yield to CI; the GUI.Forms sessions ask for pauses by message. Do not assume exclusive timing; record load with every measurement.
3. Host compilers available without installation: Ubuntu clang 21.1.8 with lld 21 and binutils 2.46, against libstdc++ 15 and glibc 2.43; no host gcc; no compiler-rt for clang 21. Our gf2 clang 23.1.7 with compiler-rt, static libc++/libc++abi/libunwind runtimes for linux x64 and arm64, and Ubuntu 24.04 sysroots for both, under `~/tapeout`. CMake 4.2.3, Ninja 1.13.2, Python 3.14.4, git 2.53, zstd 1.5.7, ccache, podman 5.7 rootless.
4. AArch64 Linux user-mode execution works through binfmt (qemu-aarch64 10.2.1, F flag); dynamic programs need `QEMU_LD_PREFIX=/usr/aarch64-linux-gnu` or the tapeout arm64 sysroot. It is functional evidence only.
5. Sudo is available non-interactively, and the owner granted full permission on the NUC (memory `nuc-full-permission`), but never print process arguments, never read `/proc/*/cmdline` of other users, never run `systemctl status` on runner units, never touch gfci's `.credentials*`, and stop only one's own processes.
6. The host CPU has AVX-512; MIR's own build and its outputs must name their instruction baseline explicitly and never derive it from the host. Correctness tests here cannot catch an AVX-512 leak; a disassembly check must.
7. Hardware counters through `perf` need sudo (`perf_event_paranoid` 4). The machine has 12 users logged in and long-running containers of other sessions; nothing in `/srv/gf-cache`, `/srv/gf-mirror`, `/home/gfci` or the `gf-*` units belongs to MIR.
8. No cron; scheduled work uses systemd timers (user timers under fable are possible).
9. `/srv/gf-mirror/current/*.git` are local, read-only mirrors of all organisation repositories (refreshed every 15 min), usable as clone sources with `--reference`.

## Seed candidates

The commission asks for a bootstrap that reconstructs MIR from a specified seed, compiles itself, reproduces its own executable and becomes independent of Clang. MIR's sources follow the house style (C++20 without lambdas, `auto`, ranges, coroutines, structured bindings or trailing returns), so the seed need only compile that dialect plus whatever its standard library headers require. None of the candidates below was test-compiled; feasibility is from the inventory.

| Seed | Exact binaries | Size | Strengths | Weaknesses |
|---|---|---|---|---|
| **S1 — system Clang 21** | `/usr/lib/llvm-21/bin/clang` with its `libLLVM.so.21.1` and `libclang-cpp.so.21.1`; headers `/usr/include/c++/15` and glibc 2.43 dev; `/usr/lib/gcc/x86_64-linux-gnu/15` (crt*.o, libgcc, libgcc_eh, libstdc++); linker `ld.lld` 21 or `ld.bfd` 2.46 with `as` | ~455 M + 46 M + glibc dev | Already installed; smallest change; C++20 complete for the house dialect | Distribution package that moves with `apt` upgrades (pin by package version and file hashes); depends on GCC's libstdc++ and libgcc, outside the membrane; no compiler-rt (no sanitizers) |
| **S2 — our gf2 Clang 23.1.7 cut** | `~/tapeout/llvm/llvm-23.1.7-gf2-linux-x64-gnu` (clang-23, ld.lld, llvm-ar, lib/libLLVM.so.23.1, lib/libclang-cpp.so.23.1, lib/clang/23 resources and compiler-rt) + `~/tapeout/runtimes/linux-x64` (libc++/libc++abi/libunwind) + `~/tapeout/sysroots/linux-x64` (glibc 2.39) | 253 M + 21 M + 338 M | The toolchain MIR replaces; identified by a `toolchain.json` patchset hash and released through toolchain-cache, so the seed is a published, hash-addressed asset; carries our libc++ and sanitizer runtimes; the same cut exists for windows-arm64 and the runtimes for arm64, musl and FreeBSD | Still loads the host's libstdc++.so.6 and libgcc_s at run time (the seed is not self-contained until relinked statically or run in the sysroot); patch 0013 may be absent |
| **S3 — GCC 15 cross to AArch64** | `aarch64-linux-gnu-g++` 15.2.0 with `/usr/lib/gcc-cross/aarch64-linux-gnu/15` and `/usr/aarch64-linux-gnu`; outputs run under qemu-aarch64 | distro packages | A compiler of **independent lineage** (GCC, not LLVM) already on the host, usable for diverse double-compiling: build MIR stage 1 with S2 and separately with S3, let each stage 1 build stage 2 for the same target, and compare stage 2 bytes | Targets only AArch64; its stage 1 runs only under qemu on the NUC (slow, functional only) |
| S4 — Emscripten's Clang 24.0.0git | `~/emsdk/upstream/bin/clang` | in 1.7 G | A second LLVM build of different revision | Same lineage as S1/S2; installed for the web host, not pinned as a seed |

Recommendation for the declared seed: **S2**, pinned by its toolchain-cache release hash and the runtimes and sysroot release hashes, with the bootstrap first making the seed self-contained (relink clang-23 statically or run it inside the sysroot so the host's libstdc++ is not a hidden input). Use S1 only as an availability fallback, and S3 as the independence witness for the "establish independence from the toolchain it originally replaced" requirement: two lineages converging on identical stage-2 bytes is evidence that no Clang-specific behaviour survives in MIR's output. The minimal seed set for the host dialect is therefore: one C++20 compiler driver and front end with its resource headers, one C++ standard library (headers and static archives), glibc headers, crt objects and libc archives for the target, one assembler-capable code generator and one ELF linker; S2 supplies all of these in one published unit except glibc, which its sysroot supplies.
