# MIR.Boot: the route to a seed on LLVM's libc, and what it costs

2026-12-24. This is a read-only study by Claude Opus 5.5 (claude-opus-5-5). Nothing was built, compiled, run or changed; no remote host was used. Sources:

- the own-libc study (`~/Developer/work/own-libc/`);
- the llvm-libc 23.1.7 tree in `/private/tmp/claude-501/s/715756334401/scratchpad/seedroute/llvm-libc` (shortened below to `libc/`);
- the gf2 recipe in `~/Developer/work/toolchain-cache-gf2/llvm/23.1.7/` (shortened to `tc/`);
- LLVM's public source at tag `llvmorg-23.1.7` on GitHub (raw files; the URLs are listed at the end);
- one measured Clang build on the M4 (`~/Developer/work/stx_build/trees/core/bootstrap/README.md`).

Every claim carries one of three marks:

- **[R]** read in the cited file or URL;
- **[I]** inferred from what was read, plus LLVM knowledge where so stated;
- **[U]** unknown, not establishable from here.

The ruling is quoted as the brief gives it. Its owner source was not seen here ([U]; memory rule "verify owner quotes").

## Summary

The route has two steps. Each step is one build per architecture.

1. **Runtimes.** Use today's glibc seed to build llvm-libc, compiler-rt builtins and crt, and libc++, libc++abi and libunwind for `{x86_64,aarch64}-unknown-linux-llvm`.
2. **Tools.** Build clang, lld and the binutils statically, as static-pie, against those runtimes.

The own-libc patches 0010-0024 are necessary, but they are not sufficient.

- **What the series misses:** clang and lld need about a dozen more llvm-libc gaps closed. Two of them are compile breaks in `LLVMSupport`: the missing `<pwd.h>` and `<sys/vfs.h>`. A few LLVM settings also change.
- **What upstream validates:** upstream's own 23.1.7 "libc++ on llvm-libc" cache switches **threads, the monotonic clock, localization, wide characters, filesystem, random_device, exceptions and RTTI off**. LLVM itself needs threads on, so the seed runs a libc++ configuration upstream has not validated.
- **Cost:** about 0.5-1.3 build-host hours per architecture at the full NUC, so about 1-2.6 h for both per clean pass. Budget two passes. At idle priority under the two CI slots, wall time is unknown and could be several times longer.
- **The musl route:** a static-pie clang+lld on musl needs only step 2, because the runtimes already exist. It has no known blocking libc gap, and costs about 0.6-1.6 machine-hours for both architectures.
- **Open question:** whether the ruling admits musl is the owner's call (section 5).

---

## 1. What the own-libc work already designed and patched

### 1.1 The design (STUDY.md, 2026-12-13)

- **The Linux libc base.** Linux x86-64 and arm64 run "full, static-pie", on llvm-libc's own Linux layer over raw system calls. Gaps go into the toolchain-cache patch series, not into STXlib (`STUDY.md:24-26`) [R]. The triple is `{x86_64,aarch64}-unknown-linux-llvm` (`STUDY.md:255`) [R]. The owner ruled "Linux base: llvm-libc full build" (`STUDY.md:814`) [R].
- **What llvm-libc is now for.** The owner rulings of 2026-12-13 recast our libc (`STUDY.md:830-856`) [R]:
  - (1) llvm-libc's pure half (string, math, conversion, formatting, sort), audited line by line;
  - (2) a thin STXlib C ABI shim (startup and exit, errno, abort, atexit, malloc mapped to `stx_minmallocpp`, `__cxa_thread_atexit`, `dl_iterate_phdr`);
  - OS services (threads, TLS, files, time, process control) become STXlib services under STXC.

  The closing line is verbatim: "llvm-libc is the audited fallback for gaps and the test oracle for math; it is not a base" (`STUDY.md:856`) [R]. So llvm-libc's role for STXlib products is:

  - the **fallback** for names STXlib does not implement: 75 symbols, listed in `INVENTORY.md:343-421` [R];
  - the **math oracle** for STXlib's own math (`STUDY.md:845`) [R].
- **Where the compiler's own programs run.** The study said they "keep running on the build container's glibc and libstdc++", and that putting them on our libc "would be a stage-1 rebuild of the toolchain against the new sysroot (a bootstrap), possible later" (`STUDY.md:637-639`) [R]. The owner's seed ruling now asks for exactly that bootstrap, for the seed.
- **libc++ over llvm-libc.** The study planned all features on: filesystem, threads, random_device, monotonic clock, wide characters, localization. It planned the time-zone database off (`STUDY.md:600`) [R]. It planned `LIBCXXABI_HAS_CXA_THREAD_ATEXIT_IMPL=OFF` "unless llvm-libc provides `__cxa_thread_atexit_impl`" (`STUDY.md:602`) [R].
  - Correction: llvm-libc 23.1.7 does provide it, at `libc/src/__support/threads/thread.cpp:145-148` [R]. INVENTORY.md lists it as a lifecycle-seam symbol (`:435`) and as "absent in llvm-libc" (`:537`); that is wrong for 23.1.7.
- **The proof planned for stage 1** (`STUDY.md:685-690`) [R]:
  - no `DT_NEEDED`, no `PT_INTERP`, no `.gnu.version_r`, no undefined dynamic symbol;
  - `ET_DYN` (static-pie);
  - no `GLIBC_` or `GLIBCXX_` string in any link input.

  The seed proof below reuses it.
- **Ruled defaults.** No dynamic loading in static programs (ruling 5, `STUDY.md:818`) [R]. The kernel floor is Linux 6.1 (ruling 4, `STUDY.md:817`) [R].

### 1.2 The inventory (INVENTORY.md, measured on linux_build)

- **What leaves the membrane today.** 544 C-library symbols, in five columns: 56 override, 187 changed representation, 75 llvm-libc fallback, 22 lifecycle seam, 204 platform (`INVENTORY.md:18-21`) [R]. The source is the GUI.Forms build, not clang or lld, so it says nothing direct about the seed's needs [I].
- **Entrypoints llvm-libc 23.1.7 lacks on both architectures** (`INVENTORY.md:559-567`) [R]:
  - `fstatat`, `flock`, `mkfifo`, `futimens`, `rewinddir`, `copy_file_range`, `eventfd`;
  - `shm*`, `pthread_attr_*sched*`, `pthread_getattr_np`, `pthread_setcancelstate`, `sem_*`;
  - `usleep`, `posix_spawnp`, `addclosefrom_np`, `posix_spawnattr_*`;
  - `waitid`, `getrusage`, `getpwuid_r`, `cfmakeraw`, `nl_langinfo_l`.

  On AArch64 it also lacks `realpath`, `dladdr`, `setlocale`, `newlocale`, `freelocale` and `uselocale`. My own check of the entrypoint lists agrees (section 2) [R].
- **The build is not LLVM-only yet.** Builtins come from libgcc and libgcc_s (`__divti3@GCC_3.0`), and the crt objects are gcc's. Stage 1 links with `--rtlib=compiler-rt --unwindlib=libunwind` and compiler-rt's crtbegin and crtend (`INVENTORY.md:492-497`) [R].
- **TLS.** `__tls_get_addr` is imported because the archives are compiled PIC with general-dynamic TLS. llvm-libc has static TLS only, so lld must relax every such access, or the code is built with `-ftls-model=initial-exec` (`INVENTORY.md:474-476`) [R].
- **Fortify.** The `_chk` symbols need either a fail-fast seam or no `_FORTIFY_SOURCE` (`INVENTORY.md:470-473`) [R]. The gf2 clang does not define `_FORTIFY_SOURCE` by default, so this does not bite the seed [I].

### 1.3 The patch series 0010-0024 (`patches/`, `series-libc.toml`)

Every patch is "ours", "to be filed" upstream. Each applies with `git apply` to the pristine 23.1.7 tarball, alone and in order (`series-libc.toml:1-6`) [R]. What each one fixes:

| # | What it fixes (all [R], from the patch and `INVENTORY.md:641-657`) | Matters for the seed? |
|---|---|---|
| 0010 | **Static-pie startup.** `do_start` computed the load base but applied only `__rela_iplt` IRELATIVE relocations. No `R_*_RELATIVE` or `DT_RELR` relocation was applied, and a missing `PT_TLS` header was dereferenced. The patch self-relocates from `_DYNAMIC` before IRELATIVE, TLS and init arrays, and exits with status 127 on any other dynamic relocation type. Confirmed in the tree: `libc/startup/linux/do_start.cpp:121-142` reads `tls_phdr->` unconditionally and has no RELATIVE pass. | **Essential.** Without it no static-pie program runs [I]. |
| 0011 | **Signal restorer.** x86-64 `__restore_rt` gets an assembly body with glibc's CFI (signal frame, CFA and registers from the `ucontext_t`). AArch64 gets the exact `mov x8,#139; svc #0` that libunwind recognises. | Crash traces only. |
| 0012 | **Vector `find_first_character`.** Off-by-one at `n`, a load when `n==0`, and an AVX2 splat with `epi16`. Latent under the Linux default. | Latent. |
| 0013 | **Word-form `memchr` and `strnlen`.** Aliasing violation (words now load through `memcpy`); `word::string_length` lacked `NO_SANITIZE_OOB`. | Yes: the default path. |
| 0014 | **`fma` signed zero** on the software path (x86-64 without FMA). | Only if LLVM calls `fma` [I]. |
| 0015 | **`logb(±inf)`** raised a spurious `FE_DIVBYZERO`. | Minor. |
| 0016 | **printf `%hd`, `%hhd`, `%wNd`** took the sign before narrowing. | Yes: clang and lld format through `snprintf` [I]. |
| 0017 | **printf `%.Ns`** read past an unterminated array. | Yes. |
| 0018 | **`vasprintf`** wrote through null on allocation failure, and leaked. | Yes: libc++ uses it. |
| 0019 | **sscanf.** `%*d` counted as an assignment; EOF never returned; the character after inf or nan lost; a signed-char scan-set index wrote out of bounds on the stack. | libc++ `%p` parse [R, INVENTORY:652]. |
| 0020 | **UTF-8 decoder** accepted overlong forms, surrogates and lead bytes F5-F7; `mbrtowc(NULL)` kept a partial state. | Yes, if wide or localization is on. |
| 0021 | **C locale.** `strcoll_l` used signed char; `setlocale(c, NULL)` dereferenced null; `uselocale` wrote an unsynchronised global, now `thread_local`. | Yes, with localization. |
| 0022 | **`wmemcmp`** overflowed on subtraction. | libc++ `char_traits<wchar_t>`. |
| 0023 | **`frexp`** left `*exp` unwritten for inf and NaN; fixed through the config. | Minor. |
| 0024 | **AArch64 entrypoint parity.** The AArch64 list lacked the ctype and string `_l` forms, `locale.h`, `nl_types`, `strftime` and most of `wchar.h`. | Yes for AArch64, but **incomplete**: see 2.4. |

Checked without a build: 0012-0020 and 0022 pass `clang++ -fsyntax-only`, and 0011's object was compiled and its `.eh_frame` decoded. 0010, 0021's locale files and 0024 "need the full-build headers and are proved by the stage-1 build" (`INVENTORY.md:659-662`, `series-libc.toml:20,174,216`) [R]. So the essential patch, 0010, has never been compiled [R].

**Numbering collision.** `series-libc.toml` says the patches are "numbered after the gf1 series' 0009" (`INVENTORY.md:638`) [R]. gf2 already uses 0010-0013: `0010-pr224812`, `0011-windows-stx`, `0012-stx-trace` and `0013-slp-operand-order` (`tc/series.toml:136-186`, `tc/patches/`) [R].

- They must be renumbered, for example to 0014-0028 after gf2's 0013.
- Their "applies in sequence" check must be redone on top of gf2's 0001-0013.
- None of gf2's patches touches `libc/`: 0008 touches libunwind; the rest touch lld, clang and llvm [R, directory scan of `tc/patches/`]. So a clean apply is likely [I].

### 1.4 AUDIT_STAGE4.md

This is the audit of the **Windows** libc in STXlib (`src/hosted/windows/libc`), with security, correctness and house-style findings S1-S11 and C1-C14 [R]. It has no bearing on the Linux seed [I].

---

## 2. What llvm-libc 23.1.7 lacks for clang and lld as static-pie programs

**Method.** I extracted the entrypoint names from `libc/config/linux/{x86_64,aarch64}/entrypoints.txt`: 1349 distinct names on x86_64 and 1143 on aarch64 [R]. I then checked them against what LLVM 23.1.7's `lib/Support/Unix/*.inc` and `config-ix.cmake` call, read at the tag (URLs at the end).

**Why a missing entrypoint is a compile break, not only a link break.** hdrgen filters each header's declarations down to the target's entrypoints (`libc/utils/hdrgen/hdrgen/yaml_to_classes.py:79-81`) unless `LLVM_LIBC_ALL_HEADERS` is on, and that option defaults OFF (`libc/CMakeLists.txt:150`) [R]. So a missing entrypoint is usually an undeclared function at compile time [I].

The full-build block runs from `x86_64/entrypoints.txt:1198` to `:1545` and from `aarch64/entrypoints.txt:1022` to `:1319` [R]. pthread, stdio `FILE`, spawn and the time functions sit inside it [R].

### 2.1 Threads

**Present on both architectures** [R]:

- `pthread_create`, `join`, `detach`, `exit`, `self`, `equal`;
- `mutex_*` and `mutexattr_*` (including `settype`); `cond_*` and `condattr_setclock`; `once`; `key_create`, `key_delete`, `get/setspecific`; `rwlock_*`;
- `attr_init`, `attr_destroy`, `attr_setstacksize`, `attr_setguardsize`; `getname_np`, `setname_np`; `pthread_sigmask`;
- `sched_getaffinity`, `__sched_getcpucount` (behind `CPU_COUNT`), `sched_yield`;
- `__cxa_thread_atexit_impl` (`thread.cpp:145`); static TLS from `PT_TLS` (`do_start.cpp:139-147`).

The gaps:

| Gap | Who needs it | Close by |
|---|---|---|
| `pthread_setschedparam` has no entrypoint, but `SCHED_IDLE` is defined (`libc/include/llvm-libc-macros/linux/sched-macros.h:23`) [R]. LLVM's `Threading.inc` calls `pthread_setschedparam` under `__linux__ && defined(SCHED_IDLE)` [R, Threading.inc]. | LLVMSupport (`set_thread_priority`): an undeclared function, so a compile break [I]. | A libc patch: `pthread_setschedparam` over `sched_setscheduler` on the thread's tid (small). Or an LLVM patch that skips it for `__LLVM_LIBC__`. |
| **The default thread stack is 64 KiB** (`DEFAULT_STACKSIZE = 1 << 16`, `libc/src/__support/threads/thread.h:148`) [R]. LLVM sets `llvm::thread::DefaultStackSize` only on Apple (8 MB) and AIX (4 MB); elsewhere it is empty, so the libc default applies [R, Threading.cpp]. glibc's default follows `RLIMIT_STACK`, usually 8 MB [I, K]. `do_start` ignores `PT_GNU_STACK` ("TODO: adjust PT_GNU_STACK", `do_start.cpp:131`) [R], so `-z stack-size` cannot fix it. | Every ThreadPool worker in lld and in clang's backend threads. Deep recursion (the type checker, the DAG combiner) on a 64 KiB stack is a likely crash [I]. | A libc patch (default 8 MB, or honour `PT_GNU_STACK`), or a one-line LLVM patch: `#elif defined(__LLVM_LIBC__)` gives 8 MB, mirroring Apple. Either is small. |
| Upstream's open "libc TLS teardown races with libc++ TLS" (issue 194029), and `pthread_t` "not comparison- or null-inspectable" [R, Discourse tracker, April 2026]. | libc++ `std::thread` and `thread_local` at exit. | [U] whether fixed by 23.1.7; first run on lld's threads shows it. A shim if needed. |
| `pthread_getattr_np` and `pthread_setcancelstate` are absent [R]. | STXlib only, not LLVM [R, Threading.inc does not call them]. | Not a seed gap. |

### 2.2 Files

**Present on both architectures** [R]:

- `open`, `openat`, `close`, `read`, `write`, `pread`, `pwrite`, `lseek`;
- `stat`, `fstat`, `lstat`, `readlink`, `readlinkat`, `getcwd`, `chdir`, `access`, `faccessat`;
- `opendir`, `readdir`, `closedir`, `fdopendir`, `dirfd`;
- `mkdir`, `mkdirat`, `rename` (stdio), `remove`, `unlink`, `unlinkat`, `rmdir`, `symlink`, `link`;
- `mmap`, `munmap`, `mprotect`, `madvise`, `posix_madvise`, `msync`, `memfd_create`;
- `fsync`, `fcntl`, `ftruncate`, `truncate`, `chmod`, `fchmod`, `fchmodat`, `fchown`, `utimensat`, `statvfs`, `fstatvfs`, `sendfile`, `isatty`, `dup`, `dup2`, `dup3`.

LLVM's Linux `Path.inc` needs the following that llvm-libc lacks [R, Path.inc at the tag; entrypoints read]:

| Gap | LLVM site [R] | Effect | Close by |
|---|---|---|---|
| **No `<pwd.h>` header at all** (absent from `config/linux/*/headers.txt`), and no `getpwuid_r` or `getpwnam_r` | `#include <pwd.h>` is unconditional in `Path.inc`; `home_directory` uses `getpwuid_r` when `HOME` is unset; `~user` expansion uses `getpwnam_r` | **Compile break of LLVMSupport** [I] | A libc patch: `pwd.h`, plus `getpwuid_r` and `getpwnam_r` parsing `/etc/passwd`. This is already planned in `STUDY.md:265`. Or a shim header and archive (fast). |
| **No `<sys/vfs.h>` or `<sys/statfs.h>`**, no `statfs` or `fstatfs` (only `statvfs`, over an internal `statfs_utils.h` in `libc/src/sys/statvfs/linux/`) | Linux `Path.inc` includes `<sys/vfs.h>` unconditionally and uses `#define STATVFS statfs`, `FSTATVFS fstatfs` for `disk_space` and `is_local` (it reads `f_type`) | **Compile break** [I] | A libc patch: `sys/vfs.h`, `statfs`, `fstatfs` (the syscall helper exists). Or a shim. |
| `futimens` is absent (and `futimes`) | `setLastAccessAndModificationTime` takes `futimens` under `HAVE_FUTIMENS`, else `futimes` | Feature-detected. With neither, the call reports "not supported" [I, K: the fallback branch was not read] | A libc patch: `futimens(fd, t)` is `utimensat(fd, NULL, t, 0)`. Trivial. |
| `umask` is absent | `fs::getUmask` | Compile or link break [I] | A libc patch (one syscall). |
| `usleep` is absent (and `sleep`) | `tryLockFile` sleeps with `usleep(1000)`; locking uses `fcntl` `F_SETLK`/`F_SETLKW`, not `flock` | Compile break [I] | A libc patch over `nanosleep`. |
| `realpath` is absent **on aarch64 only** | `getMainExecutable` (`readlink /proc/self/exe` then `realpath`), `real_path`, `openFileForRead` fallback | aarch64 compile break [I] | Extend 0024 (the source is target-independent; x86_64 lists it at `:1549`). |
| `localtime` and `localtime_r` are absent on aarch64 (x86_64 has them at `:1483-1484`) | `llvm/Support/Chrono.cpp` (`toTm`) [I, K] | aarch64 break [I] | Extend 0024. |
| `strerror_r` is the GNU form (`char *`, `libc/include/string.yaml:191-198`). It returns the table string without writing `buf` for known errors (`error_to_string.cpp:72-77`). | `llvm/lib/Support/Errno.cpp` takes the GNU path only for `__GLIBC__ && _GNU_SOURCE`; otherwise it reads `buffer` [R] | Every LLVM `sys::StrError` message comes out **empty** [I]. libc++'s `system_error` handles both forms [I, K]. | Pre-set `-DHAVE_STRERROR_R=OFF` (falls back to `strerror`), or a one-line LLVM patch adding `__LLVM_LIBC__`. |

### 2.3 Processes, signals, environment and time

**Present on both architectures** [R]:

- `posix_spawn` and the file actions `init`, `addopen`, `adddup2`, `addclose`, `destroy`;
- `fork`, `execve`, `execv`, `_exit`, `setsid`, `wait`, `wait4`, `waitpid`, `pipe`, `pipe2`, `kill`, `alarm`;
- `getrlimit`, `setrlimit`, `sigaction`, `sigaltstack`, `sigprocmask`, `sigemptyset`, `sigfillset`, `raise`, `strsignal`;
- `getenv`, `setenv`, `environ`, `getpid`, `getuid`, `geteuid`;
- `getauxval`, and `sysconf` (`_SC_ARG_MAX`, `_SC_PAGESIZE`, `_SC_NPROCESSORS_ONLN`, ...; `libc/src/unistd/linux/sysconf.cpp:128-140`);
- `clock_gettime`, `gettimeofday`, `time`, `gmtime_r`, `mktime`, `nanosleep`.

`syscall()` is a macro onto `__llvm_libc_syscall` (`libc/include/llvm-libc-macros/linux/unistd-macros.h:60-67`), so `syscall(SYS_gettid)` and `syscall(SYS_futex)` compile [R].

What LLVM uses [R, Program.inc]:

- `Execute` takes `posix_spawn` when there is no memory limit and no detach. It uses only file actions (`addopen`, `adddup2`) and **no `posix_spawnattr`**.
- Otherwise it takes `fork` and `execve`/`execv`.
- `Wait` uses `alarm` and `SIGALRM` with `wait4`, then `kill`, `wait` and `strsignal`.
- `SetMemoryLimits` uses `setrlimit` (`RLIMIT_DATA`, `RLIMIT_RSS`).

All of that exists. `posix_spawnattr_*`, `posix_spawnp` and `waitid` are absent [R] but unused by LLVM [R], so they are not seed gaps. `getrusage` is absent [R]: LLVM's `Process.inc` checks `HAVE_GETRUSAGE` and falls back to zero user and system times with a `#warning` [R]. That is a configure-only effect (`-ftime-report` shows no CPU times), and a libc patch is cheap if wanted.

### 2.4 AArch64 after patch 0024

I diffed the x86_64 list against the aarch64 list with 0024 applied. Non-math entrypoints **still missing on aarch64** [R]:

- `realpath`, `localtime`, `localtime_r`;
- `mbtowc`, `mblen`, `wctomb`, `mbstowcs`, `wcstombs` (stdlib);
- `strtoll_l`, `strtoul_l`, `strtoull_l`, `wcstoimax`, `wcstoumax`;
- `dladdr`, `getgid`, `chown`, `utimes`;
- `pthread_barrier_*`, `getcpu`;
- `sys/sem` (`semget`, `semctl`, `semop`), `ftok`, `pkey_*`, `ucontext`, `a64l`, `l64a`.

aarch64's `headers.txt` also lacks `nl_types`, `sys_ipc`, `sys_sem`, `sys_ucontext` and `ucontext`, which x86_64 has (`diff` of the two lists) [R]. 0024 adds the `nl_types` entrypoints but not the `libc.include.nl_types` header [R, patch text]. So `nl_types.h` is likely not generated on aarch64 [I]: a further one-line patch.

The seed needs at least `realpath`, `localtime_r`, the stdlib multibyte set (libc++'s `no_locale` path lists `mbtowc` [R, locale_base_api.h]) and `dladdr` (only if backtraces stay on). Close all of them with **an extension of 0024**: a "0024b" with the same rationale [I].

### 2.5 Dynamic loading (must not be needed)

- **What llvm-libc gives.** `dlopen`, `dlsym`, `dlclose` and `dlerror` are stubs: `dlopen` returns `nullptr`, with "TODO ... issues/97919" (`libc/src/dlfcn/dlopen.cpp:16-17`). `dladdr` returns -1 (`dladdr.cpp`); it is listed on x86_64 and not on aarch64 [R].
- **Where LLVM, clang and lld would call it** [R/I]:
  - **`DynamicLibrary`** (`lib/Support/Unix/DynamicLibrary.inc`, under `HAVE_DLOPEN`), reached from:
    - `-load` and `-fpass-plugin` (`PassPlugin::Load`);
    - clang `-fplugin` and `-Xclang -load`;
    - lld `--load-pass-plugin` and the LTO plugin options [I, K].
  - **`Signals.inc`**, which calls `dladdr` under `HAVE_DLOPEN && ENABLE_BACKTRACES` [R].
  - **Not llvm-symbolizer.** The crash symbolizer runs `llvm-symbolizer` as a child process; it does not load it [I, K]. libclang_rt's symbolizer belongs to the sanitizer runtimes of *compiled programs*, not to the compiler [I].
- **How it is configured off** [I]:
  - `LLVM_ENABLE_PLUGINS=OFF`. Its default follows `LLVM_ENABLE_PIC` on non-Windows hosts, so it would be ON [R, llvm/CMakeLists.txt], and `tc/recipe/common.cmake:26-27` sets it and `CLANG_PLUGIN_SUPPORT` ON [R].
  - `CLANG_PLUGIN_SUPPORT=OFF`.
  - `HAVE_DLOPEN` would be detected **true**, because `dlfcn.h` declares the stubs (`config-ix.cmake` checks `dlopen` in `dlfcn.h`) [R]. Pre-set `-DHAVE_DLOPEN=OFF`, so `DynamicLibrary` reports "not supported" and `Signals.inc` takes no `dladdr` path [I].
  - The safe-point extension is linked in statically (`LLVM_STXLIBMANAGEDSAFEPOINTS_LINK_INTO_TOOLS=ON`, `tc/extensions/managed_safepoints/llvm/CMakeLists.txt`), so plugins off does not lose it [R].

### 2.6 Backtraces and the crash handler

- **`backtrace()`.** llvm-libc has no `execinfo.h` and no `backtrace` [R]. LLVM uses `backtrace()` only under `HAVE_BACKTRACE` (from `find_package(Backtrace)`) [R, config-ix and Signals.inc]. It is not found, so it is off [I].
- **The fallback is cleared.** The fallback `unwindBacktrace` (`_Unwind_Backtrace`) is enabled only when `__GLIBC__` is defined ("`HAVE__UNWIND_BACKTRACE` is cleared unless `__GLIBC__`") [R, Signals.inc]. So on llvm-libc the crash handler prints **no frames**, whatever `LLVM_ENABLE_BACKTRACES` says [I].
- **Recommendation for the first seed:** `LLVM_ENABLE_BACKTRACES=OFF`. Later, a small LLVM patch can allow `_Unwind_Backtrace` for `__LLVM_LIBC__`. That needs both of these:
  - **patch 0011**, so frames below a signal handler unwind;
  - **a new libc patch** for the `dl_iterate_phdr` defect in the next bullet.
- **`dl_iterate_phdr` is wrong in static-pie, and 0010-0024 do not fix it.**
  - **The defect:** `create_executable_info` sets `dlpi_addr = 0` with "TODO: Calculate dlpi_addr in the PIE case" (`libc/src/link/dl_iterate_phdr.cpp:28-30`) [R]. libunwind finds `PT_GNU_EH_FRAME` at `dlpi_addr + p_vaddr` [I, K]. With a non-zero load base it looks at the wrong address, so **C++ exceptions and `_Unwind_Backtrace` fail in every static-pie program**.
  - **The fix:** `dlpi_addr = AT_PHDR - PT_PHDR.p_vaddr`, or the base `do_start` already computes. Small.
  - **The seed is affected little:** LLVM and clang are built without exceptions, and nothing catches anything [I].
  - **The product is affected a lot:** own-libc stage 1's exception-edge proof (EXC-3, EXC-5, `STUDY.md:699-700`) depends on it.
  - **Upstream state:** libc++'s `generic-llvm-libc` CI excludes libunwind "due to a missing dl_iterate_phdr implementation" (PR #193822, April 2026) [R]. 23.1.7 has an implementation, but not a PIE-correct one [R].

### 2.7 Locale, iostreams and wide characters

- **libc++ 23.1.7 has a dedicated llvm-libc path.** `RUNTIMES_USE_LIBC=llvm-libc` defines `_LIBCPP_LIBC_LLVM_LIBC` (`libcxx/CMakeLists.txt`) [R]. `locale_base_api.h` then includes `__locale_dir/support/llvm_libc.h` ahead of the Linux branch [R]. That header calls only `newlocale`, `freelocale`, `setlocale` and `localeconv`. Its `__get_locale_encoding` is a stub returning `nullptr`. For the rest it includes the `no_locale/{characters,conversions,formatting,strtonum}.h` helpers, which call the non-`_l` C functions [R].
  - So the `iswalpha_l`/`towlower_l`/`wcscoll_l`/`nl_langinfo_l` gaps INVENTORY lists (`:463-466`) **do not apply** to libc++ built for llvm-libc. They applied to the glibc-configured libc++ [I].
  - What libc++ does need: the non-`_l` wctype functions (`iswalpha` ... `towupper`, present on both), `wcscoll`, `wcsxfrm`, `strftime`, `btowc`, `wctob`, `mbrtowc`, `mbsnrtowcs`, `wcsnrtombs`, `mbtowc`, `mbrlen` and the `wcsto*` set. All are present on x86_64. On aarch64 they are missing until 0024 and the 0024b extension above [R, entrypoint check].
  - `vswprintf` is absent on both [R]; libc++ does not need it in the `no_locale` path [I].
- **wctype is ASCII-only by default.** `LIBC_CONF_WCTYPE_MODE` defaults to `LIBC_WCTYPE_MODE_ASCII` (`libc/config/config.json:177-181`) [R]. Wide classification beyond ASCII is wrong. Irrelevant to the compiler [I].
- **No iconv** (no header) [R]. LLVM does not use iconv. Clang's `-finput-charset` and `-fexec-charset` go through LLVM's own `CharSet` converters, and only ICU or iconv-backed charsets need it [I, K]. Configure-only.
- **Upstream's position at the tag.** libc++'s own cache `libcxx/cmake/caches/Generic-llvm-libc.cmake` at `llvmorg-23.1.7` (downloaded and read in full) sets the following OFF [R]:
  - `LIBCXX_ENABLE_LOCALIZATION` and `WIDE_CHARACTERS` ("Not yet fully implemented");
  - `FILESYSTEM` ("Still missing some components");
  - `RANDOM_DEVICE` ("Still needs validation before turning on");
  - `MONOTONIC_CLOCK` ("Still missing some components");
  - `LIBCXX_ENABLE_THREADS` and `LIBCXXABI_ENABLE_THREADS` ("requires LIBCXX_ENABLE_MONOTONIC_CLOCK=ON");
  - `EXCEPTIONS` and `RTTI`.

  It also sets `LLVM_LIBC_INCLUDE_SCUDO=ON` and `COMPILER_RT_BUILD_SCUDO_STANDALONE_WITH_LLVM_LIBC=ON`.
- **LLVM needs `<mutex>`, `<thread>`, `<condition_variable>`, `std::call_once` and `<chrono>` steady clocks.** So the seed's libc++ must have threads and the monotonic clock **ON**. That is beyond what upstream validates [I].
- **Localization.** LLVM's libraries avoid iostreams, but `<sstream>` and `<iomanip>` appear in parts of LLVM, clang and lld [I, K; not counted]. Recommendation: localization and wide characters **ON**, matching the own-libc plan (`STUDY.md:600`) and using 0020 and 0021. Filesystem **OFF** for the seed: LLVM uses its own `sys::fs` [I]. Random device OFF: LLVM seeds with `rand()` or `/dev/urandom`, `Process.inc` [R]. Time-zone database OFF.
- **Risk.** The libc++ test pass on llvm-libc with threads ON had 16 failures, "mostly thread, future and locale tests" [R, Discourse tracker, 2026-04-24]. The mutex hang (PR 193992), the join deadlock (issue 194034) and the parallelism detection (PR 194159) were fixed upstream in April 2026 [R, tracker]. Whether they are in 23.1.7 is [U]; 23 branched 2026-07-14 (`stx_build/desks/core/desks/coordinator/DECISIONS_2026-11-29_io.md:173`) [R], so likely yes [I].

### 2.8 malloc

- **What full-build Linux provides.** Without Scudo there are no malloc entrypoints. The `else()` branch declares `malloc`, `calloc`, `realloc`, `aligned_alloc`, `free`, `mallopt` and `posix_memalign` as **external**, supplied by someone else (`libc/src/stdlib/CMakeLists.txt:574-592`). `LLVM_LIBC_INCLUDE_SCUDO` defaults OFF (`libc/CMakeLists.txt:347`) [R].
- **The seed needs a decision:**
  - (a) Scudo (`LLVM_LIBC_INCLUDE_SCUDO=ON`, compiler-rt `scudo_standalone` in the same runtimes build), as upstream's cache does [R]; or
  - (b) STXlib's `stx_minmallocpp`, per ruling 3 ("always, on every platform, inside the membrane", `STUDY.md:816`) [R].

  Whether the seed compiler counts as "inside the membrane" is for the coordinator or owner [U]. (a) is the smaller first step [I]. `mallinfo` and `mallinfo2` are absent [R]; LLVM detects them (`HAVE_MALLINFO*`), so that is configure-only.

### 2.9 Startup objects and link mechanics

- **Startup objects.** llvm-libc builds `crt1.o` (merged relocatable), `crti.o` and `crtn.o` (`libc/startup/linux/CMakeLists.txt:132-155`), and compiles everything with `-fpie` (`libc/cmake/modules/LLVMLibCCompileOptionRules.cmake:225-226`) [R]. Clang's static-pie driver path picks **`rcrt1.o`**, `crtbeginS.o`, `crtendS.o`, and passes `-static -pie --no-dynamic-linker -z text` [R, Gnu.cpp]. llvm-libc builds no `rcrt1.o`, so the sysroot needs `rcrt1.o` as a copy of `crt1.o`; it is PIE code, and 0010 relocates [I]. With `--rtlib=compiler-rt`, the crtbegin and crtend come from compiler-rt `COMPILER_RT_BUILD_CRT` [I, K].
- **IRELATIVE.** llvm-libc itself uses no ifunc (grep of `libc/src` finds none) [R]. But 0010 ends the process on any non-RELATIVE dynamic relocation, so an `R_*_IRELATIVE` in `.rela.dyn` from a third-party object would kill the seed at start. This is noted as a property, not a gap: LLVM uses no ifunc [I, K].
- **TLS.** LLVM is compiled `-fPIC` (`LLVM_ENABLE_PIC` defaults ON [R]), so its TLS accesses are general-dynamic. lld relaxes GD and TLSDESC to local-exec when the output is an executable, static-pie included [I, K]. Prove it: no `__tls_get_addr` reference in the linked seed (`llvm-nm -u`).
- **No separate thread and math archives.** llvm-libc provides no `libpthread.a`, `libdl.a` or `librt.a`. `config-ix.cmake` probes `check_library_exists(pthread pthread_create ...)` and falls back to `PTHREAD_IN_LIBC` [R], and CMake's FindThreads may not like that [I]. Remedy: empty `libpthread.a`, `libdl.a` and `librt.a` in the sysroot, as musl does [I]. `libm.a` is built separately, and `runtimes-libc-static` links `libc` and `libm` (`runtimes/cmake/Modules/HandleLibC.cmake`) [R].
- **Kernel headers.** `LIBC_KERNEL_HEADERS` defaults to `/usr/include` (`libc/CMakeLists.txt:155-159`), which leaks host headers. Upstream agreed users should pass a pinned path [R, Discourse tracker]. The recipe must stage pinned Linux UAPI headers per architecture [I].
- **hdrgen needs PyYAML** (`libc/utils/hdrgen/hdrgen/yaml_to_classes.py` imports `yaml`) [R]. The recipe's container installs only `python3` (`tc/recipe/build.sh:144-146`) [R], so `python3-yaml` must be added [I].

### 2.10 One effect beyond gaps: constant folding

LLVM's `ConstantFolding` evaluates calls to `sin`, `exp`, `pow` and similar with the **host's** libm [I, K]. A seed on llvm-libc's correctly rounded math can therefore fold some constants differently from the glibc seed. That gives different object bytes for the same input.

- **The risk:** MIR's byte-equivalence of the seed's output.
- **The guard:** compile a fixed corpus with both seeds and compare bytes before the static seed replaces the dynamic one.
- **The cure:** an LLVM patch folding through LLVM's own `APFloat` or llvm-libc's shared math. Whether 23.1.7 already does this for some functions is [U].

### 2.11 The gap list in one table

| # | Gap | Arch | Kind | Close by |
|---|---|---|---|---|
| G1 | static-pie relocation | both | blocks start | patch 0010 (exists, never compiled) |
| G2 | `<pwd.h>`, `getpwuid_r`, `getpwnam_r` | both | compile break | libc patch or shim |
| G3 | `<sys/vfs.h>`, `statfs`, `fstatfs` | both | compile break | libc patch or shim |
| G4 | `pthread_setschedparam` (with `SCHED_IDLE` defined) | both | compile break | libc patch, or an LLVM `#if` |
| G5 | `umask`, `usleep` | both | compile break | libc patch |
| G6 | `futimens` | both | feature lost | libc patch (over `utimensat`) |
| G7 | 64 KiB default thread stack; `PT_GNU_STACK` ignored | both | likely crash in parallel lld and clang | libc patch, or LLVM `DefaultStackSize` for `__LLVM_LIBC__` |
| G8 | GNU `strerror_r` not filling `buf` | both | empty error texts | `-DHAVE_STRERROR_R=OFF`, or LLVM patch |
| G9 | `realpath`, `localtime_r`, the stdlib multibyte set, `strto*ll_l`, `nl_types` header, `dladdr` | aarch64 | compile break | extend 0024 |
| G10 | `dl_iterate_phdr` `dlpi_addr = 0` under PIE | both | no exceptions or unwinding | libc patch (needed by own-libc stage 1 anyway) |
| G11 | crash backtraces: no `backtrace()`; `_Unwind_Backtrace` gated on `__GLIBC__` | both | none (off) | `LLVM_ENABLE_BACKTRACES=OFF` now; LLVM patch later |
| G12 | `dlopen` stubs detected as `HAVE_DLOPEN` | both | config | `LLVM_ENABLE_PLUGINS=OFF`, `CLANG_PLUGIN_SUPPORT=OFF`, `-DHAVE_DLOPEN=OFF` |
| G13 | no malloc in full build | both | link break | Scudo or `stx_minmallocpp` (decision) |
| G14 | libc++ threads, monotonic clock and localization on llvm-libc are outside upstream's validated set | both | risk | enable them; prove with LLVM itself running |
| G15 | no `rcrt1.o`; no empty `libpthread.a`/`libdl.a`/`librt.a` | both | link and config | packaging step |
| G16 | `getrusage`, `mallinfo` | both | none | configure-only (LLVM falls back) |

---

## 3. The recipe change for toolchain-cache (handed over, not made by us)

### 3.1 What today's recipe does [R]

- `tc/recipe/build.sh` has one flow per host family: fetch the tarball and check its SHA-256; run `patchset.py --check`; apply `series.toml`'s patches with `git apply`; configure with `-C <host>.cmake`; `ninja distribution`; `install-distribution-stripped`; then `package.py`.
- `linux gnu` runs in an `ubuntu:24.04` container. It builds x64 natively with the container's clang, then arm64 cross-compiled with the native table generators (`build.sh:127-190`).
- `common.cmake`:
  - `LLVM_ENABLE_PROJECTS "clang;lld;clang-tools-extra"`, targets AArch64 and X86;
  - **`LLVM_BUILD_LLVM_DYLIB`, `LLVM_LINK_LLVM_DYLIB`, `CLANG_LINK_CLANG_DYLIB`, `LLVM_ENABLE_PLUGINS` and `CLANG_PLUGIN_SUPPORT` all ON** (`:23-27`);
  - ZLIB, ZSTD, LIBXML2, LIBEDIT, LIBPFM, CURL, HTTPLIB, Z3 and FFI OFF (`:54-56`);
  - vendor gf2; the tool list and distribution components (`:64-85`); compiler-rt sanitizers, libFuzzer and profile.
- `linux.cmake` (`:20-29`):
  - triple `${GF_ARCH}-unknown-linux-gnu` or `-alpine-linux-musl`;
  - `LLVM_USE_LINKER lld`;
  - `CMAKE_EXE_LINKER_FLAGS "-fuse-ld=lld -Wl,--icf=all -Wl,--gc-sections"`;
  - the programs "run on the container's libstdc++".

  This dynamic build is the glibc 2.43 / libstdc++.so.6 seed of today [I: the brief's integrator facts].
- `package.py` (`:1-34`):
  - trims compiler-rt to the host triple (`TRIPLES` table, `:51-59`; `--host` choices are fixed to that table);
  - adds licences and provenance (`share/llvm-gf/`);
  - runs the 350 MB size gate;
  - writes `toolchain.json` (schema 1, host, release, vendor, patch-set digest, files, bytes);
  - writes a deterministic tar (sorted entries, uid and mtime zeroed), compressed with `zstd -19 --long=27`, plus a `.sha256`.
- `patchset.py`:
  - **the digest** covers the tarball SHA-256, every patch in `series.toml` order, **every `.cmake`/`.sh`/`.py` in `recipe/` except `test_*`**, and every file of `extensions/` (`:86-97`);
  - `--check` refuses any `patches/*.patch` that `series.toml` does not list (`:62-65`).

### 3.2 Consequences for a seed recipe [I]

- **A new cmake file in `recipe/` changes gf2's digest** for every host, and so does a libc patch in `series.toml`. Every host package of that cut would get a new compiler identity and new caches (`patchset.py` docstring, `:6-9`).

  | Option | What it does | Cost |
  |---|---|---|
  | (i) | Make it a new cut, `gf3`: the libc patches join `series.toml`. They touch only `libc/`, which no other host compiles, so other hosts' bytes stay the same while their digest changes. | All compiler caches restart. |
  | (ii) | Keep gf2's digest and add a seed layer: `series-seed.toml`, `patches-seed/`, `recipe-seed/`. Extend `patchset.py` with `--seed`, so the seed digest is gf2's digest plus the seed patches plus the seed recipe. | Does not disturb the published gf2. Needs a `patchset.py` change. |

  Under (ii) the seed's `toolchain.json` carries both digests. (ii) is smaller to hand over. It also makes the seed visibly "gf2 code, static on llvm-libc", which is what the coordinator's reading of the ruling describes. (i) is simpler if a gf3 cut is planned anyway [I].

- **Renumber 0010-0024.** gf2 owns 0010-0013 (1.3). In a gf3 series they become 0014-0028, and the new gap patches G2-G10 follow, from 0029. In a seed layer, give them their own prefix, for example `s001`-`s015` for the existing patches, then the new ones.

### 3.3 Bootstrap order (the second recipe: `build.sh linux seed`, inside the kept gnu container) [I]

**Step 0. Inputs.**

- The published glibc gf2 package for the build host. Record its `.tar.zst` SHA-256 in `toolchain.json` as `bootstrap`.
- The patched tree: gf2's 0001-0013, then the libc series.
- **Pinned** Linux UAPI headers per architecture: a kernel tarball by SHA-256, or the container's `linux-libc-dev` at a recorded version. Not `/usr/include` as found.
- `python3-yaml` for hdrgen.

**Step A. Runtimes, per T ∈ {`x86_64-unknown-linux-llvm`, `aarch64-unknown-linux-llvm`}.** Built with the bootstrap clang from `-S runtimes`, so no new clang is needed:

```
LLVM_ENABLE_RUNTIMES="libc;compiler-rt;libunwind;libcxxabi;libcxx"
RUNTIMES_USE_LIBC=llvm-libc   LLVM_LIBC_FULL_BUILD=ON   LLVM_LIBC_ALL_HEADERS=OFF
LIBC_KERNEL_HEADERS=<staged uapi for T>
LLVM_LIBC_INCLUDE_SCUDO=ON  COMPILER_RT_BUILD_SCUDO_STANDALONE_WITH_LLVM_LIBC=ON   (or the minmallocpp decision, G13)
COMPILER_RT_BUILD_BUILTINS=ON  COMPILER_RT_BUILD_CRT=ON  COMPILER_RT_BUILD_SANITIZERS=OFF
COMPILER_RT_BUILD_{XRAY,ORC,MEMPROF,CTX_PROFILE,GWP_ASAN,LIBFUZZER,PROFILE}=OFF
COMPILER_RT_DEFAULT_TARGET_ONLY=ON   LLVM_ENABLE_PER_TARGET_RUNTIME_DIR=ON
CMAKE_{C,CXX,ASM}_COMPILER_TARGET=T   CMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY
CMAKE_POSITION_INDEPENDENT_CODE=ON
LIBCXX_ENABLE_SHARED=OFF LIBCXXABI_ENABLE_SHARED=OFF LIBUNWIND_ENABLE_SHARED=OFF
LIBCXX_CXX_ABI=libcxxabi  LIBCXXABI_USE_LLVM_UNWINDER=ON
LIBCXX_USE_COMPILER_RT=ON LIBCXXABI_USE_COMPILER_RT=ON LIBUNWIND_USE_COMPILER_RT=ON
LIBCXX_ENABLE_THREADS=ON LIBCXXABI_ENABLE_THREADS=ON LIBCXX_HAS_PTHREAD_API=ON
LIBCXX_ENABLE_MONOTONIC_CLOCK=ON LIBCXX_ENABLE_LOCALIZATION=ON LIBCXX_ENABLE_WIDE_CHARACTERS=ON
LIBCXX_ENABLE_FILESYSTEM=OFF LIBCXX_ENABLE_RANDOM_DEVICE=OFF LIBCXX_ENABLE_TIME_ZONE_DATABASE=OFF
LIBCXXABI_HAS_CXA_THREAD_ATEXIT_IMPL=ON
LIBCXX_INCLUDE_TESTS=OFF LIBCXX_INCLUDE_BENCHMARKS=OFF
CMAKE_INSTALL_PREFIX=<work>/sysroot/T/usr
```

This is upstream's `Generic-llvm-libc.cmake` [R] with threads, the monotonic clock, localization and wide characters turned ON (2.7) and exceptions left at the default ON [I].

**Step A'. Sysroot finishing.**

- `rcrt1.o` as a copy of `crt1.o`;
- empty `libpthread.a`, `libdl.a` and `librt.a`;
- `bin/T.cfg` in a copy of the bootstrap prefix, the same pattern as the Windows branch's `printf ... > "$boot/bin/$arch-w64-windows-gnu.cfg"` (`tc/recipe/build.sh:113-114`) [R]:

```
--sysroot=<work>/sysroot/T
-stdlib=libc++  --rtlib=compiler-rt  --unwindlib=libunwind  -fuse-ld=lld
-static-pie
```

**Step A''. Smoke test.** Before the long build, link and run a C and a C++ program with threads, `thread_local` and a throw on x86_64. This catches G1, G7, G10 and G14 in minutes. aarch64 can only be run on arm64 Linux (3.6).

**Step B. clang, lld and binutils, per T.** Use a `recipe-seed/linux-seed.cmake` that sets these **before** `include(common.cmake)`. Because `common.cmake` uses `set(... CACHE)`, values already in the cache win [I, CMake semantics]:

```
LLVM_ENABLE_PROJECTS="clang;lld"                       (no clang-tools-extra)
LLVM_TARGETS_TO_BUILD="AArch64;X86"   CMAKE_BUILD_TYPE=Release   LLVM_ENABLE_ASSERTIONS=OFF
LLVM_BUILD_LLVM_DYLIB=OFF  LLVM_LINK_LLVM_DYLIB=OFF  CLANG_LINK_CLANG_DYLIB=OFF
LLVM_ENABLE_PLUGINS=OFF    CLANG_PLUGIN_SUPPORT=OFF   HAVE_DLOPEN=OFF (pre-set)
LLVM_ENABLE_BACKTRACES=OFF   HAVE_STRERROR_R=OFF (unless the Errno patch)
LLVM_ENABLE_THREADS=ON   LLVM_ENABLE_PIC=ON   CMAKE_POSITION_INDEPENDENT_CODE=ON
LLVM_ENABLE_LIBCXX=ON    LLVM_STATIC_LINK_CXX_STDLIB=ON   (redundant under -static-pie; harmless)
LLVM_ENABLE_{ZLIB,ZSTD,LIBXML2,LIBEDIT,LIBPFM,CURL,HTTPLIB,Z3_SOLVER,FFI}=OFF  (as common.cmake)
LLVM_ENABLE_RUNTIMES=""   LLVM_INCLUDE_{TESTS,BENCHMARKS,EXAMPLES,DOCS}=OFF  CLANG_INCLUDE_TESTS=OFF
LLVM_TOOL_LLVM_DRIVER_BUILD=ON  (recommended, see 3.5)
CLANG_ENABLE_STATIC_ANALYZER=OFF  CLANG_ENABLE_OBJC_REWRITER=OFF  (optional: fewer TUs; a behaviour
                                   change versus gf2 (--analyze) for the coordinator to accept)
CMAKE_SYSTEM_NAME=Linux  CMAKE_SYSTEM_PROCESSOR=<arch>  CMAKE_SYSROOT=<work>/sysroot/T
CMAKE_{C,CXX,ASM}_COMPILER_TARGET=T   LLVM_HOST_TRIPLE=T
LLVM_DEFAULT_TARGET_TRIPLE=<arch>-unknown-linux-gnu   (keep what gf2 emits by default today [U: confirm
                                   the published seed's default triple])
LLVM_NATIVE_TOOL_DIR=<work>/build-x64/bin  (tablegen from the glibc build; or let it build its own
                                   static tablegen as an early run test on x86_64)
CMAKE_EXE_LINKER_FLAGS="-fuse-ld=lld -static-pie -Wl,--icf=all -Wl,--gc-sections -Wl,-z,pack-relative-relocs"
LLVM_PARALLEL_LINK_JOBS=2
LLVM_DISTRIBUTION_COMPONENTS="clang clang-resource-headers lld llvm-ar llvm-ranlib llvm-dlltool
                              llvm-nm llvm-objdump llvm-objcopy llvm-strip llvm-readelf [llvm-driver]"
GF_VENDOR=gf2 (CLANG_VENDOR/LLD_VENDOR as common.cmake)
```

Notes on these settings:

- 0010 applies RELR, so `pack-relative-relocs` is safe and shrinks the image (`0010...patch`, the `TAG_RELR` handling) [R].
- `clang-resource-headers` must ship: the driver cannot compile anything without `stddef.h` and the rest [I].
- The safe-point extension stays (`LLVM_EXTERNAL_PROJECTS`, `LINK_INTO_TOOLS`), so the seed carries the same pass as gf2 [R, common.cmake:37-41].

**Where the patches enter.** All of them are applied once, in `prepare_source` (`tc/recipe/build.sh:44-62`) [R], in series order:

1. gf2's 0001-0013;
2. the renumbered 0010-0024;
3. the new G2-G10 patches;
4. the LLVM-side patches, if chosen instead of libc patches: G4 (`SCHED_IDLE`), G7 (`DefaultStackSize`), G8 (`Errno`), G11 (`_Unwind_Backtrace` for llvm-libc).

The libc patches matter only in step A. The LLVM-side ones matter only in step B.

### 3.4 Packaging and hashing [I]

- **`package.py` changes:**
  - new hosts `linux-x64-seed` and `linux-arm64-seed`, with `TRIPLES` entries;
  - a way to ship **no compiler-rt**, since the seed is driver, linker and binutils only; for example `--no-runtimes`, skipping `trim_runtimes`;
  - the same licences and provenance, now also `libc/LICENSE.TXT`, `libcxx`, `libcxxabi`, `libunwind` and `compiler-rt`. The seed links llvm-libc, libc++ and Scudo into its own binaries. `LICENSED` today lists `llvm`, `clang`, `lld`, `clang-tools-extra` and `compiler-rt` only (`package.py:60`) [R]; all of these are Apache-2.0 WITH LLVM-exception [I].
- **`toolchain.json` gains:**
  - `c_library: "llvm-libc"`, `link: "static-pie"`;
  - `bootstrap` (the SHA-256 of the glibc package that built it);
  - `kernel_headers` (version and SHA-256);
  - `runtimes_digest` (the digest of the step A install tree);
  - both patch-set digests (3.2).
- **The archive.** The same deterministic tar and `zstd -19 --long=27` with a `.sha256` (`package.py:166-205`) [R]. The asset would be `llvm-23.1.7-gf2-linux-x64-seed.tar.zst`.
- **A second asset from step A**, `...-sysroot-linux-llvm-<arch>.tar.zst`, holding libc, libm, crt, libc++, libc++abi, libunwind and builtins. That is own-libc stage 1's runtime payload (`STUDY.md:626-632`) [R], so the seed's first step is also stage 1's first build [I].
- **The proof, run by the integrator, before publishing.** This is stage 1's ELF rule (`STUDY.md:685-690`) [R], applied to the seed:
  - `llvm-readelf -h -l -d`: `ET_DYN`, no `PT_INTERP`, no `DT_NEEDED`;
  - `llvm-nm -D -u` empty;
  - no `__tls_get_addr`;
  - no `GLIBC_` or `GLIBCXX_` string;
  - and the decisive one: run the seed inside an **empty container** (`FROM scratch` plus the seed plus a source file). That proves no glibc dependency at run time [I].
  - Then compile the MIR corpus with both seeds and compare the object bytes (2.10).

### 3.5 Size and the multicall binary [I]

The gf2 package fits 350 MB because every program shares `libLLVM.so` and `libclang-cpp.so` (`common.cmake:8-12`) [R]. Statically, each tool carries its own copy of LLVM. Rough sizes, not measured: clang well over 100 MB, lld tens of MB, each binutil tens of MB. Eight separate static programs may break the 350 MB gate.

`LLVM_TOOL_LLVM_DRIVER_BUILD=ON` builds one multicall `llvm` executable, with symlinks generated from each tool's registered aliases (`llvm/tools/llvm-driver/CMakeLists.txt`: `LLVM_DRIVER_TOOLS`, `add_llvm_tool_symlink`) [R]. The option exists at the tag, default OFF [R, llvm/CMakeLists.txt]. That gives one link, one copy of LLVM and one binary to hash. Which of the eight tools register into the driver at 23.1.7 is [U]: grep `GENERATE_DRIVER` in each tool's CMakeLists before relying on it. Clang, lld, llvm-ar, nm, objcopy, objdump and readobj are expected [I, K].

### 3.6 Proving aarch64

The NUC is x86-64. aarch64 is cross-compiled there exactly as today's arm64 cut is (`build.sh:181-185`) [R]. Running it needs arm64 Linux:

- the M4 has no Linux (memory: colima deleted);
- RAVEN is Windows (memory);
- what is left is GitHub's `ubuntu-24.04-arm`, or qemu-user on the NUC. Whether the NUC has `qemu-aarch64-static` is [U].

A static-pie binary runs under qemu-user without a sysroot [I].

---

## 4. Cost

### 4.1 Basis

- **The measurement.** On the M4, one fresh build of Clang 23.1.7 + `clang-resource-headers` + `llc` + `lld` [R, `stx_build/trees/core/bootstrap/README.md:5,11-15,30`; `METHOD.md:21`]:
  - AArch64;X86, Release, `-j4`, one link job, no ccache;
  - **3,555 Ninja steps, 2,881 objects, 562 s elapsed, 2,209 child CPU-seconds** (about 0.61 CPU-hours on M4 P-cores).
- **The seed (b) differs from it** [I]:
  - it drops `llc` (its libraries are mostly needed by clang anyway);
  - it adds the libraries the binutils need: Object, ObjCopy, the DWARF and Symbolize parts of DebugInfo, the X86 and AArch64 disassemblers, LibDriver, DlltoolDriver, TextAPI. Call it +5-15% of the translation units;
  - it compiles against a different libc and libc++, a cost of about zero;
  - it links statically: one large link with the multicall driver, or about 8 links without it. That is a few percent of compile CPU.
  - Net: **about 2,300-2,600 M4 CPU-seconds**. With `CLANG_ENABLE_STATIC_ANALYZER=OFF`, perhaps 10-15% fewer [I].
- **The runtimes (a) have no measurement here.** Translation-unit counts:
  - llvm-libc full build: 1,349 entrypoints (x86_64), of which about 800 are libm, each one object, plus the support objects [R count];
  - libc++ about 110 heavy sources; libc++abi about 20; libunwind about 10; compiler-rt builtins about 300 small files; crt; Scudo about 20 [I, K];
  - hdrgen: about 85 headers through Python, mostly serial [R header count, I time].
  - Estimate: **about 1,200-2,900 M4 CPU-seconds** [I].
- **NUC throughput.** The i7-1165G7 has 4 cores and 8 threads. Per-thread compile speed is about 1/2.0-1/2.6 of an M4 P-core (single-core benchmarks; [K]). SMT gives about +20-30% on compile loads [K]. So the whole machine is about **1.7-2.8 M4 P-core equivalents**; the M4 run kept 3.9 cores busy (2,209/562).
- **Memory.** 61 GiB is ample: two link jobs of 3-6 GB each [I].
- **Disk.** `build.sh` counts about 30 GB per tree (`tc/recipe/build.sh:19`) [R]. A static, non-dylib tree is somewhat larger [I].

### 4.2 Estimates, in build-host hours of the whole NUC (all 8 threads)

| Step | x86-64 (native) | AArch64 (cross) | Basis |
|---|---|---|---|
| (a) llvm-libc + compiler-rt builtins, crt, Scudo + libc++, libc++abi, libunwind | 0.15-0.5 h | 0.15-0.5 h (same compile work; no run) | 1,200-2,900 M4-s ÷ (1.7-2.8) |
| (b) clang + lld + binutils, static-pie, Release, X86+AArch64 targets, no tests | 0.25-0.45 h, plus configure and install, so **0.3-0.6 h** | the same, **0.3-0.6 h** (table generators from the native build) | 2,300-2,600 M4-s ÷ (1.7-2.8) |
| Both architectures, one clean pass | | | **about 0.9-2.2 h** (a)+(b)+(a)+(b) |
| With one repair pass | | | **about 2-5 h**. A libc header change rebuilds every LLVM translation unit, because all of them include libc headers, so a repair pass is a near-full pass. |

### 4.3 Uncertainty and idle priority

- **About ±50% on (b)** [I]. It is anchored to one measured build of nearly the same target set, scaled by an estimated core ratio. The ratio is the largest error: NUC thermal limits and DDR bandwidth under compile load are not measured.
- **About 2x on (a)** [I]. No llvm-libc full build has been timed on our hosts.
- **The number of passes** dominates real cost. This document's gap list (2.11) exists to make the first pass one batch ("no build-hunt-peck"). Unknown gaps remain likely in G14 (libc++ threads on llvm-libc) and in any libc call clang or lld makes outside `lib/Support/Unix`, which I did not read [U].
- **Idle priority.** The two CI slots "pin all eight CPUs", so MIR work runs only in their idle time. Wall-clock = machine-hours ÷ the idle fraction, and that fraction is [U]. At 50% idle, one clean pass for both architectures is about 2-4.5 h of wall time. At 20% it is about 4.5-11 h. Overnight lulls shorten it.
  - Run it as `nice -n 19` or `chrt --idle 0`, or with podman `--cpu-shares 2`, so the runners are never slowed [I].
  - A long link at idle priority can stall behind runner jobs; `LLVM_PARALLEL_LINK_JOBS=2` keeps memory bounded [I].

---

## 5. A smaller first step that already removes glibc: static-pie on musl

### 5.1 What exists (integrator's observation, given in the brief; not seen here)

- Runtimes `~/fb/volume/runtimes/llvm-23.1.7-linux-{x86_64,aarch64}-musl`: `libc++.a`, `libc++abi.a`, `libunwind.a`. The manifest says musl, `position_independent` true, `hermetic` true, built by `toolchain-volume.sh` with `runtime_recipe.linux_options("musl")`.
- Sysroots `~/fb/volume/sysroots/{x86_64,aarch64}-linux-musl`.

The local copy of that script (`~/Developer/work/linux-build/slim/toolchain-volume.sh:280-330`) [R] also builds compiler-rt **builtins and crt objects** for `{x86_64,aarch64}-unknown-linux-musl` into `clang-resource/lib/<triple>/`. It writes `<arch>-unknown-linux-musl.cfg` with `--sysroot`, `-resource-dir`, `--rtlib=compiler-rt` and `--unwindlib=none` (`:222-224`). The musl sysroots come from **`alpine:latest`**, unpinned (`:96-98`). Whether the NUC's volume matches this local copy is [U] (likely [I]).

`linux_options` builds static, PIC archives with `LIBCXX_HAS_MUSL_LIBC=ON` (`~/Developer/work/stxlib-first/template_harness/harness/runtime_recipe.py:77-85`, an older checkout) [R].

### 5.2 What a static-pie clang+lld on musl needs [I]

- **Only step (b).** The same seed cache as 3.3, with:
  - `CMAKE_SYSROOT` set to the musl sysroot; triple `<arch>-unknown-linux-musl` for compiling, `LLVM_HOST_TRIPLE` likewise;
  - `-stdlib=libc++` from the musl runtime directory (`-isystem .../include/c++/v1`, `-L .../lib`);
  - `--rtlib=compiler-rt` with the musl `clang-resource`, and **`--unwindlib=libunwind`**, not the cfg's `none`;
  - `-static-pie`.
- **The start file.** musl supplies `rcrt1.o` for static-pie, and has done so since 1.1.20 [K]. Check that it is in the sysroot.
- **libc gaps: none known.** musl has `pwd.h`, `sys/vfs.h`/`statfs`, `futimens`, `umask`, `usleep`, `posix_spawn`, `pthread_setschedparam`, `realpath` and `localtime_r` on both architectures [K]. LLVM on musl is a long-standing configuration: Alpine and other musl distributions ship clang [K].
- **Same configure items as llvm-libc:**
  - `LLVM_ENABLE_PLUGINS=OFF` and `CLANG_PLUGIN_SUPPORT=OFF`. musl's static `dlopen` fails at run time [K].
  - `LLVM_ENABLE_BACKTRACES` gives no frames on musl. musl has no `execinfo` [K], and `_Unwind_Backtrace` is gated on `__GLIBC__` [R].
  - The `strerror_r` issue does not arise: musl's is the XSI form [K].
- **Two run-time risks:**
  - **The default thread stack is 128 KiB on musl** [K], and `DefaultStackSize` is unset for Linux [R]. musl honours a `PT_GNU_STACK` size for new threads, so `-Wl,-z,stack-size=8388608` is the known remedy [K; verify against the sysroot's musl version]. Or use the same one-line LLVM patch as G7.
  - **musl's malloc is slow under LLVM's allocation pattern** [K]. This affects speed, not correctness. Scudo or `stx_minmallocpp` linked in would cure it; that is a separate decision.
- **Reproducibility.** Pin the Alpine sysroot by package versions or a tarball SHA-256. `alpine:latest` is not a seed input [I]. Record it in `toolchain.json` as for llvm-libc.
- **Cost.** About **0.3-0.6 NUC machine-hours per architecture**, so **0.6-1.2 h for both** in one clean pass, or about 0.6-1.6 h including the risk of a configure repair. Fewer repair passes are expected than for llvm-libc. The proof is the same as in 3.4, except that the empty-container test proves "no glibc", not "LLVM's libc".

### 5.3 Whether the ruling admits musl (not decided here)

The wording as given: **"seed: the seed should always depend on clang/libc. not glibc."**

- **Reading A: "clang/libc" names LLVM's libc.** It reads like a path in the LLVM project, the `libc/` beside `clang/` (llvm-libc). The seed must depend on that library, and "not glibc" names what it replaces.
  - Musl is then **not** an admissible seed. It could at most be an internal stepping stone that is never published.
  - The full route in sections 2-4 is required.
  - The surrounding record points the same way: the own-libc base ruling ("Linux base: llvm-libc full build", `STUDY.md:814`), and the study's view of a musl base as "matching their flaws" (`STUDY.md:46-51`) with musl to be dropped (`STUDY.md:334-345`) [R].
  - Those rulings concern the product libc, not the seed. They inform this reading; they do not settle it [I].
- **Reading B: "clang/libc" means the seed depends on clang and a C library, and only glibc is ruled out.** "Not glibc" is then the only exclusion.
  - The static-pie musl seed (5.2) satisfies the ruling outright. It could be published first, cheaply, with llvm-libc following as an improvement.
  - Under this reading the musl seed is not merely a step, so "always" would hold for it.

What each implies for the plan:

| | Reading A | Reading B |
|---|---|---|
| First published seed | the llvm-libc seed | the musl seed (5.2) |
| Gap patches before publishing | all of 2.11 | none |
| Cost before the first publish | about 1-2.6 machine-h plus repairs | about 0.6-1.6 machine-h |
| Can musl be published as the seed? | no; at most built unpublished to de-risk step (b)'s cache and link flags (it shares all of 3.3 except the sysroot) | yes; llvm-libc comes later as the house libc |

Only the owner can say which reading is meant [U].

---

## Route and cost

| Step | What it removes | Prerequisite | NUC machine-hours (all 8 threads; wall = this ÷ idle fraction) | Risk |
|---|---|---|---|---|
| 0. Renumber the libc series after gf2's 0013; write G2-G10 (or the shims) and 0024b; choose the malloc (G13) and the digest scheme (3.2) | nothing yet | this document; coordinator decisions on G13 and 3.2 | 0 (agent minutes) | low |
| 1m. *(Reading B only, or unpublished under A)* static-pie clang+lld+binutils on musl, both architectures | glibc, libstdc++ and libgcc_s from the seed; the launchers and `LD_LIBRARY_PATH`; the host glibc ≥ 2.38 floor | the existing musl runtimes and sysroots (pin Alpine); seed cache 3.3 with the musl sysroot; `-z stack-size` | 0.6-1.6 | low to medium (thread stack, malloc speed) |
| 1a. llvm-libc + builtins, crt, Scudo + libc++, libc++abi, libunwind for `{x86_64,aarch64}-unknown-linux-llvm`, built by the glibc gf2 | prepares both | step 0; pinned UAPI headers; PyYAML | 0.3-1.0 (both architectures) | medium: 0010 never compiled; G14 is outside upstream's validated set |
| 1a'. Sysroot finishing and a smoke test (threads, TLS, throw) on x86_64 | catches G1, G7, G10 and G14 before the long build | 1a | about 0.05 | — |
| 1b. clang+lld+binutils static-pie on llvm-libc, both architectures (multicall recommended) | glibc and every host library; the seed runs from an empty container | 1a; G2-G9 closed; configure items G8, G11, G12 | 0.6-1.2 | medium: unknown libc calls in clang or lld; the 350 MB gate without multicall |
| 1c. Proof: ELF rule, empty-container run, byte comparison against the glibc seed on the MIR corpus; aarch64 run on arm64 Linux | — | 1b; an arm64 Linux host (GitHub arm runner or qemu-user [U]) | about 0.1 | medium (2.10 math folding) |
| Repair pass (expected once) | — | findings from 1a' to 1c | +0.9-2.2 | — |
| **Total, llvm-libc route** | | | **about 2-5** | |
| **Total, musl first step** | | | **about 0.6-1.6** | |

## Sources (web; all read 2026-12-24)

- LLVM 23.1.7 sources:
  - `llvm/cmake/config-ix.cmake`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/cmake/config-ix.cmake
  - `llvm/CMakeLists.txt`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/CMakeLists.txt
  - `lib/Support/Unix/Path.inc`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/lib/Support/Unix/Path.inc
  - `lib/Support/Unix/Program.inc`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/lib/Support/Unix/Program.inc
  - `lib/Support/Unix/Signals.inc`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/lib/Support/Unix/Signals.inc
  - `lib/Support/Unix/Process.inc`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/lib/Support/Unix/Process.inc
  - `lib/Support/Unix/Threading.inc`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/lib/Support/Unix/Threading.inc
  - `lib/Support/Unix/Unix.h`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/lib/Support/Unix/Unix.h
  - `lib/Support/Threading.cpp`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/lib/Support/Threading.cpp
  - `lib/Support/Errno.cpp`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/lib/Support/Errno.cpp
  - `tools/llvm-driver/CMakeLists.txt`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/llvm/tools/llvm-driver/CMakeLists.txt
  - `clang/lib/Driver/ToolChains/Gnu.cpp`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/clang/lib/Driver/ToolChains/Gnu.cpp
  - `libcxx/CMakeLists.txt`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/libcxx/CMakeLists.txt
  - `libcxx/include/__locale_dir/locale_base_api.h`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/libcxx/include/__locale_dir/locale_base_api.h
  - `libcxx/include/__locale_dir/support/llvm_libc.h`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/libcxx/include/__locale_dir/support/llvm_libc.h
  - `libcxx/cmake/caches/Generic-llvm-libc.cmake`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/libcxx/cmake/caches/Generic-llvm-libc.cmake
  - `runtimes/cmake/Modules/HandleLibC.cmake`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/runtimes/cmake/Modules/HandleLibC.cmake
  - `libc/docs/full_host_build.md`: https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/libc/docs/full_host_build.md
- [libc full host build documentation](https://libc.llvm.org/full_host_build.html). It builds only libc and compiler-rt, uses `--unwindlib=none -static`, and says llvm-libc "is missing many critical functions needed to build non-trivial applications."
- [libc++ PR #193822, generic-llvm-libc CI](https://lists.llvm.org/pipermail/libcxx-commits/2026-April/122482.html): libunwind excluded for lack of `dl_iterate_phdr`.
- [libc++ PR #174967, the RUNTIMES_USE_LIBC=llvm-libc flag](https://lists.llvm.org/pipermail/libcxx-commits/2026-January/118275.html).
- [Discourse: "Building LIBCXX with LLVM's LIBC"](https://discourse.llvm.org/t/building-libcxx-with-llvms-libc/90657) (2026-04-24): the test results, the fixed hangs, and the open TLS teardown race.
