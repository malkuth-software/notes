# STXlib: decision survey for the owner

Draft of 2026-11-13. The owner asked to be surveyed in detail on the
decisions this library needs, in particular where glibc, musl, the Microsoft C
runtime (UCRT) and libc++ each chose differently, with no presumed preference
and room for an approach of our own.

Each decision lists options and a recommendation; the recommendation is this
draft's, not a decision. Nothing here is decided until the owner answers, and
each answer is recorded in `decisions/` on this branch.

**On the facts.** The library behaviours below are from the libraries'
documentation and source as this draft understands them. Facts marked
*(confirm)* are less certain. Stage B0 confirms every one against the pinned
sources, with file and line, before a decision that rests on it is recorded;
a fact that does not survive is struck and the decision is reopened.

**Status, 2026-11-13 (after rounds 1-3; record:
`decisions/2026-11-13-survey-round-1.md`).**
- Answered: the name (STXlib); D1 (replace stx_auxlib; the boundary before
  GUI.Forms 1.0); D2 (FreeBSD, not Genode; a customised FreeBSD UEFI loader
  handing off directly; Pi through U-Boot's UEFI; an M4 VM from the start);
  the appliance's scope and supervisor (kernel shim plus a protected
  GUI.Forms supervisor process); the runtime split (supervisor on our own
  runtime, everything else hosted on FreeBSD's libraries); D7 (exceptions
  shadowed for developers at every ABI; release code without exceptions for
  everything ours, which for GUI.Forms comes after 1.0); D18 (all four seats
  now). Owner correction: GUI.Forms reaches 1.0 first; formal verification
  and the freestanding form are GUI.Forms 2.0.
- Superseded: D3 and D4 (Genode's licence and toolchain), and D15's
  recommendation (the type boundary now comes before 1.0).
- Later the same day (`decisions/2026-11-13-succession-and-command.md`):
  STXlib owns stx_auxlib's succession, GUI.Forms owns the use; the
  "STD::lib calls in gui.forms" thread is no longer stx_auxlib's owner and
  is not consulted (this supersedes the note under D1 below).
- Round 4, 2026-11-13 (`decisions/2026-11-13-survey-round-4.md`): the
  seats' first hand-ins. Accepted M1, M2, M4, M5, S3, S5, R, P1-P3, Q1,
  Q3-Q6, Q8, B1-1-B1-3, B2-1, B2-2 (3) and the downloads; S2 recorded
  separately; Q7 deferred. Open: S1 (to explain again), B1-4, the LLVM 23
  repin.
- Still open: D5 and D6, now only for the supervisor's own runtime; D8-D14;
  D16; D17; D19 (each download asked at the time). Phase II's design
  questions are listed in FORWARD_PROGRAMME section 7.

The text below is the survey as first put to the owner; Genode-specific
parts of D2-D4 are kept for the record.

Part A is the programme's shape. Part B is behaviour, area by area. Part C is
process.

---

## Part A: shape

### D1. Library shape and name

stx_auxlib already calls itself "the owned seam between portable code and its
platform", and its `src/hosted/` is in effect the hosted interface modules.
It also holds owned algorithms (math, BLAKE2s, precedence, voting, btree)
that are not interfaces.

- **a. Split.** A new library takes stx_auxlib's interface surface
  (`src/hosted/`, the platform-service headers) plus the new vocabulary,
  discipline, freestanding modules and runtime. stx_auxlib keeps the owned
  algorithms and builds on the new library's vocabulary.
- **b. Grow stx_auxlib.** One library; this workspace is its next phase.
- **c. A layer under stx_auxlib.** The new library holds only the vocabulary,
  discipline and freestanding runtime; stx_auxlib keeps its hosted modules.

**Recommendation: a.** It draws the line the owner drew ("an interfacing
library", "not my own standard library"): interfaces on one side, algorithms
on the other. The freestanding form then replaces exactly one library's
interface modules. Pure algorithms are also the easiest first verification
targets, and they stop depending on any host. stx_auxlib's owner is the
"STD::lib calls in gui.forms" thread; a split needs its agreement and a
migration plan, which B0 writes.

**Name.** `stxlib` is a placeholder. Options in the stx family: `stxlib`,
`stx_interface`, `stx_seam`, `stx_edge`, or a name of the owner's. No vendor
in the package name (standing rule).

### D2. The freestanding environment

The owner named a stripped-down Genode setup and kernel. Genode runs on
several kernels, including its own base-hw, NOVA and seL4, and on Linux as
ordinary processes (base-linux) for development. The earlier freestanding
direction (2026-10-27 and 2026-10-31) was a UEFI program in a VM on the M4.

**D2a. Kernel.**
- **a. base-hw,** Genode's own kernel: the shortest path to bring-up.
- **b. seL4:** its functional correctness, and for some configurations its
  binary correspondence, are published proofs. That fits the owner's
  "everything outside OS code verified" best, because the kernel would carry
  its own proof. Which seL4 configurations are proved for arm64 is
  *(confirm)*, as is how complete Genode's seL4 support is today.
- **c. NOVA:** a microhypervisor Genode Labs uses for its desktop system on
  x86 *(confirm the arm64 status)*.

**Recommendation:** bring up on base-hw, keep the kernel behind Genode's API,
and name seL4 as the target for the verified configuration once B5 runs.

**D2b. Relation to the UEFI direction.**
- **a.** Genode replaces the UEFI-direct demonstration.
- **b.** Both: a minimal UEFI-direct program as a demonstration, Genode as the
  real environment.
- **c.** Genode booted through UEFI: the UEFI work becomes Genode's boot path
  rather than a separate runtime.

**Recommendation: c.** One freestanding runtime, not two; the UEFI goal is
met by the boot path.

**D2c. Bring-up host.**
- **a.** An arm64 VM on the M4 (QEMU's `virt` machine, or VMware Fusion as
  first planned). Either is host software on the M4, which today installs
  none for experiments: an owner decision.
- **b.** The RunPod x86-64 host, under QEMU/KVM.
- **c.** base-linux in the M4's Alpine VM first (no new host software), then
  a real kernel.

**Recommendation: c, then a.** base-linux exercises our Genode environment
module on what is already there; the VM follows for the kernel.

### D3. Licensing of the freestanding image

Genode is licensed AGPLv3 with an added linking permission, and Genode Labs
offers commercial licences on request. GUI.Forms and its helper libraries are
MIT; the owner's apps are PolyForm Noncommercial 1.0.0 (2026-10-27). Whether
the linking permission covers a PolyForm program inside a Genode image needs
the permission's actual text read against PolyForm; this draft draws no legal
conclusion.

- **a.** Until it is resolved, freestanding images carry only MIT programs
  (GUI.Forms test programs, the Gallery); product licensing is decided before
  any app ships freestanding.
- **b.** Ask Genode Labs for commercial terms now.
- **c.** Avoid Genode: our own minimal root task on seL4 directly (seL4's
  kernel is GPLv2; its user-level libraries are permissively licensed
  *(confirm)*), which leaves user-space programs unaffected by the kernel's
  licence.

**Recommendation: a**, with the licence text reviewed in B0.

### D4. Toolchain for the freestanding form

Our toolchain is pinned LLVM 22.1.8. Genode traditionally builds with its own
GCC-based tool chain, and its C++ standard library port has been GCC's
libstdc++ *(confirm the current release)*. Genode's API is C++ and has
historically used exceptions *(confirm how much remains)*.

- **a.** Our components with LLVM 22 against Genode's API headers; Genode's
  own components with its tool chain. Safe only if no C++ runtime object
  (exception, RTTI, standard-library type) crosses between the two.
- **b.** Everything with Genode's tool chain, our code included (it already
  compiles under GCC's library through the per-fold libstdc++ check).
- **c.** No Genode; seL4 directly, all LLVM 22 (see D3c).

**Recommendation:** decide after B0 inspects a pinned Genode release (does it
build with Clang; does its base API still require exceptions); provisionally
**a**.

### D5. The freestanding C runtime underneath

libc++ itself includes C headers (`string.h`, `stdlib.h`, `math.h`...). In
the freestanding form something must provide them.

- **a. Our own minimal subset,** in house-style C++, exactly what libc++'s
  freestanding headers, the compiler's runtime calls and our code need:
  memory and string primitives, `abort`, the math entry points routed to
  stx_auxlib's kernels, startup. musl and LLVM's libc kept as references, with
  equivalence checks against them.
- **b. Genode's own libc,** which derives from FreeBSD's.
- **c. LLVM's libc** (llvm-libc): Apache-2.0 with the LLVM exception, same
  toolchain, designed in components, with baremetal configurations.
- **d. musl:** MIT, small, C (the strongest tool support for verification).
- **e. PDCLib:** public domain, small; DIVINE uses it inside its model.

**Recommendation: a.** It is the only option where every line is ours to
verify and the surface is exactly what is used. If B3's thesis measurement
comes out against house-style C++ for this layer, **d** becomes the fallback,
verified as C.

### D6. How much of libc++ in the freestanding form

- **a. Header-only freestanding slice:** `<type_traits>`, `<limits>`,
  `<utility>`, `<array>`, `<span>`, `<bit>`, `<atomic>`, `<new>`,
  `<concepts>`, `<cstdint>`, most of `<algorithm>`, used under libc++'s
  configuration macros; nothing from libc++'s compiled library; containers and
  strings come from our vocabulary.
- **b. Build libc++** with its optional features off (filesystem,
  localisation, threads, wide characters, random device, exceptions, RTTI:
  the build switches exist in recent libc++ *(confirm at 22.1.8)*) over the
  runtime from D5, giving `std::vector`, `std::string` and the rest.
- **c. No libc++** at all in the freestanding form.

**Recommendation: a.** The smallest surface to verify, and it matches the
boundary's rule that containers and strings crossing a boundary are ours.
**b** stays available if GUI.Forms code needs a `std::` container that has
no owned counterpart yet.

### D7. Exceptions and RTTI in the freestanding form

Owner decision 2026-10-31: exceptions and RTTI stay with the toolchain for
the mostly-freestanding phase; the UEFI prerequisite was to ship an unwinder
and the C++ ABI runtime, or to move subsystem boundaries to explicit results
first. House style already allows exceptions only at subsystem boundaries,
and the boundary already carries failures as data.

- **a.** Ship LLVM's libunwind and libc++abi in the freestanding runtime;
  code is unchanged.
- **b.** Freestanding builds use `-fno-exceptions -fno-rtti`; GUI.Forms'
  subsystem boundaries move to explicit results everywhere (a GUI.Forms
  change, for its coordinator, after 1.0).
- **c.** Explicit results at boundaries everywhere, exceptions still allowed
  inside subsystems on hosted builds only.

**Recommendation: b, staged through c.** Verification tools handle
exception-free code far better, the unwinder and ABI runtime leave the
trusted base, and the boundary design already transports failure as data.
Coupled with D4 if Genode's API throws.

### D8. Allocation semantics and the freestanding allocator

What the libraries do:

| Behaviour | glibc | musl | UCRT | macOS libc | C standard |
|---|---|---|---|---|---|
| `malloc(0)` | unique non-null | unique non-null | non-null | non-null | null or unique |
| `realloc(p, 0)` | frees, returns null | returns a small allocation *(confirm)* | frees, returns null | *(confirm)* | undefined since C23 |
| `aligned_alloc` | yes | yes | absent; `_aligned_malloc` paired with `_aligned_free`, never `free` | yes | C11 |
| Failure | rare under Linux overcommit; the OOM killer acts later | as glibc | commit charge fails early | as glibc, with compressed memory | null |
| libc++ `operator new` failure | throws `bad_alloc`; aborts without exceptions | | | | |

Options:
- **a.** Our owned buffer semantics: a zero-size request is the empty buffer
  (no allocation; its release is a no-op); there is no `realloc`, only a
  named grow operation that may extend in place when the backend can; one
  aligned allocation call pair; exhaustion is a named failure result at the
  call, and fail-fast only where a site states it cannot handle it.
- **b.** Follow the host for each.
- **c.** As **a**, but exhaustion always fails fast (simpler contracts, no
  recovery paths to verify).

**Recommendation: a.** It removes every divergence above by construction and
gives one contract to prove.

**Freestanding backend:**
- **a.** mimalloc with a Genode primitive layer (mimalloc already has
  per-platform `prim/` layers).
- **b.** Our own allocator over Genode RAM dataspaces, in proof scope.
- **c.** mimalloc first, our own later.

**Recommendation: c.** mimalloc is third-party and outside proof scope; it
is listed as an assumption until replaced or proved.

---

## Part B: behaviour, area by area

### D9. Numeric text

| Behaviour | glibc | musl | UCRT | libc++ / others |
|---|---|---|---|---|
| Locale in `strtod`, `printf` | follows `LC_NUMERIC` | minimal locale support; decimal point stays `.` *(confirm)* | follows the locale | `to_chars`/`from_chars` are locale-free |
| NaN spelling | `nan`, `-nan` | `nan`, `-nan` | `nan`, `-nan(ind)` for the default NaN *(confirm)* | `to_chars`: `nan`, `-nan` |
| Hex floats (`%a`) | normalised, shortest digits | similar | full precision digits *(confirm)* | `to_chars` hex |
| Shortest round-trip | not in `printf` | not in `printf` | not in `printf` | `to_chars` (libc++, MSVC STL and libstdc++ all Ryu-derived) |
| `long double` | 80-bit on x86-64, 128-bit quad on arm64 Linux | as glibc | 64-bit | macOS arm64: 64-bit |
| `wchar_t` | 32-bit | 32-bit | 16-bit | follows the platform |

Options:
- **a.** Locale-free always; shortest round-trip for formatting, exact
  correctly rounded parsing; NaN as `nan`/`-nan` with no payload; no
  `long double` in the vocabulary; UTF-8 only (UTF-16 only inside the
  Windows module). stx_auxlib's text seam already does most of this.
- **b.** Locale-aware formatting offered as a separate, named capability for
  user-facing numbers, beside **a**.
- **c.** Follow the host.

**Recommendation: a, with b later** if GUI.Forms needs localised number
display (that belongs with its translation work, not here).

### D10. Mathematics contract

| | glibc | musl | UCRT | Apple libm |
|---|---|---|---|---|
| Accuracy | documented per function; recent releases took correctly rounded single-precision functions from CORE-MATH *(confirm versions)* | derived from FreeBSD's msun, about 1 ulp | its own; known quirks (`tan(±inf)` gives a negative NaN, finding 11) | high, not documented as correctly rounded |
| `errno` on domain errors | sets it | *(confirm)* | sets it | does not |

stx_auxlib today: owned kernels with a proved 0.51 ulp bound for sin, cos
and tan over 2^-27 to 2^32; other functions' bounds are sampled.

- **a.** A proved bound of at most 0.51 ulp for every function.
- **b.** Correctly rounded everywhere.
- **c.** Correctly rounded for single precision (proved by exhaustive
  enumeration of all 2^32 inputs against a correct reference, which is a
  proof), proved 0.51 ulp for double.

In every option: no `errno`, floating-point exception flags are not part of
the contract, and FMA differences stay logged per the standing FMA note.

**Recommendation: c.** It is achievable now, and exhaustive enumeration is
real proof for float. Correct rounding for double is a later choice once
the speed cost is measured against the 2x ceiling.

### D11. Threads

| Behaviour | glibc | musl | Windows | macOS |
|---|---|---|---|---|
| Default thread stack | `RLIMIT_STACK`, usually 8 MiB | 128 KiB | 1 MiB reserve from the image header | 512 KiB for secondary threads |
| Minimum stack | large on arm64 (finding 20) | small | | |
| Thread-local destructors | at thread exit; order across libraries unspecified | | interacts with DLL unload | |
| Mutex recursion | undefined for the default type | as glibc | SRW locks: not recursive | as glibc |

- **a.** Every thread is created with an explicit stack size and a guard
  page; no default exists. No thread-local storage with a non-trivial
  destructor in our code; per-thread state is an explicit context. Recursive
  locking is a defect, trapped in check builds. Waits take a named
  predicate (no lambdas).
- **b.** As **a**, but with a documented library default stack size (say
  1 MiB) for callers that do not choose.
- **c.** Follow the host.

**Recommendation: b**, with the default stated in the API.

### D12. Clocks, time zones and calendars

| Behaviour | Linux (glibc, musl) | Windows | macOS |
|---|---|---|---|
| Monotonic clock during suspend | `CLOCK_MONOTONIC` stops; `CLOCK_BOOTTIME` continues | QPC behaviour *(confirm)* | `mach_absolute_time` stops; `mach_continuous_time` continues |
| Zone data | tzdata files (`TZ`, `/etc/localtime`); musl also POSIX `TZ` strings | registry zones, different identifiers and less history; IANA data via ICU on recent Windows *(confirm)* | tzdata |

- **a.** Two named clocks, "interval" (stops in suspend) and "elapsed"
  (continues), each reporting whether this host supports it. Zones come from
  an owned IANA database compiled into the library; the host supplies only
  the zone's name. Identical local times on every host and in the
  freestanding form.
- **b.** As **a** for clocks; zones from the host through a capability.
- **c.** UTC only in the freestanding form; host zones elsewhere.

**Recommendation: a.** Determinism is a standing requirement, and host zone
data differs. Cost: the database's size, and an update policy (IANA
publishes several releases a year).

### D13. Files and paths

| Behaviour | Linux | Windows | macOS |
|---|---|---|---|
| Replace by rename | atomic | `MoveFileExW` replace is not guaranteed atomic; newer POSIX-semantics rename *(confirm version)* | atomic |
| Durability | `fsync` reaches the device; the directory needs its own `fsync` for a rename | `FlushFileBuffers` | `fsync` does not guarantee media; `F_FULLFSYNC` does |
| Text mode | none | the CRT translates CRLF in text mode | none |
| Names | bytes, not necessarily UTF-8 | UTF-16, possibly with unpaired surrogates | UTF-8; APFS preserves but compares normalisation-insensitively |

- **a.** Binary I/O only. Named durability levels (none, ordered, durable
  including the directory). Atomic replace as a capability that reports
  whether it is atomic on this host. Paths stay the owned UTF-8 type; host
  names that are not valid Unicode are carried losslessly (WTF-8 for
  Windows' unpaired surrogates, an escape for invalid POSIX bytes).
- **b.** As **a**, but reject non-Unicode host names instead of carrying
  them.
- **c.** Follow the host.

**Recommendation: a.** Rejecting names would make some real files
unreachable; carrying them losslessly keeps the type honest.

### D14. Error model and failure policy

| Behaviour | glibc | musl | Windows | macOS |
|---|---|---|---|---|
| Error channel | thread-local `errno` | thread-local `errno` | `GetLastError`, `NTSTATUS`, CRT `errno` | thread-local `errno` |
| Numeric values | Linux values | Linux values | different | BSD values (differ from Linux) |
| Messages | glibc text | musl text | CRT text | Apple text |

The status-review thread (2026-11-13) set the shape: catch at the edge,
record, carry across as a value, rebuild on the other side.

- **a.** One error record: our closed set of kinds; our code; the foreign
  code as a separately typed datum (OS family plus value), never compared
  with ours; the operation; an optional captured trace. Message text is for
  people and is never parsed. Allocation failure follows D8.
- **b.** As **a**, with message text carried from the host.
- **c.** Map foreign codes to ours and drop the originals.

**Recommendation: a.** Dropping the foreign code loses diagnosis; carrying
host text breaks determinism of anything that shows it.

### D15. Owned vocabulary at GUI.Forms' boundary, and when

The divergence audit's C++-library findings (container layout, `noexcept`
moves, short-string size, `std::function`, `unique_ptr` layout, ABI tags,
out-of-line atomic wait) all arise because `std::` types or behaviours cross
our boundary or our tests.

- **a.** GUI.Forms adopts the owned vocabulary at its public C++ surface in
  1.1, as part of the "epistemic conquest" goal; until then the vocabulary is
  built and proved here, and the C ABI (already free of `std::` types) uses
  the error record.
- **b.** Earlier, inside the C ABI implementation only, before 1.0.
- **c.** Never at the C++ surface: the C ABI plus C++ wrappers is the stable
  surface, and the C++ API may keep `std::` types.

**Recommendation: a.** It keeps the owner's order (1.0 first) and the
owner's 1.1 goal. Owned types stay inside where measured paths justify them,
matching the 2026-11-02 decision (named allocation calls now,
allocator-aware containers only on measured paths).

### Further behaviour areas (no decision needed unless the owner wants one)

- **Startup and teardown.** Static initialisation order across translation
  units is unspecified; `exit` runs `atexit` handlers while other threads may
  still run (glibc); DLL unload order adds more on Windows. Proposed: no
  static constructors or destructors with effects in our libraries; one
  explicit initialise and shutdown sequence; process exit through stx_auxlib's
  one owned path.
- **Atomics and waiting.** Atomics wider than the hardware supports fall back
  to locks in a separate library on GCC targets; libc++ implements wait and
  notify out of line, differently per build (finding 12). Proposed: only
  always-lock-free sizes (checked at compile time); our own wait and notify
  over futexes, `WaitOnAddress`, macOS's public wait-on-address call
  *(confirm availability on macOS 14)*, and Genode's primitives.
- **Hardening.** glibc's `_FORTIFY_SOURCE`, libc++'s hardening modes and
  MSVC's `/GS` and iterator debugging all differ. Proposed: validation of
  foreign input is part of the contract and always on; internal invariants
  are proved rather than checked at run time; sanitizer and integer-check
  builds continue as now.
- **Random.** Settled in stx_auxlib (owner, 2026-10-31).
- **Signals and console events.** Settled in stx_auxlib's events and
  capabilities modules.

---

## Part C: process

### D16. Verification tools and the label "verified"

- **a.** Choose from B3's measurements (VERIFICATION_PROGRAMME section 3).
  Provisional roles: ESBMC for C++ bodies, CBMC for the C-level runtime and
  contract-based modular proofs, GenMC for weak-memory concurrency, Lean 4
  for algorithm proofs, Gappa or Sollya for numeric bounds.
- **b.** Commit to one engine now (ESBMC) and add others only on need.

The label: **"verified" means P0 and P1 with no unproved bound**; P2-P4 are
named separately.

**Recommendation: a**, and the label as stated.

### D17. Trust chain scope

- **a.** T1 and T2 required for every release build (ours and GUI.Forms'
  once it adopts); T3 as a pilot. Certified builds turn off the machine
  outliner and link-time optimisation; identical-code folding is allowed and
  recorded.
- **b.** T1 only for now.
- **c.** As **a**, but keep LTO and check the chain at the LTO unit.

**Recommendation: a.** T2 is cheap and is what catches insertion inside a
routine in practice; LTO can come back under **c** once the checker handles it.

### D18. Seats and start

Four seats (`sb1` interfaces, `sb2` freestanding, `sb3` verification, `sbi`
integrator and standby) plus this workspace's coordinator. They count against
the owner's worker budget (today: five GUI.Forms workers plus one per
product).

- **a.** All four start once D1-D7 are answered.
- **b.** `sb1` and `sb3` first (vocabulary and the tool evaluation); `sb2`
  when B1's gate is recorded.
- **c.** One seat until B0 is done.

**Recommendation: b.**

### D19. Downloads to approve

Each is asked separately at the time, with file, source and size. Some may
already be on the M4 (the LLVM sources used to build the pinned runtime).

- LLVM 22.1.8 sources: libc++, libc++abi, libunwind, compiler-rt builtins,
  LLVM libc (references and the freestanding slice);
- musl, at a pinned release (reference);
- a pinned Genode release; the chosen kernel (base-hw is in Genode's tree;
  seL4 separately);
- ESBMC, CBMC, GenMC, DIVINE, cpp-verify (evaluation in B3);
- Lean 4, Gappa, Sollya (as B3 and B7 need them);
- an emulator for D2c, if chosen (host software on the M4).
