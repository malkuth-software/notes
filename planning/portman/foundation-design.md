# Portman | The STX foundation and physical coordinates

SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception

## Application and architecture

Preserve all caller-visible Clang types, selected language rules, target libraries and object formats. Build the owned services on STXlib, including the allocator, types, algorithms, paths, result states, synchronization and hosted facilities. Keep its public vocabulary inside the service. Where the replacement has no mutable state, make it a pure operation in the STXlib fork and link the operation into its consumer. Measuring an arbitrary process-boundary penalty would answer a different question from the cost of executing that operation.

Use the pinned STXlib at `2707e8038d01bd3ae8883514b607f138d9996a8b` and a private source copy. Install additive sources from `portman/stxlib/` relative to its root. Refuse a changed base, conflicting files and a partial installation. Record the base, overlay contents, effective tree and build conditions. Include STXlib's existing license and any linked dependency notices with redistributions. Supply the assembled root as `PORTMAN_STXLIB_ROOT`. The controlling repository keeps the recipe, patches, tests and new source under Apache-2.0 WITH LLVM-exception. Leave all shared source trees unchanged.

### Foundation interfaces

| System | Accepted mechanisms | Ownership and refusal |
|---|---|---|
| Type vocabulary | Use STXlib integer widths, bounded views, paths, identities and operation results. Translate external values at their first use. | Reject malformed data and unrepresentable extents before conversion. Typed handles have an issuing owner. Neither a pointer nor a table slot identifies a product across sessions. |
| Allocation | Use STXlib's fallible containers and allocator in new code. Retain the LLVM owner and allocation contract of existing returning interfaces. | Reacquire borrows after every resize. No external release of STX storage. Limit content growth explicitly. A server may reclaim a workspace only after all readers have ended. |
| Platform and C library | Use the pinned STXlib build with its system include override and hosted services. Keep an independently compiled driver and a separate controller. | No global operator or C allocation interposition. Verify actual symbol binding and runtime state ownership. Distinguish compiler-internal STX math from target arithmetic and calls selected by user code. |
| Admission | Compile pure operations inside the existing component. Services use `stxlib::algorithms`, `stxlib::boundary` and their transitive state with C++20 under the library's CMake rules. | One static state in a single owned image. If multiple images share STX resources, require a shared matching state. Establish the dependency closure by inspecting each linked product. |

The scanner below is independent of allocator state. The controller has different requirements. Build its subtree with the pinned STXlib sources, C++20, exceptions off in the owned code, managed safe-point plugin off, tests in a separate qualification configuration, and explicit state linkage. Verify the actual allocator in Release and sanitized configurations. The controller's configuration must not reach the driver build, plugin ABI or target-program command line. No new allocator, locale, process, math or byte-interner interface is authorized by mere inclusion of an upstream header.

## Physical line offsets

### Contract

Clang 23.1.7's `LineOffsetMapping::get` records zero followed by the byte after each physical line ending. Enumerate every LF and every CR whose immediate successor is absent or differs from LF. Thus CR LF gives one event, LF CR gives two, CR CR LF gives two, and a terminal newline yields an offset equal to the full byte count. Ignore syntax, encoding, line splicing and trigraphs. Preserve the existing returned layout and the allocator supplied by Clang. Keep this operation separate from tokenization.

Provide a private C declaration shared by the C++17 consumer and C++20 implementation. `portman_line_batch` accepts a read-only byte pointer spelled `const char *`, a full input length, a starting byte offset, a disjoint writable pointer to live unsigned 32-bit slots and their capacity. Length, start and capacity are `uint32_t`. Return two named `uint32_t` fields, `consumed` and `written`. No pointer survives the call. The controller, file system and runtime do no work on this path.

* An empty suffix returns zero in both fields. Reject null storage with a positive required extent, a start beyond the extent or a zero output capacity by returning both fields zero before writing. Overlap is excluded by construction. Only the caller establishes that both spans exist. There is no valid nonempty call returning zero progress.
* A successful call emits increasing absolute end offsets into the first `written` slots. A full output returns immediately after the last emitted terminator. Otherwise consume the remaining suffix, even if no event occurred. Unwritten slots remain unread. The next invocation begins at the returned consumption plus the previous start. No carry survives a call because the CR test always has the full input length.
* Require the input to fit the consumer, including the extra zero entry. The ordinary file path already refuses byte counts at or above the maximum unsigned value. The public function can be called independently. Use the upstream implementation unchanged outside the admitted extent. A 64-bit host can represent the final allocation of `(line_count + 1) * sizeof(unsigned)` for this range. Preserve the upstream handling of a failed allocation.

### Production of one batch

Use the private STXlib `src/algorithms/portman/lanes.hpp` across F02 and F07. `stxlib::portman::Lanes16` defines a sixteen-byte `Value` with `load(const char*)`, `splat(u8)`, `equal(Value, Value)`, unsigned inclusive `in_range(Value, u8, u8)`, bitwise `either(Value, Value)`, `mask(Value)` and `first_unset(Value)`. A load requires exactly sixteen readable bytes and no alignment. Comparisons yield all ones or zero per byte. For a comparison mask, bit i of `mask` names byte i and all higher bits are zero. `first_unset` returns the index of the first zero lane or sixteen. Select NEON on AArch64, SSE2 on x86-64, and a scalar fallback elsewhere. Use the host's architectural baseline, with no optional ISA requirement and no runtime dispatch. Keep the common header consumable as C++17. Include only the STXlib type vocabulary and privately required compiler headers. No installed Clang header changes.

At each complete 64-byte block with another byte readable, inspect four lane groups. From each loaded group form equality masks for CR and LF, then place them at bit offsets 0, 16, 32 and 48 in two unsigned 64-bit words C and L. Form N from L shifted right once and the comparison of the following byte with LF widened to 64 bits then shifted left 63 positions. Emit the set bits of `L | (C & ~N)` in increasing order, adding one and the block's absolute offset. Every load is within its recorded extent. A block's last CR yields only if the next byte is not LF. The next block then contributes that LF exactly once if present.

The last one to 64 bytes use a local 65-byte zero-padded block with a synthetic non-LF successor. Copy only the live suffix. Padding never sets an event bit. No alignment or terminator from the caller is assumed. No read beyond the suffix and no shift by 64 is necessary. Use trailing-zero count only on nonzero event words, clearing the lowest set bit after each output. If at least 64 slots remain, even a full block of LFs fits. For the last short output span, stop after its final slot without consuming further events. Split the bounded-output case from the full-block interior. Measure the tail and slot boundary independently from the block interior.

The design deliberately avoids two out-of-line R12 `mask_equal` calls per block. They require two table dispatches, two input traversals and a dependency on process SIMD selection. Reuse the underlying baseline lane operations, retaining STXlib's existing notices and identifying any reused portions. The independent reference remains the physical byte definition above.

### Consumer and ownership

Preserve Clang's existing temporary `SmallVector<unsigned, 256>`, starting with offset zero. Let s be its live size and n the input length. Until all bytes are consumed, there is at least one available event slot in the mathematical bound `1 + n - s`, because s cannot exceed one plus the number of consumed bytes. Compute the next span in a widened type. Use up to 4,096 existing free slots, bounded by the remaining byte count. If no slot is free, request one more first and use the resulting capacity. Check growth against the owner maximum before each increase. Call `resize_for_overwrite` to establish the live output range, then take the pointer. Neither its address nor a reference into the vector crosses a subsequent size or capacity change.

Check `0 < consumed <= n - start` and `written <= min(slots, consumed)` before committing the new prefix. On invalid progress truncate the unpublished temporary back to s, then discard it and run the original implementation from byte zero. No partially populated result reaches the caller. On success truncate the unused tail, advance by the returned extent and repeat. The consumer writes no uninitialized slot to the returned array. All-LF input consumes one byte per emitted slot, so s reaches exactly `n + 1` on the final batch without requiring an additional growth. Only after successful completion use the original constructor with the caller's allocator.

### Construction order

| Order | Piece | Requires | Yields |
|---|---|---|---|
| 0 | Immutable upstream and STXlib sources, notices and overlay inventory | Declared revisions and digests | Independent reference tree and private candidate tree |
| 1 | STXlib `types.hpp`, private lane header and the C declaration | 0 | Bounded host operations and explicit field layout for consumers |
| 2 | STXlib private line scanner, independent scalar reference and differential tests | 1 | A stateless, hidden C entry point and evidence of its contract |
| 2 | F07 identifier recognition | 1 | Independent use of the same lane operations, with lexical policy left at the calling site |
| 3 | LLVM `portman/overlays/lines.patch` | 2 and unmodified Clang 23.1.7 `SourceManager.cpp` | Source-local integration before the other source overlays |
| 4 | `clangBasic`, then its ordinary consumers | 3 | Driver, tools, component archives and shared configurations under their original names |
| 5 | Compiler comparison and replacement | 4 and the unchanged reference | Behavior, performance and independent acceptance or withdrawal of each overlay |

Place the separate C++20 kernel source in the `add_clang_library(clangBasic ...)` source list before `DEPENDS`. Use source-local include directories for the private declaration and implementation. Disable precompiled-header reuse on the implementation, compile it with the correct C++20 spelling for the host driver and keep the symbol hidden. Do not raise LLVM's C++17 baseline. The source list is compiled into `obj.clangBasic` on object-library generators and directly into `clangBasic` on other generators. Check both the resulting archive and the aggregate Clang library. Introducing a link from `clang` alone leaves other consumers unresolved. No STX target depends on the newly built Clang tools or on a managed compiler plugin. A clean configuration without the overlay must still build the unmodified reference.

### Qualification

Compare every offset, including zero, against independent byte enumeration. Exhaust short strings over CR, LF, NUL and an ordinary byte. Include VT, FF, high bytes, alternating runs, all-LF, all-CR, no events and a final byte on a protected boundary. Exercise every alignment modulo 16, every split around 16 and 64 bytes, output capacities 0, 1, 2, 63, 64, 65, 255, 256 and 4,096, and restarts at boundaries. Verify sentinels beyond every writable prefix. Prove near-limit arithmetic without allocating a four-gigabyte fixture. Compare scalar and native kernels in release and under address and undefined-behavior sanitizers. Check actual Clang line and column diagnostics on mixed endings, precompiled headers and macro expansions. Verify no added dynamic symbols, global constructors, allocator dependencies, instructions above baseline or altered driver arguments. Compare the same full builds independently of kernel throughput. Withdraw a slower implementation, retaining the evidence and reference.
