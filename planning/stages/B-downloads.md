# Stages B1 and B2: downloads to ask the owner

Draft of 2026-11-13 by seat sb3. Nothing below has been downloaded. Each
item is for the coordinator to ask the owner (D19: each download asked
with file, source and size). Sizes are the byte counts the sources
reported on 2026-11-13 (GitHub release API, or the server's
`Content-Length`); a size marked *unconfirmed* could not be read without
downloading. Every file is to be checked against its published hash or
signature where one exists, and recorded in `PROVENANCE.md`.

Status, revised 2026-11-13: the coordinator reports the B1 items approved
and fetched by sbi to `/Volumes/Storage/stxlib_workers/` (ESBMC 8.6 and
CBMC 6.11.0 by Homebrew, cpp-verify 0.1.1 with its `.sha256`, cvc5 1.4.2,
the GenMC v0.20.0 source, libffi, musl 1.2.6 with its `.asc`, RFC 7693).
With every control dropped (thesis decision), **items 8, 9 and 10 are no
longer needed by B1**: musl 1.2.6 (item 8) was fetched for control M and
can be kept or removed as the coordinator prefers; item 9 is withdrawn with
B1-4; item 10 is not needed. Decision B1-1 = 1: proofs run natively on the
M4 (macOS arm64). DIVINE is out (B1-2 = 1). cpp-verify's licence was read
before use: Apache License 2.0 with LLVM Exceptions (`LICENSE.TXT`; README
at v0.1.1, line 213); its bundled Z3 is MIT.

## 1. B1: needed now

| # | Tool, version | File | Source | Size (bytes) | Why |
|---|---|---|---|---|---|
| 1 | ESBMC 8.6 | `esbmc-macos.zip` | https://github.com/esbmc/esbmc/releases/download/v8.6/esbmc-macos.zip | 12,940,049 | primary C++ bounded model checker and k-induction (rows 01-21, 24). Its architecture and whether it needs other libraries are *unconfirmed* until opened; the size suggests it links shared libraries. Fallback A: the Homebrew bottle `esbmc` 8.6 (arm64), which pulls `llvm@22`, `z3`, `bitwuzla`, `boost`, `fmt`, `gmp`, `python@3.15`, `yaml-cpp` (sizes *unconfirmed*). Fallback B, for a Linux arm64 host: `esbmc-linux-armv8.zip`, 225,194,817 |
| 2 | CBMC 6.11.0 | Homebrew bottle `cbmc` 6.11.0, `arm64_tahoe` or `arm64_sequoia` (by the M4's macOS) | https://ghcr.io/v2/homebrew/core/cbmc/blobs/sha256:3fb094c69d4a877d89c3471c0c0adff0526220261e593f7ffb6f13d4224129f8 (tahoe) | *unconfirmed* (the registry needs a token to report it) | C model checker with contracts and loop invariants (rows 01-21, 24; the C controls). CBMC publishes no macOS release file; the formula has no runtime dependencies. Fallback for Linux arm64: `ubuntu-24.04-arm64-cbmc-6.11.0-Linux.deb`, 70,811,094, from https://github.com/diffblue/cbmc/releases/tag/cbmc-6.11.0 |
| 3 | cpp-verify 0.1.1 | `cpp-verify-0.1.1-llvm23.1.3-macos-arm64.tar.xz` and its `.sha256` | https://github.com/SwayamInSync/cpp-verify/releases/download/v0.1.1/cpp-verify-0.1.1-llvm23.1.3-macos-arm64.tar.xz | 60,624,816 (+ 113) | contract-based C++ verifier with Lean export, evaluated on the rows it can express. GitHub does not identify its licence (the repository is an LLVM fork with `LICENSE.TXT`); the licence must be read before use |
| 4 | GenMC 0.20.0 | source archive of tag `v0.20.0` (commit `fab5bba7d9efaf76990227c2f59d62c11c7ea2a3`) | https://github.com/MPI-SWS/genmc/archive/refs/tags/v0.20.0.tar.gz | *unconfirmed* (served without a length; the repository is about 3.4 MB by GitHub's count) | weak-memory model checker for rows 22-23 (RC11, IMM). Apache-2.0. Built on the M4 by the integrator against the pinned LLVM 22.1.8 (GenMC supports LLVM 19-22); needs CMake and libffi, either of which may be a further download if the M4 lacks it (the coordinator to check) |
| 5 | Bitwuzla 0.9.1 | `Bitwuzla-macOS-arm64-static.zip` | https://github.com/bitwuzla/bitwuzla/releases/download/0.9.1/Bitwuzla-macOS-arm64-static.zip | 5,505,266 | second SMT solver for ESBMC (two solvers from different code bases). Only if item 1's build does not include it |
| 6 | cvc5 1.4.2 | `cvc5-macOS-arm64-static.zip` (the non-GPL build) | https://github.com/cvc5/cvc5/releases/download/cvc5-1.4.2/cvc5-macOS-arm64-static.zip | 37,282,692 | second solver for cpp-verify's portfolio and CBMC's SMT back end |
| 7 | Z3 | `z3-5.4.1-arm64-osx-13.3.zip` | https://github.com/Z3Prover/z3/releases/download/z3-5.4.1/z3-5.4.1-arm64-osx-13.3.zip | 54,265,670 | only if items 1 or 2 need an external Z3 (cpp-verify has Z3 4.13.4 built in) |
| 8 | musl 1.2.6 source | `musl-1.2.6.tar.gz` and `musl-1.2.6.tar.gz.asc` | https://musl.libc.org/releases/musl-1.2.6.tar.gz | 1,082,499 (+ signature) | control M sources for the thesis measurement (B1 section 5.2), lifted verbatim into harnesses |
| 9 | musl 1.2.5 source | `musl-1.2.5.tar.gz` and `.asc` | https://musl.libc.org/releases/musl-1.2.5.tar.gz | 1,080,786 (+ signature) | the known-defect control (CVE-2025-26519 in `iconv`), only if decision B1-4 (a) |
| 10 | libc++ at llvmorg-22.1.8 | `llvm-project-22.1.8.src.tar.xz` (+ `.sig`) | https://github.com/llvm/llvm-project/releases/download/llvmorg-22.1.8/llvm-project-22.1.8.src.tar.xz | 167,061,596 (+ 119) | control L sources. **Probably already on the M4** (the pinned runtime is built from these sources); the coordinator to check before asking |
| 11 | RFC 7693 | `rfc7693.txt` | https://www.rfc-editor.org/rfc/rfc7693.txt | *unconfirmed* (small text) | the BLAKE2s reference code for row 17's P2, copied into the repository as a reference file |

Not proposed: DIVINE 4.4.2 (`divine-4.4.2.tar.gz`, 38,209,230, from
https://divine.fi.muni.cz/download/divine-4.4.2.tar.gz, released
2020-02-01; static binaries for Linux x86-64 only, size *unconfirmed*),
left out by decision B1-2 = 1.

## 2. B2: later, listed for planning only

Not to be asked until B2's code is written:

| # | Tool, version | File | Source | Size (bytes) | Why |
|---|---|---|---|---|---|
| 12 | GNU binutils 2.47 | `binutils-2.47.tar.xz` (+ `.sig`) | https://ftp.gnu.org/gnu/binutils/binutils-2.47.tar.xz | 29,034,716 | second disassembler (`objdump`), second demangler (`c++filt`), second assembler (`as`) for ELF arm64; built by the integrator (on the M4 for raw-byte disassembly, and in the Linux VM). Alternative to ask instead: Alpine 3.24's `binutils` package inside the VM (size unconfirmed) |
| 13 | Zydis 4.1.1 | source archive of tag `v4.1.1` | https://github.com/zyantific/zydis/archive/refs/tags/v4.1.1.tar.gz | *unconfirmed* | third, independent x86-64 decoder; **deferred with x86-64 (B2-2 = 3)**, to CI |

GCC for the second build of the checker (B2 section 3.2 and 6): Alpine
3.24's `gcc` package in the Linux VM, a download to be asked when B2's code
is written (size unconfirmed).

## 3. Totals

Unconditional B1 items with known sizes (1, 3, 6, 8): about 112 MB. With
the conditional solvers (5, 7): about 172 MB. Plus the CBMC bottle and the
GenMC archive, whose sizes could not be read (unconfirmed;
the coordinator can read them when asking). Item 9 adds about 1 MB if B1-4 (a); item 10 (167 MB) is likely
not needed.
