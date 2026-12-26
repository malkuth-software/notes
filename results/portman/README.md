# Portman • Qualification log

Use the [predeclared comparison](../../planning/portman/operation-design.md) to interpret a trial. The [construction specification](../../planning/portman/README.md) defines the complete task. Each result below applies only to the indicated source, compiler construction and workload.

## Reference construction · 26 December 2026

Built the unmodified LLVM 23.1.7 release with the installed Homebrew Clang 23.1.7 on the Apple M4. The release archive SHA-256 was `dad1251bcc0b96000c6dc68097b571b7de9794cb77c30c0adbd35d297de6923c`. Used CMake 4.2.1, Ninja 1.13.2, SDK 26.5, Python 3.15.2 and the [reference release configuration](https://github.com/malkuth-software/stx_build/blob/b3fe70f10806b3f34f76d665a0ce4a4ed6e21257/bootstrap/tools/rounds.py) with four jobs and one concurrent linker. The graph covered Clang, its resource headers, llc and LLD with the AArch64 and X86 targets enabled.

The compilation database listed 4,788 entries. Ninja completed 3,555 steps. The driver identified itself as Clang 23.1.7 and the resource header probe found stddef.h. These counts represent different inventories. This construction established a usable bootstrap control. It carries no comparative timing result.

| Executable | SHA-256 |
|---|---|
| clang-23 | `a6a57ad7398c3cb79c7a297c14c34ce7f6d3fd914a4ec3ecfe9e183499272536` |
| llc | `15a5c7b92d4bee4701697f65be933b31d0159f7c73e1e7207980525ac32c8d6d` |
| lld | `527491051160996c1b0dcee23ac21aa79b90947720315486cdecc75ab62cf302` |

## Integrated sources

The [first candidate](https://github.com/malkuth-software/stx_build/commit/0b2533eb01485d6a0ddcf5086cfde6ecb37328c4) combines seven changes derived from earlier repeated-read studies, five front-end changes including the STXlib physical line scanner, and three LLVM changes. The separately supplied function-order file is optional. The source-only comparison keeps placement and profile guidance off. The STXlib fork starts at `2707e8038d01bd3ae8883514b607f138d9996a8b`.
