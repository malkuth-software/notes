# stx_boundary: forward programme

Draft of 2026-11-13, written from the owner's brief of that day. `stx_boundary`
is a working name (decision D1). Where this file says "the owner wants" it
quotes or restates the owner's brief; where it says "proposed" it is this
draft's design, open to the owner. Open choices are numbered D1-D19 in
`DECISION_SURVEY.md` and are not assumed here.

## 1. What the owner asked for

- **Not our own standard library.** An interfacing library that protects
  GUI.Forms from the outside world.
- **Every interface is foreign,** and the library protects the client from us
  as well as us from the host. This continues the status-review thread's last
  exchange (2026-11-13): once every type that crosses our boundary is our own,
  the standard library underneath stops mattering at the boundary;
  exceptions cross as data, not as native unwinding; memory is freed by
  whoever allocated it.
- **Native to GUI.Forms.** GUI.Forms should need minimal work to take on this
  discipline: the library supplies it, GUI.Forms consumes it.
- **Interface modules:** one for each operating-system family, and one
  freestanding.
- **The freestanding form:** a compilation profile in which a stripped-down
  Genode setup and kernel bootstrap a GUI.Forms program runtime as its own
  operating environment. It needs freestanding standard-library capabilities,
  extracted to some degree from libc++.
- **Performant and pragmatic:** equivalent to the major libraries where it
  overlaps them, without all their features. "We are not reinventing the
  wheel. We are adding a tire."
- **Formal verification of everything outside operating-system code,**
  support libraries first, then GUI.Forms. The owner's working thesis is that
  house-style code, with minimal polymorphism and uncertainty, is
  intrinsically easier for an engine to verify than most projects' code.
- **A trust chain that does not depend on trusting the compiler** (the owner's
  approach to "trusting trust"): `TRUST_CHAIN.md`.
- **The owner wants to be surveyed** on where glibc, musl, the Microsoft C
  runtime and libc++ each chose differently, with no presumed preference and
  room for an approach of our own: `DECISION_SURVEY.md`.

## 2. What exists already

**stx_auxlib** (malkuth-software/stx_auxlib, main 08c8132) is already "the
owned seam between portable code and its platform":

- public headers name no platform type; `src/hosted/` implements the surface
  over the C++ standard library and the host, and a freestanding
  implementation would replace it whole;
- seams done: memory (mimalloc v3.5.3 behind named calls; host malloc under
  sanitizers; the allocation tag check mode), thread pool, threads, clocks,
  calendar, text formatting and parsing (locale-free), files, paths (owned
  UTF-8), environment, process, console, random (named frozen algorithms,
  entropy fails closed), capabilities, children, desktop, terminal, events;
- owned algorithms: math kernels with a proved sin/cos/tan reduction
  (certificate tool, 94 certified cases), BLAKE2s, the precedence chain,
  Preference Ranked Voting, stx_btree;
- verification today: six builds per change (plain, secure, UBSan,
  ASan+UBSan, TSan, integer checks) and the 2x performance ceiling;
- owner decisions of 2026-10-31 recorded in its README, including:
  exceptions and RTTI stay with the toolchain during the mostly-freestanding
  phase; desktop services are named capabilities that report themselves
  unsupported; consumers' own platform files are sealed there, GUI.Forms'
  host adapters are not.

**The allocator ownership-boundary model** (owner, 2026-11-02): our memory
never crosses into foreign freeing and we never free foreign memory; each
foreign boundary takes an allocator hook or never takes ownership; no
process-wide override.

**The standard-library divergence audit** (projects
`desks/coordinator/STDLIB_DIVERGENCE_AUDIT.md`, 18 findings plus 2) and the
GUI.Forms 1.1 stretch goal built on it (`GOALS_1.1.md`): where libc++,
libstdc++, the MinGW/UCRT runtime and the MSVC STL diverge, GUI.Forms defines
the behaviour itself. GUI.Forms 1.0 comes first.

**The earlier freestanding direction** was a UEFI program in a VM on the M4
(owner, 2026-10-27 and 2026-10-31: own malloc, freestanding libm, a libc and
libc++ audit). The Genode form is newer; D2 asks how the two relate.

## 3. Where it works

| Profile | C library underneath | C++ library underneath | Status |
|---|---|---|---|
| macOS 14+ (arm64, x86-64) | Apple libc | pinned LLVM 22 libc++ | hosted |
| Linux, glibc (arm64, x86-64) | glibc | libc++ inside our binaries; libstdc++ for consumers of a C++ API | hosted |
| Linux, musl (Alpine) | musl | as above | hosted |
| Windows (x86-64, arm64 later) | UCRT (MinGW-w64 CLANG64; MSVC later) | static libc++ | hosted |
| FreeBSD | FreeBSD libc | libc++ | stretch |
| Freestanding on Genode | none of the host's: our runtime subset | our freestanding subset, drawn from libc++ | new |
| Freestanding on a hosted test bed | our runtime subset, in an ordinary process | as above | proposed (section 6, stage B4) |

The last row is a proposed device: the freestanding runtime is built and
tested as an ordinary process on the M4 (linked with `-nostdlib` against our
own runtime, with a few system calls as its only contact with the host)
long before Genode boots, so its tests and proofs do not wait on bring-up.

## 4. What it delivers

1. **The vocabulary of the boundary.** Owned types with a layout we define,
   for everything that crosses a boundary: views and owned buffers, UTF-8
   strings, owning handles, identities, results and error records, named
   callback targets with context. They are what GUI.Forms' public and C ABI
   surfaces would carry instead of `std::` types (D15 asks when).
2. **The foreign-interface discipline as a library.** Call gates that catch at
   the edge and turn a failure into our error record; callback trampolines
   with revocation and a stated execution context; validation before use of
   everything a foreign party hands us; allocation ownership tags. This is
   house-style section 2 made into code GUI.Forms calls instead of re-deriving
   per subsystem.
3. **Interface modules.** Hosted: POSIX (glibc, musl, macOS, FreeBSD) and
   Windows (UCRT). Freestanding: the Genode environment. Each capability
   reports itself supported or not; no portable semantic encodes one
   platform's assumptions (GUI.Forms' GIVEN rule).
4. **The freestanding runtime.** The C and C++ support subset a GUI.Forms
   program needs with no host library: memory primitives, the compiler's
   runtime helpers, startup and static initialisation, thread-local storage,
   atomics, operator new and delete over our allocator, and a freestanding
   slice of libc++ (D5, D6, D7).
5. **Settled behaviour where the major libraries disagree.** For each area in
   the survey, one defined behaviour, cited against the libraries' choices,
   with a conformance or equivalence check (house style section 8).
6. **Proofs.** A proof report per module: what is proved, under which bounds
   and assumptions, with which tool (`VERIFICATION_PROGRAMME.md`).
7. **A trust certificate per build.** The correspondence chain from source to
   image (`TRUST_CHAIN.md`).

What it does not deliver: a general-purpose libc or C++ standard library for
other programs; iostreams, locales, `wchar_t` text, or dynamic loading in the
freestanding form; a process-wide replacement of anyone's allocator.

## 5. Proposed architecture

```
client program ──calls──▶ GUI.Forms (core, controls, hosts, C ABI, C#)
                               │ uses only the boundary vocabulary
                               ▼
                    stx_boundary  (the tire)
   include/stx_boundary/   vocabulary, error records, capability declarations
   src/core/               call gates, trampolines, ownership tags, validation
   src/hosted/posix/…      glibc · musl · macOS · FreeBSD
   src/hosted/windows/     UCRT
   src/freestanding/genode/  Genode sessions behind the same capabilities
   runtime/                freestanding C and C++ subset (freestanding only)
                               │
           ┌───────────────────┴──────────────────┐
     host libc / libc++ / OS               Genode + kernel (D2)
        (foreign, hosted)                  (foreign, freestanding)

stx_auxlib: owned algorithms (math, hashing, btree, random generators,
            text formatting cores, calendar arithmetic) over the vocabulary
```

Proposed rules that make the boundary checkable rather than conventional:

- **System calls only in interface modules.** No translation unit outside
  `src/hosted/` and `src/freestanding/` includes an OS header or contains a
  system-call instruction. The trust chain checks this on the compiled output
  (`TRUST_CHAIN.md`, tier T2), so the rule holds for the binary, not only the
  source.
- **One error record format** at every boundary: kind, our code, the foreign
  code as a separately typed datum (never confused with ours: house style
  section 3), the operation, and an optional captured trace. The C ABI and
  the C# layer rebuild exceptions from it.
- **Capabilities, not ambient authority.** A module receives the capability
  it uses (files, clock, entropy, surface, process) instead of reaching for a
  global. In the freestanding form these map onto Genode sessions, which are
  themselves capabilities, so the model is the same on both sides.
- **No type erasure at the boundary.** A callback is a named target plus
  context (house style sections 5 and 7), never `std::function`.

D1 asks whether this is a new library split from stx_auxlib, stx_auxlib grown
into it, or a new layer under stx_auxlib. The diagram shows the proposed
split: interface modules and vocabulary move to the boundary library,
algorithms stay in stx_auxlib.

## 6. Stages and gates

Each stage starts only when its dependencies' gates are recorded in
`results/` on this branch. Effort is bounded in work units, not wall-clock.

| Stage | Work | Depends on | Gate (recorded measurement) |
|---|---|---|---|
| **B0 Survey and audit** | Answer the decision survey. Confirm each divergence fact in the survey against pinned sources, with file and line. Inventory every outward call GUI.Forms and stx_auxlib make. | owner answers D1-D7 | Survey decisions recorded; each fact cited or struck |
| **B1 Vocabulary and discipline** | Owned boundary types, error record, call gates, trampolines with revocation, ownership tags (from stx_auxlib's design). Hosted only. | B0 | One GUI.Forms seam prototype (the C ABI error path) carries no `std::` type; conformance and death tests pass in the six-mode matrix |
| **B2 Hosted interface modules** | stx_auxlib's `src/hosted/` reorganised into per-family modules, with capability reporting; Linux musl and glibc as separate checked profiles. | B1, D1 | Full suite on the M4 (six modes), the Alpine VM, Linux CI and Windows CI; performance within the 2x ceiling |
| **B3 Verification pipeline** | Tool evaluation over a fixed set of functions; the proof report format; the house-style verifiability measurement. | B1 (code to prove), D16 | First module fully proved at P0-P1; the thesis measurement recorded, whatever it shows |
| **B4 Freestanding runtime on a hosted test bed** | The C subset and freestanding C++ slice; startup, TLS, atomics; built `-nostdlib` and run as a process on the M4. | B1, D5-D8 | stx_auxlib's algorithm tests and B1's tests pass on the runtime; no host library symbol linked (checked) |
| **B5 Genode bring-up** | Genode environment and kernel per D2-D4; capabilities mapped to Genode sessions (timer, RAM, ROM, framebuffer or GUI session, input). | B4, D2-D4 | A headless GUI.Forms test program runs; then one Gallery page presents to the Genode framebuffer (BGRA8) |
| **B6 Trust chain T1-T2** | Routine inventory, call-graph and system-call correspondence, section map; certificates for our builds on the M4 and CI. | B2, D17 | Certificates for stx_boundary and stx_auxlib; planted negative controls (an extra routine, an extra system call, an altered section) all caught |
| **B7 Support libraries proved** | P0-P2 over stx_boundary, stx_auxlib, stx_btree; then a handoff plan for GUI.Forms core modules in dependency order. | B3 | Proof report complete for the support libraries; the remaining assumptions listed |
| **B8 Translation validation pilot** | Tier T3 on leaf routines of the proved core. | B6, B7 | Validated routines listed with flags and tool versions |

GUI.Forms is touched only by its own coordinator, and only after its 1.0
work: GUI.Forms consumes this library as a pinned dependency, as was decided
for stx_auxlib. B1's prototype seam is written here against a GUI.Forms
snapshot and handed over as a proposal.

## 7. House style in this library

The eleven sections apply in full. Where this library leans on them hardest:

- **1 Memory:** owned boundary types; the allocator ownership model; tags in
  check builds; no allocation in call gates.
- **2 Failure and foreign interfaces:** the library's purpose. Entry-point
  types are taken from declarations, never retyped (the lifetime checker's
  rule), which matters doubly for Genode's C++ API and the kernel ABI.
- **3 Types:** OS error codes and ours are distinct types; byte offsets and
  character positions stay apart in the UTF-8 types.
- **4 Authority:** capabilities; stale identities rejected; revoked callbacks
  stopped.
- **5 Callbacks:** trampolines state event order, reentrancy and revocation.
- **7 Abstractions:** no type erasure, no universal callable, no speculative
  portability layer: an interface module exists only for a platform we
  build and test.
- **8 Kernels and 9-11 spelling:** as in GUI.Forms.

Proposed additions for verification (to be raised in the notes repository
against `HOUSE_STYLE.md`, not assumed): every loop states its maximum
iteration count or carries an invariant; no recursion without a stated depth
bound (the bounded-recursion branch already merged on notes main); function
pointers only in named capability tables; inline assembly and `volatile`
only inside interface modules.

## 8. Epistemic rules for this programme

- **Prove, do not sample** (owner, 2026-11-02). Exhaustive enumeration of a
  whole input domain (all 2^32 floats, say) against a correct reference is a
  proof; a random subset is not.
- **State choices as choices.** The owner's per-item decisions and this
  programme's tuning are labelled as such, never as general truths.
- **No measurement, no claim.** "Fast", "verified", "equivalent" each name
  the measurement or proof behind them.
- **The thesis is a hypothesis.** "House style is more verifiable" is
  measured in B3 by the fraction of functions the engine proves without
  manual annotations, against the corresponding functions of musl or libc++
  under the same tool and bounds. Either result is recorded.
- **Negative results are kept** in `results/`.

## 9. Seats

| Seat | Role | Track file (projects) | Stages |
|---|---|---|---|
| coordinator | the session in `~/Developer/stx_boundary_workers` | `desks/stx_boundary/STATE.md` | all; folds and lands |
| `sb1` | interfaces: vocabulary, discipline, hosted modules | `tracks/stx_boundary/interfaces.md` | B1, B2 |
| `sb2` | freestanding: runtime, Genode environment | `tracks/stx_boundary/freestanding.md` | B4, B5 |
| `sb3` | verification and trust chain | `tracks/stx_boundary/verification.md` | B3, B6, B7, B8 |
| `sbi` | integrator and standby (builds on the M4) | `tracks/stx_boundary/integrator.md` | every batch |

No seat starts before the owner answers D1-D7 and D18 (B0's gate).
