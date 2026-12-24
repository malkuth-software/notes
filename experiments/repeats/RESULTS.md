# Repeated work in Clang/LLVM 23.1.7: fixes and measurements

M4 (`m4mini`), 2026-12-23. Work directory `/Volumes/Storage/priroda/repeats`. Every number below was counted on the M4; nothing is predicted. Raw records are in `data/`, the scripts in `tools/`.

## Summary

| Fix | Patch | Instructions | Cycles | Verdict |
|---|---|---|---|---|
| SmallVector push_back (trivially copyable) reads the size once | `pushback.diff` | −0.197% (0.008) | −0.722% (0.053) | **kept** |
| FunctionDecl::getBuiltinID fetches the attribute list once | `builtinid.diff` | −0.264% (0.008) | −0.311% (0.051) | **kept** |
| SmallVector append reads the size once | `append.diff` | −0.044% (0.008) | −0.176% (0.064) | kept, marginal |
| SmallVector emplace_back and non-trivial push_back read the size once | `emplace.diff` | −0.031% (0.006) | −0.024% (0.049) | dropped alone; see the group |
| SmallVector swap reads sizes and buffers once | `swap.diff` | −0.031% (0.007) | −0.103% (0.046) | dropped alone; see the group |
| tok::isAnnotation defined inline | `annotation.diff` | −0.027% (0.008) | −0.194% (0.046) | dropped alone; see the group |
| Profile functions read their kind fields once | `profile.diff` | −0.020% (0.007) | −0.106% (0.040) | dropped alone; see the group |
| CompareImplicitConversionSequences computes each rank once | `kindrank.diff` | −0.012% (0.008) | −0.057% (0.063) | **dropped** |
| TokenLexer::Lex reads its members before the token copy | `tokenlexer.diff` | −0.005% (0.008) | −0.089% (0.051) | **dropped** |
| DenseMap insertion reuses the entry count | `entries.diff` | **+0.031%** (0.006) | +0.033% (0.049) | **dropped: more work** |
| all ten | | −0.457% (0.008) | −0.687% (0.053) | |
| pushback + builtinid + append ("survivors") | | −0.460% (0.007) | −0.661% (0.046) | |
| survivors + emplace + swap + annotation + profile ("survivors4") | | −0.506% (0.006) | −0.846% (0.046) | |

Each fix alone against stock, 12 Clang files, 20 rounds (`data/judge1.*`); the last three rows: 20 rounds (`all`) and 16 rounds (`data/judge2.*`). Mean of per-round paired differences of the 12-file totals, standard error in brackets. Every compiler produced byte-identical objects for every file in every round, in both runs.

## Noise

| Control (same source as stock) | Instructions | Cycles |
|---|---|---|
| renamed copy of stock, run 1 | −0.001% (0.007) | −0.076% (0.048) |
| renamed copy of stock, run 2 | +0.021% (0.015) | +0.053% (0.057) |
| stock relinked, code shifted 64 B | −0.025% (0.008) | +0.003% (0.042) |
| stock relinked, code shifted 2112 B | −0.018% (0.007) / −0.003% (0.012) | −0.249% (0.051) / −0.099% (0.053) |
| stock relinked, objects in reverse order | −0.010% (0.009) / +0.003% (0.007) | −0.088% (0.050) / +0.023% (0.048) |
| stock rebuilt with `-falign-functions=32` | −0.037% (0.007) | −0.152% (0.054) |

Two values: run 1 / run 2. A layout change alone moves the instruction count by up to 0.037% and cycles by up to 0.25%, beyond its own standard error. That is the noise a source change must beat, because every source change also moves the code. The rule used: a fix is kept when it lowers instructions by more than the largest layout-control shift (0.037%) and by more than three standard errors. append (−0.044%) clears it narrowly. emplace, swap, annotation and profile clear three standard errors against the renamed copy but not the layout shift, so alone they are dropped.

As a group the four lower instructions beyond the noise: survivors4 against survivors, same run, −0.046% (0.005) instructions, −0.186% (0.058) cycles. The effects do not add: the ten singles sum to −0.600% instructions, all ten measured −0.457%; the three survivors sum to −0.505%, measured −0.460%, about the sum of pushback and builtinid alone. Whether append adds anything on top of the other two is therefore not established.

## 1. Doubting the first result

**Reproduction.** Built here with stock's own driver, `clang-pushback` is byte-identical to `boot/judge/clang-smallvector` (built by the shaper3 driver). The build method was checked first: the same procedure with an unchanged `SmallVector.h` overlaid gives a `clang-23` byte-identical to stock.

**Layout controls.** stock and push_back, each linked four more ways: a padding object of 16 or 2064 bytes in front of the code (the linker rounds the shifts to 64 and 2112 bytes: object sections are 64-byte aligned, so every function moves by the same amount), the objects and archives in reverse order, and a rebuild with `-falign-functions=32`. Each push_back layout against the stock of the same layout, paired per round, 20 rounds:

| Layout | Instructions | Cycles |
|---|---|---|
| as built | −0.197% (0.008) | −0.722% (0.053) |
| shifted 64 B | −0.172% (0.004) | −0.552% (0.057) |
| shifted 2112 B | −0.174% (0.007) | −0.315% (0.046) |
| reverse link order | −0.166% (0.007) | −0.525% (0.057) |
| functions aligned to 32 | −0.135% (0.008) | −0.585% (0.043) |

The cycle gain survives every layout, between −0.32% and −0.72%, mean −0.54%. It depends on layout by about as much as the layout controls move stock: the −0.83% first reported is the upper end. The same check for survivors (judge2): as built −0.661%, shifted 2112 B −0.739%, reverse order −0.790% cycles, instructions −0.455% to −0.464%.

**Full Clang build.** Two clean builds of Clang (target `clang`, `-j 4` each, at the same time, every compile counted by the launcher), one by stock and one by push_back (`data/fullpair.out`):

| | Compiles | Instructions | Cycles | Wall |
|---|---|---|---|---|
| stock | 2757 | 19,468,334,466,401 | 9,120,653,712,789 | 714 s |
| push_back | 2757 | 19,430,730,133,942 | 9,065,326,244,342 | 707 s |
| difference | | **−0.193%** | **−0.607%** | −7 s |

All 2754 objects identical, and the two resulting `clang-23` binaries identical. One pair only: no standard error, and the two builds shared the machine, so the cycle split between them is not controlled.

## 2. Finding more

The ranked list holds only the top 2000 fences, so all 391 parts of the fence map were read instead (`tools/agg.py`, `tools/agg2.py`: 14,256 repeated loads, 1.55 G recorded visits). They were grouped by the store or call they are loaded again after, and by the accessor reloaded. Visits are execution counts from the fence map's profile; its predicted savings were not used.

| Cause (store or call it repeats after) | Visits | Picked |
|---|---|---|
| SmallVector push_back element copy (SmallVector.h:582) | 519 M | pushback |
| SmallVector set_size store (SmallVector.h:95), mostly inside FoldingSetNodeID pushes in Profile | 31 M | profile |
| SmallVector swap loop (SmallVector.h:83 again) | 25 M | swap |
| Decl::hasAttrs again (DeclBase.h:526), mostly getBuiltinID | 22 M | builtinid |
| FunctionProtoType::Profile after AddString calls | 22 M | no: the calls are opaque and real |
| TokenLexer::Lex token copy (TokenLexer.cpp:672) | 20 M | tokenlexer |
| emplace_back element construction (Sema.h:6978 and others) | 15 M | emplace |
| QualType::getTypePtr again across visitor calls | 13 M | no: needs restructured visitors |
| tok::isAnnotation, an out-of-line call (Token.h:131) | 12 M | annotation |
| SmallVector constructor's BeginX after pointer stores (SmallVector.h:69) | 12 M | no: void* aliases every pointer store; no local fix |
| PointerIntPair memcpy reads, CompareImplicitConversionSequences | 12 M + 20 M | kindrank |
| PopExpressionEvaluationContext after a Sema call | 10 M | no: the call may change the vector |
| DenseMap setUsed store before the entry count (DenseMap.h:75) | 8 M | entries |
| SmallVector uninitialized_copy in append (SmallVector.h:524) | 6 M | append |

Siblings were fixed with their site: push_back(const T&) and push_back(T&&) beside emplace_back, append(N, Elt) beside append(range), TemplateArgument::Profile beside FunctionProtoType::Profile.

The recorded visits did not predict the measured order: getBuiltinID had 22 M visits and saved more than push_back's 519 M, because each avoided `getAttrs()` is an out-of-line DenseMap lookup, not one load.

## 3. The fixes, and why each is correct when an element refers into its own container

All are local reads into locals, or one hoisted lookup. No casts, no attributes, no new aliasing assumption.

- **pushback.** Count is read before the copy and used for the slot and the new size. Values that refer into the vector: when growth is needed, growAndPushBack copies the element first, unchanged. Without growth nothing moves. The element slot is in the buffer, never in the header that holds Size, so the copy cannot change Size.
- **emplace.** emplace_back and both non-trivial push_back overloads read the size once and construct at `begin() + Count`; emplace_back returns that slot, which is what back() computed. The size is read after reserveForParamAndGetAddress, which may grow but keeps the size. Arguments referring into the vector are handled by the unchanged grow paths. A constructor that re-entered this same vector would already break the original, which computed end() before constructing.
- **append.** The size is read before reserve, which keeps it; the destination is computed from begin() after reserve, as before. A source range inside the vector is still asserted safe by assertSafeToAddRange; the fill overload still copies through EltPtr.
- **swap.** Both sizes are read before the reserves (which keep them), both buffers after (they may move). Swapping or copying elements cannot change either vector's size or buffer; `this == &RHS` still returns first. New sizes: RHS gets RHSSize + (LHSSize − RHSSize) = LHSSize, as before.
- **entries** (dropped). grow() moves the entries and keeps their count, so NewNumEntries is current after it.
- **tokenlexer** (dropped). Tok is a Token; the TokenLexer contains no Token member, so the copy cannot change CurTokenIdx, NumTokens, Macro or Tokens. Tokens[Idx + 1] is still read after the copy, as before.
- **annotation.** The same switch, moved into the header as an inline function.
- **builtinid.** With no attributes every getAttr was null, so 0 is returned at once. Otherwise the list is fetched once; between there and its last use the function only reads attributes and IdentifierInfo, and never adds attributes, so the reference stays valid. hasAttr and getAttr are defined as hasAttrs() plus the same specific-attr search on getAttrs().
- **kindrank** (dropped). getKindRank is a const read; nothing runs between the two comparisons.
- **profile.** epi and the TemplateArgument are not part of the FoldingSetNodeID's storage (unsigned values in its own buffer), so adding to ID cannot change the fields read once.

## 5. Sanitizer tests

A separate tree on the M4 was built with Homebrew clang 23.1.7, `LLVM_USE_SANITIZER=Address;Undefined`, assertions on, AArch64 only. The survivors4 overlay was applied (pushback, builtinid, append, emplace, swap, annotation, profile): every kept fix, and the four that were dropped alone but lower instructions as a group. The command is `tools/stage4.sh survivors4`. Options: `ASAN_OPTIONS=detect_leaks=0:halt_on_error=1`, `UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1`.

| Binary | Covers | Result |
|---|---|---|
| ADTTests (SmallVectorTest, DenseMapTest and the other ADT suites) | the SmallVector fixes | 2169 of 2169 passed, 3 disabled, exit 0 |
| AllClangUnitTests (AST, Lex, Sema, Tooling, ASTMatchers and the rest) | builtinid, annotation, profile, and the ADT fixes as used by clang | 27142 passed, 8 skipped, 6 disabled, none failed, exit 0 |

Neither log has an AddressSanitizer or UBSan report. entries, kindrank and tokenlexer were not tested because they were dropped.

## Not verified

- The full-build pair was run once, for push_back only; survivors were not measured on a full build, and no build was repeated.
- Only the M4 was measured. Not the Pi 4, not x86-64.
- Why entries runs more instructions was not examined. That fixes do not add up was measured, not explained.
- The layout controls are four relinks and one rebuild per compiler; layouts the linker cannot produce (shifts within 64 bytes) were not tried.
- clang's lit suite was not run with the changes. Leak detection was off in the sanitizer runs.
- Clangs built by the patched Clangs (the byte-for-byte rebuild judge) were not checked.

## Interruptions

One judge run was stopped and discarded after another agent's compiles overlapped it (07:45, and one run whose guard paused on this agent's own exiting processes). The recorded runs (`judge1`, `judge2`, the full pair) ran under `/Volumes/Storage/priroda/measure.lock`, with no unclean record.
