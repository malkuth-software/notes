# Audit B: the standard-library capabilities STXlib has obtained, and should obtain

Written by sb1, 2026-11-15. This is audit 2 of 3 under the owner's mission
constraint (`decisions/2026-11-15-mission-constraint.md`). The question is
which standard-library and host facilities GUI.Forms and the programs built
on it use, which of them STXlib already governs, and which it should govern
before 1.0. The owner's words: STXlib should govern "not only current
discretionary abberation but also other functions part of standard
libraries".

**Scope, after the owner's correction.** The audit covers the whole
standard library, not only what the consumers call: "i also mean things
they dont call, that we might someday" (relayed by the coordinator).
Section 2 classifies what the consumers call; section 3 goes header by
header through the C++ standard library and the C library, with who calls
each facility today as a column.

Audit 3 (platform variance) covers what varies by host in detail. This
audit names a variance only where it is the reason to obtain something.

---

## 0. Scope, sources and method

**Consumers.** Every repository was read through git only (`ls-tree` and
`cat-file` at the commit below). No working tree was read, and nothing was
written to any of them.

| Consumer | Repository and commit | Files scanned |
|---|---|---|
| GUI.Forms | `gui_forms_workers/integration/gui_forms` at `401001da7` (cp32 fold C, integration head) | 1,602 |
| plan-paint | `plan-paint` `1f56e91` | 180 |
| swiftedit | `swiftedit` `ebc8b77` | 102 |
| pocket-bible | `pocket-bible` `71327e1` | 26 |
| books (Pocket Library) | `books` `1c58eba` | 96 |
| PlaySuite games | `playsuite-games` `0efc1f0`, plus the 15 `playsuite-games-*` clones (other branches of the same repository) | 912 |
| template_harness | `template_harness` `335f5b8` and `template_harness_fransushi` `7826be6` (two branches) | 67 |

Notes on the consumer list:
- No File Manager clone exists under `~/Developer`, so it is not covered.
- Where one repository has several clones (PlaySuite, template_harness),
  each path is counted once. The main clone's version wins, and the other
  clones add only paths that main lacks.

**What was scanned.**
- GUI.Forms: `src/` and `include/`, excluding `src/host/` (the
  window-system hosts) and test, tool and vendored directories.
- The programs: all source files except `vendor/`, `third_party/`, tests,
  benchmarks, experiments, tools, build trees, and PlaySuite's `incoming/`
  (drop copies of games already in `games/`).

The skip rule is `SKIP_DIRECTORY` in the tool.

**Method.** The tool is `sb1/dev/tools/std_audit.py`. Its raw output is in
`sb1/dev/logs/std-audit-2026-11-15/`:
- `facilities.tsv`: every facility, by consumer, with occurrences and
  files;
- `families.tsv`;
- `includes.tsv`;
- `adoption.tsv`: the groups used in section 4;
- `rows.tsv`: the per-row counts of section 3, from
  `sb1/dev/tools/std_rows.py` over `facilities.tsv`;
- `summary.txt`.

The scan is lexical:
- comments and literals are removed, then names are matched;
- `std::` names are counted when written qualified or through a namespace
  alias. No consumer has `using namespace std` (0 directives; 1 `using
  std::name`, in GUI.Forms), so qualified names are nearly complete;
- C and host functions are counted as free calls, not member calls;
- a C name that is also a common identifier (`log`, `time`, `open`, `read`)
  counts only in a file that includes a C header. Host names count only in
  a file that includes a POSIX, Windows or Apple header.

Counts are occurrences in source, not call frequencies. A name used through
a macro or a function pointer is not seen. **This is a sampled inventory,
not a proof of completeness.** The counts size the work; each item named
below was checked by hand in at least one file.

**Classes** (the coordinator's):
- **(a) obtained**: STXlib covers it; the module and API are named.
- **(b) should obtain**: there is a boundary or determinism reason: a type
  that crosses an ABI, behaviour that varies by host, exceptions under
  `-fno-exceptions`, or allocation whose failure cannot be reported.
- **(c) leave to the toolchain**: pure, exactly specified, the same on every
  host (libc++ throughout, FORWARD_PROGRAMME section 4).
- **(d) undecided**: needs an owner choice, given as options.

---

## 1. Inventory: occurrences (distinct facilities) per family

From `summary.txt`. Each "host:" row counts direct POSIX, Windows or Apple
calls outside GUI.Forms' window-system hosts.

| Family | GUI.Forms | plan-paint | swiftedit | pocket-bible | books | PlaySuite | template_harness |
|---|---|---|---|---|---|---|---|
| containers | 9965 (14) | 1171 (12) | 215 (6) | 160 (6) | 535 (7) | 5639 (13) | 13 (1) |
| strings and text | 10113 (13) | 841 (11) | 642 (10) | 245 (5) | 581 (5) | 3319 (7) | 18 (2) |
| formatting and parsing | 617 (20) | 388 (15) | 50 (9) | 21 (8) | 60 (6) | 742 (24) | - |
| numerics and math | 5508 (44) | 2111 (35) | 186 (7) | 17 (4) | 480 (23) | 12357 (56) | - |
| time | 346 (22) | 43 (11) | 40 (12) | 21 (4) | 37 (6) | 356 (13) | - |
| filesystem | 120 (19) | 167 (32) | 167 (11) | 36 (3) | 92 (14) | 247 (13) | - |
| threads and atomics | 1063 (25) | 212 (18) | 74 (9) | - | 25 (11) | 371 (24) | - |
| random | - | 2 (1) | - | - | - | 41 (6) | - |
| memory | 5111 (23) | 805 (9) | 257 (7) | 22 (5) | 203 (8) | 841 (12) | 9 (3) |
| process and environment | 35 (5) | 9 (1) | 3 (2) | 1 (1) | 5 (2) | 67 (3) | - |
| locale | 13 (3) | 11 (3) | 1 (1) | - | - | 19 (4) | 1 (1) |
| I/O | 128 (19) | 13 (6) | 65 (7) | 97 (15) | 49 (15) | 336 (23) | 8 (1) |
| exceptions and errors | 2106 (18) | 535 (11) | 584 (14) | 5 (4) | 62 (8) | 211 (10) | 9 (4) |
| vocabulary types | 5406 (21) | 213 (14) | 132 (6) | 9 (1) | 80 (6) | 567 (18) | 4 (2) |
| algorithms and utilities | 5237 (55) | 326 (15) | 196 (11) | 11 (2) | 104 (11) | 820 (31) | 11 (3) |
| type support | 25964 (45) | 1559 (10) | 1290 (8) | 402 (6) | 1802 (11) | 12320 (15) | 4 (1) |
| host: POSIX | 58 (17) | 35 (15) | 87 (37) | 14 (9) | 2 (2) | 4 (4) | - |
| host: Windows | 18 (11) | 20 (12) | 66 (25) | 12 (10) | 3 (2) | 3 (2) | - |
| host: Apple | 4 (3) | 4 (1) | 2 (1) | 2 (2) | - | 16 (2) | - |

The groups that decide the classification (`adoption.tsv`):

| Group | GUI.Forms | plan-paint | swiftedit | pocket-bible | books | PlaySuite | template_harness |
|---|---|---|---|---|---|---|---|
| transcendental math (`sin` ... `hypot`) | 115 | 357 | 0 | 0 | 27 | 4484 | 0 |
| locale- or exception-sensitive parsing (`stoi`, `atoi`, `stod`, `strtod`, `sscanf` ...) | 2 | 51 | 2 | 14 | 0 | 224 | 0 |
| `to_string` | 403 | 286 | 39 | 3 | 45 | 353 | 0 |
| string streams and manipulators | 67 | 39 | 1 | 0 | 6 | 136 | 0 |
| `snprintf` family | 24 | 8 | 0 | 2 | 1 | 17 | 0 |
| clock reads (`steady_clock::now`, `system_clock::now`, `clock`, `mach_absolute_time`) | 17 | 10 | 3 | 5 | 9 | 129 | 0 |
| calendar and local time (`localtime`, `put_time`, `tm`) | 0 | 5 | 7 | 0 | 0 | 0 | 0 |
| `std::filesystem` | 120 | 166 | 167 | 35 | 92 | 245 | 0 |
| host-variant random (`rand`, `random_device`, distributions, `shuffle`) | 0 | 4 | 0 | 0 | 0 | 37 | 0 |
| C ctype and `toupper`/`tolower` | 5 | 4 | 0 | 0 | 0 | 19 | 1 |
| `std::locale` (all `locale::classic`) | 8 | 7 | 1 | 0 | 0 | 0 | 0 |
| `getenv` | 8 | 9 | 1 | 1 | 4 | 65 | 0 |
| console streams and stdio to the console | 66 | 6 | 53 | 68 | 11 | 78 | 8 |
| file streams and stdio files | 15 | 3 | 4 | 9 | 16 | 139 | 0 |
| threads and locks | 692 | 85 | 67 | 0 | 16 | 143 | 0 |
| futures and `async` | 0 | 8 | 0 | 0 | 8 | 62 | 0 |
| `std::atomic` and memory orders | 365 | 119 | 7 | 0 | 0 | 163 | 0 |
| `shared_ptr` family | 4296 | 755 | 132 | 20 | 140 | 341 | 5 |
| `unique_ptr` family | 710 | 26 | 124 | 2 | 47 | 417 | 4 |
| unordered containers and `std::hash` | 224 | 22 | 0 | 0 | 10 | 78 | 0 |
| `std::sort` (unstable) | 72 | 24 | 1 | 0 | 4 | 57 | 0 |
| standard exception types thrown or caught | 2050 | 523 | 571 | 2 | 51 | 174 | 9 |
| `std::function` | 232 | 4 | 3 | 0 | 8 | 24 | 0 |
| `std::string` and wide strings | 5640 | 764 | 415 | 185 | 387 | 2791 | 13 |
| containers that allocate | 4356 | 676 | 201 | 133 | 390 | 4508 | 13 |

**Host calls outside the window-system hosts**, by consumer (calls/files):
- GUI.Forms:
  - pthreads in `src/core/threading/atomic_pool/atomic_pool.c` (54 calls),
    the C original of STXlib's `AtomicPool`;
  - `dladdr`, `backtrace_symbols_fd` (the fail-fast report);
  - `_NSGetExecutablePath`, `GetModuleFileNameW`, `GetCommandLineW`;
  - `task_info`/`mach_task_self` (`src/render/skia/bundled_font_memory_report.cpp`);
  - `LoadLibraryW`/`GetProcAddress`;
  - `MultiByteToWideChar`, `_wgetenv`, `_wfopen`.
- plan-paint:
  - `posix_spawnp`, `waitpid`, `kill`, `pipe`;
  - `mkstemp` (`src/forms/linux_desktop.cpp:92`);
  - `flock` (`src/recovery.cpp:152`, a single-instance lock);
  - `open`, `read`, `close`, `link`, `readlink`;
  - `CreateFileW`, `MoveFileExW`, `GetModuleFileNameW`,
    `GetUserDefaultLocaleName`.
- swiftedit:
  - POSIX file calls with `fsync` and `unlinkat` (atomic saves);
  - `sigaction` and `sigprocmask`;
  - `tcsetattr`, and console modes (`GetConsoleMode`, `SetConsoleMode`,
    `WriteConsoleW`);
  - `CreateFileW`, `FlushFileBuffers`.
- pocket-bible:
  - `open`, `fsync`, `fcntl`;
  - `getrusage`, `sysconf`, `task_info` (`src/core/process_counters_*.cpp`);
  - `CreateFileW`, `MoveFileExW`, `FlushFileBuffers`.
- books and PlaySuite:
  - `posix_spawnp`/`waitpid`, and `ShellExecuteW` with
    `MultiByteToWideChar` (opening a URL or file);
  - PlaySuite also: `mach_absolute_time` (7 files),
    `CFStringCreateWithCString` (9 files) and
    `pthread_set_qos_class_self_np`.

So the programs, not only GUI.Forms, reach the host directly, each with
its own copy of the same few tasks: atomic file replace, spawning a
process, opening a URL, single-instance locking, process counters and
console modes.

---

## 2. Classification by family (what the consumers call)

### Containers

| Facility | Class | Module and API, or reason |
|---|---|---|
| `std::array`, `std::span`, `initializer_list`, `as_bytes` | (c) | no allocation and exactly specified. At a boundary, STXlib's `View`/`MutableView` (`view.hpp`) is the type (a) |
| `std::vector`, `deque`, `map`, `set`, `list` (GUI.Forms 4,356; PlaySuite 4,508) | (d) | They allocate through `operator new`. In a build without exceptions, exhaustion cannot be reported: libc++ ends the process, or a `bad_alloc` unwinds through code that has no handlers. They also cross GUI.Forms' C++ API. Owned replacements are D15's 1.1 vocabulary; D8 decides the exhaustion policy (section 5, B-d1 and B-d2) |
| `unordered_map`/`unordered_set` and `std::hash` (GUI.Forms 224, PlaySuite 78) | (b) where iteration order or the hash value is observed (output order, persisted data, tests); (c) otherwise | `std::hash` values and bucket order are implementation details. They change between C++ libraries and libc++ versions, so any output that depends on them varies. STXlib has frozen ordered maps (stx_btree's `unsync_map`, `bbtree_map`, `optimal_map`; private today) and a frozen hash (`hash.hpp`, BLAKE2s, for digests) |
| `Buffer`, growable arrays | (a) | `buffer.hpp` (`Buffer<Element>::allocate_zeroed`, exhaustion as `out_of_memory`); `src/core/growable.hpp` (private) |

### Strings and text

| Facility | Class | Module and API, or reason |
|---|---|---|
| `std::string_view` inside a program | (c) | exactly specified, no allocation |
| text at a boundary (validated UTF-8) | (a) | `text_view.hpp` `TextView`; `text.hpp` (validation, owned UTF-8 text); `path.hpp` `PathText` for host names |
| `std::string` (GUI.Forms 5,640) | (d) | It allocates, and a build without exceptions cannot report exhaustion. It crosses GUI.Forms' C++ API. This is D15 (section 5, B-d1) |
| `std::wstring`, `wchar_t` (GUI.Forms 38) | (b) | `wchar_t` is 16 bits on Windows and 32 elsewhere. Every use found is a Windows conversion that STXlib's Windows module already owns (`src/hosted/windows/utf16.cpp`, the path and environment calls), so the consumers' remaining uses become (a) when they move to `Path`, `read_variable` and `open_with_desktop` |
| C string functions (`strlen`, `strcmp`, `strchr`) | (c) | exactly specified |
| `std::regex` | none used | none |

### Formatting and parsing

| Facility | Class | Module and API, or reason |
|---|---|---|
| integers and reals to text, and back, locale-free | (a) | `numeric_text.hpp`: `format_integer`, `format_signed`, `format_unsigned`, `format_real`, `to_text`, `TextWriter`; `parse_signed`, `parse_unsigned`, `parse_double`, `parse_float`, `TextScanner`, `trim` |
| `std::to_string` (1,129 across consumers) | (b) | For integers the result is exact. For `float` and `double` it is defined as `sprintf("%f")` until C++26, which depends on the C locale's decimal point and prints six fixed digits (not round-trip). The type cannot be told apart lexically, so all uses are counted. `numeric_text` covers both |
| `stoi`, `stod`, `atoi`, `atof`, `strtod`, `strtol`, `sscanf` (PlaySuite 224, plan-paint 51) | (b) | `strtod` and `atof` read `LC_NUMERIC`'s decimal point; `stoi` and `stod` throw `invalid_argument` and `out_of_range` (process end without exceptions); `atoi` is undefined on overflow. `numeric_text` covers them |
| `ostringstream`, `istringstream`, `quoted`, `setprecision`, `setw` (GUI.Forms 67, PlaySuite 136) | (b) | The streams use the global locale (hence the `locale::classic()` calls in GUI.Forms, plan-paint and swiftedit), allocate, and carry stream state. `TextWriter` and `TextScanner` cover composition and field scanning |
| `snprintf` family (52) | (b) | Formats are strings, and `%f`/`%g` follow the locale. Covered by `numeric_text` |
| `std::to_chars`, `std::from_chars` | (c) | Exact and locale-free, and already `numeric_text`'s engine. Their compiled-library part matters only to the own runtime (D6), which the mission constraint now limits |

### Numerics and math

| Facility | Class | Module and API, or reason |
|---|---|---|
| transcendental functions (`sin`, `cos`, `tan`, `atan2`, `exp`, `log`, `pow`, `hypot`, `tanh` ...; PlaySuite 4,484, plan-paint 357, GUI.Forms 115) | (a) | `math.hpp`: owned kernels with the same bits on every host and stated bounds. C libraries' results differ by an ulp or more. **Obtained but not yet adopted** by any program (section 4) |
| `sqrt`, `fabs`, `floor`, `ceil`, `trunc`, `round`, `fmod`, `fma`, `copysign`, `ldexp`, comparison and classification | (c) | IEEE 754 fixes their results exactly; allowed by F2 |
| `lround`, `lrint` and conversions of out-of-range floats | (c), with the caution that out-of-range input is unspecified | specified for in-range values. Out of range, the result is unspecified and differs by architecture. Audit 3 lists the sites |
| `min`, `max`, `clamp`, `numeric_limits`, `numbers::pi`, `<bit>`, `gcd`, `midpoint`, `lerp` | (c) | exactly specified |
| `std::reduce` of floating point, parallel algorithms | (b) where used on floats | the order is unspecified. STXlib's fixed-order reduction (`src/core/float_reduce.hpp`, F5) is private |
| `std::accumulate` | (c) | left to right, specified |
| `std::complex` multiply and divide (PlaySuite 9) | (b), low | Annex G behaviour is implementation-defined. One file |

### Time

| Facility | Class | Module and API, or reason |
|---|---|---|
| `steady_clock::now` (PlaySuite 89 ...), `mach_absolute_time`, `clock_gettime` | (a) | `clocks.hpp`: `IntervalTime` and `ElapsedTime` (D12 a: whether sleep is counted is named, not left to the host) |
| `system_clock::now` | (a) | `clocks.hpp` `WallTime` |
| `clock()` (PlaySuite 2) | (b) to (a) | It measures CPU time on POSIX and wall time on Windows. Replace with `IntervalTime`; a CPU-time clock is item R7 (section 6) |
| `localtime`, `put_time`, `tm`, `time_t` (plan-paint 5, swiftedit 7) | (a) | `localtime` is not thread-safe, reads the host's zone database, and `put_time` follows the locale. Covered by `local_time.hpp` (`local_time`, `host_zone`, compiled IANA zones) and `calendar.hpp` (ISO 8601 text, `civil_from_wall`) |
| `chrono` durations and arithmetic (`milliseconds`, `duration_cast`) | (c) | exactly specified integer arithmetic. `clocks.hpp` `Duration` is the boundary form |

### Filesystem

| Facility | Class | Module and API, or reason |
|---|---|---|
| `std::filesystem::path` (554) and operations (`create_directories`, `exists`, `rename`, `remove`, `absolute`, `canonical`, `file_size`, `directory_iterator`, `temp_directory_path`) | (a) | `path.hpp` `Path`/`PathText` (lossless host names, D13 a) and `files.hpp`: `create_directory`, `create_directories`, `remove`, `remove_tree`, `rename`, `absolute`, `resolve`, `inspect` (`FileInformation`: kind, size, `modified`), `list_directory`, `read_file`, `write_file` with `Durability`, `copy_file`, `create_link`, `read_link`, `temporary_directory`, `working_directory`, `File`. `std::filesystem::path` is `wchar_t` on Windows and narrow elsewhere, its string conversions are lossy, and its operations throw |
| `filesystem::equivalent` (plan-paint 5) | (b) | not obtained: file identity (device and inode, or volume serial and file index) |
| `weakly_canonical` (plan-paint 3) | (b), small | not obtained; `resolve` requires the path to exist |
| `last_write_time` | (a) | `FileInformation::modified` |
| `copy` with `copy_options::recursive` (books 1) | (b), small | not obtained: a tree copy |
| POSIX `open`, `fsync`, `unlinkat` and Windows `CreateFileW`, `MoveFileExW`, `FlushFileBuffers` for atomic saves (swiftedit, pocket-bible, plan-paint) | (a) | `write_file` with `Durability`, and atomic replace (D13 a) |
| `mkstemp` (plan-paint) | (b) | not obtained: create a unique temporary file |
| `flock` (plan-paint recovery lock) | (b) | not obtained: advisory whole-file lock, or a single-instance lock |

### Threads and atomics

| Facility | Class | Module and API, or reason |
|---|---|---|
| `std::thread`, `mutex`, `lock_guard`, `scoped_lock`, `condition_variable`, `this_thread::sleep_for`, `get_id`, `stop_token`, `call_once`, `hardware_concurrency` (GUI.Forms 692) | (a) | `threads.hpp`: `Thread`, `Mutex`, `ScopedLock`, `ConditionVariable`, `OnceFlag`, `StopSignal`, `sleep_for`, `sleep_until`, `yield_thread`, `current_thread`, `processor_count`; D11 b (4 MiB stacks, guard page, recursion trapped). `std::thread` throws `system_error` and is unusable without exceptions; stack size and naming vary by host |
| thread pool | (a) | `thread_pool.hpp` `AtomicPool` (the port of GUI.Forms' own `atomic_pool.c`) |
| `std::future`, `promise`, `async` (PlaySuite 62, plan-paint 8, books 8) | (b) | `std::async`'s thread policy is implementation-defined (libc++ starts a thread per call), and failure crosses as an exception through `future::get`. Not obtained: a task-and-result facility over `AtomicPool` |
| `std::atomic` and memory orders (GUI.Forms 365) | (c) | Exactly specified for lock-free sizes. Two cautions. A size that is not lock-free falls back to a lock in a separate library on GCC targets, so a compile-time `is_always_lock_free` check is advised. `atomic::wait`/`notify` are compiled-library code that varies by platform *(confirm uses; none seen in the top counts)* |
| thread priority or QoS (`pthread_set_qos_class_self_np`, PlaySuite 1) | (b), low | not obtained |

### Random

| Facility | Class | Module and API, or reason |
|---|---|---|
| `rand`/`srand` (PlaySuite 30), POSIX `random` (plan-paint 2) | (a) | Sequences and `RAND_MAX` differ by C library (32,767 on Windows). Covered by `random.hpp`: `Xoshiro`, `ChaCha`, `uniform_unit`, `uniform_real`, `chance`, `shuffle`, `seed_from_number`, `entropy_seed` |
| `random_device` | (a) | It may be deterministic or throw, depending on the implementation. Covered by `entropy.hpp` `fill_entropy` |
| `uniform_real_distribution`, `shuffle` | (a) | The distribution algorithms are unspecified, so the same engine gives different values per C++ library. Covered by `random.hpp` |
| `mt19937` engine itself | (c) | exactly specified; only the distributions over it vary |

### Memory

| Facility | Class | Module and API, or reason |
|---|---|---|
| `malloc`, `calloc`, `free` (plan-paint, swiftedit) | (a) | `memory.hpp` `allocate`/`release` and `Buffer`, one allocator across modules (D11 b). Mixing allocators across Windows modules is the host variance |
| `memcpy`, `memmove`, `memcmp`, `memset` | (c) | exactly specified |
| `std::unique_ptr`, `make_unique` | (c) inside a program; (d) at GUI.Forms' C++ API (D15) | layout is libc++'s. `make_unique` reports exhaustion only by exception (D8) |
| `std::shared_ptr`, `weak_ptr`, `make_shared`, `dynamic_pointer_cast` (GUI.Forms 4,296) | (d) | They allocate a control block (D8). They are the ownership model of GUI.Forms' C++ API, so they cross it (D15). `dynamic_pointer_cast` needs RTTI, which the constrained mission keeps |
| `std::align_val_t`, aligned `new` | (c) | specified |

### Process and environment

| Facility | Class | Module and API, or reason |
|---|---|---|
| `getenv` (PlaySuite 65, plan-paint 9, GUI.Forms 8) | (a) | It is not thread-safe beside `setenv`, and reads the ANSI code page on Windows. Covered by `environment.hpp` `read_variable`, `set_variable`, `remove_variable` |
| `exit`, `atexit` | (a) | `process.hpp` `register_exit_task` and the owned exit path. `atexit` order with live threads is the variance |
| `abort`, `terminate`, `raise` (GUI.Forms 19) | (a) | `fail_fast.hpp` `fail_fast` (with the report) |
| `posix_spawnp`, `waitpid`, `kill`, `pipe`, `fork`, `CreateProcessW` (plan-paint, books, PlaySuite, swiftedit) | (a) | `children.hpp` `Child`, `ChildRequest` (lossless arguments), `ChildStreams` |
| `ShellExecuteW` and Apple open calls for URLs and files (books, PlaySuite) | (a) | `desktop.hpp` `open_with_desktop`, `reveal_in_file_manager` |
| `_NSGetExecutablePath`, `GetModuleFileNameW`, `GetCommandLineW` | (a) partly | `desktop.hpp` `current_executable`. Arguments in UTF-8 are sc1's platform-layer item (pending) |
| `sigaction`, `sigprocmask`, console control events (swiftedit) | (a) | `events.hpp` `EventWatch`, `ProcessEvent`, `ignore_broken_pipes` |
| `dladdr`, `backtrace`, `LoadLibraryW`/`GetProcAddress` (GUI.Forms) | (a) pending | sc1's platform layer: dynamic loading, image sections, stack capture and address lookup (claude/interfaces-platform-rest, not folded) |
| `getrusage`, `sysconf`, `task_info`, `GetProcessMemoryInfo` (pocket-bible process counters, GUI.Forms font memory report) | (b) | not obtained: process resource counters (resident and peak memory, CPU time). Each host has a different call and units (pocket-bible's header lists three) |

### Locale

| Facility | Class | Module and API, or reason |
|---|---|---|
| `std::locale::classic()` imbued on streams (GUI.Forms 8, plan-paint 7, swiftedit 1) | (a) | Every use defends against the global locale. They disappear with `numeric_text` |
| `isalnum`, `isspace`, `isalpha`, `toupper`, `tolower` (PlaySuite 19, GUI.Forms 5, plan-paint 4) | (b) | They depend on the C locale and are undefined for a negative `char`. Not obtained as such: `numeric_text` skips ASCII whitespace internally, but there is no public ASCII classification or case mapping |
| user locale name (`GetUserDefaultLocaleName`, `CFLocaleCopyCurrent`) | (d) | This belongs to GUI.Forms' localisation, which its hosts already serve. D9 option 2 is the locale-aware formatter if wanted (section 5, B-d4) |
| `mbstowcs`, `codecvt`, `wstring_convert` | none used outside hosts | none |

### I/O

| Facility | Class | Module and API, or reason |
|---|---|---|
| `cout`, `cerr`, `printf`, `fprintf`, `fputs` to the console (pocket-bible 68, swiftedit 53, GUI.Forms 66) | (a) | `console.hpp` `write_console`, `write_console_line`, `read_console_line`, `console_is_terminal`; `terminal.hpp` `RawTerminal`, `terminal_size` (replacing `tcsetattr` and console modes). Windows console encoding, interleaving and buffering are the variance |
| `ifstream`, `ofstream`, `getline`, `fopen`, `fwrite` (PlaySuite 139) | (a) | `files.hpp` `read_file`, `write_file`, `File` (`open`, `read`, `write_all`, `seek`, `sync`). A narrow-string stream path uses the ANSI code page on Windows, text mode translates newlines, and stream errors are flags or exceptions. Line splitting over read bytes is `TextScanner` |

### Exceptions and errors

| Facility | Class | Module and API, or reason |
|---|---|---|
| standard exception types thrown and caught (GUI.Forms 2,050, plan-paint 523, swiftedit 571) | (a) | `error.hpp` `ErrorRecord`, `result.hpp` `Status`/`Result`, `gate.hpp` (`call_gate`, `call_as_result`, `invoke_callback`), `fail_fast.hpp`. Moving GUI.Forms off exceptions is A3, after 1.0 |
| `errno`, `std::error_code`, `errc` (69 + 48) | (a) | numeric values differ by OS. Covered by `ForeignCode` (family and value, never compared with ours) |

### Vocabulary types, algorithms, type support

| Facility | Class | Module and API, or reason |
|---|---|---|
| `optional`, `pair`, `tuple`, `variant`, `any`, `byte` | (c) inside a program | exactly specified. Only `.value()` and `std::get` on the wrong alternative throw; without exceptions they end the process, as a broken precondition should |
| `std::function` (GUI.Forms 232) | (c) inside a program; (a) at a boundary | It may allocate, and throws `bad_function_call`. At a boundary, `callback.hpp` `CallbackTarget` |
| `std::sort`, `partial_sort`, `nth_element` (GUI.Forms 72, PlaySuite 57) | (c), with a rule | The order of equal elements is unspecified and changes between implementations. Use only with a total order, or use `std::stable_sort`, whose result is fully specified. A lint rule, not a facility |
| `move`, `find`, `copy`, `lower_bound` and the rest | (c) | exactly specified |
| type traits, concepts, fixed-width integers | (c) | compile time |

---

## 3. The whole standard library, header by header

Section 2 classifies what the consumers call. This section covers every
facility of the C++ standard library and the C library, called or not,
because STXlib should know its answer before a consumer first reaches for
one (the owner's example: the search algorithms).

**Verdicts.**
- **own**: STXlib implements it, with the same behaviour on every host and a
  stated failure path. Section 2's (a) is an *own* already obtained.
- **wrap**: STXlib supplies a thin face over the toolchain's implementation,
  to fix failure reporting, allocation or exceptions. The algorithm stays
  the toolchain's.
- **govern**: STXlib states a rule for itself and its consumers (allowed
  under a condition, or not used). The rule is checked by a tool where one
  can be written (R4 in section 6). No new facility.
- **leave**: the toolchain's version is used as it is, because the result is
  exactly specified and the same on every host.

**Reasons**, as tags in the tables:
- [order]: the standard leaves a result unspecified (an order, a layout, a
  value), so it may differ between C++ libraries and between versions of
  one library. One libc++ on every host (FORWARD_PROGRAMME section 4) does
  not settle it, because the version changes;
- [host]: the behaviour comes from the host (C library, kernel, system
  files);
- [exc]: failure is reported only by an exception, which `-fno-exceptions`
  turns into a process end (D7);
- [alloc]: it allocates through the global `operator new` or `malloc`, so
  exhaustion is D8's case and the memory is not STXlib's allocator's;
- [state]: hidden global state (the locale, a static buffer, `errno`, the
  floating-point environment);
- [abi]: the layout is the library's, so it cannot cross the C ABI;
- [ub]: misuse is undefined behaviour with no check.

**"Called today"** gives occurrences per consumer from
`sb1/dev/logs/std-audit-2026-11-15/rows.tsv` (tool `sb1/dev/tools/std_rows.py`
over `facilities.tsv`). Short names: GF GUI.Forms, PS PlaySuite, pp
plan-paint, se swiftedit, pb pocket-bible, bk books, th template_harness.
"none" means no occurrence was found by the lexical scan (section 0), and
for a whole header, that no consumer includes it.

### 3.1 Algorithms (`<algorithm>`)

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| Non-modifying search: `find`, `find_if`, `count`, `search`, `search_n`, `find_end`, `find_first_of`, `adjacent_find`, `mismatch`, `equal`, `all_of`, `lexicographical_compare` | none needed | **leave** | exactly specified results; linear; no allocation | GF 127, PS 114, pp 28, th 4, bk 3, se 2 |
| Searchers: `default_searcher`, `boyer_moore_searcher`, `boyer_moore_horspool_searcher` | none; `TextView` has no search | **own** (R3) text search on `TextView` and byte views: `find`, `find_last`, `contains`, `starts_with`, `ends_with`, `split`, and ASCII case-insensitive forms | [alloc] [exc]: the Boyer-Moore searchers build their tables on the global heap (and a `std::unordered_map` for wide keys), so a failure throws `bad_alloc`. The two-way algorithm (Crochemore and Perrin) has a linear worst case and needs no allocation. UTF-8 is self-synchronising, so a byte search for valid UTF-8 never matches inside a character | none (consumers search with `string_view::find`) |
| Binary search: `lower_bound`, `upper_bound`, `equal_range`, `binary_search`, `partition_point` | none needed | **leave**, with a rule | exact given its precondition: the range is partitioned by the same comparator. [ub] otherwise. Rule: sort and search with one named comparator | GF 56, PS 10, se 4 |
| Unstable sorting and selection: `sort`, `partial_sort`, `nth_element`, `partition`, `is_sorted` | none | **govern**: a total order (equal elements indistinguishable), or `stable_sort` | [order]: the order of equivalent elements is unspecified. libc++'s `_LIBCPP_DEBUG_RANDOMIZE_UNSPECIFIED_STABILITY` shuffles before these calls in a test build, which turns reliance on the order into a test failure (libc++ 15 and later; to confirm on the toolchain in use). That build switch is part of R4 | GF 75, PS 58, pp 24, bk 4, se 1 |
| Stable sorting and merging: `stable_sort`, `stable_partition`, `merge`, `inplace_merge` | none | **leave** | the result is exactly specified. They try a temporary buffer through `operator new(nothrow)` [alloc], and fall back to a slower algorithm with the same result when it fails, so nothing is lost but time | GF 23, PS 21, bk 1, pp 1, pb 1, se 1 |
| Heaps: `make_heap`, `push_heap`, `pop_heap`, `sort_heap` | none | **own** (R6) a binary heap with stable tie-breaking (insertion sequence), over a caller's buffer or STXlib's allocator | [order]: only the heap property is specified, not the layout, so which of two equal-priority elements comes out first depends on the library and can change between releases. That decides replay in schedulers, timer queues, event ordering and path search | GF 3 |
| Set operations on sorted ranges: `set_union`, `set_intersection`, `set_difference`, `set_symmetric_difference`, `includes` | none needed | **leave** | exactly specified, including which copy of equivalent elements is kept | none |
| `min`, `max`, `minmax`, `clamp`, `min_element`, `max_element` | none needed | **leave** | exactly specified. With a NaN the result depends on argument order, which is specified; the code style appendix A1 covers NaN | PS 4,967, GF 3,234, pp 941, bk 285, se 165, pb 1 |
| Modifying: `copy`, `fill`, `transform`, `generate`, `replace`, `remove`, `unique`, `reverse`, `rotate`, `shift_left`, `erase_if` | none needed | **leave** | exactly specified | PS 144, GF 120, pp 15, bk 7 (includes `std::remove`, which is also `<cstdio>`'s name) |
| Permutations: `next_permutation`, `prev_permutation`, `is_permutation` | none needed | **leave** | exactly specified | none |
| `shuffle`, `sample` | `random.hpp` `shuffle` (owned Fisher-Yates over `uniform_below`) | **own**: obtained for `shuffle`; add `sample` (R12) | [order]: how `std::shuffle` and `std::sample` consume the generator is unspecified, so one seed gives different results on libc++, libstdc++ and MSVC | PS 1 |
| Parallel algorithms (`<execution>` policies) | none | **govern**: not used. If wanted, STXlib offers policies over `AtomicPool` (R8) | [host]: the backend and thread count are the library's (libc++ runs serially or on its own backend; libstdc++ needs TBB). [order]: floating-point reductions regroup. An exception in an element function calls `std::terminate` | none; no consumer includes `<execution>` |

### 3.2 Numerics (`<numeric>`, saturation)

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `accumulate`, `inner_product`, `partial_sum`, `adjacent_difference`, `iota`, `gcd`, `lcm`, `midpoint` | none needed | **leave** | the evaluation order is specified (left to right), so even floating-point results are fixed | GF 6, PS 4, se 4, pp 1 |
| `reduce`, `transform_reduce`, `inclusive_scan`, `exclusive_scan` (and the `transform_` scans) | private `src/core/float_reduce.hpp` (F5 fixed shape) | **own** for floating point (R13, public fixed-order reduction); **leave** for integers | [order]: the grouping is unspecified, so a floating-point sum may differ between library versions and policies. Integer addition is associative, so integers are exact | none |
| Saturating arithmetic (`add_sat`, `mul_sat`, C++26) and overflow checks | private `src/core/checked.hpp` (`STXLIB_MODULAR`, the integer-sanitizer build) | **leave** when the toolchain has it; STXlib's integer-check build stays the rule for its own code | exactly specified | none |

### 3.3 Ranges and iterators

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `std::ranges` algorithms and `views` | none | **leave**, with the verdict of the classic algorithm each one mirrors (`ranges::sort` is governed like `sort`) | header templates; views are lazy and do not allocate | th 2, GF 1 |
| Iterator helpers: `begin`, `end`, `next`, `distance`, `back_inserter`, iterator adaptors | none needed | **leave** | exactly specified | GF 59, PS 40, pp 12, bk 6, se 3 |

### 3.4 Containers

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `array`, `span`, `bitset`, `initializer_list`, `mdspan` | `view.hpp` `View`/`MutableView` at a boundary | **leave** inside a module; `View` at a boundary | no allocation, exact. [abi]: `std::span`'s layout is not specified, so it does not cross the C ABI | GF 5,599, PS 1,122, pp 297, bk 143, pb 26, se 14 |
| `vector`, `deque`, `list`, `forward_list` | `buffer.hpp` `Buffer`; private `growable.hpp` (growth reported as a result) | **(d)**: B-d1 (D15) and B-d2 (D8) | [alloc] [exc]: exhaustion throws `bad_alloc`, or ends the process without exceptions. `deque`'s block size is the library's | PS 4,265, GF 4,117, pp 638, bk 360, se 186, pb 86, th 13 |
| Fixed-capacity vector (`inplace_vector`, C++26) | none | **own** (R14): fixed capacity in place, `push` reports `limit_exceeded` | no allocation at all, which A3 shape B and the freestanding image need. The standard's `push_back` throws `bad_alloc` when full, and the toolchain may not have it yet | none (new) |
| `map`, `set`, `multimap`, `multiset` | private stx_btree maps (`unsync_map`, `bbtree_map`, `optimal_map`) | **own** (R5): public frozen ordered map | iteration order is exact, but every node is an allocation [alloc] [exc] | PS 193, pb 47, GF 23, bk 20, pp 16, se 15 |
| `flat_map`, `flat_set` (C++23) | none | **leave** when the toolchain has them, over a governed container; R5 covers the need | exactly specified, sorted vectors | none |
| `unordered_map`, `unordered_set` and the multi forms | none | **govern**: no observed iteration order; **own** through R5 where order matters | [order]: iteration order and bucket growth follow `std::hash` and the library's policy, which differ between libraries and versions | GF 216, PS 50, pp 22, bk 10 |
| `queue`, `stack` | none | **leave**, over the governed container | adaptors only | pp 4 |
| `priority_queue` | none | **own** with the heap (R6) | [order] as for heaps; [alloc] through its `vector` | PS 2 |
| `valarray` | none | **govern**: not used | aliasing and expression-template freedoms are the library's; nothing uses it | none |

### 3.5 Strings, text and formatting

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `string`, `u8string`, `u16string`, `u32string` | `text.hpp` `Utf8String` (owned, valid UTF-8); `TextView` | **(d)** at GUI.Forms' C++ surface (D15); `TextView` and `Utf8String` at a boundary | [alloc] [exc]: `bad_alloc`, `out_of_range`, `length_error`. The small-string capacity is the library's [abi] | GF 5,690, PS 2,883, pp 802, se 425, bk 396, pb 212, th 13 (with `wstring`) |
| `wstring`, `wchar_t` | Windows module (`utf16.cpp`), private `wtf8.hpp` | **govern**: only in host code | [host]: 16 bits on Windows, 32 elsewhere | in the row above |
| `string_view` | `TextView` (validated UTF-8) at a boundary | **leave** inside a module; **govern** the throwing members (`at`, `substr`, `copy`) under no exceptions | no allocation, exact. [exc] for the three members | GF 4,421, PS 433, se 217, bk 185, pp 33, pb 33, th 5 |
| `regex` | none | **govern**: not used | [alloc] [exc] (`regex_error`, also on a complexity limit). Matching time and stack depth are the library's and can be exponential; libstdc++ recurses per character. [state]: classes and collation follow the global locale. A file-name pattern (`*.txt`) is a glob, which STXlib can own on need | none; no consumer includes `<regex>` |
| `to_string`, `stoi`, `stol`, `stoul`, `stod`, `stof` | `numeric_text.hpp`: `to_text`, `format_*`, `parse_*` | **own**: obtained | [exc] `invalid_argument`, `out_of_range`. [state]: `stod` reads the C locale's decimal point, and `to_string(double)` is `"%f"` until C++26 | PS 458, GF 403, pp 336, bk 45, se 41, pb 3 |
| `to_chars`, `from_chars` | `numeric_text` is built on them (`src/algorithms/numeric_text.cpp`) | **wrap**: obtained | exact and locale-free, but the result is an `errc`, and hosts differ on the edge cases `numeric_text` decides (a leading `+`, out-of-range subnormals). Floating-point `from_chars` arrived late in libc++ (to confirm on the toolchain in use) [host] | GF 118, PS 11, bk 8, se 8, pp 4, pb 2 |
| `format`, `format_to`, `vformat`, `print`, `println` | `numeric_text` (`format_*`, `Field`, `TextWriter`) for numbers and fields | **govern**: not in STXlib; consumers only with compile-time format strings, in development paths. A `wrap` (a `TextWriter` sink for `format_to_n`) is possible later if programs want the syntax | [exc] `format_error` for a runtime format string; [alloc] for `format`; [state]: the `L` option reads the locale; `print`'s console path on Windows is the library's [host] | none; no consumer includes `<format>` |
| Character conversion: `codecvt`, `wstring_convert`, `mbrtoc8`, `c8rtomb`, `mbrtoc16`, `mbrtoc32` | `text.hpp` `validate_utf8`; private UTF-16 and WTF-8 code | **own** (R15): public UTF-8, UTF-16 and UTF-32 transcoding | `codecvt` and `wstring_convert` are deprecated and leave the standard in C++26. [state]: the `mbrtoc` functions follow the C locale. Consumers call `MultiByteToWideChar` directly | none in `std`; `MultiByteToWideChar`/`WideCharToMultiByte` in GF 4, PS 2, bk 2, se 2 |
| Streams: `iostream`, `fstream`, `sstream`, `iomanip`, `syncstream`, `spanstream` | `console.hpp`, `files.hpp`, `TextWriter`, `TextScanner` | **own**: obtained; **govern**: no streams inside STXlib | [state]: the global locale and `imbue`; stream state flags; text mode on Windows [host]; an optional exception mask [exc]; no error detail | PS 401, GF 116, se 67, pp 53, bk 51, pb 34, th 8 |

### 3.6 Random numbers (`<random>`)

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| Engines: `mt19937`, `mt19937_64`, `minstd_rand`, `ranlux`, `seed_seq` | `random.hpp` `ChaCha12Stream`, `Xoshiro256PlusPlus`, `Seed`, `seed_from_number` | **leave** the engines; STXlib's are the recommended ones | exactly specified (the standard gives each engine's 10,000th output) | PS 4 |
| Distributions: `uniform_int`, `uniform_real`, `bernoulli`, `normal`, `exponential`, `poisson`, `discrete`, `piecewise_*` | `uniform_below`, `uniform_between`, `uniform_unit`, `uniform_unit_float`, `uniform_real`, `chance`, `scale_into` | **own**: obtained for uniform and Bernoulli; add normal, exponential and discrete (weighted choice by alias table), and `sample` (R12) | [order]: the distribution algorithms are unspecified, so one engine and seed give different values per library and version | PS 1 |
| `random_device` | `entropy.hpp` `fill_entropy`, `entropy_seed` | **own**: obtained | [host]: the source is implementation-defined and may be deterministic on some targets; failure throws [exc] | PS 5, pp 2 |

### 3.7 Time (`<chrono>`)

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| Durations and ratios: `duration`, `duration_cast`, `floor`, `ceil`, `round`, the named durations | `clocks.hpp` `Duration` at a boundary | **leave** inside a module; `Duration` at a boundary | exact integer arithmetic. The `rep` of a named duration is only "at least N bits" [abi] | GF 306, PS 181, se 27, pp 23, bk 21, pb 8 |
| Clocks: `system_clock`, `steady_clock`, `high_resolution_clock`, `file_clock`, `utc_clock`, `tai_clock`, `gps_clock` | `clocks.hpp` `WallTime`, `IntervalTime`, `ElapsedTime` (D12 a) | **own**: obtained | [host]: resolution, epoch and whether sleep counts are the library's and the host's. `high_resolution_clock` is a different alias per library, and `file_clock`'s epoch differs | PS 180, GF 41, bk 16, pp 15, pb 15, se 6 |
| Calendar: `sys_days`, `year_month_day`, `weekday`, `hh_mm_ss` | `calendar.hpp` (`civil_from_wall`, `weekday_of`, ISO 8601) | **leave** inside a module; `calendar.hpp` at a boundary | exact proleptic Gregorian arithmetic | GF 1 |
| Time zones: `tzdb`, `zoned_time`, `current_zone`, `locate_zone`, leap seconds | `local_time.hpp` (`Zone`, `host_zone`, `local_time`, compiled tzdata) | **own**: obtained | [host]: the database is the host's files (and its version), or ICU on Windows; an unknown name throws [exc] | none |
| Time text: chrono formatting and `parse`, `put_time`, `get_time` | ISO 8601 text in `calendar.hpp` | **own**: obtained for ISO 8601; localised forms are D9 (B-d4) | [state]: `%c`, `%x` and month names follow the locale; [exc] | in the streams row (`put_time`) |

### 3.8 Files (`<filesystem>`)

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| All of `std::filesystem`: `path`, operations, `directory_iterator`, `space`, `permissions` | `path.hpp`, `files.hpp` (section 2) | **own**: obtained, except `equivalent` (R9), `weakly_canonical` and tree copy (R11), and `space` and setting permissions (on need) | [exc] or a host `error_code`; `path` is `wchar_t` on Windows and its conversions are lossy [host]; symbolic links, permissions and the `last_write_time` epoch differ by host; directory order is the host's [order] | PS 245, se 167, pp 166, GF 120, bk 92, pb 35 |

### 3.9 Threads, synchronisation and atomics

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `thread`, `jthread`, `this_thread` | `threads.hpp` `Thread`, `sleep_for`, `sleep_until`, `yield_thread`, `current_thread`, `processor_count` | **own**: obtained | [exc] `system_error` on creation; [host]: the default stack size (D11 b fixes 4 MiB); `hardware_concurrency` may be 0 | GF 195, PS 35, pp 33, bk 8, se 4 |
| `mutex`, `lock_guard`, `unique_lock`, `scoped_lock`, `condition_variable`, `once_flag`, `call_once` | `Mutex`, `ScopedLock`, `ConditionVariable`, `OnceFlag` | **own**: obtained | [exc] `system_error` from `lock`; [host]: which clock a timed wait uses | GF 483, PS 108, pp 52, se 42, bk 8 |
| `recursive_mutex`, `timed_mutex` | none | **govern**: not used in STXlib; recursion is a design smell the house rules avoid | as above | in the row above (GF) |
| `stop_token`, `stop_source`, `stop_callback` | `StopSignal` (without callbacks) | **own**: obtained; callbacks on need | `jthread`'s stop state is a heap block [alloc] | se 21, GF 20 |
| `shared_mutex`, `shared_lock` | none | **own** on need: a reader-writer lock over `pthread_rwlock` and `SRWLOCK` | [host]: fairness differs (glibc prefers readers by default; `SRWLOCK` is not fair); [exc] | none |
| `counting_semaphore`, `binary_semaphore`, `latch`, `barrier` | none | **own** on need, over `Mutex` and `ConditionVariable` (or the address wait below) | [host]: libc++ builds them on its atomic wait, whose timing differs per host; a barrier's completion step may throw [exc] | none |
| `future`, `shared_future`, `promise`, `packaged_task`, `async` | none | **own** (R8): tasks and results over `AtomicPool` | [host]: `async`'s policy is unspecified (libc++ starts a thread per call); failure crosses as an exception [exc] | PS 65, bk 9, pp 8 |
| `atomic`, `atomic_ref`, `atomic_flag`, fences, memory orders | used inside `AtomicPool` and `stxlib_state` | **leave**, with a rule: compile-time `is_always_lock_free` for every atomic type used (part of R4) | exactly specified, but a type that is not lock-free falls back to a lock in a separate library [host] | GF 365, PS 163, pp 119, se 7 |
| `atomic::wait`, `notify_one`, `notify_all` | private `spin_lock.hpp` (yield, then sleep) | **own** on need: a wait-on-address over `futex`, `__ulock_wait`, `WaitOnAddress` and `_umtx_op` | [host]: libc++ uses the futex on Linux and the ulock on Apple, and elsewhere a shared table with backoff; latency and spurious wake-ups differ. The NanoBSD-style image is the `_umtx_op` case | none |
| `hazard_pointer`, `rcu` (C++26) | none | **govern**: not used before the toolchain has them | new; implementation-defined reclamation timing | none |
| C11 `threads.h`, and `pthread_*` outside STXlib | `threads.hpp` | **govern**: not used outside STXlib's hosted layer | [host]: Apple has no `threads.h`; `pthread` is absent on Windows | `pthread_*` GF 54, se 4, PS 1 |

### 3.10 Bits, math and floating point

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `<bit>`: `bit_cast`, `popcount`, `countl_zero`, `countr_zero`, `rotl`, `rotr`, `has_single_bit`, `bit_width`, `byteswap`, `endian` | none needed | **leave** | exact and `constexpr` | PS 42, GF 22, bk 14, pp 10, pb 10 |
| Transcendentals: `exp`, `log`, `log2`, `log10`, `pow`, `hypot`, `atan`, `atan2`, `asin`, `acos`, `tan`, `cbrt`, `sinh`, `cosh`, `tanh`, `asinh`, `acosh`, `atanh`, `sin`/`cos` (as `sincos`) | `math.hpp`, owned with proofs and certificates | **own**: obtained. Missing: `sin` and `cos` as single functions (fronts over `sincos`), `exp2`, `expm1`, `log1p` (R1) | [host]: apart from `sqrt` and `fma`, IEEE 754 and the standard do not require correct rounding, so glibc, Apple's libm, the Windows UCRT and FreeBSD's msun differ in the last bit | PS 4,484, pp 357, GF 115, bk 27; of which `sin` 1,973, `cos` 988, `exp2` 36, `log1p` 3, `expm1` 2 |
| `erf`, `erfc`, `tgamma`, `lgamma` | none | **own** on need, with the same certificates | [host] as above; `lgamma` also writes `signgam` [state] | none |
| Exact functions: `sqrt`, `fabs`, `floor`, `ceil`, `trunc`, `round`, `fmod`, `remainder`, `fma`, `fmin`, `fmax`, `copysign`, `nextafter`, `frexp`, `ldexp`, `scalbn`, `modf`, classification, `lerp` | none needed | **leave** | IEEE 754 fixes the result exactly (F2) | PS 2,806, GF 1,891, pp 697, bk 151, se 2 (with the row below) |
| `rint`, `nearbyint`, `lrint`, `lround`, `llround` | none | **leave**, with two rules: the rounding mode is never changed (next rows), and out-of-range input is not passed | out of range the result is unspecified and differs by architecture [host]; audit 3 lists the sites | in the row above |
| Special functions: `cyl_bessel_j`, `legendre`, `riemann_zeta`, `expint`, `beta` and the rest | none | **govern**: not used | [host]: quality varies widely, and libc++ implements few of them | none |
| `<numbers>`: `pi`, `e`, `sqrt2` ... | none needed | **leave** | exact constants | pp 83, PS 16, GF 7 |
| `<cfenv>`: `fesetround`, `feenableexcept`, `fetestexcept` | rule in `docs/CODE_STYLE_APPENDIX.md` A1 | **govern**: not used. The environment is the default everywhere: round to nearest, no traps | [state] per thread, and compilers ignore it without `FENV_ACCESS`; traps are host-specific [host] | none |
| `complex` | none | **leave** arithmetic; **govern** its transcendental members (`exp`, `log`, `pow` of a `complex`), which call the host's libm | Annex G edge cases are implementation-defined [host] | PS 10 |

### 3.11 Memory

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `unique_ptr`, `make_unique` | `handle.hpp`, `Buffer` | **leave** inside a module; **(d)** at the C++ surface (D15) | single owner, no shared state; `make_unique` allocates [alloc] | GF 710, PS 417, se 124, bk 47, pp 26, th 4, pb 2 |
| `shared_ptr`, `weak_ptr`, `make_shared`, pointer casts | none | **(d)**: B-d1 (D15) | [alloc] control block; [abi] layout; `bad_weak_ptr` [exc] | GF 4,296, pp 755, PS 341, bk 140, se 132, pb 20, th 5 |
| `allocator`, `allocator_traits`, `uninitialized_*`, `construct_at`, `destroy_at`, `assume_aligned` | `memory.hpp` `allocate`/`release` | **leave** the construction helpers; **wrap** on need: an allocator adaptor so `std` containers draw from STXlib's heap, its exhaustion behaviour set by D8 | the allocator memory note: STXlib's allocator owns everything | GF 4 |
| `pmr`: `memory_resource`, `monotonic_buffer_resource`, pool resources | none; no public arena | **own** on need: a public arena over STXlib's allocator; **govern** `std::pmr` types off every boundary | growth and upstream policy are the library's; exhaustion throws [exc]; `pmr` containers are distinct types [abi] | none |
| `operator new` and `delete`, `set_new_handler`, `bad_alloc`, `align_val_t`, `launder` | `memory.hpp` (the allocator, mimalloc) | **govern**: D8 decides whether STXlib supplies the fail-fast new-handler (A3 stage G5) | [exc] or a process end | GF 106, PS 2, th 2 |
| `malloc`, `calloc`, `realloc`, `free`, `aligned_alloc` | `memory.hpp` `allocate`/`release` | **own**: obtained | [host]: `aligned_alloc` is absent on Windows; memory freed by another module's heap fails on Windows [abi] | GF 12, PS 2 |

### 3.12 Functions, vocabulary and type support

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `function`, `move_only_function`, `bind`, `invoke`, `ref`, `mem_fn`, `not_fn` | `callback.hpp` `CallbackTarget` at a boundary | **leave** inside a module; `CallbackTarget` at a boundary | `std::function` may allocate [alloc], throws `bad_function_call` [exc], and has the library's layout [abi] | GF 234, PS 45, bk 15, pp 13, se 3 |
| `std::hash` | `hash.hpp` (BLAKE2s, for digests) | **govern**: a `std::hash` value is never persisted, printed, compared across runs or used for an observed order. A specified table hash only if STXlib ever offers hashed containers | [order]: values differ between libraries and versions | PS 28, GF 8 |
| Comparators and three-way comparison: `less`, `greater`, `strong_ordering`, `compare_three_way` | none needed | **leave** | exact | GF 40, pp 10, PS 3, bk 1 |
| `optional`, `variant`, `any`, `pair`, `tuple`, `expected`, `<utility>` (`move`, `forward`, `exchange`, `swap`, `to_underlying`), `byte` | `result.hpp` `Result`/`Status` at a boundary | **leave** inside a module, with a rule: under no exceptions use the non-throwing accessors (`*`, `get_if`), not `value()`, `get` or `any_cast` | exact; the three accessors throw [exc]; `expected` is replaced by `Result` at a boundary | GF 9,863, PS 937, pp 628, se 312, bk 149, pb 20, th 9 |
| Type support: `<type_traits>`, `<concepts>`, `<limits>`, `<cstdint>`, `<cstddef>`, `<compare>`, `<version>`, `<climits>`, `<cfloat>`, `<cstdarg>` | `types.hpp` | **leave** | compile-time and exact | GF 26,244, PS 12,347, bk 1,805, pp 1,585, se 1,313, pb 406 |

### 3.13 Errors and diagnostics

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| Exception types: `exception`, `runtime_error`, the `logic_error` family, `bad_*`, `exception_ptr`, `current_exception`, `terminate`, `uncaught_exceptions` | `error.hpp`, `result.hpp`, `gate.hpp` (`call_as_result`), `fail_fast.hpp` | **own**: obtained (failure as `Result`; the gate translates at a boundary) | [exc]; D7: no exceptions in release code | GF 1,955, se 562, pp 523, PS 172, bk 51, th 7, pb 2 |
| `system_error`, `error_code`, `errc`, categories | `ForeignCode` | **own**: obtained | [host]: values are the host's codes, and `message()` text is the host's (and may allocate) | GF 56, PS 37, se 22, pp 12, bk 11, pb 3 |
| `<stacktrace>` | pending: sc1's platform layer (stack capture and address lookup) | **own** (pending) | [host]: symbol lookup is `dladdr` or DbgHelp, and it allocates; libc++ does not ship `<stacktrace>` (to confirm on the toolchain in use) | none (`backtrace` in GF 2) |
| `source_location` | the gate's frame record (A2-1) takes what it is given | **leave** | the file-name text is the compiler's (full or relative path) | none |
| `assert` | `require.hpp` `STXLIB_REQUIRE` | **govern**: `STXLIB_REQUIRE` in STXlib; consumers are free | `assert` depends on `NDEBUG`, prints a host format and calls `abort` | none counted (a macro, not seen by the scan) |
| Contracts (`pre`, `post`, `contract_assert`, C++26) | `STXLIB_REQUIRE` | **govern** when the toolchain has them: the evaluation semantic per build matches `STXLIB_REQUIRE`'s | the semantic is chosen per translation unit [host] | none |
| `<debugging>`: `breakpoint`, `is_debugger_present` (C++26) | none | **own** on need (host calls) | [host] | none |

### 3.14 Locale and coroutines

| Facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `locale`, facets, `setlocale`, `localeconv` | none, by design (D9 a: STXlib is locale-free) | **govern**: never changed from the classic "C" locale for machine text; not used in STXlib | [state]: the global locale changes number text, character classes, collation and streams process-wide; names differ by host [host] | GF 8, pp 7, se 1 |
| Coroutines: `coroutine_handle`, `suspend_always`, `generator` (C++23) | none | **leave** the language support; **govern** frame allocation (a frame is allocated through `operator new` unless elided; a promise type can route it to STXlib) | [alloc] | th 4 |

### 3.15 The C library

C functions that `<cmath>`, `<cstdlib>` memory and the others above already
cover are not repeated.

| Header and facility | STXlib today | Verdict | Reason | Called today |
|---|---|---|---|---|
| `<ctype.h>`: `isalpha`, `isspace`, `tolower`, `toupper`, `isw*` | none | **own** (R2): ASCII classification and case mapping | [state] locale; [ub] for a negative `char` other than `EOF` | PS 19, GF 5, pp 4, th 1 |
| `<errno.h>`, `strerror`, `perror` | `ForeignCode` | **own**: obtained; **govern**: `strerror` not used | [state]: `strerror` returns a static buffer; `strerror_r` has two incompatible signatures (GNU and XSI) [host] | PS 1, pp 1 |
| `<setjmp.h>`: `setjmp`, `longjmp` | none | **govern**: not used | [ub]: skipping destructors; it would cross the gate | none |
| `<signal.h>`: `signal`, `raise` | `events.hpp`, `fail_fast` | **own**: obtained | [host]: `signal()` semantics differ (BSD and System V); Windows has a small subset | GF 8 |
| `<stdio.h>`: the `printf` family, `fopen`, `fread`, `fwrite`, `fflush`, `remove`, `rename`, `tmpnam`, `tmpfile` | `console.hpp`, `files.hpp`, `numeric_text` | **own**: obtained; **govern**: `tmpnam` not used (R10 replaces it) | [state] locale decimal point; text mode and the ANSI code page on Windows [host]; `tmpnam` races | GF 104, PS 88, pb 68, pp 9, bk 5 |
| `<stdlib.h>` conversions: `atoi`, `atof`, `strtol`, `strtod` | `numeric_text` `parse_*` | **own**: obtained; **govern**: `ato*` not used | [ub] on overflow for `ato*`; [state] decimal point for `strtod` | PS 109, pb 12, GF 2, pp 1 |
| `<stdlib.h>` `rand`, `srand` | `random.hpp` | **govern**: not used | [state]; [host]: `RAND_MAX` is 32,767 on Windows, and the algorithm differs by C library | PS 30 |
| `<stdlib.h>` `qsort`, `bsearch` | none | **govern**: not used; the C++ algorithms under the sort rule | [order]: equal elements, as for `sort`; no type safety | none |
| `<stdlib.h>` `getenv`, `setenv`, `system` | `environment.hpp`, `children.hpp` | **own**: obtained; **govern**: `system` not used | [host]: `getenv` races `setenv`; `system` runs a shell | PS 65, pp 9, GF 8, bk 4, pb 1, se 1 |
| `<stdlib.h>` `exit`, `abort`, `atexit`, `quick_exit` | `process.hpp` `register_exit_task`, `fail_fast` | **own**: obtained | [host]: order against static destructors and other modules | GF 11, PS 2, bk 1 |
| `<stdlib.h>` multibyte: `mblen`, `mbtowc`, `mbstowcs`, `wcstombs` | none | **govern**: not used; R15 transcodes | [state] locale | none |
| `<string.h>` memory and byte strings: `memcpy`, `memmove`, `memset`, `memcmp`, `memchr`, `strlen`, `strcmp`, `strchr`, `strstr` | none needed | **leave**; **govern**: `strcpy`, `strcat`, `strncpy` not used | exact; the three copies are unbounded or leave no terminator [ub] | GF 85, PS 84, pp 29, bk 16, se 1 |
| `<string.h>` `strtok`, `strcoll`, `strxfrm` | none | **govern**: not used | [state]: `strtok` keeps a static position; `strcoll` and `strxfrm` follow the locale | none |
| `<time.h>`: `time`, `clock`, `mktime`, `gmtime`, `localtime`, `strftime` | `clocks.hpp`, `local_time.hpp`, `calendar.hpp` | **own**: obtained; **govern**: `gmtime`, `localtime`, `clock` not used | [state] static result buffer and `TZ`; [host]: `clock()` is CPU time on POSIX and wall time on Windows | PS 2, pp 2, se 2 |
| `<threads.h>` | `threads.hpp` | **govern**: not used | [host]: missing on Apple | none |
| `<uchar.h>`, `<wchar.h>`, `<wctype.h>` | `text.hpp` | **govern**: not used outside host code; R15 transcodes | [state] locale; [host] `wchar_t` width | none |
| `<stdint.h>`, `<stddef.h>`, `<limits.h>`, `<float.h>`, `<inttypes.h>`, `<stdbool.h>`, `<stdalign.h>`, `<stdarg.h>` | `types.hpp` | **leave** | compile-time | in type support (3.12) |

### 3.16 What the whole-library view adds

- **Most of the library is *leave*.** The algorithms, set operations,
  permutations, binary search, `<bit>`, the exact math, ranges, the
  vocabulary types and the byte-string functions are exactly specified.
  STXlib would add nothing by owning them.
- **What STXlib must own is where the standard leaves a result open.** The
  order cases are unstable sorts, heaps, hashed containers, distributions,
  shuffles and unordered reductions; the host cases are clocks, zones,
  files, threads, the C locale and libm. Most of these are obtained. The
  new items are the heap (R6), text search (R3), the remaining
  distributions (R12), fixed-capacity storage (R14) and public transcoding
  (R15).
- **Governance is a list of about twenty rules,** not code. It needs one
  check to be more than advice (R4). The rules: no `regex`, `rand`,
  `strtok`, `strerror`, `localtime`, `gmtime`, `setjmp`, `qsort`, `ato*`,
  `tmpnam`, `system`, locale changes, `<cfenv>`, execution policies,
  special functions or `valarray`; `sort` only with a total order;
  `std::hash` never observed; non-throwing accessors under no exceptions;
  lock-free atomics only.

---

## 4. Obtained but not adopted

Most of what varies is already obtained. The consumers still call the
host's version. This is not STXlib work; it is the swap-in GUI.Forms and
each program would do. It is listed because it is where the variance the
owner named still lives:

| Obtained in STXlib | Still called directly by |
|---|---|
| `math.hpp` | PlaySuite 4,484, plan-paint 357, GUI.Forms 115, books 27 |
| `numeric_text.hpp` (instead of `to_string`, `stoi`/`atoi`/`stod`, streams, `snprintf`) | PlaySuite 730, plan-paint 384, GUI.Forms 496, books 52, swiftedit 42, pocket-bible 19 |
| `files.hpp` and `path.hpp` (instead of `std::filesystem`, file streams, POSIX and Win32 file calls) | PlaySuite 384, swiftedit 254, plan-paint 208, GUI.Forms 138, books 108, pocket-bible 67 |
| `clocks.hpp` and `local_time.hpp` | PlaySuite 129, GUI.Forms 17, plan-paint 15, swiftedit 10, books 9, pocket-bible 5 |
| `random.hpp` and `entropy.hpp` | PlaySuite 37, plan-paint 4 |
| `environment.hpp` | PlaySuite 65, plan-paint 9, GUI.Forms 8, books 4 |
| `console.hpp` and `terminal.hpp` | PlaySuite 78, pocket-bible 68, GUI.Forms 66, swiftedit 53 (plus its console-mode calls) |
| `children.hpp` and `desktop.hpp` | plan-paint, books, PlaySuite, swiftedit (spawn, wait, `ShellExecuteW`) |
| `threads.hpp` and `thread_pool.hpp` | GUI.Forms 692, PlaySuite 143, plan-paint 85, swiftedit 67 |

Two notes on these counts:
- Before 1.0, GUI.Forms' adoption is the A2 scope (boundary types, the
  platform layer, development shadowing). Behaviour changes in its C++ API
  are observed only (S3 = 1).
- The programs are not bound by S3. How and when they adopt is outside
  STXlib's lane and goes to the GUI.Forms coordinator as a proposal
  (section 6).

---

## 5. Undecided (d): options for the owner

**B-d1. Owned containers, strings and ownership pointers** (`vector`,
`string`, `map`, `shared_ptr`). This is D15, still open, restated for this
audit:
1. **Owned vocabulary at GUI.Forms' C++ surface in 1.1** (recommended,
   D15 a). Before 1.0, STXlib exposes only the narrow items below (R5, the
   ordered map). This matches the constrained mission: minimally useful
   before 1.0.
2. Earlier, inside the C ABI implementation, before 1.0 (D15 b). The surface
   is large: 9,965 container and 10,113 string uses in GUI.Forms alone.
3. Never at the C++ surface (D15 c). The C ABI stays the stable surface.

**B-d2. Exhaustion in `std::` containers without exceptions.** This is D8
(round 5). It decides whether STXlib supplies a fail-fast new-handler hook
for applications (A3 stage G5). It is not separate from D8.

**B-d3. Should STXlib offer futures?**
1. **A task-and-result facility over `AtomicPool`** (recommended, R8).
   Failure is a `Status`/`Result`, and the thread policy is ours.
2. Leave `std::async` and futures to the programs. They stay
   exception-based and host-policy-dependent.

**B-d4. The user's locale and localised numbers.**
1. **GUI.Forms' hosts own the user locale; STXlib stays locale-free**
   (recommended; D9 a). D9 option 2 adds a named locale-aware formatter if
   translation work asks.
2. STXlib reads the user locale name too, as a platform-layer capability.

---

## 6. Should obtain: ranked, with sizes

This list covers the whole library (section 3), not only what the
consumers call (section 2). Sizes are house-style C++ with tests, or
Python for a tool:
- **S**: up to about 400 lines and a seat-day;
- **M**: 400-1,500 lines.

Rank weighs four things: the order or host reason; how many consumers call
the facility today; how many direct host calls it removes; and how much of
the code already exists in STXlib.

| Rank | Item | Verdict and reason | Called today | Size |
|---|---|---|---|---|
| R1 | **Math completions**: `sin` and `cos` as single functions (fronts over the proved `sincos`), and `exp2`, `expm1`, `log1p` with certificates like the other kernels | own; [host] libm results differ in the last bit. Without these the largest call family cannot adopt `math.hpp` | `sin` 1,973, `cos` 988, `exp2` 36, `log1p` 3, `expm1` 2 (PS, pp, GF, bk) | M (about 600; three new kernels and their proofs) |
| R2 | **ASCII helpers**: classification and case mapping on bytes and `TextView` (`is_ascii_alpha`, `is_ascii_space`, `ascii_lower`, ...) | own; [state] locale, [ub] negative `char` | PS 19, GF 5, pp 4, th 1 | S (about 150) |
| R3 | **Text search** on `TextView` and byte views: `find`, `find_last`, `contains`, `starts_with`, `ends_with`, `split`, and ASCII case-insensitive find and compare; two-way algorithm (linear worst case, no allocation) | own; the standard searchers allocate and throw; `TextView` has no search today | every consumer, through `string_view::find` (not counted by name) | S to M (about 450) |
| R4 | **The governance check**: the rules of 3.16 as a tool (`tools/check_std_rules.py`, forbidden names and headers over STXlib's sources, offered to consumers); `static_assert(is_always_lock_free)` beside each atomic type; `_LIBCPP_DEBUG_RANDOMIZE_UNSPECIFIED_STABILITY` in the test builds | govern; makes the rules checked, not advice | the consumers' `rand` 30, `ato*` 109, `localtime`, `strerror` and unstable sorts would be reported | S (about 250 plus CMake and CI lines) |
| R5 | **Public frozen ordered map**: expose stx_btree's `unsync_map` (and `bbtree_map` for shared use) | own; [order] for `unordered_*`; exhaustion as a result (D8 a, as coded) | `unordered_*` GF 216, PS 50, pp 22, bk 10, where order is observed | M (the API and docs; the code exists) |
| R6 | **Deterministic heap and priority queue**, stable tie-breaking by insertion sequence | own; [order] heap layout | GF 3, PS 2 | S (about 300) |
| R7 | **Process resource counters**: resident and peak memory, user and system CPU time | own; [host] three calls with different units (`getrusage`, `task_info`, `GetProcessMemoryInfo`) | pocket-bible's `process_counters_*`, GF's font memory report, PS's `clock()` | S to M (about 400) |
| R8 | **Tasks and results over `AtomicPool`** (B-d3 option 1) | own; [host] `async` policy; [exc] | PS 65, bk 9, pp 8 | M |
| R9 | **File identity and locking**: `same_file`; advisory whole-file lock and single-instance lock | own; [host] `flock`, `LockFileEx`; `equivalent` throws | pp (`equivalent` 5; `flock` in `recovery.cpp`) | S to M |
| R10 | **Unique temporary files** (`mkstemp`, `CreateFileW` with `CREATE_NEW`) | own; [host]; `tmpnam` races | pp (`linux_desktop.cpp`) | S |
| R11 | **Path completions**: `weakly_canonical` and recursive tree copy | own; [exc] [host] | pp 3, bk 1 | S |
| R12 | **Distributions and sampling**: normal, exponential, discrete (alias table), and `sample`, built on the owned `math.hpp` so values are the same on every host | own; [order] distribution algorithms | PS 1 (and the games' hand-written Gaussian noise, not counted) | S to M (about 450) |
| R13 | **Public fixed-order float reduction** (expose `float_reduce.hpp`'s F5 shape) | own; [order] `reduce` grouping | none; it guards future use | S (the code exists) |
| R14 | **Fixed-capacity vector** (`inplace_vector` analogue; `push` reports `limit_exceeded`) | own; no allocation, for A3 shape B and the freestanding image | none (new) | S (about 300) |
| R15 | **Public transcoding**: UTF-8, UTF-16 and UTF-32, validated, with counts | own; `codecvt` is leaving the standard; the `mbrtoc` functions follow the locale | `MultiByteToWideChar`/`WideCharToMultiByte` GF 4, PS 2, bk 2, se 2 | S (the Windows module's code exists) |

**On need, not ranked** (no consumer today, and the standard's version is
avoided by a rule meanwhile): reader-writer lock; semaphore, latch and
barrier; wait-on-address; a public arena; an allocator adaptor for `std`
containers (after D8); glob matching for file-name patterns; `erf` and the
gamma functions; stop callbacks; free space and setting permissions; thread
QoS or priority (PS 1); debugger presence.

**Total.** Eight S, four S-to-M and three M: about 7,000 lines with tests.
A cut for 1.0 that fits the constrained mission (minimally useful before
1.0) would be R1 to R6, about 2,500 lines; R7 to R15 can follow in 1.x as
consumers ask. That cut is a recommendation for the roadmap, not a
decision.

---

## 7. For the roadmap

- **Pre-1.0 STXlib work from this audit is small.** The whole-library view
  (section 3) adds items but no large one: eight S, four S-to-M and three M,
  about 7,000 lines with tests (section 6). The recommended cut for 1.0 is
  R1 to R6, about 2,500 lines. Everything else that varies is already
  obtained (sections 2 and 4).
- **Most of the standard library is *leave*.** STXlib owns only where the
  standard leaves a result open (an order or a host behaviour), and
  governs the rest by a short list of rules (3.16), which R4 makes a check.
- **The big lever is adoption, not new code.** PlaySuite's 4,484
  transcendental calls (once R1 gives `sin` and `cos` as single
  functions) and every program's direct POSIX and Win32 file, spawn and
  console code are already covered. The roadmap should carry a
  "programs adopt STXlib" track. It is a proposal to the GUI.Forms
  coordinator; it does not edit their trees.
- **Waiting on the owner:** B-d1 (D15) and B-d2 (D8) decide the large
  families (containers, strings, ownership pointers). B-d3 and B-d4 are
  small.
- **Limits of this audit:**
  - the scan is lexical and sampled (section 0); a "none" in section 3
    means no occurrence was found, not a proof of absence;
  - three toolchain facts in section 3 are marked "to confirm" (libc++'s
    stability randomiser, its `<stacktrace>`, its floating-point
    `from_chars`); they need a look at the toolchain in use, not a run;
  - GUI.Forms' window-system hosts are out of scope (audit 3);
  - no File Manager clone exists;
  - the counts for programs on non-main branches are included only for
    paths main does not have.
