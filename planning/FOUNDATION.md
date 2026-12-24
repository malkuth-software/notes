# MIR's foundation: STXlib

2026-12-24. This document replaces the foundation the plan and the first briefs were written on. It governs wherever a brief, an amendment or the plan says otherwise.

## The owner's rulings

> erm, what are you doing? we have our own json reader in sxtlib, and if you dont dogfood stxlib then there's no point doing MIR, since MIR is supposed to build on top of STX/libc++

> if you want to rewrite or demand certain behaviors of our JSON reader like having an option for it to not allow recursion then that's alright. But I expect everything- everything to use STX's allocator, transcendentals, and to make good use of the available algorithms in it.

The Coordinator had started MIR on a foundation of its own, MIR.Core, with no library header, reading the owner's "accepted on own foundation" of 2026-12-23 as acceptance of that. That reading is withdrawn. What MIR.Core built is the source of several contributions to STXlib listed below; nothing else of it remains in MIR's path.

## The rules

1. **MIR is written on STXlib.** Every allocation in MIR goes through STXlib's allocator. Every container, view, text type, reader, writer, file, thread, wait, process, clock, hash, search, sort, map and mathematical kernel that STXlib provides is used from STXlib. No program of MIR implements a facility STXlib has, in whole or in part, for any reason, including to make MIR easier to compile.
2. **Where STXlib falls short, the shortfall is a request of STXlib,** stated as a behaviour and delivered as a branch of STXlib handed in to STXlib's own integrator through GUI.Forms' Coordinator's queue. MIR keeps a facility of its own only when nothing like it belongs in STXlib by STXlib's own stated scope.
3. **MIR's language is STXlib's.** MIR is written in C++20 under the house style and under every rule STXlib sets for itself and its consumers (`studies/mir-on-stxlib.md`, section 4): failures as data and no exceptions; no `std` type in a public header; the allocator and membrane rules; STXlib's naming. MIR's own code additionally uses no run-time type information, no recursion over data, and no host floating point in target arithmetic. The narrow dialect of the first Core brief, and every ban in it that STXlib's own headers break (constructors and destructors, concepts, variadic templates, the compiler's type-trait builtins), is withdrawn.
4. **libc++ is used as STXlib uses it.** MIR includes a standard header only where STXlib's rules allow a consumer to.
5. **Transcendentals are STXlib's.** Wherever MIR evaluates a mathematical function, in constant folding or anywhere else, it calls STXlib's kernels, which give the same bits on every host. Target arithmetic in formats a host cannot be relied on to have stays in software in MIR (rule 7).
6. **Fingerprints are BLAKE3** by the owner's ruling of 2026-12-23. STXlib has BLAKE2s and SHA-256 and no BLAKE3, so BLAKE3 is a request of STXlib; the study's suggestion of SHA-256 in its place was not accepted and is not followed.
7. **MIR keeps:** the software arithmetic of target number formats (fixed-width integers to 128 bits, unbounded integers, IEEE binary16, binary32, binary64 and binary128 and the x87 format with per-target rules, exact literal conversion), because STXlib's numeric text is for host formats; command-line scanning; the test runner; the stored finding, position and origin records; the allotment of identity kinds; and everything that is compiler or build-database logic. All of it stands on STXlib's types and allocator.

## Requests of STXlib

From `studies/mir-on-stxlib.md`, section 3, with the Coordinator's rulings. Each is one branch of STXlib, written in STXlib's style with STXlib's kind of tests, by MIR's coders, starting from what MIR.Core built and proved where that exists.

| # | Behaviour | Ruling |
|---|---|---|
| R2 | A general arena with marks and a fixed-block pool, over STXlib's allocator | Requested. From Core's `memory` |
| R3 | The never-moving growable array, which exists privately, made public with typed handles | Requested |
| R4 | File mapping: read-only, and shared writable with flush; one fault mechanism on every host | Requested. From Core's `os` |
| R5 | Opening an existing file for reading and writing without truncating it | Requested |
| R6 | Durable rename and directory synchronization | Requested |
| R7 | The change time among a file's facts | Requested |
| R8 | Child processes with a complete environment, a working directory, bytes for standard input, standard output and standard error apart, and the killing of a whole process group | Requested. From Core's `os` |
| R11 | The table hash made public and frozen, so it may appear in stored formats | Requested |
| R12 | Byte-classification kernels over 64-byte blocks at the three SIMD tiers | Requested. From Core's `simd` |
| R14 | A bit set | Requested |
| R16 | A check of a JSON object's members against a set: unknown and missing members refused | Requested; this is the strictness the owner asked of manifests |
| new | BLAKE3, scalar and at the two vector tiers, with an incremental form, against the official vectors | Requested. From Core's `hash` |
| R1 | Reserved address ranges with commit on demand | Not requested. MIR's structures are built from allocator blocks and the never-moving array; nothing reserves address space |
| R9 | Task stacks and switching between them | Not requested now. See below |
| R10 | Multi-lane SHA-256 | Not requested. Fingerprints are BLAKE3 |
| R13 | Priority re-key in the priority queue | Not requested. MIR.Order re-inserts and discards the stale entry |
| R15 | A public exact big integer | Not requested. It stays in MIR's `number` unless STXlib asks for it |

## Tasks run on threads

The first briefs gave every task a stack of its own and a context switch written in assembly. STXlib's stack anchor, stack walker, trace engine and ManagedThread safe points all assume one stack per thread, so that mechanism could only be built inside STXlib, as a deep change. MIR does not ask for it. A task of MIR.Order runs on an STXlib thread; a task that must wait blocks on STXlib's address-keyed wait; the scheduler bounds the number of tasks running at once to the worker count and starts or wakes another when one blocks. A producer is still ordinary straight-line code, and no producer is a state machine. The cost is a kernel switch per park and a thread per parked task; tasks are coarse, so it is accepted, measured in MIR.Order's done-when, and revisited only if the measurement says so.

## The bootstrap

Stage 0 can no longer be one header-free source file that knows nothing but itself. It is, in order: a pinned list of seed-compiler commands, written out in full with no logic, that builds the part of STXlib MIR stands on and the seed builder; then the seed builder, itself written on STXlib, building everything from manifests. The list is generated by the seed builder from the manifests and committed, and a test regenerates it and compares.

The part of STXlib that MIR stands on is `stxlib_state` and `stxlib_boundary` whole and the named subset of `stxlib_algorithms` (`studies/mir-on-stxlib.md`, section 5.2). Building it without CMake must reproduce what section 6 of that study lists: the mathematical kernels compiled twice on x86-64 with different definitions; STXlib's own `math.h` first among system includes; two sources compiled with exceptions; one header generated at configure time; and about eight configure-time probes, each of which becomes a declared fact of the target. STXlib therefore carries a manifest in MIR's format in its own repository, and is the first repository so described.

Milestone M2, MIR compiling MIR, now follows M3: MIR must compile STXlib and the libc++ STXlib uses before it can compile itself. GUI.Forms needs both in any case, so no work is added; two milestones change places.

## What becomes of MIR.Core

MIR.Core's integrator and seats stay. Their work is now, in this order: the contributions to STXlib above, each ported from Core's proven code into STXlib's style on a branch of STXlib; then MIR.Core as it remains, which is `number`, `cli`, `test`, `finding` and the identity rules, rewritten onto STXlib's types. Core's published headers stay on `main` until the programs that would have inherited them are rewritten, and are then removed in one commit.
