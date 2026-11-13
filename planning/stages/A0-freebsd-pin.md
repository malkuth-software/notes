# A0: FreeBSD release pin and toolchain (proposal)

Seat sb2, 2026-11-13. A proposal for the coordinator and the owner; nothing
here is decided. Read online at the commits named below; nothing was
downloaded or built.

## Sources and citation form

| Key | Source | Commit |
|---|---|---|
| `S` | freebsd-src, branch `releng/15.2` ("15.2: Update to BETA2", 2026-11-13) | `fb9033d2876dc3ca2a2c56b68d3ce698da1a6269` |
| `S151` | freebsd-src, branch `releng/15.1` (15.1-RELEASE patch branch, last commit 2026-10-20) | `95719d8a895bf8170851e9844d9b4092b1d2b6fe` |
| `P` | freebsd-ports, `main` | `1cf3a436a19cdf321e8068223cae78979649556b` |
| `L21` | llvm-project, tag `llvmorg-21.1.8` | tag |

A citation `S:path:line` means that file and line at that commit (read
through the GitHub mirror, `raw.githubusercontent.com/freebsd/freebsd-src/<commit>/<path>`;
cgit.freebsd.org serves the same commits). The same form is used in
`A0-boot-path.md`, `A0-drivers.md` and `C-appliance-design.md`.

## 1. Where FreeBSD stands on 2026-11-13

From freebsd.org/releases and freebsd.org/security (read 2026-11-13):

| Release | Released | End of life | Base Clang and libc++ |
|---|---|---|---|
| 15.1-RELEASE | 16 June 2026 | 31 March 2027 | 19.1.7 (`S151:lib/clang/include/clang/Basic/Version.inc:1-6`) |
| 15.2-RELEASE | expected 8 December 2026 (BETA2 builds began 13 November; RC1 27 November) | 30 September 2027 (schedule page) | 21.1.8 (`S:lib/clang/include/clang/Basic/Version.inc:1-6`); libc++ `_LIBCPP_VERSION 210108` (`S:contrib/llvm-project/libcxx/include/__config:31`) |
| 14.5-RELEASE | 8 September 2026 | 30 June 2027 | not read (14 is the legacy branch) |
| stable/15 | branch | 31 December 2029 | 21.1.8 at the time of reading (`main` also 21.1.8) |

`S:sys/conf/newvers.sh:52-54` reads `REVISION="15.2"`, `BRANCH="BETA2"`. The
release tag will be `release/15.2.0`; 15.1's is `release/15.1.0`.

## 2. Options for the pin

1. **15.2-RELEASE (`release/15.2.0`), reading `releng/15.2` at a recorded
   commit until the tag exists. Recommended.** Base Clang and libc++ 21.1.8,
   one major behind our LLVM 22.1.8 pin rather than three; supported to
   30 September 2027, and stable/15 to the end of 2029. It is the first 15.x
   with the newer LLVM, and the newest Wi-Fi and Pi fixes of 15.1 are in it
   (15.1 release notes: iwlwifi, rtw88 and rtw89 from Linux 7.0; Pi 400
   xhci; Pi 3 virtual GPIO). C1 can start on 15.2-BETA images and move to
   the release image when it ships (download list, `C1-downloads.md`).
2. **15.1-RELEASE (`release/15.1.0` plus patches).** Released and stable
   today, but base Clang is 19.1.7 and it reaches end of life on
   31 March 2027, long before GUI.Forms 2.0. A re-pin would follow within
   months.
3. **stable/15 at a commit.** Newest drivers, but no release engineering,
   no binary images to start the VM from, and a moving target for citations.

Pin policy, proposed with option 1: the appliance follows FreeBSD minor
releases on the 15 branch. Each re-pin re-reads every citation in the A0 and
C documents at the new tag and records what moved; a change that alters a
design answer is reported, not absorbed.

## 3. Toolchain and how it relates to our LLVM 22 pin

Facts:
- FreeBSD can build world and kernel with an external toolchain:
  `CROSS_TOOLCHAIN` names a make file in `${LOCALBASE}/share/toolchains`,
  and "LLVM toolchain packages use the name llvm<major version>"
  (`S:share/man/man7/build.7:556-571`).
- The ports tree carries `devel/llvm22` at **22.1.8**, the exact version of
  our pin (`P:devel/llvm22/Makefile:2`), and it installs that toolchain file,
  `share/toolchains/llvm22.mk` (`P:devel/llvm22/Makefile:136-137`).
- FreeBSD can be built on macOS and Linux with `tools/build/make.py`, given
  the cross toolchain's bin directory (`S:tools/build/make.py:31-42`). Our
  integrator's M4 is a macOS host with LLVM 22.1.8; whether that install
  includes `lld` and the FreeBSD targets is **unconfirmed** (a question for
  the integrator, no download).
- libc++ 21 states support for Clang 19, 20 and 21-git
  (`L21:libcxx/docs/index.rst:135`). Clang 22 compiling against FreeBSD's
  base libc++ 21 headers is therefore outside libc++'s stated support; the
  headers reject only Clang older than 19
  (`L21:libcxx/include/__configuration/compiler.h:36`).

Three components need a toolchain decision. Options for each, recommendation
first:

**3a. Kernel, loader and the shim module.**
1. **Build all three with LLVM 22.1.8 (`CROSS_TOOLCHAIN=llvm22`, or
   `make.py --cross-bindir` on the M4). Recommended.** One compiler identity
   for everything of ours that runs below userspace, which is what the trust
   chain records (`TRUST_CHAIN.md`, toolchain identity). Risk: the 15.2 tree
   is tested with Clang 21; Clang 22 may raise new warnings under `-Werror`.
   Unknown until the integrator builds; fallback is option 2 for the stock
   parts only.
2. Build FreeBSD's parts with its in-tree Clang 21.1.8 and only our shim and
   loader changes with LLVM 22. Two compiler identities in one boot chain.
3. Use FreeBSD's release binaries for kernel and loader, build only the shim.
   Rules out the customised loader and the minimal kernel; not viable beyond
   the first VM boot.

**3b. Our hosted binaries on FreeBSD (registered services written by us,
GUI.Forms applications).** `FORWARD_PROGRAMME.md` section 4 lists "FreeBSD
libc and libc++ (FreeBSD's own system C++ library)". That pairing is now
known to put Clang 22 outside libc++ 21's support. Options:
1. **FreeBSD libc as the host C library; libc++ 22.1.8 linked statically
   inside our binaries, as in the Linux profiles. Recommended.** One libc++
   version across every profile; FreeBSD's libc++ stays the system library
   for foreign programs only. Changes the profile table's FreeBSD row (a
   coordinator edit to section 4 if accepted).
2. FreeBSD's system libc++ 21 with Clang 22: works in practice for most
   code, unsupported by libc++'s policy; each LLVM bump on either side is a
   new risk.
3. FreeBSD's system libc++ 21 with FreeBSD's Clang 21: supported, but a
   second compiler for one profile.

**3c. The supervisor on STXlib's own runtime.** No choice to make here: the
own runtime and its libc++ slice come from our LLVM 22.1.8 sources (survey
D5, D6, still open for the runtime's content), and no FreeBSD libc or libc++
is linked. Only the system-call interface of the pinned kernel is foreign.

## 4. What the pin fixes for the other documents

- Every FreeBSD citation in `A0-boot-path.md`, `A0-drivers.md` and
  `C-appliance-design.md` is at `S` (BETA2) and is re-read at
  `release/15.2.0`.
- Base OpenSSL at the pin is 3.5.9 (`S:crypto/openssl/VERSION.dat:1-6`),
  relevant to the web interface (design question 6).
- U-Boot for the Pi: ports build U-Boot 2026.10 (`P:sysutils/u-boot-master/Makefile:136`)
  with the `rpi_arm64_defconfig` board (`P:sysutils/u-boot-rpi-arm64/Makefile:6`);
  Pi firmware port version 1.20260521 (`P:sysutils/rpi-firmware/Makefile:2`).
  These are C3 pins, recorded here so they are not chosen twice.

## Unconfirmed

- Whether the 15.2 tree builds cleanly with Clang 22.1.8 (needs a build).
- Whether the M4's LLVM 22.1.8 install has `lld` and the aarch64/amd64
  FreeBSD targets needed by `make.py`.
- 15.2-RELEASE's date is a schedule, not a fact, until announced.
