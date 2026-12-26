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

## First candidate construction · 26 December 2026

All 15 selected changes applied. The seeded release build completed 3,556 of 3,556 Ninja steps, including the new physical line scanner. The build log had no compiler warnings. The executable retained the external token annotation predicate and contained the hidden line-batch function. Its dynamic dependencies were libc++ and libSystem. The separately built STXlib service does not form part of this first binary.

| Product or input | SHA-256 |
|---|---|
| Verified stock source inventory under the common recipe | `93506001d26d99099a3dd30befef3f2654d80ff224d4ef8564d89cd501bb953c` |
| Candidate LLVM source inventory under the common recipe | `20d01d880233406384dd6b56606ed669e4fe9bbb82a523f44410e88e6926b7b0` |
| clang-23 | `063a2fd0afa1b4a58c3825a6de9f75f4e162d09d2bb11f55c1b4d4c4f23b457e` |
| llc | `ace441e214e88c7c6dd3da6004b2bcafb389e3134095bff731a992a214b98da2` |
| lld | `2ffb5c4b21b7c217cfef19f6f5cbfdffd436da5cefcf0d7b8e5468f9c08787dd` |

The seed was the same Homebrew compiler used for the reference construction. Neither elapsed construction time measures Clang3 compiling Clang. The additional link input, changed headers and clean compiler construction are intentionally different workloads.

### Scanner checks

Compiled the [line oracle](https://github.com/malkuth-software/stx_build/blob/0b2533eb01485d6a0ddcf5086cfde6ecb37328c4/portman/tests/lines.cpp) in C++20 and the [identifier oracle](https://github.com/malkuth-software/stx_build/blob/0b2533eb01485d6a0ddcf5086cfde6ecb37328c4/portman/tests/identifiers.cpp) in C++17. Each ran once with native Arm64 lanes and once with the scalar fallback, both at O3 and at O1 with address and undefined-behavior sanitizers, frame pointers and recovery disabled. All eight executables exited successfully. Each line run checked 343,655 cases over 686,897 calls. The identifier test varied every byte in every lane at every alignment and every 16-bit termination mask. These checks concern the component algorithms alone.

### Initial compatibility tests

The [behavioral oracle](https://github.com/malkuth-software/stx_build/blob/c2458f2e378189f99b554580213b210e64805df6/portman/behavior.py) ran 98 invocations with the two seed-built drivers identified above. It checked expected behavior on each side as well as comparing the two. All 53 comparisons matched and all 28 expected rejection cases were rejected as specified. The [machine record](behavior0.json) covers 56 artifacts and eight cross-reads. Both compilers read precompiled headers and C++20 modules written by either compiler. Tests included diagnostics, argument expansion, driver modes, dependencies and code generation for AArch64 and x86-64. These tests do not cover the entire language or all host configurations.

The [static library consumer](https://github.com/malkuth-software/stx_build/blob/c2458f2e378189f99b554580213b210e64805df6/portman/tests/base.cpp) also ran successfully with stock headers and libraries, candidate headers and libraries, and stock headers against the candidate libraries. This checks the tested token symbol and vector operations. It does not establish compatibility with every plugin.

### Unit suites and repeatability

The [test correction](https://github.com/malkuth-software/stx_build/commit/8970f17) replaced an invalid call to Module::front with a checked dereference of its first iterator. The first unit build had failed to compile that test. The new [source verification](verified-change.json) changes just that test file. The compiler implementation remains the one built above.

[All three suite runs](unit-counts.json) are retained. The [complete rerun](summary.json) of the four affected suites reported the counts below. The eight Portman-specific tests were also run as a focused group. They are included in the complete counts.

| Suite | Passed | Skipped | Disabled | Portman tests |
|---|---:|---:|---:|---:|
| LLVM ADT | 2,152 | 0 | 3 | 1 |
| LLVM IR | 875 | 0 | 0 | 2 |
| Clang Basic | 116 | 3 | 0 | 3 |
| Clang combined | 27,143 | 8 | 6 | 2 |
| Total | 30,286 | 11 | 9 | 8 |

Two earlier runs require separate treatment.

1. The supervisor supplied a private module-cache path. The upstream [default-path test](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/clang/unittests/Driver/ModuleCacheTest.cpp#L20-L26) expects a path with the default suffix. The driver used the supplied path verbatim. Unsetting the override and isolating the home directory made that test pass unchanged.
2. The next run reported a different inferred indentation for an event in [TimeProfilerTest.ConstantEvaluationC99](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/clang/unittests/Support/TimeProfilerTest.cpp#L590-L609). The fixture [infers nesting](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/clang/unittests/Support/TimeProfilerTest.cpp#L168-L244) from endpoints quantized to microseconds. Two spans can appear nested when their boundaries round together. A passing full rerun does not resolve that ambiguity.

We linked the same unmodified profiler test against each library set, then ran four groups of 1,000 repetitions in stock, Portman, Portman, stock order. Stock failed 882 and 905 times, or 1,787 of 2,000. Portman failed 882 and 896 times, or 1,778 of 2,000. [Counts](clock.json) and [observed trace variants](trace-shapes.json) show both shapes on both binaries. This establishes a repeatability issue shared with the reference. The repeated test fails frequently and is unsuitable as a stand-alone equivalence test.

## First self-build • superseded

The [first candidate with its corrected test](https://github.com/malkuth-software/stx_build/commit/8970f17) built twice under the [self-build procedure](https://github.com/malkuth-software/stx_build/blob/457c59f1a42058eabcb164b0f0ce0ca70557d251/portman/judge.py). The first run used the Homebrew-built candidate as driver. Its output compiler, SHA-256 `de07a8558d49abd42a0ee09161bb808625bd18e1c7d3d0102397190db60890fb`, was the actual second driver. Both runs produced [the same 3,572 entries](initial-self.json) including the same compiler, llc, lld, resource files and tool aliases. No profile-guided flags or saved function order were supplied. Rebuilding Portman measures a different graph from the unmodified Clang benchmark. These two timings do not establish a speedup.

### Why the candidate was retired

The original SmallVector changes saved a count across address-taking and bypassed address-taking in the repeated-value fill. Trivial copyability does not rule out an overloaded address operator. Even an enum can have one. Such an overload can return an alternate value for the fill. A class overload can also run code between reading the size and publishing an added element. The input in the [regression check](https://github.com/malkuth-software/stx_build/blob/07bbf139e39407b351287899993635b6fb9b66e5/portman/tests/vector_address.cpp) uses alternate sources and does not invalidate storage.

The [correction](https://github.com/malkuth-software/stx_build/commit/07bbf139e39407b351287899993635b6fb9b66e5) retains the original path for classes, unions, enumerations and volatile elements. The earlier passing self-build cannot qualify the new compiler or erase this defect. All admission evidence must name the tested revision.

### Three-way regression test

The M4 ran [the same witness](https://github.com/malkuth-software/stx_build/blob/e0b99c84660e016081bfc4ce71190677723524d0/portman/tests/vector_address.cpp) against three versions of the LLVM headers. All three used the same installed seed, stock generated headers and stock support archives. The [observed codes](vector-address.json) were 0 for stock, 3 for the superseded candidate and 0 for the repair. Code 3 identifies the lost enum source-selection behavior on fill. The class probe verifies source selection without an invalidating callback, so it does not reproduce the separate reentrancy hazard. A new [source transaction](repair-source.json) confirmed that the only changed LLVM source relative to the prior self-build was SmallVector.h.

## Matched stock control

The unchanged release built twice under the same clean self-build procedure. The [stock record](stock-self.json) has two matching 3,571-entry manifests, including 2,881 object files. Its second driver is its first product and reproduced itself as `ed42a3dd35f4ed332e5645eab2031860dcb39e49fa488e386cce3d22e061655c`. The extra object when constructing Clang3 belongs to its STXlib scanner. Comparing 3,572 to 3,571 would compare different input graphs. The elapsed-time comparison uses the same 3,571-entry unmodified product on both sides. The inventory includes executable-directory entries and aliases beyond the earlier historical count of distinct Ninja products.
