# Brief: MIR.Insn

Program 7 of MIR (`planning/MIR.md`, section 4.7). Parents: MIR.Core, MIR.Object. Tree: `mir/insn/` in malkuth-software/stx_build. Integrator branch: `mir/insn`. Starts when MIR.Object's `target` and `model` build in the yard.

The owner's direction for every instruction given to a coder, to be carried word for word in each piece the integrator hands out:

> Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system.

## 1. What to construct

MIR is a compiler system that replaces the whole Clang pipeline for x86-64 and AArch64, its assembler included. Construct everything MIR knows about individual machine instructions as bit patterns and as text: one declarative table per architecture; the tool that turns the tables into code; the encoder from an instruction to bytes; the decoder from bytes to an instruction; and the assembler for assembly source files and for the templates of inline assembly. The machine program selects among these instructions, the emitter encodes through this program, the linker patches and inspects code with it, and the emitted-code review decodes with it. What an instruction computes is not this program's knowledge; selection patterns belong to MIR.Mach, keyed by the instruction identities defined here.

The properties to preserve: for every instruction form and every operand assignment it admits, the bytes equal those of the seed's assembler, so that MIR's objects are comparable with Clang's byte for byte; the decoder inverts the encoder exactly; the tables are the single source of every fact about a form, and no encoder, decoder or assembler carries a fact that is not generated from them. The objective: encoding is a table lookup and a fixed composition per form, with no search and no decision per byte.

The instruction sets are declared by the plan's rule 6 and nothing else may ever be emitted: on x86-64 the baseline through SSE2; the 256-bit tier's set (AVX2, FMA, F16C, BMI1, BMI2 and the VEX forms of the earlier vector instructions) and the CRC32 instructions, each only in functions marked for it; on AArch64 the Armv8.0-A base and NEON, with CRC32 and SHA-2 only in marked functions. Every form in the tables names the set it belongs to; AVX-512 and every other set are absent from the tables altogether.

Write in the MIR dialect and under the conventions of section 2 of `briefs/core.md`. Modules in inheritance order: `table`, `gen`, `encode`, `decode`, `asm`.

## 2. The modules

### 2.1 `table`

`x86_64.insn` and `aarch64.insn` are line-oriented text, one instruction form per row. A row gives: the form's permanent identity; its mnemonic in each assembler syntax the corpus uses; its operands, each a register of a class, a memory reference of an addressing shape, an immediate with width, signedness and scale, or a code reference with its reach; the encoding as a composition of fields (for x86-64: legacy prefixes, the REX or VEX prefix and what each of its bits takes from, the opcode map and bytes, the ModRM and SIB use, displacement and immediate widths; for AArch64: the 32-bit pattern and the placement of each operand's bits, including the encodings of logical, shifted and floating immediates); the registers and flags it reads and writes implicitly; whether it reads or writes memory and how many bytes; whether it ends a block, calls or returns; the instruction set it belongs to; the fixup kind, from MIR.Object `target`, that an unresolved reference in each operand produces; for a relative branch, its reach and the form that replaces it when the target is too far; and the two numbers MIR.Priroda prices with, the lane and the service ticks, from `studies/mir-priroda-inventory.md` (a load four ticks and one more per 64-byte line it spans, a store one per line, multiplication three, division twelve, everything else one).

Do not write the rows by hand. Transcribe them with a host tool from machine-readable descriptions published by the architectures' owners or under an open licence: Arm's machine-readable A64 instruction set description, and an openly licensed x86 encoding database. Before admitting either source, have a research agent establish its licence and report it to the Coordinator. Commit the transcribed tables with a record of the source, its version and its digest; the sources themselves are not carried.

The tables cover exactly the closure of what MIR needs, and grow by request: the forms the two selection tiers of MIR.Mach emit (begin with the integer arithmetic, logic, shift, multiply and divide, compare and test, conditional set and move, moves and loads and stores of every width with every addressing shape, address computation, extension, branches, calls and returns, stack operations, and the scalar and packed SSE2 and NEON floating-point and integer operations); the instructions behind the 481 intrinsics in use (`studies/mir-language-stxlib-stx.md`); every instruction in STXlib's assembly files and in the corpus's inline assembly; the atomics, the CRC32 and SHA-2 forms, and the system instructions the runtime needs.

### 2.2 `gen`

A host tool in the MIR dialect that reads a table and writes, deterministically, the constant tables and code of the encoder, the decoder and the assembler's mnemonic and operand matching, and a header of form identities for MIR.Mach. It validates the table first: no two forms decode from the same bytes, every operand's bits are placed exactly once, every form names a known set and fixup kind. The manifest's generator step runs it.

### 2.3 `encode` and `decode`

`encode(form, operands, storage)` writes the bytes of one instruction and returns its length and the fixups its unresolved references need. Where one instruction has several encodings, the choice is a fixed rule that reproduces the seed assembler's: the shortest immediate and displacement that hold the value, the canonical ModRM and SIB for each base and index, the canonical alias for each AArch64 form. `decode(bytes)` returns the form and operands or an `invalid` result with the offset, and never reads beyond the span. Provide the instruction-set query the emitted-code review uses to verify that a function contains only forms of its own mark.

### 2.4 `asm`

Assemble one assembly source, already preprocessed, into an `ObjectModel`, and assemble an inline assembly template with its operands substituted into a list of instructions and fixups for the emitter. Accept the GNU syntax for both architectures and the Intel syntax on x86-64, with the directive that switches between them; labels, including numeric local labels; symbol expressions; sections with their flags in each object format; symbol binding, visibility, type and size; data and alignment directives; macros, repetition and conditional assembly; the frame directives, which build MIR.Object's `FrameRecord`; the Windows unwind directives; the line directives; and the Mach-O directives the corpus uses. Resolve branches within a section, relaxing a short form to its long alternative by iteration to a fixed point from the short forms. Report every error as a diagnostic with a position, as data.

## 3. Tests and the done-when

The oracle is the seed's assembler and disassembler, through MIR.Boot's oracle harness. For every form in the tables and for generated operand assignments at and around every boundary of every field, the encoder's bytes equal the seed's assembly of the same instruction, and the decoder returns the form and operands encoded. For generated byte strings, the decoder accepts exactly what the seed's disassembler accepts within the declared sets, and re-encoding what it decoded yields the canonical bytes. Every assembly file of STXlib assembles to sections, symbols and relocations equal to the seed's, compared through MIR.Object's reader. Branch relaxation over generated layouts ends at a fixed point with every reference in reach and no longer form than needed. The generator rejects each class of malformed table row.

Provide the tool `mir-insn`: assemble a file, disassemble a section, encode one instruction given as text, and list the forms of a set.

Insn is done for its first target when, in the yard, built by the seed: the x86-64 baseline forms of section 2.1's first list pass every test above with and without sanitizers and two clean builds give identical bytes. Continue without waiting through AArch64's base and NEON, the marked sets of both architectures, and `asm`; the program is done when all of section 2.1's coverage passes.

## 4. Order of work

The row format is the first hour's work and the integrator's to settle with MIR.Mach's needs in view. Then four lines: the transcription tool and the x86-64 table; the transcription tool and the AArch64 table; `gen` with the encoder and decoder skeletons; the assembler's reader of directives, labels and expressions, which is independent of any instruction. Give each coder one piece at a time with the sections of this brief it needs, section 2 of `briefs/core.md` and the owner's direction above.

Publish the header of form identities to `main` as soon as the first table generates: MIR.Mach, MIR.Link and MIR.Emit are written against it. The integrator alone builds, in the yard on the NUC through the slot queue (`mir/boot/YARD.md`). Nothing is compiled on the laptop. Contact the Coordinator for three reasons only: a need that requires design beyond what is written here, which includes the licences of the two sources; a successful build of a done-when; a tie over whether something belongs in Insn or in another program.
