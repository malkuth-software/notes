# Audit C: platform variance in what GUI.Forms and its programs call

Audit 3 of 3 for the 2026-11-15 mission constraint
(`notes/decisions/2026-11-15-mission-constraint.md`). Seat sc1, 2026-11-15.
Read only: nothing was built or run. Every source was read online, and the
macOS SDK headers on this laptop were read in place. Nothing was downloaded.

**Scope.** For each family of standard-library calls, this audit records:
- whether the behaviour differs between the hosts STXlib targets;
- when the difference matters to GUI.Forms or a program built on it;
- whether STXlib already governs it.

It closes with a ranked list of what STXlib should govern next, sized for
the 1.0 roadmap.

**Baseline.** This audit extends two documents and repeats neither:
- `notes/planning/DECISION_SURVEY.md` Part B (D9-D14 and "Further behaviour
  areas");
- the reduced divergence audit
  (`projects/desks/coordinator/STDLIB_DIVERGENCE_AUDIT.md`, findings 1-18
  plus 19-20).

Where a row here touches one of those, it cites it ("survey D11", "finding
10") and adds only what is new.

**Call list.** sb1's audit B (`sb1/dev/notes/audits/B-std-capabilities.md`)
does not exist yet; its directory is empty. The call list therefore starts
from the families in the order and is weighted by what GUI.Forms actually
calls. The weights are `git grep` counts over `src/`, `include/`, `tests/`,
`tools/` and `demo/` in the GUI.Forms integration clone at 401001da7. Each
weight shows how much code would move if STXlib governed that call.

## 0. Pins and how facts are cited

| Source | Pin | Read at |
|---|---|---|
| glibc | tag `glibc-2.39` (Ubuntu 24.04's, the CI host) | github.com/bminor/glibc (sourceware mirror) |
| musl | tag `v1.2.5` | github.com/kraj/musl (git.musl-libc.org returned 502 during the audit) |
| libc++ / libc++abi | tag `llvmorg-22.1.8` | github.com/llvm/llvm-project |
| FreeBSD 15.2 | `fb9033d2876dc3ca2a2c56b68d3ce698da1a6269` | github.com/freebsd/freebsd-src |
| Apple Libc | tag `Libc-1752.120.2` | github.com/apple-oss-distributions/Libc |
| Apple libpthread | tag `libpthread-539.100.4` | github.com/apple-oss-distributions/libpthread |
| Apple libmalloc | tag `libmalloc-812.100.31` | github.com/apple-oss-distributions/libmalloc |
| macOS SDK headers | MacOSX27.0.sdk (Command Line Tools on this laptop) | read in place |
| MinGW-w64 headers | tag `v14.0.0` | github.com/mingw-w64/mingw-w64 |
| UCRT | Microsoft Learn pages, cited with their docs git commit | learn.microsoft.com |

Citation forms:
- `file:line` is at the pin of its row.
- **Unconfirmed** marks a fact that was not read at a pin in this audit.
- Microsoft facts cite the page and the docs commit it was read at. The UCRT
  sources themselves are not public.

## 1. A correction to the premise: "libc++ everywhere" is per host

The order treats libc++ 22 as the shared C++ layer. In practice the C++
library differs by host and by consumer.

**STXlib CI** (`.github/workflows/ci.yml`):
- linux-glibc: libc++ from apt.llvm.org's `llvm-toolchain-noble-22`, with a
  warning when it is not 22.1.8 (ci.yml:59-74).
- linux-musl: Alpine's clang22 and libc++, 22.1.3-r0 (ci.yml:123-127).
- Windows: MSYS2 CLANG64 with "its current LLVM", with a warning when it is
  not 22.1.8 (ci.yml:183-199).
- macOS: the pinned 22.1.8.

**FreeBSD 15.2's base libc++** is 21.1.8: `_LIBCPP_VERSION 210108` at
contrib/llvm-project/libcxx/include/__config:31, and
`LLVM_REVISION "llvmorg-21.1.8-…"` at lib/clang/include/VCSVersion.inc:1.
A program built on the appliance with the base toolchain therefore gets
libc++ 21, not 22.

**GUI.Forms' Linux builds use the distribution libstdc++**, not libc++.
The divergence audit says so under "Toolchains", and its findings 1-8 come
from that. GUI.Forms' `cmake/llvm22.cmake:8-25` selects the pinned libc++ on
Darwin hosts only.

What follows from this:
- Every "libc++" row below holds for macOS and Windows, and for Linux only
  in STXlib's own builds.
- For GUI.Forms on Linux, read "libstdc++ (not audited here)" in those rows.
- STXlib's public headers carry no `std::` types (house style), so this
  matters only for code that calls `std::` directly. That is GUI.Forms, and
  programs built on it.

## 2. Number and text conversion

GUI.Forms calls:

| Call | Count | Where |
|---|---|---|
| `std::to_string` | 1158 (434 in src/include) | everywhere |
| string streams | 140 | 52 files |
| `setprecision`/`fixed` | 29 | |
| `snprintf` | 79 | 25 of them with `%f`/`%g`/`%e` |
| `strtod`/`strtol`/`atof` | 33 | |
| `std::to_chars`/`std::from_chars` | 48 each | |
| `std::sto*` | 8 | |

The streams are imbued with `std::locale::classic()` in at least 12 places.
GUI.Forms' Linux host sets only LC_CTYPE, with `std::setlocale(LC_CTYPE, "")`
at src/host/linux/application/linux_host.cpp:865.

| Behaviour | glibc | musl | UCRT (MinGW) | macOS | FreeBSD | libc++ | Matters for | STXlib governs |
|---|---|---|---|---|---|---|---|---|
| `std::to_string(double)` | **C-1** | | | | | uses the host's `snprintf("%f")` | text, determinism | yes (numeric_text `to_text`) |
| decimal point in `printf`/`strtod` | follows LC_NUMERIC **C-2** | always `.` **C-3** | follows LC_NUMERIC **C-4** | follows locale (unconfirmed at tag) | follows locale **C-5** | | text, parsing once a program calls `setlocale(LC_ALL, "")` | yes (locale-free numeric_text, D9 a) |
| `ostream << double`, `istream >> double` | | | | | | the host's `snprintf`/`strtod` in the C locale, then the stream's numpunct **C-6** | NaN spelling, digits and allocation follow the host | partly: numeric_text replaces it, but streams are not governed |
| NaN text from `printf` | `nan`/`-nan` (survey D9) | `nan`/`NAN` with sign **C-7** | `nan`, `nan(snan)`, `nan(ind)` **C-8** | unconfirmed | unconfirmed | | text identity across hosts | yes (numeric_text) |
| which `printf` runs on MinGW | n/a | n/a | the UCRT's, or MinGW's own when `_GNU_SOURCE`, `_POSIX_C_SOURCE` or `_XOPEN_SOURCE` is defined **C-9** | n/a | n/a | | the same source formats differently per translation unit | no |
| `to_chars(long double)` | 80-bit on x86-64, quad on arm64 (survey D9) | as glibc | 64-bit | 64-bit | quad on arm64 (unconfirmed) | cast to `double` first **C-10** | round trip of `long double` is lost where it is wider than `double` | yes (no `long double` in the vocabulary, D9 a) |
| `std::stoi`/`stod` | | | | | | throw `invalid_argument`/`out_of_range` | exceptions | yes (numeric_text `parse_*` return Parsed) |

Cited facts:
- **C-1** libc++ src/string.cpp:360-362: `to_string(float/double)` is
  `as_string(snprintf, …, "%f", val)`, and `long double` uses `"%Lf"`.
  `to_wstring` uses `swprintf` the same way (:365-367). So
  `std::to_string(0.1)` is `"0.100000"`, and its decimal point is the host
  C library's under LC_NUMERIC.
- **C-2** glibc-2.39 stdlib/strtod_l.c:591-595: the decimal point is
  `_NL_CURRENT (LC_NUMERIC, DECIMAL_POINT)`. stdio-common/printf_fp.c:1107
  and :1112 take it with `_nl_lookup (loc, LC_NUMERIC, DECIMAL_POINT)`.
- **C-3** musl v1.2.5:
  - src/internal/floatscan.c:87 and :332 test the literal `'.'`;
  - src/stdio/vfprintf.c:247 writes the literal `'.'`;
  - musl's decimal point does not follow any locale.
- **C-4** Microsoft Learn, setlocale (docs commit 93cba03): LC_NUMERIC sets
  the "Decimal-point character for the formatted output routines (such as
  `printf`), for the data-conversion routines".
- **C-5** FreeBSD:
  - contrib/gdtoa/strtod.c:111 and :118 read
    `localeconv_l(loc)->decimal_point`;
  - lib/libc/stdio/vfprintf.c:467-469 does the same.
  - Apple Libc derives from FreeBSD's gdtoa and vfprintf (unconfirmed at
    tag; the expected path was not found).
- **C-6** libc++ include/__locale_dir/num.h:
  - `num_get` parses floating values with
    `__locale::__strtof/__strtod/__strtold(…, _LIBCPP_GET_C_LOCALE)`
    (:210-220);
  - `num_put` formats with `__locale::__snprintf(…, _LIBCPP_GET_C_LOCALE, …)`
    and falls back to `__locale::__asprintf` (:949-957) when the buffer is
    too small;
  - so the digits, the NaN and infinity spellings, and the allocation (host
    `malloc` inside `asprintf`) come from the host C library.
- **C-7** musl v1.2.5 src/stdio/vfprintf.c:201-202: `"inf"`/`"INF"`, and
  `"nan"`/`"NAN"` for `y!=y`, with the sign prefix applied as for numbers.
- **C-8** Microsoft Learn, "Format specification syntax" (docs commit
  feeb487): infinity `inf`, quiet NaN `nan`, signaling NaN `nan(snan)`,
  indefinite NaN `nan(ind)`, "may be prefixed by a sign". `%a` defaults to 13
  hex digits of precision.
- **C-9** MinGW-w64 v14.0.0 mingw-w64-headers/crt/_mingw.h.in:442-454:
  - `__USE_MINGW_ANSI_STDIO` becomes 1 when `_POSIX`, `_POSIX_SOURCE`,
    `_POSIX_C_SOURCE`, `_ISOC99_SOURCE`, `_XOPEN_SOURCE` or `_GNU_SOURCE` is
    defined;
  - for C++ alone it becomes 1 only when `__MSVCRT_VERSION__ < 0xE00`, and
    `_UCRT` sets 0xE00 (:233-234);
  - so on CLANG64 the UCRT's `printf` runs unless such a macro is defined,
    in which case MinGW's own implementation runs;
  - STXlib defines `_GNU_SOURCE` in Linux-only files, so it is not affected
    today.
- **C-10** libc++ src/charconv.cpp:48-51: `to_chars(…, long double)` passes
  `static_cast<double>(__value)`. The same holds for the format and
  precision overloads (:61, :76).

## 3. Formatting and console output

GUI.Forms calls:

| Call | Count |
|---|---|
| `std::printf`/`std::fprintf` | 380 (mostly tests and tools) |
| `std::cout`/`std::cerr`/`printf(` | 1911 |
| `std::format`/`std::print` | none |
| `_setmode`/`SetConsoleOutputCP` | none |

| Behaviour | POSIX hosts | Windows | libc++ | Matters for | STXlib governs |
|---|---|---|---|---|---|
| `std::print` to a terminal | writes bytes | converts to UTF-16 and calls `WriteConsoleW` when the stream is a console **C-11** | as shown | text: UTF-8 shows correctly only through `print`, not through `printf`/`cout` | yes (console `write_console`, which converts to UTF-16 on Windows) |
| UTF-8 through `printf`/`cout` to a console | shown as UTF-8 | interpreted in the console's code page; the CRT's narrow text is ACP unless `setlocale(…, ".UTF8")` (Windows 10 1803+) **C-12** | | garbled non-ASCII output on Windows | yes (console) |
| newline translation on stdout/stderr and files | none | text mode by default: `\n` → CRLF on output, CRLF → `\n` and CTRL+Z = EOF on input **C-13** | `fstream` opened without `binary` inherits it | byte identity of files written with `ofstream` (122 fstream uses) | yes (files, binary only, survey D13) |
| `std::format` floating point | | | `to_chars`-based, host-independent **C-14** | | not needed: host-independent, but throws `format_error` at run time |

Cited facts:
- **C-11** libc++ src/print.cpp:
  - `__is_windows_terminal` calls `GetConsoleMode` on
    `_get_osfhandle(fileno(stream))` (:39-50);
  - `__write_to_windows_console` calls `WriteConsoleW` (:55-57).
- **C-12** Microsoft Learn, setlocale (93cba03):
  - "At program startup, the equivalent of `setlocale( LC_ALL, "C" )`";
  - UTF-8 code page "Starting in Windows 10 version 1803";
  - `__argv`, `_acmdln` and `_pgmptr` "must use the default Windows ANSI
    code page (ACP)".
- **C-13** Microsoft Learn, fopen (docs commit 1079298):
  - the `t`/`b` table and "CTRL+Z is interpreted as an end-of-file
    character on input";
  - "If t or b isn't given … the default translation mode is defined by the
    global variable `_fmode`".
- **C-14** libc++ include/__format/formatter_floating_point.h:61-75 calls
  `std::to_chars` for every floating presentation.

## 4. Locale and character classification

GUI.Forms calls:

| Call | Count | Where |
|---|---|---|
| `std::locale` | 12 | all `imbue(std::locale::classic())` |
| ctype calls | 13 | |
| `towupper`/`iswalpha` | none | |
| `newlocale(LC_ALL_MASK, "", 0)` | | Linux date patterns, src/host/linux/locale/posix_locale.cpp:83 |

| Behaviour | glibc | musl | UCRT | macOS | FreeBSD | libc++ | Matters for | STXlib governs |
|---|---|---|---|---|---|---|---|---|
| `isalpha(c)` and friends | table indexed by `c`, locale-dependent **C-15** | ASCII arithmetic, locale-free **C-16** | A-Z, a-z in "C"; undefined outside EOF and 0..0xFF, with an assertion in the debug CRT **C-17** | rune table (unconfirmed at tag) | rune-table lookup `_CurrentRuneLocale->__runetype[c]` **C-18** | | a negative `char` (UTF-8 lead byte) is UB in glibc's table and asserts in debug UCRT; results above 127 differ by host and locale | no (no ctype in STXlib) |
| `setlocale(LC_ALL, "")` with no LANG/LC_* set | "C" | "C.UTF-8" **C-19** | the user-default name with the ANSI code page **C-12** | unconfirmed | unconfirmed | | which multibyte and case rules apply | no |
| a named locale that is not installed | `newlocale` fails | succeeds with a stub that has no data **C-20** | depends on Windows NLS | | | `std::locale("name")` throws `runtime_error` on failure **C-21** | exceptions; a "de_DE" UI behaves differently per host | no |
| `mbrtowc` on a byte ≥ 0x80 in the "C" locale | unconfirmed | maps the byte to U+DF80+byte (lossless) **C-22** | unconfirmed | unconfirmed | unconfirmed | | text decoding of foreign bytes | yes for paths and arguments (WTF-8 and escapes, D13 a) |
| `strcoll` | locale collation (unconfirmed line) | `strcmp` in every locale **C-23** | `CompareString`-based (unconfirmed) | unconfirmed | localedef collation (unconfirmed) | | sorting of names in UI lists | no |
| `towupper`/`towlower` | locale data | musl's own Unicode tables **C-24** | unconfirmed | unconfirmed | rune tables | | case-insensitive search and compare | no |

Cited facts:
- **C-15** glibc-2.39 ctype/ctype.h:79-89:
  `__isctype(c, type) ((*__ctype_b_loc ())[(int) (c)] & …)`, a table
  indexed by `c`.
- **C-16** musl v1.2.5 src/ctype/isalpha.c:6:
  `return ((unsigned)c|32)-'a' < 26;`.
- **C-17** Microsoft Learn, isalpha (docs commit fe1e403): "undefined if c
  isn't EOF or in the range 0 through 0xFF … When a debug CRT library is
  used … the functions raise an assertion."
- **C-18** FreeBSD include/_ctype.h:97-117: `__maskrune` and `__sbistype`
  read `_CurrentRuneLocale->__runetype[_c]`.
- **C-19** musl v1.2.5 src/locale/locale_map.c:44-47: LC_ALL, then the
  category variable, then LANG, else `"C.UTF-8"`. Line :52 maps malformed
  names to "C.UTF-8".
- **C-20** musl v1.2.5 src/locale/locale_map.c:99-102: when no locale file
  is found, a new map is still allocated under the requested name.
  `MUSL_LOCPATH` is read at :66.
- **C-21** libc++ src/locale.cpp:
  - `__throw_runtime_error` at :508 and :516 for a null name;
  - named-locale construction failures at :576, :586, :620, :630, :938,
    :948.
- **C-22** musl v1.2.5:
  - src/multibyte/internal.h:20 `#define CODEUNIT(c) (0xdfff & (signed char)(c))`;
  - src/multibyte/mbrtowc.c:25 uses it when `MB_CUR_MAX==1`;
  - src/internal/locale_impl.h:45 `MB_CUR_MAX (CURRENT_UTF8 ? 4 : 1)`.
- **C-23** musl v1.2.5 src/locale/strcoll.c:7 `return strcmp(l, r);`.
- **C-24** musl v1.2.5 src/ctype/towctrans.c:3-8 and :68: its own rule
  tables, not locale files.

## 5. Time, clocks and time zones

GUI.Forms calls:

| Call | Count |
|---|---|
| `std::chrono::steady_clock` | 337 |
| `system_clock` | 1 |
| `sleep_for`/`sleep_until` | 73 |
| `condition_variable` | 17 |
| `localtime`/`gmtime`/`strftime`/`mktime` | 31 (Linux locale patterns and tests) |
| `std::chrono` time zones | none |

| Behaviour | Linux | macOS | Windows | FreeBSD | libc++ | Matters for | STXlib governs |
|---|---|---|---|---|---|---|---|
| `steady_clock` across system sleep | `CLOCK_MONOTONIC`: stops (survey D12) | `CLOCK_MONOTONIC_RAW` = `mach_continuous_time`: **keeps counting** **C-25** | `QueryPerformanceCounter`: **keeps counting** **C-26** | `CLOCK_MONOTONIC` = uptime: stops (A1 platform-rest reading) | per host as shown **C-25** | animations, timeouts and frame pacing after a laptop wakes: on macOS and Windows a 2-hour sleep is a 2-hour step in `steady_clock`, on Linux and FreeBSD it is none | yes: `IntervalTime` stops on every host and `ElapsedTime` continues (D12 a), but GUI.Forms uses `steady_clock` |
| `system_clock` resolution | | | | | `microseconds` on every host **C-27** | timestamps finer than 1 µs are lost | yes (`WallTime`) |
| `condition_variable::wait_for` | `steady_clock` deadline via `pthread_cond_clockwait` (glibc ≥ 2.30 only) | **system_clock** deadline, `pthread_cond_timedwait` | **system_clock** deadline converted to milliseconds | **system_clock** deadline, although FreeBSD has `pthread_cond_clockwait` **C-29** | **C-28** | a wall-clock change (NTP step, user edit) stretches or cuts waits everywhere but glibc, including musl | yes: STXlib `ConditionVariable` uses a monotonic or relative wait on IntervalTime |
| `sleep_for` granularity | `nanosleep` | `nanosleep` | `Sleep(ceil ms)`; the system tick (~15.6 ms by default) bounds it **C-30** | `nanosleep` | as shown | a 1 ms sleep can take ~16 ms on Windows (frame pacing, polling loops) | partly: STXlib `sleep_for` is also `Sleep(ms)` (threads_windows.cpp:152) |
| `std::chrono` tzdb | `/usr/share/zoneinfo/tzdata.zi` | `#error` (not built) | `current_zone` throws "unknown time zone" | `#error` | **C-31** | a program using `zoned_time`/`current_zone` builds on Linux only | yes (local_time with compiled IANA data, D12 a); GUI.Forms does not use std tzdb |
| `current_zone` on Linux | `TZ`, then the `/etc/localtime` link, then `/etc/timezone`; throws otherwise | | | | **C-31** | exceptions | yes (`host_zone`) |
| default zone source in C | `TZ`, else `TZDEFAULT` (`/etc/localtime`) **C-32** | unconfirmed | Windows registry (unconfirmed) | `TZ`, else `TZDEFAULT` **C-33** | | `localtime_r` output differs with host data (survey D12) | yes |
| `localtime_r` on MinGW | n/a | n/a | an inline wrapper, defined only when `_POSIX_THREAD_SAFE_FUNCTIONS` is (implied by `_POSIX_C_SOURCE`) **C-34** | n/a | | portable code calling `localtime_r` fails to compile on Windows without the macro | yes (local_time) |

Cited facts:
- **C-25** libc++ src/chrono.cpp:
  - Apple branch at :173-184 calls `clock_gettime(CLOCK_MONOTONIC_RAW)`;
  - Windows `QueryPerformanceCounter` at :187-204;
  - generic `clock_gettime(CLOCK_MONOTONIC)` at :241-245.
  - Apple Libc-1752.120.2 gen/clock_gettime.c:115-116 maps
    `CLOCK_MONOTONIC_RAW` to `mach_continuous_time()`, and
    `CLOCK_UPTIME_RAW` to `mach_absolute_time()` (:121-122).
- **C-26** Microsoft Learn, "Acquiring high-resolution time stamps" (docs
  commit 99ef036): QPC "returns the total number of ticks that have
  occurred since the Windows operating system was started, including the
  time when the machine was in a sleep state such as standby, hibernate, or
  connected standby."
- **C-27** libc++ include/__chrono/system_clock.h:28
  `typedef microseconds duration;`.
- **C-28** libc++:
  - include/__condition_variable/condition_variable.h:147-165 converts the
    wait to a `system_clock` deadline unless `_LIBCPP_HAS_COND_CLOCKWAIT`;
  - include/__config:650-656 sets that macro to 1 only for Android API ≥ 30
    or `_LIBCPP_GLIBC_PREREQ(2, 30)`;
  - src/condition_variable.cpp:41-60 then calls
    `__libcpp_condvar_timedwait`, which is `pthread_cond_timedwait`
    (include/__thread/support/pthread.h:126-127);
  - Windows: src/support/win32/thread_win32.cpp:104-107 computes
    `abstime - system_clock::now()` in milliseconds for
    `SleepConditionVariableSRW`.
- **C-29** FreeBSD include/pthread.h:203 declares `pthread_cond_clockwait`.
  musl v1.2.5 include/pthread.h has none (a grep found no match).
- **C-30** libc++ src/support/win32/thread_win32.cpp:190-194 rounds with
  `ceil<milliseconds>` and calls `Sleep`. Microsoft Learn, Sleep (docs
  commit 0bbc807): "If dwMilliseconds is greater than one tick but less
  than two, the wait can be anywhere between one and two ticks", with
  `timeBeginPeriod` to raise the resolution. The RTC rate of 64 Hz
  (15.625 ms) is from the QPC page (C-26).
- **C-31** libc++ src/experimental/tzdb.cpp:
  - :56-61 `__libcpp_tzdb_directory()` returns `/usr/share/zoneinfo/` under
    `__linux__` and `#error "unknown path to the IANA Time Zone Database"`
    otherwise;
  - :692 opens `tzdata.zi`;
  - :709-713 Windows `current_zone` throws "unknown time zone";
  - :715-793 is the POSIX order: TZ, `/etc/localtime` symlink,
    `/etc/timezone`, then `__throw_runtime_error`.
- **C-32** glibc-2.39 time/tzset.c:377 `getenv ("TZ")`, :395
  `tz = TZDEFAULT`. timezone/tzfile.h:25 sets `TZDIR "/usr/share/zoneinfo"`.
  musl v1.2.5 src/time/__tz.c:132-136 reads `TZ`, else `/etc/localtime`,
  and searches `/usr/share/zoneinfo/`, `/share/zoneinfo/` and
  `/etc/zoneinfo/`.
- **C-33** FreeBSD contrib/tzcode/localtime.c:948 `name = TZDEFAULT`.
- **C-34** MinGW-w64 v14.0.0 crt/time.h:300-305.

## 6. Filesystem and paths

GUI.Forms calls:

| Call | Count | Notes |
|---|---|---|
| `std::filesystem` | 457 (31 files in src/include) | 58 of them the heavier operations |
| `.string()`/`u8string`/`u8path` | 83 | |
| fstreams | 122 | |
| `fopen` | 8 | |

| Behaviour | POSIX hosts | Windows | libc++ | Matters for | STXlib governs |
|---|---|---|---|---|---|
| `path::string()` and narrow construction | bytes | converts through the ANSI (or OEM) code page and **throws** `filesystem_error` (illegal byte sequence) when a character has no ACP form **C-35** | as shown | a user's file named in another script makes `.string()` throw on Windows (83 sites) | yes: `Path` holds lossless WTF-8 (D13 a) |
| `fopen(narrow name)` | bytes | ACP (or OEM after `SetFileApisToOEM`); UTF-8 only in the ".UTF8" locale on 1803+ **C-36** | | non-ASCII names fail on Windows | yes (files) |
| `remove_all` | descriptor-relative (`openat`/`unlinkat`, `O_NOFOLLOW`): race-safe | `directory_iterator`-based, "vulnerable to some race conditions" (symlink swap) **C-37** | as shown | deleting a tree that another process can modify | yes (`remove_tree`; check its Windows implementation against the same race) |
| `copy_file` | `copy_file_range`, then `sendfile`, then streams (Linux); others vary **C-38** | `CopyFileW` (unconfirmed) | as shown | durability and metadata differ (survey D13 for durability) | yes (`copy_file` with CopyMode) |
| `current_path` | glibc and Apple: `getcwd(nullptr)` allocation; musl and FreeBSD: `pathconf(_PC_PATH_MAX)` buffer **C-39** | `_wgetcwd` | as shown | long working directories on musl and FreeBSD | yes (`working_directory`) |
| `PATH_MAX` | glibc and musl 4096 **C-40**; macOS and FreeBSD 1024 **C-41** | 260 / 32767 units | | fixed buffers sized from `PATH_MAX` truncate on macOS and FreeBSD | yes (maximum_path_bytes = 98,304, D13 a follow-up) |
| directory listing order | host order (unspecified) | host order | `directory_iterator` unspecified | determinism of anything listed | yes (`list_directory` sorts by bytes, files.hpp:12-13) |
| throwing overloads | | | every `std::filesystem` call without `error_code&` throws | exceptions (A3, release without exceptions) | yes (Result everywhere) |

Cited facts:
- **C-35** libc++ src/filesystem/path.cpp:423-445:
  - `__wide_to_char` uses `AreFileApisANSI() ? CP_ACP : CP_OEMCP` and
    reports `errc::illegal_byte_sequence` on `used_default`;
  - `__char_to_wide` uses `MB_ERR_INVALID_CHARS` and reports the same;
  - both build `ErrorHandler<size_t> err("…", nullptr)`, so the report
    throws (ErrorHandler's throw-on-null `ec` is in src/filesystem/error.h;
    line unconfirmed);
  - include/__filesystem/path.h:394 sets `value_type` to `wchar_t` on
    Windows, and :340-348 calls `__wide_to_char` for `string()`.
- **C-36** Microsoft Learn, fopen (1079298): "a narrow filename string is
  interpreted using the ANSI codepage (CP_ACP) … can be changed to the OEM
  codepage". setlocale (93cba03) gives the ".UTF8" exception.
- **C-37** libc++ src/filesystem/operations.cpp:815-823: "That
  implementation uses `directory_iterator`, however it is vulnerable to
  some race conditions, see https://reviews.llvm.org/D118134", and it is
  selected for `_LIBCPP_WIN32API`. The `openat` version is at :880-911,
  with `O_NOFOLLOW` at :882.
- **C-38** libc++ src/filesystem/operations.cpp:48-58 and :198-296:
  `copy_file_impl_copy_file_range`, `copy_file_impl_sendfile`, and the
  `fstream` fallback.
- **C-39** libc++ src/filesystem/operations.cpp:566-575:
  `#if defined(_LIBCPP_WIN32API) || defined(__GLIBC__) || defined(__APPLE__)`
  uses the allocating `getcwd`; otherwise `pathconf(".", _PC_PATH_MAX)`.
- **C-40** glibc: Linux `PATH_MAX` 4096 (unconfirmed line). musl v1.2.5
  include/limits.h:47 `#define PATH_MAX 4096`.
- **C-41** MacOSX27.0.sdk usr/include/sys/syslimits.h:103
  `PATH_MAX 1024`. FreeBSD sys/sys/syslimits.h:61 `PATH_MAX 1024`.

## 7. Threads, mutexes and condition variables

GUI.Forms calls:

| Call | Count |
|---|---|
| `std::thread` | 198 |
| `std::jthread` | 1 |
| `std::mutex` | 289 |
| `std::recursive_mutex` | 2 |
| `std::atomic` | 288 |
| `thread_local` | 73 (35 in src/include) |
| `hardware_concurrency` | 1 |

| Behaviour | glibc | musl | Windows | macOS | FreeBSD | libc++ | Matters for | STXlib governs |
|---|---|---|---|---|---|---|---|---|
| default stack of `std::thread` | `RLIMIT_STACK` (unlimited → `ARCH_STACK_DEFAULT_SIZE`) **C-42** | **128 KiB** **C-43** | executable header, linker default 1 MB **C-44** | **512 KiB** **C-45** | **2 MiB** on 64-bit **C-46** | `pthread_create(…, nullptr, …)`: the host default **C-47** | deep layout or recursion overflows on musl first (survey D11 gave the numbers unconfirmed; these are the citations) | yes: STXlib `Thread`, 4 MiB default (D11), but GUI.Forms uses `std::thread` |
| `PTHREAD_STACK_MIN` | 16384; **131072 on aarch64** **C-48** | 2048 **C-43** | n/a | 16384 / 8192 **C-49** | unconfirmed | | finding 20; small explicit stacks refused | yes (Thread checks the size) |
| `hardware_concurrency` | `sysconf(_SC_NPROCESSORS_ONLN)` | same | `GetActiveProcessorCount(ALL_PROCESSOR_GROUPS)` | same as glibc | same as glibc | **C-50** | pool sizing | yes, but see correction K-1 |
| `thread_local` destructors | `__cxa_thread_atexit_impl` in libc | no `__cxa_thread_atexit_impl` (unconfirmed absence): libc++abi's fallback | MinGW: unconfirmed | Apple `_tlv_atexit` (unconfirmed) | libc has `__cxa_thread_atexit_impl` **C-51** | fallback limits **C-52** | without the libc hook: no `dlclose` protection, main-thread `thread_local` destructors run late (after statics start), and ordering against `notify_all_at_thread_exit` changes | partly: house rule (survey "Startup and teardown"), no `thread_local` with a destructor in STXlib; not governed for GUI.Forms |
| `std::mutex` recursion and timed waits | see survey D11 and C-28 | | | | | | | yes |

Cited facts:
- **C-42** glibc-2.39 sysdeps/nptl/pthread_early_init.h:33-41: the soft
  `RLIMIT_STACK`, `ARCH_STACK_DEFAULT_SIZE` when it is infinite or
  unreadable, and at least `PTHREAD_STACK_MIN`.
- **C-43** musl v1.2.5:
  - src/internal/pthread_impl.h:197 `DEFAULT_STACK_SIZE 131072`, :198
    guard 8192;
  - include/limits.h:67 `PTHREAD_STACK_MIN 2048`.
- **C-44** Microsoft Learn, "Thread Stack Size" (docs commit 3aee48a): "The
  default stack reservation size used by the linker is 1 MB", rounded to
  the allocation granularity (64 KB).
- **C-45** Apple libpthread-539.100.4 src/pthread.c:85
  `DEFAULT_STACK_SIZE (size_t)(512 * 1024)`, used at :455.
- **C-46** FreeBSD lib/libthr/thread/thr_private.h:301
  `THR_STACK_DEFAULT (sizeof(void *) / 4 * 1024 * 1024)`, which is 2 MiB on
  LP64. :308 sets the initial thread to twice that.
  lib/libthr/thread/thr_init.c:88 and :118 use it.
- **C-47** libc++ include/__thread/support/pthread.h:182
  `return pthread_create(__t, nullptr, __func, __arg);`.
- **C-48** glibc-2.39:
  - sysdeps/unix/sysv/linux/bits/pthread_stack_min.h:20 sets 16384;
  - sysdeps/unix/sysv/linux/aarch64/bits/pthread_stack_min.h:22 sets
    131072.
- **C-49** MacOSX27.0.sdk usr/include/limits.h:115 and :117 (arm64 and
  other).
- **C-50** libc++ src/thread.cpp:66-87: `sysconf(_SC_NPROCESSORS_ONLN)`
  wherever that name is defined, Apple included;
  `GetActiveProcessorCount(ALL_PROCESSOR_GROUPS)` on Windows.
- **C-51** FreeBSD lib/libc/stdlib/cxa_thread_atexit_impl.c:74. glibc
  provides it (libc++abi detects it as a weak symbol,
  libcxxabi/src/cxa_thread_atexit.cpp:25-30).
- **C-52** libc++abi src/cxa_thread_atexit.cpp:34-50 lists the fallback's
  limits (dso_symbol ignored; main-thread destructors run by a static
  object's destructor; first-iteration TLS-key ordering). :109 compiles the
  fallback only `#if defined(__linux__) || defined(__Fuchsia__)`, so on
  musl it is the path taken when libc lacks the hook.

## 8. Random numbers

GUI.Forms calls:

| Call | Count |
|---|---|
| `std::mt19937` | 10 |
| `std::random_device` | none |
| `<random>` distributions | none |
| `rand()` | none |

| Behaviour | glibc | musl | UCRT | macOS | FreeBSD | libc++ | Matters for | STXlib governs |
|---|---|---|---|---|---|---|---|---|
| `std::random_device` source | `/dev/urandom` file | same | `rand_s` | `arc4random` | `arc4random` | **C-53** | on the arc4random hosts any token other than `"/dev/urandom"` **throws** `system_error`; on Linux an unreadable `/dev/urandom` (chroot, sandbox) throws at construction | yes (`entropy_seed`, `fill_entropy`) |
| `rand()` range and algorithm | `RAND_MAX` 2^31-1, TYPE_3 additive feedback **C-54** | 2^31-1, 64-bit LCG **C-55** | **0x7fff** **C-56** | 0x7fffffff **C-57** | 0x7fffffff, `random_r` TYPE_3 state **C-58** | | the same seed gives different sequences; UCRT's range is 15 bits | yes (random: ChaCha generator and owned distributions) |
| `std::mt19937` | | | | | | engine algorithm fixed by the standard | host-independent | n/a |
| `<random>` distributions | | | | | | algorithms unspecified: libc++ and libstdc++ differ | the Linux GUI.Forms build (libstdc++) would differ from macOS and Windows | yes (`uniform_*`, `shuffle`) |

Cited facts:
- **C-53** libc++:
  - include/__config:138-150 picks the source: ARC4 for Apple, FreeBSD,
    NetBSD, OpenBSD and DragonFly; WIN32 `rand_s`; `DEV_RANDOM` otherwise;
  - src/random.cpp:58-64 is the arc4random version;
  - src/random.cpp:66-70 opens the token file and calls
    `__throw_system_error`;
  - src/random.cpp:42-44 throws for a token other than `/dev/urandom` in
    the getentropy configuration. The arc4random constructor's token check
    is not quoted; per the comment at __config:138-139 the token "must be
    /dev/urandom".
- **C-54** glibc-2.39 stdlib/stdlib.h:87 `RAND_MAX 2147483647`;
  stdlib/random_r.c:120-122 TYPE_3 with degree 31.
- **C-55** musl v1.2.5 include/stdlib.h:84 `RAND_MAX (0x7fffffff)`;
  src/prng/rand.c:13-14 `seed = 6364136223846793005ULL*seed + 1; return seed>>33;`.
- **C-56** Microsoft Learn, RAND_MAX (docs commit c4c400b): "defined as the
  value 0x7fff". MinGW-w64 v14.0.0 crt/stdlib.h:106 agrees.
- **C-57** MacOSX27.0.sdk usr/include/_stdlib.h:124.
- **C-58** FreeBSD include/stdlib.h:70; lib/libc/stdlib/rand.c:76-80
  `rand()` is `random_r(rand3_state)`.

## 9. Mathematics (libm)

GUI.Forms calls:

| Call | Count |
|---|---|
| `std::isfinite` | 867 |
| `std::floor` | 395 |
| `std::clamp` | 384 |
| `std::ceil` | 189 |
| `std::round` | 90 |
| `std::lround`/`std::llround` | 57 / 45 |
| `std::sqrt` | 40 |
| `std::hypot` | 23 |
| `std::sin`/`std::cos` | 19 / 20 |
| `std::fmod` | 14 |
| `std::pow` | 9 |
| `std::cbrt`/`std::atan2` | 6 each |
| `std::exp2` | 4 |
| `std::nearbyint` | 2 |

Survey D10 and findings 10-11 cover last-bit accuracy. Two kinds of call
there show no variance on any host:
- exact operations: floor, ceil, round, trunc, fmod, sqrt, fabs, copysign
  and nextafter, which IEEE 754 or C fixes exactly;
- `std::clamp` and `std::isfinite`, which are header code. This assumes no
  `-ffast-math`, which STXlib's float discipline forbids.

| Behaviour | glibc | musl | UCRT (MinGW header) | macOS | FreeBSD | Matters for | STXlib governs |
|---|---|---|---|---|---|---|---|
| `math_errhandling` (writes `errno` on domain and range errors?) | `MATH_ERRNO \| MATH_ERREXCEPT` unless fast-math **C-59** | `MATH_ERREXCEPT` only (2) **C-60** | `MATH_ERRNO \| MATH_ERREXCEPT` (non-fast) **C-61** | a run-time call, `__math_errhandling()` **C-62** | `MATH_ERREXCEPT` **C-63** | `errno` is a hidden write on two hosts: it costs performance, blocks vectorisation (`-fmath-errno` defaults, divergence audit "removed" list), and leaks state between calls | yes for the functions in `stxlib::math` (no errno, D10); not for `exp2`, `nearbyint`, `lround` |
| `lround`/`llround`/`lrint` outside the target range, or NaN | unspecified result plus FE_INVALID (C17 7.12.9.7); x86-64 conversions give the "integer indefinite" `INT64_MIN`, AArch64 `fcvtas` saturates (**unconfirmed** at a pin) | as left | as left | as left | as left | 102 GUI.Forms call sites round layout values that can be huge or NaN after a bad division: the result differs by architecture, so pixel positions differ | no |
| `exp2` | host libm, accuracy per host | | | | | the same as finding 10 for 4 sites | no: `stxlib::math` lacks `exp2` |
| `long double` width | see survey D9 and C-10 | | | | | | yes (excluded) |

Cited facts:
- **C-59** glibc-2.39 math/math.h:1044-1049.
- **C-60** musl v1.2.5 include/math.h:26-28 `#define math_errhandling 2`.
- **C-61** MinGW-w64 v14.0.0 crt/math.h:175-179: 0 under fast math,
  `MATH_ERREXCEPT` in its second branch, `MATH_ERRNO | MATH_ERREXCEPT`
  otherwise. The condition lines were not quoted; whether the UCRT's
  functions honour it is unconfirmed.
- **C-62** MacOSX27.0.sdk usr/include/math.h:126-127
  `#define math_errhandling (__math_errhandling())`. The value it returns
  is not visible in headers (unconfirmed; Apple's libm is not in the open
  sources read).
- **C-63** FreeBSD lib/msun/src/math.h:60-62
  `math_errhandling MATH_ERREXCEPT`.

## 10. Memory allocation and alignment

GUI.Forms calls:

| Call | Count |
|---|---|
| `aligned_alloc`/`_aligned_malloc`/`posix_memalign` | 19 |
| `malloc_usable_size`/`_msize` | none |

| Behaviour | glibc | musl | UCRT | macOS | FreeBSD | Matters for | STXlib governs |
|---|---|---|---|---|---|---|---|
| `realloc(p, 0)` | **frees, returns NULL** **C-64** | allocates a minimum block (via `malloc(0)`-like path) **C-65** | **frees, returns NULL** **C-66** | **allocates a minimum block, then frees p** **C-67** | **allocates** (jemalloc `zero_realloc_action_alloc`) **C-68** | the same call leaks or double-frees depending on host when code assumes one answer | yes: `memory::allocate`/`release` (allocator-owns-everything); `realloc` not offered |
| `aligned_alloc` | yes | yes (and a guard when malloc is replaced, C-69) | **not provided**; `_aligned_malloc` must be freed with `_aligned_free` (unconfirmed: page not re-read) | yes | yes | 19 GUI.Forms sites branch per host already | yes (`memory::allocate(size, alignment)`) |
| `malloc` alignment | 16 on 64-bit (generic header, line not quoted) | 16 (unconfirmed line) | 16 on x64 (unconfirmed) | 16 | 16 (jemalloc, unconfirmed) | | yes (allocate takes the alignment) |

Cited facts:
- **C-64** glibc-2.39 malloc/malloc.c:180 and :334-344:
  `REALLOC_ZERO_BYTES_FREES 1`, "realloc (p, 0) … p is freed".
- **C-65** musl v1.2.5 src/malloc/mallocng/realloc.c:7-10 has no zero
  special case: it returns `malloc(n)` for a null `p` and continues to
  resize otherwise. That the result is a minimum block is unconfirmed
  beyond these lines.
- **C-66** Microsoft Learn, realloc (docs commit a87b10e): "If size is
  zero, then the block pointed to by memblock is freed; the return value is
  NULL", and "realloc hasn't been updated to implement C17 behavior".
- **C-67** Apple libmalloc-812.100.31 src/malloc.c:2829-2860: for
  `new_size == 0`, `_malloc_zone_malloc(default_zone, new_size, …)`, then
  `_free(in_ptr)`.
- **C-68** FreeBSD:
  - contrib/jemalloc/src/jemalloc.c:118-123 defaults to
    `zero_realloc_action_alloc` unless
    `JEMALLOC_ZERO_REALLOC_DEFAULT_FREE`;
  - lib/libc/stdlib/malloc/jemalloc/include/jemalloc/internal/jemalloc_internal_defs.h:426
    leaves it `#undef`.
- **C-69** musl v1.2.5 src/malloc/mallocng/glue.h:42
  `DISABLE_ALIGNED_ALLOC (__malloc_replaced && !__aligned_alloc_replaced)`.

## 11. Environment and process

GUI.Forms calls:

| Call | Count |
|---|---|
| `getenv`/`setenv`/`_wgetenv` | 76 (19 in src) |
| `std::exit`/`atexit`/`abort`/`quick_exit` | 213 |
| `std::system`/`popen` | none |

| Behaviour | glibc | musl | Windows | macOS | FreeBSD | Matters for | STXlib governs |
|---|---|---|---|---|---|---|---|
| `getenv` against a concurrent `setenv` | no lock in `getenv` **C-70** | no lock **C-70** | CRT environment lock (unconfirmed) | unconfirmed | unconfirmed | a data race (a crash, not a wrong value) when any thread sets a variable | yes (environment, under STXlib's lock), but only for calls through STXlib |
| `argv`, `environ` encoding | bytes | bytes | **ACP**, fixed at startup **C-12** | bytes | bytes | non-ACP arguments are lost on Windows | yes (`process_arguments`, lossless; branch claude/interfaces-platform-rest) |
| exit while threads run, `atexit` order | survey "Startup and teardown" | | | | | | yes (exit_tasks) |

Cited facts:
- **C-70** glibc-2.39 stdlib/getenv.c:23 defines `getenv` with no lock. A
  grep for "lock" found none in the file; `setenv.c` takes `envlock`
  (unconfirmed line). musl v1.2.5 src/env/getenv.c:11-12 does a plain scan.

## 12. I/O buffering and text mode

Survey D13 (text mode) and C-13 cover newline translation. Buffering
follows the C standard on every host:
- stderr is not fully buffered;
- stdout is line-buffered when it is a terminal and fully buffered when it
  is redirected.

The UCRT's choice for a console stdout is unconfirmed. This matters only
for interleaving of `printf` and `std::cout` output with child processes,
and for crash logs: output buffered in stdout is lost at `abort`.
- STXlib's console writes unbuffered through `write_console`, and its
  fail-fast path writes directly to the standard-error descriptor
  (host.hpp).
- Not governed: GUI.Forms' 380 `std::printf`/`std::fprintf` sites, mostly
  in tests and tools.

## 13. Wide characters and UTF-16

GUI.Forms calls:

| Call | Count |
|---|---|
| `wchar_t`/`std::wstring` | 189 |
| `MultiByteToWideChar`/`WideCharToMultiByte` | 43 |
| `char16_t`/`u16string` | 2 |

| Behaviour | Linux, macOS, FreeBSD | Windows | libc++ | Matters for | STXlib governs |
|---|---|---|---|---|---|
| `wchar_t` | 32-bit (survey D9; macOS arm/_types.h:101-105) | 16-bit | | `std::wstring` code is UTF-32 on POSIX and UTF-16 on Windows; the same code splits surrogates on one host only | partly: WTF-8 and UTF-16 conversion exist in src/core/wtf8.hpp and src/hosted/windows/utf16.hpp, but nothing is public |
| `c16rtomb`/`mbrtoc16` | locale multibyte (unconfirmed per host) | **always UTF-8**, regardless of `setlocale` **C-71** | | the one standard UTF-8 ↔ UTF-16 path behaves differently on Windows | no |
| `std::codecvt_utf8`, `wstring_convert` | | | deprecated in C++17 and removed from C++26 unless `_LIBCPP_ENABLE_CXX26_REMOVED_CODECVT` **C-72** | the usual portable converter disappears at C++26 | no |
| `path::value_type` | `char` | `wchar_t` | C-35 | `path::c_str()` differs in type per host | yes (Path) |

Cited facts:
- **C-71** Microsoft Learn, setlocale (93cba03): `mbrtoc16`, `mbrtoc32`,
  `c16rtomb` and `c32rtomb` "still only translate to and from UTF-8 and not
  the code page set via setlocale".
- **C-72** libc++ include/codecvt:71 is the C++26 removal guard. :75, :199
  and :442 mark `codecvt_mode`, `codecvt_utf8` and `codecvt_utf16` as
  `_LIBCPP_DEPRECATED_IN_CXX17`.

## 14. Corrections to STXlib's own sources found on the way

Not fixed here: the audit is read only, and threads is not sc1's module.

- **K-1** `processor_count` on Windows undercounts on machines with more
  than 64 logical processors.
  - It uses `GetNativeSystemInfo`'s `dwNumberOfProcessors`
    (src/hosted/windows/threads_windows.cpp:154-158). Microsoft documents
    that as "The number of logical processors in the current group"
    (SYSTEM_INFO page, docs commit 9267262).
  - libc++ 22.1.8 uses `GetActiveProcessorCount(ALL_PROCESSOR_GROUPS)`
    (C-50).
  - Fix: one line, same call as libc++.
- **K-2** Wrong comments about libc++ in threads.
  - threads_posix.cpp:22-24 says libc++ uses "sysctl hw.ncpu on Apple".
    libc++ 22.1.8 uses `sysconf(_SC_NPROCESSORS_ONLN)` wherever it is
    defined (C-50).
  - threads_posix.cpp:17-20 says libc++ waits with
    `pthread_cond_timedwait_relative_np` on macOS. libc++ 22.1.8 uses
    `pthread_cond_timedwait` with a system_clock deadline (C-28).
  - threads_windows.cpp:23-25 repeats the `GetNativeSystemInfo` claim.
  - STXlib's own behaviour is unaffected except K-1. The comments should
    cite libc++ at the pin.
- **K-3** STXlib's Windows `sleep_for` is `Sleep(ms)`
  (threads_windows.cpp:152), so it has the same system-tick floor as
  libc++ (C-30). A high-resolution waitable timer
  (`CreateWaitableTimerExW` with `CREATE_WAITABLE_TIMER_HIGH_RESOLUTION`,
  Windows 10 1803+, unconfirmed at a pin) would govern it.

## 15. What STXlib should govern next (ranked, for the roadmap)

**Ranking.** Each item is ranked by three things together:
- how much GUI.Forms calls it (section weights);
- how bad the variance is (wrong output, crash or exception beats a
  performance difference);
- how much STXlib already has, so the cost is adoption rather than new
  code.

**Sizes.**
- S: up to 1 seat-day, under ~300 lines with tests.
- M: 2-4 seat-days.
- L: a week or more.

**Two parts.** "STXlib" is the work in this repository. "Adoption" is the
GUI.Forms change, which is GUI.Forms' coordinator's to schedule.

1. **Time for UI: one interval clock, monotonic waits, sleep precision.**
   - Variance: C-25/C-26 (`steady_clock` counts sleep on macOS and Windows
     only); C-28/C-29 (wall-clock-sensitive waits everywhere but glibc);
     C-30 (Windows 16 ms sleeps).
   - GUI.Forms weight: 337 + 73 + 17.
   - STXlib, S:
     - an adapter note and a `stxlib::IntervalTime`-to-tick conversion
       GUI.Forms can wrap (no `std::` in public headers, so the
       `std::chrono` clock wrapper lives in GUI.Forms);
     - a high-resolution Windows `sleep_for` (K-3);
     - fix K-1/K-2.
   - Adoption, M. Highest value per line.
2. **Files through Path and Result instead of `std::filesystem`, fstreams
   and narrow `fopen`.**
   - Variance: C-35 (throws on Windows for non-ACP names); C-36; C-37
     (Windows `remove_all` race); throwing overloads (A3); C-13 text mode.
   - GUI.Forms weight: 457 + 122 + 8 + 83.
   - STXlib, M:
     - (corrected 2026-11-15) STXlib already had the open file handle,
       `File` in `files.hpp`, with `sync(Durability)`, and
       `inspect().modified`; this audit missed both. What was missing:
       positioned reads and writes, the open file's own metadata,
       `set_modified` and `set_size` (done on
       `claude/interfaces-platform-rest`, 7574d12);
     - a `remove_tree` on Windows that does not follow a swapped reparse
       point (C-37's race): rewritten relative to held directories, with a
       depth bound, on POSIX and Windows (same commit).
   - Adoption, L.
3. **Numbers to text everywhere: `to_string`, streams, `snprintf`.**
   - Variance: C-1, C-2-C-6, C-8, C-9.
   - GUI.Forms weight: 434 + 140 + 79 + 33.
   - STXlib, S: confirm `RealFormat` covers fixed and precision forms
     (`setprecision`/`fixed`, `%.*f`). Add one if missing.
   - Adoption, M. Safe today only because GUI.Forms sets LC_CTYPE alone,
     not LC_NUMERIC. A program that calls `setlocale(LC_ALL, "")` breaks
     its own numbers on glibc and Windows but not on musl.
4. **Threads with stated stacks.**
   - Variance: C-42-C-47 (128 KiB to 8 MiB defaults); C-48.
   - GUI.Forms weight: 198.
   - STXlib, S: `Thread` already gives 4 MiB (D11). Add a thread name and
     a stop token if GUI.Forms needs them (`jthread` is used once).
   - Adoption, M.
5. **ASCII character classes and a public UTF-16/WTF-8 conversion.**
   - Variance: C-15-C-18 (negative `char` UB, debug assertions,
     locale-dependent results); C-71/C-72.
   - GUI.Forms weight: 13 ctype + 43 Win32 conversion calls + 189 `wchar_t`.
   - STXlib, S: `ascii::is_alpha`/`to_lower` and similar, constexpr and
     total over `char`. Promote `wtf8::from_utf16`/`to_utf16` to a public
     header with Result.
   - Adoption, S-M.
6. **Rounding to integers with a stated result.**
   - Variance: lround and llround out of range or NaN (unconfirmed per
     architecture); C-59-C-63 (`errno` side effects); `exp2` missing.
   - GUI.Forms weight: 102 + 4.
   - STXlib, S:
     - `math::round_to_i64` returning a saturated value or a Result;
     - `math::exp2` under the D10 contract;
     - both are pure and bounded, so both go in proof scope.
   - Adoption, S.
7. **Unicode case mapping and folding for search and compare.**
   - Variance: C-24 (musl's own tables), C-23 (`strcoll` is `strcmp` on
     musl), and locale-data dependence elsewhere.
   - GUI.Forms weight: low today (none of `towupper`/`iswalpha`), but
     search boxes and sorted lists need it.
   - STXlib, M for simple case folding and General Category from the
     Unicode Character Database. The UCD files are a download, so they need
     the owner's approval. Collation (UCA) is L and belongs after 1.0, or
     with the host behind a capability.
8. **Thread-exit cleanup without `thread_local` destructors.**
   - Variance: C-51/C-52 (destructor timing and `dlclose` safety differ
     without the libc hook).
   - GUI.Forms weight: 35 `thread_local` sites in src.
   - STXlib, M: a per-thread slot with an explicit destructor run by
     `Thread`'s exit path. Mostly an adoption rule.
9. **Random through STXlib.**
   - Variance: C-53-C-58.
   - GUI.Forms weight: 10 `mt19937`, which is host-independent.
   - STXlib: none (random exists).
   - Adoption, S, and only where a libstdc++ Linux build would change a
     distribution.
10. **The MinGW `printf` switch.**
    - Variance: C-9.
    - Weight: build-wide.
    - STXlib, S: define `__USE_MINGW_ANSI_STDIO=0` explicitly for STXlib's
      Windows targets. Recommend the same to GUI.Forms, so no translation
      unit silently switches formatter.
11. **User-facing locale formatting (dates, numbers for display).**
    - Variance: C-12, C-19-C-21, survey D9 b.
    - GUI.Forms weight: Linux `posix_locale` plus the Windows and macOS
      host equivalents.
    - Needs the decision below before work. Host capability, M per family.

Already governed, no new work beyond landing the pending branch:
- environment and `argv` (C-12, C-70; `process_arguments` on
  claude/interfaces-platform-rest);
- time zones (C-31-C-34);
- directory order and `PATH_MAX` (C-40/C-41);
- allocation and `realloc` (C-64-C-69, through `memory::allocate`);
- console output (C-11/C-12).

## 16. Decisions this raises (for the coordinator to put to the owner)

1. **The C++ library on Linux for GUI.Forms.** GUI.Forms builds Linux with
   libstdc++, while STXlib and every other host use libc++ (section 1).
   - a. Keep it. Every `std::` behaviour on Linux is libstdc++'s, and
     items 3, 4 and 9 above are what keeps outputs equal.
   - b. Move GUI.Forms' Linux builds to libc++ 22, as STXlib's CI already
     does. Then section 2-13's libc++ rows hold on every host.
   - Recommendation: **b**. One C++ library makes every row of this audit
     checkable once instead of twice, and the libstdc++ syntax-only gate
     (divergence audit recommendation) remains as a portability check.
2. **Unicode tables for case folding (item 7).**
   - a. Download the UCD release files for one Unicode version, with the
     file, source and size asked first, and generate tables.
   - b. Leave case-insensitive matching to the host per family.
   - c. Defer past 1.0.
   - Recommendation: **a** for simple folding only, before 1.0. Collation
     stays deferred.
3. **Display formatting from the user's locale (item 11).**
   - a. A host capability in STXlib (read the user's date, time and number
     patterns per family).
   - b. Keep it in GUI.Forms' hosts as today.
   - Recommendation: **b** for 1.0, which matches the survey's D9 note
     that it belongs with translation work. Revisit for 1.1.

## 17. What this audit did not cover

- libstdc++ itself, beyond noting where GUI.Forms uses it.
- Apple's libm, whose sources are not published, and Apple Libc's gdtoa
  path at the tag (C-5, C-62).
- The UCRT's sources (Microsoft documentation only).
- Rows marked unconfirmed, which are claims to check against a pin before
  any decision rests on them. The two that matter most are the
  `lround`/`llround` results per architecture (section 9) and musl's lack
  of `__cxa_thread_atexit_impl` (section 7).
