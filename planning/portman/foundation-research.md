# Portman | The STX foundation

Apache-2.0 WITH LLVM-exception

The compiler has two responsibilities. Run inside the STX boundary and preserve the behavior of the program being compiled under its selected toolchain. The first responsibility never licenses a change to the second. The distinction applies even to identical spellings such as `malloc`, `sin` and `memcpy`.

## 1. Type vocabulary and authority

1. **Intent.** Preserve Clang's external types, diagnostics, spelling and data layouts while giving each internal value a precise meaning.
2. **Generalization.** Translate between representations with different authorities over the same information. A storage location, the value there, its identity and its position in a sequence can vary independently.
3. **System.** The producer owns lifetimes. Each consumer receives only the rights it needs. A server must reject an old request's identities even if it reuses the same storage.
4. **Mechanics.** Keep physical bytes, path encodings, Unicode text, target integers and host extents distinct. Check every narrowing conversion, align and bound each region before use, and pass the live extent with a borrow. Perform host or wire conversion once at the boundary. Returning a borrow requires rejecting temporary owners.
5. **Generalization.** This is representation selection under observable equivalence. Preserve distinctions a later observer can detect. A dense index is sufficient for local storage access. A durable reference needs its domain and validity as well.
6. **Synthesis.** Use STXlib's `Byte`, `usize`, exact-width integers, `View<T>`, `MutableView<T>`, `TextView`, `Path` and `PathText`. Give source offsets, target widths and table positions distinct types. Issue `Identity<Tag>` under one owner, check exhaustion, and couple exported handles to the authority that issued them. A reused hash slot or a restarted issuer cannot establish identity. Use `OperationStatus`, `OperationResult<T>` and `ErrorRecord` for failures. Keep a normal negative result such as an unsuccessful lookup in the successful domain. Retain required LLVM types at existing interfaces and adapt directly where the lifetime permits it. Interprocess records have explicit fields and lengths, with no object representations, process pointers or padding.

The vocabulary must preserve arbitrary bytes in object names, embedded zeros in raw data, ill-formed source text and losslessly escaped host paths. `HashTextIndex` accepts well-formed UTF-8. It cannot serve an arbitrary byte interner. A digest or numeric hash can identify a candidate bucket, and the original bytes decide equality.

## 2. Allocation and lifetime

1. **Intent.** Keep the peak working set and the cost of producing and discarding a translation unit bounded across many requests.
2. **Generalization.** Objects sharing a lifetime can share a reclamation event. Objects with independent readers require independent evidence of last use.
3. **System.** Distinguish process state, immutable published products, invocation state, speculative state and thread-local scratch. A completion, diagnostic, cancellation or child process can outlive the computation that issued it. Reclaim only after all such uses settle.
4. **Mechanics.** Count requested bytes, committed bytes, high-water marks, movement on growth, zeroing and retained slack separately. Bound multiplication, alignment, capacity growth, replacement peaks and traversal depth. Give concurrent writers separate workspaces. Clear references before releasing their targets. Reset only live regions that require initialization.
5. **Generalization.** The distribution of lifetimes and the need for stable addresses determine whether a contiguous array, segmented store, region or pool is useful. Reserving virtual space does not itself bound mapping count or physical memory.
6. **Synthesis.** Use fallible STXlib `Vector`, `Buffer`, `InlineVector` and ownership types where their contracts fit. Prefer caller-owned reusable buffers for bulk results. Use `memory::allocate_at_least`, `resize_in_place` and `release` for storage with special requirements. Measure growth and bulk release against the same traces. Use the STXlib arena fork for bounded lifetimes with trivial destruction, and its stable-vector fork when a trivially copyable record must retain its address. Keep resource owners outside rewindable storage. Rewind on rollback only after revoking readers. Bound retained capacity after an unusually large request.

STXlib's normal backend is `stx_minmallocpp`. Its host backend permits sanitizer instrumentation. Record `memory::backend()` and `tags_checked()` in the test results. A standard container using `StdAllocator<T>` has a distinct allocator type and fails fast on exhaustion. Use that route only where those semantics fit. A content-sized allocation with a recoverable failure requires a fallible owner. A vector's growth may invalidate every borrow. A stable address says nothing about simultaneous updates. Keep traversal storage explicit and bounded.

## 3. Platform services and the C library

1. **Intent.** Make host services replaceable behind stable contracts for the compiler itself, including operations introduced by code generation.
2. **Generalization.** A binding can be selected at source, instantiation, lowering, link or load time. A declaration alone establishes only one of those choices.
3. **System.** The owned executable, a loadable plugin, a foreign host and the compiled application may each have different allocators, runtime state and library rules. The allocator of origin must release the allocation. No native unwind may escape a boundary. Every process owns its state. Modules sharing STX resources in one process need the same state instance.
4. **Mechanics.** Trace header search, emitted calls, inline expansions, linker resolution, runtime symbol ownership and actual allocation pairs. Exercise scalar, array, aligned, sized and nonthrowing C++ forms, C allocation families, over-alignment, shutdown and release across module boundaries. Include cold starts, cancellation and repeated requests. Verify compilation of user programs with different sysroots leaves their search paths and link commands unchanged.
5. **Generalization.** This is contract-preserving substitution under mixed ownership. A replacement is sound only over a closed set of callers whose preconditions, observable side effects and disposal paths it preserves.
6. **Synthesis.** Link STXlib's state, boundary and algorithms in dependency order. Use its hosted implementations for files, clocks, waits, threads, channels and child processes. Keep reusable extensions in the STXlib fork. Prefer explicit routes for new code. For unchanged C++ types in owned images, the GUI.Forms executable allocator is the precedent for a matched replacement set. Prove its scope and plugin compatibility before using it. Keep an external release routine for foreign storage. Do not impose allocation interposition on other programs. Link the STX override directory before the underlying C library wherever supplied. Check the installed as well as the build-tree interface.

**Two binding hazards.** At the inspected revision, linking STXlib leaves ordinary `malloc` and `operator new` with the toolchain. GUI.Forms' executable opt-in covers C++ separately and omits its replacement when a sanitizer intercepts allocation. Also, STXlib's overriding `math.h` reaches the host definitions on macOS and Linux. Use `stxlib::math` explicitly for compiler computations under its contract. The public numeric kernels flush subnormals in software. Retain exact target arithmetic and target library semantics for constant evaluation. A fold to an STX kernel must establish that the target call binds to that kernel with the matching semantics. Check signed zero, NaN, subnormal, exception and rounding behavior.

**Process isolation.** A resident service cannot silently substitute the server's working directory, environment or standard streams for the caller's. The inspected `Child` gives a child null input and can capture only a combined output stream. The extended child fork supplies explicit environment, directory, input bytes, distinct captures and group termination. Its buffered capture must be checked against inherited descriptors, interactive input, streaming, cancellation under backpressure and descendant lifetimes before claiming ordinary command compatibility.

## 4. Library admission and reuse

1. **Intent.** Give each reusable operation one accountable provider and keep each compiler image reproducible.
2. **Generalization.** Select an implementation for a contract over its entire domain, including failure, cost, visibility and lifetime.
3. **System.** The seed builds the pinned substrate. The substrate serves each compiler component. A target program selects its own runtime. A fork must be recoverable from published sources and an exact revision or a reproducible series of changes.
4. **Mechanics.** Resolve one STXlib revision for the closure. Record the STX pin, fork changes, build flags, generated headers, runtime selection and licensing notices. Inspect every exported or imported symbol family affected by an override. Repeat on a clean installation to catch accidental dependencies on the source tree.
5. **Generalization.** Compare providers by domain overlap and the amount of work they make unnecessary across consumers. An apparent speedup that shifts decoding, copying or cleanup to another component must be charged there.
6. **Synthesis.** Reuse STXlib's bounded JSON reader, XML, search, sort, priority queues, indexes, Unicode facilities, threading, SIMD selection and math where the precise contract allows it. Use stx's `stx_zlib` for compatible DEFLATE and zlib operations. Check compressed bytes when Clang promises a specific stream. Keep target-format conversion and compiler-specific policy with the compiler. Extend the STXlib fork for missing general operations, and stx for package-level extensions. Preserve existing dependency notices. Keep new Portman work under Apache-2.0 WITH LLVM-exception.

### Evidence available before constructing the fork

The source inspection used STXlib `2707e8038d01bd3ae8883514b607f138d9996a8b`, stx `2629cb3df1f520778631e2898ce935ab200c6f27` and the STX.Build notes at `41af59d5df293e534a6adb6af261786022a0d52f`. That stx revision pins STXlib `3ab72e4db014d0b62032fb627d1b286d1d23a58d`. Its CMake build accepts a separate checkout through `FETCHCONTENT_SOURCE_DIR_STXLIB`. Check the selected checkout explicitly before configuring. Two unrelated pins can otherwise produce two sets of runtime assumptions.

| Existing source | Scope and evidence needed |
|---|---|
| STXlib `types.hpp`, `identity.hpp`, `result.hpp`, `hash_map.hpp`, `vector.hpp`, `memory.hpp`, `std_allocator.hpp` | Check stale handles, malformed inputs, exhaustion and foreign release. |
| STXlib `CMakeLists.txt`, `src/hosted/c_library/include/math.h`, `docs/CODE_STYLE_APPENDIX.md` | Check actual bindings, overrides and numerical contracts for each host and target. |
| GUI.Forms `src/runtime/program_allocator/program_allocator_replacement.cpp`, `tools/check_internal_allocations.py` | Reference for explicit opt-in and auditing. Portman needs its own closure analysis, especially for plugins. |
| STXlib development revisions `271e8e50` (arena), `96c33aa1` (stable vector), `75a124fb` (children), `0279b752` (mapping), `ac69e95e` (byte interning) | Candidate changes preserved from earlier work. Reconcile interfaces and generated files against the chosen pin. Test the exact combined sources. Map only immutable files protected against truncation. |
| stx `cmake/Stxlib.cmake`, `stxlib.lock`, STX.Build notes `planning/FOUNDATION.md`, `studies/mir-on-stxlib.md` | Distinguish historical requests from capabilities present in the selected source. Keep the existing seed and reference compiler independently reproducible. |

These observations come from source inspection. They establish no performance result and grant no replacement automatic acceptance.
