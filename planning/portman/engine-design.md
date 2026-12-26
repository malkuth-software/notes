# Portman code generation and optimization

SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception

## Application and architecture

Preserve the decisions of the requested Clang 23.1.7 pipeline while reducing the work required to make them. Deliver the three independently removable changes below as overlays on the pinned upstream source. Retain its driver options, plugins, pass order, object formats, debug records, error behavior and library interfaces. Never add processor-specific switches to a user's job in order to speed up the benchmark.

Keep the live semantic graph, target, diagnostics, AST and LLVM context with the invocation that owns them. A target configuration may serve many calls when immutable. A mutable IR unit, its pending analyses and its handles remain local to one graph. A pointer used in a local structural key is valid only in its original domain. A future service must establish identity and dependencies separately before it can reuse such a result.

The paired review rejected three attractive shortcuts. A caller that serializes the AST after a global layout barrier prevents emission from requesting further semantic work. Copying the bytes of a wide integer into a node key reverses the two words on big-endian hosts. Tracking only the answers from direct invalidation calls loses a nested invalidation when the caller remains valid. The designs below address those counterexamples.

### E01. Pointer representation and index widths

Apply `layout-widths.patch` to [DataLayout.h](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/include/llvm/IR/DataLayout.h#L501-L511). Retain both public signatures and the exported `getPointerSpec` implementation. [Construction](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/lib/IR/DataLayout.cpp#L194-L202) establishes a space-zero record in the sorted collection. [Lookup](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/lib/IR/DataLayout.cpp#L746-L755) already returns that first record for space zero.

Read `PointerSpecs[0].BitWidth` in the pointer-width query for argument zero and `PointerSpecs[0].IndexBitWidth` in the index-width query for argument zero. Retain the assertion that its address space is zero. Delegate every nonzero query to the existing function, including unknown spaces. A nonzero program or global address space does not redefine address space zero. Keep the returned value as a width. No caller receives an additional borrow. No allocation, mutation, or extra state is involved.

Exercise `llvm/unittests/IR/DataLayoutTest.cpp` on a layout with nonzero program, global and alloca spaces, an overridden space zero, distinct pointer and index widths, another explicit space and a missing space. Repeat after copy assignment from another layout. Compare both widths with the expected numbers and the existing byte queries where byte aligned. Check generated code for a remaining out-of-line call on constant zero, growth on variable-space paths and differences in emitted objects. Reject if the additional branch outweighs the saved calls.

### E06. Structural identity

Apply `profiles.patch` to [FoldingSet.h](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/include/llvm/ADT/FoldingSet.h#L208-L243). One profile owns a `SmallVector<unsigned, 32>`. Its callers include Clang type profiling and [SelectionDAG](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/lib/CodeGen/SelectionDAG/SelectionDAG.cpp#L737-L770). Leave the node table, hash, string representation, comparisons, pointer conversion and growth policy intact.

Take the value by copy. For any accepted integer no wider than one unsigned word, retain one push. For a wider value, take the unsigned low word by conversion and the high word by converting to unsigned long long before shifting right by 32. Preserve the significance order independently of host byte order. Form a disjoint two-element array with both elements initialized. On 64-bit hosts the vector's count is at most a 32-bit unsigned value and adding two in the size type is representable. When both words fit, append the pair with one range operation. Insufficient space takes the incumbent sequence of two pushes, preserving growth, failure location and partial progress on exhaustion. Retain that same incumbent sequence if the host size type is too narrow for the bound. Reacquire destination storage through the vector after any growth. No pointer into the local array escapes the call.

Extend `llvm/unittests/ADT/FoldingSet.cpp` with an independent oracle that constructs a profile using only single unsigned words. Cover signed negatives, the highest bit, all bits set, unequal low and high halves, native long under either data model, and pointer-width emission. Prefix lengths 0, 30, 31, 32, 33 and lengths around the next heap boundary test both storage paths. Compare exact sequences through profile equality and confirm both hash functions. Include clear and reuse. Inspect optimized code for two stores or a paired store without a stack spill. Retain the existing implementation if the range helper adds work or consumes the benefit in code footprint.

### E09. Invalidation

Apply `invalidation.patch` to [PassManagerImpl.h](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/include/llvm/IR/PassManagerImpl.h#L164-L219). Keep the early return for all-preserved. The current first traversal gives every listed analysis exactly one cached answer. A secondary traversal consults every answer even when no result is removed.

Accumulate one Boolean, initially false, during the existing traversal. On a cache hit consume the stored Boolean before continuing. On a miss perform the existing invalidation callback unconditionally, record its answer after it returns, retain the cycle assertion and combine the answer with the accumulator. Neither the callback nor insertion may be short-circuited. Retain no iterator into the answer map across a callback, since [nested queries](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.7/llvm/include/llvm/IR/PassManager.h#L316-L389) may grow it. Leave the removal loop, instrumentation, destruction and cache erasure in their original sequence. Enter this loop only when the accumulated answer is true. Keep the final empty-list cleanup unconditional.

For a valid query graph all dependency calls operate on the same IR unit and preserved set, refer to cached analyses and form no cycle. The ordered result list covers every such analysis. A result first reached by recursion supplies its cached answer at its place in the list. All stored answers are final. If the accumulated answer is false the old second traversal performs local lookups only. If true it executes unchanged, including every callback. A plugin that implements a custom invalidation method keeps exactly the same number and order of method calls. No fields or virtual members change. Mutation that destroys the current traversal from inside a callback remains outside the incumbent's iterator contract.

Exercise `llvm/unittests/IR/PassManagerTest.cpp` with ordered, named analysis factories and an instrumentation callback. Arrange a preserved analysis first which queries one or more later analyses through the invalidator. It must retain no dependency on results it allows to be erased. Test a true nested answer while every direct answer is false, the all-false case with a partial preservation set, a table larger than eight entries, a later direct invalidation after a true hit, all-preserved and empty-list cases. Compare call counts, erasure notifications, notification order and cached membership. Retain the existing indirect-analysis tests. Compare the fraction and lengths of all-false walks against the cost of the reduction. Adding state to every analysis result or collecting another vector of iterators is unnecessary for this test.

## Construction order and remaining contracts

The investigation numbers identify systems, independent of their construction order. The rows below order the contracts by prerequisite. A built interface can support calls back to its provider through a capability already supplied at construction. This permits the lazy source and semantic callbacks that Clang makes today. The current LLVM and Clang implementations serve every untouched row. Each further replacement needs its own measured justification.

| Level | System | Earlier requirement | Product, lifetime and acceptance |
|---|---|---|---|
| 0 | E01 Target layout | Driver target selection and LLVM support | Widths and layout facts per target. Accept the address-space tests and cross-target IR comparisons. |
| 0 | E06 Structural interning | The common vector and hash implementation | Exact local keys under their owner. Verify growth, lookups, collisions and stable hashes. |
| 0 | E05 Constant arithmetic | Target number rules and existing arithmetic | Exact limbs, rounding and exceptional results. Test unusual widths and signed boundaries. |
| 0 | E17 Instruction legality | Target descriptions and generated instruction tables | Legal action and feature facts per subtarget. Compare supported and rejected instruction forms. |
| 1 | E02 Call ABI | E01 and completed frontend layout F21 for each demanded definition | Calling sequence, hidden arguments and return obligations per signature. Compare cross-linked declarations and definitions. |
| 1 | E07 IR mutation | E01, E05 and E06 | Values, uses, blocks and metadata under one context. Compare verifier and use-order results after rewrites. |
| 2 | E04 Exceptional control flow | E02 and E07 | Cleanup exits, regions and personalities per function. Check unwinding, destructors, exceptional edges and diagnostics. |
| 2 | E08 Bitcode | E07 and the bitstream format | A portable artifact only through its existing versioned format. Cross-read lazily and eagerly and compare bytes. |
| 2 | E09 Pipeline and invalidation | E07 and the pass registry | Answers valid under the current unit and preservation set. Compare nested dependencies, callbacks and plugin behavior. |
| 3 | E03 Expression lowering | F23 publication, E02, E04, E05 and E07 | Ordered IR effects and origins. Accept incomplete work through existing deferred callbacks. Compare IR, emitted symbols and failure paths. |
| 3 | E10 Graph structure | E07 and E09 | Dominance, loops and ordered regions. Recompute from scratch after adversarial graph edits for comparison. |
| 4 | E11 Alias and memory | E01, E09 and E10 | Query-specific interference answers. Compare offsets, unknown calls and ordered effects against the same query sequence. |
| 4 | E12 Ranges | E05, E09 and E10 | Context-limited known bits and ranges. Test poison, assumed paths and depth limits. |
| 5 | E13 Local simplification | E11 and E12 | Ordered rewrites and follow-up work. Preserve diagnostic and metadata behavior as well as IR bytes. |
| 5 | E15 Call graph and inlining | E09 through E12 | Call edges, component changes and decisions. Compare recursive calls, cloning and budget exhaustion. |
| 6 | E14 Loop transforms | E10 through E13 and E17 | Selected transforms and remarks. Check scalar tails, legality failures and cost-model ties. |
| 6 | E18 Instruction selection | E03, E06, E07, E17 and the configured IR pipeline | Target operations and dependency edges. Verify custom properties, multiple results and selector fallbacks. |
| 7 | E20 Live intervals | E18 | Ordered live segments under machine-function ownership. Test lane overlap, call masks and renumbering. |
| 8 | E19 Machine scheduling | E18 and E20 | Chosen order with hazards and weak preferences. Compare decisions and verify every edge. |
| 9 | E21 Allocation | E19 and E20 | Assignments, split ranges, spills and copies. Compare post-allocation machine IR and instruction bytes. |
| 10 | E22 Frame and unwind | E02 and E21 | Offsets, saves and unwind events. Compare stack probes, dynamic frames and exception tables. |
| 11 | E23 Assembler | E17 and final instruction stream or direct assembly input | Fragment bytes and resolved fixups. Check branch-range limits, alignment, inline assembly and diagnostics. |
| 11 | E24 Debug data | Frontend coordinates, E07, E20 and E22 | Ranges and position fixups. Compare inline frames, line records, DWARF and CodeView. |
| 12 | E25 Object writer | E23 and E24 when enabled | Format-specific sections, symbols and relocations. Compare objects byte for byte and with independent readers. |
| 13 | E26 Symbol resolution | Driver link plan and object or summary readers | Ordered definition choices and archive extraction. Check weak symbols, groups, duplicate and missing diagnostics. |
| 14 | E16 Link-time optimization | E08, E15 and E26 for resolutions, existing backend for per-partition jobs | Materialized partitions re-enter the backend. Check prevailing symbols, import order, full and thin modes. |
| 15 | E27 Image layout | E25, E26 and E16 when enabled | Executable, maps and sidecars under the requested linker. Compare relocations, stubs, loader behavior and symbols. |
| Tool construction | E28 Placement and E29 Feedback | A working seed and Q03 training controls | Immutable, identified construction inputs. Compare with matched controls and unseen jobs. Keep these inputs out of the programs being judged. |

The levels describe which implementation can be constructed first. Runtime execution follows the configured pass pipeline, including repeated optimizations, interleaved scheduling, analysis repair, LTO re-entry and native assembler jobs. For external linkers preserve invocation arguments, tool resolution, execution and failure behavior.

## Integration controls

Apply each overlay to a verified source tree as a separate choice after the common vector fixes. Rebuild every affected object, precompiled header, tool and in-tree plugin. A fallback build with a stale header is not a valid comparison. Use stock, the common fixes alone, individual additions and the integrated candidate at identical target settings. Separate compiler construction experiments E28 and E29. Compare outputs before measuring speed. Exercise raw IR, bitcode, diagnostic failures, plugin callbacks and full Clang jobs, and repeat with sanitizers. A successful full build does not exercise every target, plugin or mode. Record the scope of each run.
