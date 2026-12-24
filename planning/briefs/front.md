# Brief: MIR.Front

Program 9 of MIR (`planning/MIR.md`, section 4.9). Parents: MIR.Core for `coordinate`, `diagnostic` and `lex`; MIR.Core, MIR.Order, MIR.Base and MIR.Object for `file`, `names` and `prep`. Tree: `mir/front/` in malkuth-software/stx_build. Integrator branch: `mir/front`. The first three modules start when MIR.Core builds in the yard; the other three start when MIR.Base builds and are specified in a second part of this brief, written then.

The owner's direction for every instruction given to a coder, to be carried word for word in each piece the integrator hands out:

> Write in the imperative, as though addressing an infinitely capable engineer who understands every relevant mathematical, computational and engineering concept but has no prior knowledge of the particular system being requested. Describe precisely what is to be constructed, its purpose, its inputs and outputs, the theoretical and algorithmic formulation by which it should operate, the properties it must preserve, and the objective it should optimize. Derive the design from the fundamental nature of the problem. Use exact technical vocabulary freely. Prefer dense, coherent paragraphs. Omit tutorials, analogies, persuasion, conversational framing, speculative alternatives and explanations of established concepts. Every sentence should contribute information necessary to constructing the intended system.

## 1. What to construct

MIR is a compiler system for C11 and C++20 in which every result is an answer stored with the observations that justify it and reused wherever those observations hold. Its governing idea for the front end, in the owner's words, is that the compiler never re-reads: a file is tokenized once per distinct content, a header is preprocessed once per distinct set of facts it tested, and positions are kept apart from content so that moving text does not disturb what the text means. Construct the first stage of that front end: the representation of source positions; the diagnostics engine every later program reports through; and the lexer, which turns the bytes of one file into a compact token array that is a pure function of those bytes and a lexical profile.

The properties to preserve: the token array of a file is identical on every host and at every SIMD tier; it contains no absolute path, no position outside the file and nothing that depends on where the file was included from. The objective: lexing throughput in bytes per second on the build host at its baseline tier, and bytes of token array per token.

Write in the MIR dialect and under the conventions of section 2 of `briefs/core.md`, which bind this program unchanged.

## 2. The modules of the first part

### 2.1 `coordinate`

A source is identified by the content identity of its bytes. Within a session a source is interned to a `Source` handle. A `Position` is a source and a byte offset; a `Range` is a position and a length. Nothing stored by any program holds a line number, a column or a path; those are computed from a position when a diagnostic is rendered or a tool asks. Provide the line index of a source, an array of line-start offsets built in one pass over the newline bit plane the lexer already computes, recognizing both line endings; conversion of an offset to line and column, with the column both in bytes and in displayed cells for the caret line; and the `LineMap` overlay through which a later module applies `#line` directives to give presumed file and line. Provide `Origin`, a handle into a table that will express, for a token produced by macro expansion, where it was spelled and where it was expanded; define the table's record here (kinds: in a file; spelled in a macro definition and expanded at an origin; an argument of an expansion) and leave its population to the preprocessor.

### 2.2 `diagnostic`

A diagnostic is data and is part of the answer of the producer that issued it, so that a reused answer replays its diagnostics. `Diagnostic` holds an identity, an origin, typed arguments (text, integer, a name, an opaque handle a later program knows how to print), notes, and fix ranges with replacement text; it holds no rendered text. Identities are 32-bit numbers in ranges allotted one per program in a table this module owns; a program's catalogue gives each identity a name, a default severity, the name of the Clang warning flag it corresponds to where one exists, and a message template with numbered placeholders and the selection and plural forms the templates need. Define the catalogue's file format and write the host tool, in the MIR dialect, that turns a catalogue into constant tables; the manifest's generator step runs it.

`Policy` maps identities to severities (ignored, remark, warning, error, fatal) from the warning options the invocation census records: the group options, their negations, promotion of all warnings or of one to errors, and regions set by diagnostic pragmas, which make the policy a function of position. Reproduce the group membership of Clang 23 for every warning MIR implements, in a table owned here to which every program contributes its rows. A `Sink` collects one producer's diagnostics in emission order. Rendering orders a unit's diagnostics by position and then by emission sequence, and writes the text format tools parse today (file, line, column, severity, message, the flag in brackets, the source line with caret and ranges, fix hints) and a line-oriented machine format. Rendering is the only place a path or a line number appears.

### 2.3 `lex`

Input: the bytes of one source and a lexical profile, C11 or C++20. Output: one `TokenArray`, a single contiguous little-endian block with a versioned header that is stored and mapped as it stands. It holds parallel arrays of eight bytes per token: kind (8 bits), flags (8 bits: first on its line, preceded by white space, spelling needs cleaning; whether a token lies in a directive is the preprocessor's to decide and is not recorded), length (16 bits, with an escape to a side table for longer tokens) and offset (32 bits); a side array giving, for each identifier token in order, the table hash of its cleaned spelling; a buffer of cleaned spellings for the tokens whose source bytes contain a line splice, a trigraph or a universal character name; the ranges of comments; and the line-start offsets. Ordinary spellings stay in the source and are never copied.

The tokens are preprocessing tokens: identifier; preprocessing number; character constant and string literal, each with its encoding prefix and, for strings, the raw form; every punctuator of the profile as its own kind, digraphs included; and a kind for a byte that begins no token. Header names are context-dependent and are produced by a separate entry point the preprocessor calls at the position after an include directive's name or a has-include operator. Apply translation phases 1 to 3 exactly as the profile's language defines them and as the seed implements them: validation of UTF-8 and removal of a byte-order mark; trigraphs in the C11 profile only; line splicing, including the seed's tolerance of trailing white space before the newline; comments of both forms; raw string literals in the C++20 profile, inside which splices and trigraphs are not applied; digit separators in the C++20 profile; maximal munch with the language's stated exceptions. Malformed input never fails the lexer: it yields tokens and diagnostics, as data.

Formulate the work as bit-parallel classification with an exact continuation. Over each block of 64 bytes compute, with MIR.Core `simd`'s `mask_equal` and `mask_in_range` at the selected tier, the bit planes the scanner consults: identifier-continue, horizontal white space, newline, double quote, apostrophe, backslash, star, and the bytes of 128 and above. The scanner then moves from token to token: it dispatches once on the class of the first byte and finds the end of each run (an identifier, a number, white space, the body of a comment, the body of a literal up to the next quote, backslash or newline) by bit scans over the planes, crossing block boundaries by carrying the scan, so that its work is proportional to the number of tokens and escapes rather than to the number of bytes. Planes are computed once per block and only for blocks the scanner reaches. No decision is taken per byte inside a run. Every tier yields the identical array.

## 3. Tests and the done-when

The oracle is the seed's raw lexer: for every file of the corpus and both profiles, MIR.Boot's oracle harness stores the seed's raw token dump, and the token kinds, spellings and positions of `lex` must equal it token for token. Ask MIR.Boot's integrator for that answer kind through its inbox on your first day. Add generators of adversarial sources: bytes weighted toward quotes, backslashes, slashes, stars, newlines and prefix letters; runs that cross a block boundary at each of the 64 phases; every literal form interrupted by end of file; splices inside every token kind; invalid UTF-8 at every position within a sequence. On generated input the three tiers must agree with each other and with a straightforward byte-at-a-time reference lexer written for the purpose and kept as the permanent comparison. For `diagnostic`, render a generated set and compare the text format with the seed's rendering of the same diagnostics on the same sources. For `coordinate`, compare line and column of every token against the seed's dump.

Provide the tool `mir-front` with subcommands to dump a file's tokens in the oracle's normal form, to time the lexer over a file list, and to render a diagnostic catalogue.

The first part is done when, in the yard, built by the seed for x86-64 Linux natively and AArch64 Linux under emulation: tokens equal the seed's for every corpus file under both profiles; the tiers and the reference agree on a million generated sources; every test passes with and without sanitizers; two clean builds give identical bytes; and the throughput of each tier over the corpus is reported in bytes per second with the average bytes of array per token.

## 4. Order of work

Three lines side by side: `coordinate` with the origin record; `diagnostic` with the catalogue format, its tool and the policy; `lex`, split between two coders as the scanner with its planes and the reference lexer with the generators. Give each coder one module at a time with its section of this brief, section 2 of `briefs/core.md` and the owner's direction above.

MIR.Tree and MIR.Parse will be written against `coordinate`, `diagnostic` and the token array; publish their headers and the array's layout to `main` as soon as they are stable. The integrator alone builds, in the yard on the NUC through the slot queue (`mir/boot/YARD.md`). Nothing is compiled on the laptop. Contact the Coordinator for three reasons only: a need that requires design beyond what is written here; a successful build of the done-when; a tie over whether something belongs in Front or in another program.

## Amendments from the critique of the briefs

These amendments bind. Where one differs from the text above, the amendment governs. They are the upheld findings of nine critics on 2026-12-23 (`results/MIR-critique-briefs.md`), each a defect, the change that cures it, and the second reader's adjustment to that change.

The Coordinator read every finding below and rules as follows where a finding left a choice. MIR declares no virtual function: an interface with more than one implementation is a constant-initialized record of function pointers taking a leading `void* self`. MIR's own assembly is unpreprocessed `.s` in GNU syntax, one file per calling convention, selected by the manifest. Generated headers are never committed; the seed builder stages them under `out/gen/<program>/include/`. A program builds against its parents as published on `main`, never against another integrator's working tree. The diagnostic record, the storable position and origin records, the `IdentityKind` enumeration and the frozen `table_hash` live in MIR.Core; MIR.Front keeps the catalogue tool, the policy and rendering. The generic demand table lives in MIR.Base; MIR.Tree owns the table of semantic questions and MIR.IR the table of back-end questions. MIR.Object publishes first a dependency-free header of the numeric enumerations every program shares (`TargetId`, `ConventionId`, `TlsModel`, `SectionRole`, `IsaMark`). A reference in code is one format-neutral record defined by MIR.Object, which alone maps it to each format's native relocation kind. A question whose answer depends on where it is asked keeps that point out of its identity and records what it read there as observations. Where a finding offers alternatives and no ruling above settles it, take the verifier's adjustment.

### front-1 (blocker)

**Defect.** Source is a session-interned handle and Origin a handle into a table, yet both are written into stored answers. Tree stores a parallel origin array in every chunk. Base stores each producer's diagnostics with its answer, and Diagnostic holds an origin. A session handle means nothing once the answer is reused in another session, so every replayed diagnostic and every stored tree origin breaks. Origins also have to compose across reuse: a header preprocessed once is reused in many units, so its origin table belongs to the header's answer, not the unit's. No stored form is defined for either.

**Change.** Define two forms, exactly. Stored form: an answer carries a source table (the content identity of each source it refers to). A stored Position is (source-table index u32, offset u32). A stored Origin is (origin-table index u32) into the origin table of the answer that produced the token, with a record kind that points to an origin in an imported answer (that answer's identity plus an index), so origins from reused headers compose. Session form: the Source and Origin handles, with load and store conversions provided by `coordinate`. Give the byte layout of both records. State that Tree chunks, diagnostics in answers and IR origins hold only the stored form. Since IR cannot include Front, also state that the stored record is plain bytes (u32 words) that IR carries without Front's header.

**Adjustment.** As proposed, with two additions. First, the stored source table names content identity only: no path, no include site. That keeps front 1's rule that nothing depends on where a file was included from, and keeps Tree's chunk identity unit-independent (see front-10). Second, publish the stored Position, Range and Origin records as plain u32 words in a header-free layout section of front.md, so IR and Tree can copy them without including Front.

### front-2 (blocker)

**Defect.** The planes cannot implement the C11 profile the brief requires. No `?` plane is computed. In C11, `??/` is a backslash, and before a newline it is a line splice. So a run scan that stops only at quote, backslash or newline ends string, character and comment bodies in the wrong place. For example, `"a??/"b"` is one string, and a `//` comment ending in `??/` continues onto the next line. Lexing may use `?` only through the trigraph check, but nothing finds it. There is also no `\r` plane. The seed treats a lone CR as a newline as well as CRLF, and a splice may be backslash-CR-LF, but the line index recognizes "both line endings" from a newline plane built on LF only. Line numbers, splices and comment ends then all differ from the seed on CR input.

**Change.** Add a `?` plane, consulted only when the profile enables trigraphs. Define a run terminator as quote, backslash, newline, or (with trigraphs) `??` followed by one of `=/'()!<>-`, with `??/` treated as a backslash. Add a CR plane. Define the newline plane as LF or CR, and define a line end as LF, CRLF or lone CR, as the seed's line table does. Define a splice as a backslash (or `??/`), then optional horizontal white space, then one line end, matched across block boundaries. Add generator cases for each trigraph and for CR and CRLF at every block phase.

**Adjustment.** As proposed. Also state the seed's line-table rule exactly: LF, CR, CRLF and LFCR each count as one line end, with LFCR counted as one as Clang's ComputeLineNumbers does. Make the `?` plane part of run termination only when the profile's trigraph switch is set to apply, and mark trigraph-bearing tokens needs-cleaning from the same plane.

### front-3 (major)

**Defect.** A two-valued profile (C11 or C++20) does not match what the seed is invoked with, so tokens will differ from the oracle. STXlib's C files set no -std and compile at Clang's default C dialect, gnu17, where trigraphs are off (only warned) and, in recent Clang, raw string literals are on in GNU C modes. Behaviour also differs by profile in ways the brief does not list. These must be fixed per profile:
- `$` in identifiers
- the u8 character prefix: a prefix in C++20, but in C11 `u8` followed by `'a'` is two tokens
- the user-defined-literal suffix
- the `<::` exception
- `<=>` against `<=` then `>`
- `::`, `.*` and `->*` in C
- the Unicode identifier tables: C11 Annex D ranges against the XID_Start and XID_Continue tables Clang applies in every C++ mode
- whether trigraph sequences raise a -Wtrigraphs 'ignored' diagnostic

**Change.** Make the lexical profile a fixed record of switches derived from the language and dialect feature slots, stored in the TokenArray header and hashed into its key:
- trigraphs: apply, warn or ignore
- digraphs
- raw strings
- digit separators
- u8 character prefix
- user-defined-literal suffixes
- `::`
- `<=>`
- the `<::` rule
- `$` in identifiers
- the Unicode identifier table: C11 or XID

List the record's value for each of -std=c11, gnu17 and -std=c++20, each checked against the seed's raw dump before coding. Define the identifier-continue plane as including `$` when that switch is set. Name the Unicode tables and their source data (UCD version) as generator inputs.

**Adjustment.** As proposed. Also derive the profile solely from the language and dialect feature slots (MIR.md 4.3 `feature`), so that the TokenArray key ('keyed by content and lexical profile', MIR.md 4.9) is the profile record's identity. Record the seed's actual default C standard by running it once, rather than assuming gnu17.

### front-4 (major)

**Defect.** The layout leaves the very interfaces Parse, Tree and the preprocessor are written against in parallel for each coder to invent:
(a) The length escape is unspecified: no sentinel value, no side-table key or search rule. Raw strings and long literals exceed 64 KiB.
(b) No token is linked to its cleaned spelling. The buffer is said to exist, but token i cannot find its entry.
(c) The identifier hash array is ordered by identifier rank, so a random-access token index (macro bodies, tentative-parse marks) needs a rank structure that is not specified.
(d) There is no user-defined-suffix flag or suffix offset. In C++20, `"abc"_x` and `'a'_y` are single tokens and the parser must split them.
(e) There is no erroneous-literal flag for unterminated or malformed literals, and none for an unterminated block comment.
(f) "First on its line" and "preceded by white space" do not say whether lines are logical (after splices) or physical, or whether a comment counts as white space. The seed uses logical lines and counts comments as white space, and stringizing depends on it.
(g) The 32-bit offset sets an unstated 4 GiB limit with no refusal.
(h) The header field list, the version, the section order, alignment and the comment-range encoding are all unstated.

**Change.** Give the byte layout in full:
- header: magic, version, profile record, token count, source byte count, and offset and count of each section, every section 8-byte aligned
- kind, flags, length and offset arrays
- long-length side table: sorted (token index u32, length u32), used when length is 0xFFFF
- cleaned-spelling index: sorted (token index u32, buffer offset u32, length u32)
- identifier hash array: one u64 per token, parallel to the hot arrays, zero for tokens that are not identifiers; or a per-64-token rank prefix if density matters
- comment ranges: (offset u32, length u32)
- line starts: u32 each
- lexer diagnostics (see front-6)

Define the flags: logical first-on-line; leading space, with comments counting as space; needs cleaning; has a user-defined suffix, with the suffix start in the cleaned or side record; erroneous. Refuse a source of 2^32 bytes or more with `limit`.

**Adjustment.** As proposed, or at minimum state that the integrator fixes the full layout, header, section table, escape and index records, flag semantics (logical lines, comments as white space), before either lex coder starts, and publishes it in `mir/front/` as the shared contract. Whether the identifier hash array is stored at all depends on the front-5 decision.

### front-5 (major)

**Defect.** The stored, mapped TokenArray embeds `table_hash` values, but Core says that hash is never stored. Coders following both briefs must break one of them, or each picks a different stored hash. That makes the token array's bytes, and so its identity, disagree between the lexer and every reader that recomputes or checks it.

**Change.** State the rule once in front.md and ask Core to amend 3.7 to match. Either: (a) `table_hash` is declared a frozen, specified function (algorithm and constants fixed, changed only with an epoch change) that may appear in stored formats, and the TokenArray stores it; or (b) the TokenArray stores no hash, and the hash array is built at map time into a session-side array. Name the chosen option in the layout.

**Adjustment.** Prefer option (a): freeze `table_hash` as a specified function, with algorithm and constants fixed and changed only with an epoch change, and allow it in stored formats. Amend core.md 3.7 to say so. That keeps loading a mapping, which Tree states as an objective and Front implies by 'stored and mapped as it stands'. If (b) is chosen instead, drop the side array from the TokenArray contents in 2.3.

### front-6 (major)

**Defect.** Lexing the whole file context-free before the preprocessor runs gives tokens and diagnostics the seed never produces.
(1) `#include <it's.h>` lexes as an unterminated character constant. `#include <a//b.h>` starts a comment, and `<a/*b.h>` starts a block comment that can swallow the rest of the file. A separate header-name entry point called later cannot repair the following tokens.
(2) The seed lexes conditional groups that are skipped, and the text of `#error` and `#warning`, without lexer diagnostics: apostrophes in `#if 0` prose are common. The brief makes lexer diagnostics data, but the TokenArray has no section for them, so the preprocessor cannot drop the ones that fall in skipped or header-name ranges.
(3) C++20 header-unit `import <x>;` lines and `__has_include(<...>)` also need header names.

**Change.** Have the lexer itself recognize the directive-head pattern, which is still a pure function of the bytes. A header name is lexed in the main pass and given kind header_name at these places:
- a `#` first on its logical line followed by `include`, `include_next` or `import`
- `__has_include(` or `__has_include_next(`
- in C++20, a logical line beginning with `import` or `export import`

Add a lexer-diagnostic section to the TokenArray: (diagnostic identity, offset, length, argument word), sorted by offset. State that `prep` emits only the entries that fall outside skipped groups, `#error` and `#warning` text, and header-name tokens, so the lexer never writes to a Sink directly.

**Adjustment.** As proposed for header-name recognition in the main pass: `#` or `%:` first on a logical line, then `include`, `include_next` or `import`, with comments and white space allowed between, and the `__has_include` forms. Keep the separate entry point for header names assembled from macro-expanded tokens. For diagnostics, the lexer's diagnostics need not live inside the TokenArray. State instead that the lex answer's diagnostics are data that `prep` consumes and filters by range (skipped groups, #error and #warning text, header names), and that they are never replayed directly to a unit's Sink.

### front-7 (major)

**Defect.** The oracle assumed does not exist in the form stated. Boot's harness stores only the post-preprocessing token sequence, with line markers dropped and no positions. The seed's raw dump (`clang -cc1 -dump-raw-tokens`) differs from the TokenArray in ways nobody is told to normalize:
- it writes to stderr, for the main file only
- in keep-whitespace mode it emits white space as `unknown` and comments as `comment`
- every identifier and keyword is `raw_identifier`
- a digraph prints under its equivalent's kind (`<:` as l_square)
- spellings are printed cleaned and unescaped between quotes, so raw strings and white space containing newlines or `'` break line parsing
- positions are physical line and column, not offsets
- raw mode makes no header names and emits no diagnostics, so the lexer's diagnostics and header names have no oracle at all

The brief also tells the `mir-front` coder to dump "in the oracle's normal form", which nobody has defined.

**Change.** Fix the oracle command and the normal form in front.md, and send the same text to Boot as the answer-kind request. Run `clang -cc1 -dump-raw-tokens` per corpus file (each header as main file) with the profile's -std and language flags. Normalize as follows:
- drop `unknown` tokens whose spelling is all white space
- turn `comment` tokens into comment ranges
- compare the kinds of identifiers and keywords as one class
- compare punctuators by kind plus raw spelling, so digraphs are distinct
- turn line:col into offsets through the file's line table
- escape the spelling as hex

State that header-name tokens are compared only through the preprocessed-stream oracle. Lexer diagnostics are compared against the seed's `-fsyntax-only` output (or `-E` with diagnostics) on dedicated malformed-input files, not against the corpus dump.

**Adjustment.** As proposed. Put the normal form in front.md and send the identical text to Boot as the answer-kind request, since Boot owns one documented normal form per kind. Spellings in the dump are printed cleaned, so compare cleaned spelling plus raw offset and length.

### front-8 (major)

**Defect.** An "opaque handle a later program knows how to print" cannot work. A handle is session-local, yet diagnostics are stored and replayed in other sessions. Under the lower triangle Front cannot call Tree's or Abi's printer, and no dispatch mechanism is given. Clang's message text, which the rendering must reproduce, needs template operators that "selection and plural forms" does not cover: `%select`, `%plural`, `%s`, `%ordinal`, `%diff` (template type diffing over two arguments together), `%q` (qualified name), `%sub` and `%enum_select`. Type arguments are also printed with an `aka` desugaring. Each program writing its catalogue later will invent its own syntax and argument encoding.

**Change.** Define argument kinds as numbers allotted per program, in the same table as the diagnostic identity ranges. A stored argument is (kind u16, payload length, payload bytes), where the payload for a type or entity is its persistent identity plus whatever printing needs, never a session handle. Add a printer table: an array of function pointers indexed by argument kind, filled by MIR.Driver `register` at start-up, with the signature `print(payload, PrintOptions, Writer&)`. Fix the template syntax as Clang's (`%N`, `%select{..|..}N`, `%plural{..}N`, `%sN`, `%ordinalN`, `%diff{..}N,M`, `%qN`, `%sub{..}`) and put its grammar in the catalogue format, with a line-oriented catalogue record: identity name, default severity, Clang flag, group list, template.

**Adjustment.** As proposed, with one change: the printer table is owned by Front `diagnostic` and filled by MIR.Driver `register` (MIR.md 4.27), so Front calls no program it cannot include. State that rendering a diagnostic whose argument kind has no registered printer is a defect that the renderer reports, not a silent fallback.

### front-9 (major)

**Defect.** Policy is underspecified at the points where producers and renderer must agree.
(a) The brief does not say whether producers store diagnostics unfiltered and severity is applied at render, which answer reuse across warning flags needs, or whether they observe the policy. Fatal errors and -Werror counts change whether compilation proceeds, so some part must be known at production.
(b) Regions set by `#pragma clang diagnostic` are a function of position in the unit's expansion order, not of (source, offset). A header reused across units sees different pragma states from its includers, and the Position defined here cannot express that.
(c) Warnings in system headers are suppressed (with -Wsystem-headers and `#pragma GCC system_header`). Without this, libc++ floods every build and -Werror builds fail.
(d) The group table is "owned here, to which every program contributes its rows", but Front is built before those programs and cannot include them. Expanding -Wall needs all rows. There is also no mechanism for unknown or unimplemented group names: `-Wno-unused-command-line-argument` and `-Wno-attributes` are in the census and must be accepted silently, and `__has_warning` needs the full name list.

**Change.** State the following:
- Producers store every diagnostic unfiltered, at its catalogue severity. Policy is applied at render and at the unit's error decision.
- The fatal and error-limit stop is decided by the pipeline from the rendered count, never inside a reused producer.
- Policy regions are keyed by the unit's expansion ordinal (the position in the unit's token stream), and diagnostics carry their unit-level origin when rendered.
- Add an `in system header` property per included file instance, and the suppression rule.
- Front owns the complete Clang 23 group-name list and its group-to-group nesting, extracted by a host tool from DiagnosticGroups.td of the seed's source. Each program's generated catalogue table registers its identity-to-group rows at start-up through MIR.Driver `register`.
- A known group with no implemented members is accepted silently, and an unknown name raises the seed's unknown-warning-option diagnostic.

**Adjustment.** As proposed, except for the first point: 'producers store every diagnostic unfiltered' would force expensive analyses, such as the Lint flow checks, to run even when disabled. Better: a producer stores its diagnostics at catalogue severity, unfiltered by policy. Whether a costly group is computed at all is a feature-slot observation recorded in the producer's trace, so reuse stays correct. Policy is applied only at render and at the unit's error decision.

### front-10 (major)

**Defect.** Identifying a source only by its content identity loses what rendering and the preprocessor need. Two files with identical bytes, such as empty headers or copies, become one Source. The seed renders the path by which the file was reached, `__FILE__` expands to it, and `#pragma once` works by file identity, not content. The renderer must also print the seed's 'In file included from' stack and 'expanded from macro' notes. Those need the unit's inclusion graph and origin chain, and no input to the renderer is defined for them. The Origin record kinds also miss tokens the preprocessor makes: `##` pastes and `#` stringizing (spelled in a scratch buffer), `_Pragma` destringizing, builtin macro results (`__LINE__`, `__COUNTER__`), and tokens from the predefines and command-line -D buffer. Nor does it give the included-from link of a file origin. Ordering a unit's diagnostics by position is not the seed's order, which is emission order with notes attached (instantiation diagnostics come at the end of the unit). So the text comparison in section 3 fails.

**Change.** Split identity in two. Content (the TokenArray key) is the content identity. A file instance is (content identity, root, relative path as reached, include parent's origin, system-header flag), and it is what a Position's source-table entry names. Add origin kinds:
- file instance with include site
- macro-definition spelling with expansion origin
- macro argument with expansion origin
- scratch (paste or stringize result) with expansion origin
- `_Pragma` with expansion origin
- builtin-macro result
- predefines or command line

Specify the renderer's inputs: the unit's file-instance table, origin table, LineMap and the source bytes. Specify its output of the include stack and macro notes in the seed's text. Change the order to emission sequence within a unit, with notes kept after their diagnostic, and keep ordering by position only for the machine format.

**Adjustment.** Keep stored Positions naming content only, as in front-1. Make the file instance a unit-level record owned by the unit's preprocessing answer, never by a reused header answer: (content identity, root, relative path as reached, include site as a unit-level origin, system-header flag). The renderer takes that table, the unit's origin chain, the LineMap and the source bytes, and from them produces the include stack and the macro notes in the seed's text. Add the missing origin kinds:
- scratch (paste or stringize result) with its expansion origin
- `_Pragma` with its expansion origin
- builtin-macro result
- predefines buffer
- command-line buffer

Keep the deterministic order by position, with notes kept after their diagnostic. Have section 3 compare rendered diagnostics with the seed's as a multiset of (location, severity, message, flag, notes).

### interfaces-1 (blocker)

**Defect.** No brief defines a storable encoding of a source position, a macro-expansion origin or a diagnostic. Front defines only session handles, yet Tree chunks, token arrays, stored diagnostics and IR side tables must all persist positions.

**Change.** Add to front.md 2.1 a persistent `StoredPosition` record: 16-byte content identity, u32 offset, u32 length. Add a persistent expansion-origin record: kind, spelling position, expansion position, macro definition identity. Specify that stored origin chains are interned per answer object, and that session `Source`/`Origin` handles are resolved through a load-time array, the same way Tree resolves imports. Put the same storable position record in a module below IR, either Core `base` or Object `model`, so that Front, Tree and IR share one layout. ir.md 2.5 then defines the instruction origin as that record plus an inlining-chain index. front.md 2.2 forbids session handles in a stored Diagnostic and requires its arguments to be text, integers or identities.

**Adjustment.** Same substance, but put the storable position record in Core, not 'Core or Object'. IR `form` inherits Core only; Object is a parent of `interpret` alone, so a record in Object `model` would not reach `form` without changing its parents and start wave. Define in Core `hash` (or a small module just above it) `StoredPosition {Identity source; u32 offset; u32 length;}` and a stored expansion-origin record, both interned per answer object and resolved to session handles at load through an array, as Tree does for imports. Front `coordinate`, Tree `store` and IR `form` all use that one layout. front.md 2.2 forbids session handles in a stored Diagnostic.

### interfaces-5 (major)

**Defect.** Front (program 9) owns the one diagnostic record, the allotment of identity ranges per program, and a group-membership table 'to which every program contributes its rows'. Programs 3, 4, 6, 7, 8 and 17 cannot include Front, yet each must report findings as data. Programs above 9 must contribute rows to a table compiled into Front, which is an upward dependency the manifest forbids, because manifest paths may not leave the program's folder. Each of the lower programs will invent its own finding record, and the driver will have to guess how to render them.

**Change.** Move the diagnostic record (identity, a storable position per finding 1, typed arguments, notes and fixes) and the range allotment into Core, as a `finding` module after `containers`, or into Object `model`. Keep in Front only the catalogue tool, Policy and rendering. Replace the shared group table with per-program catalogue fragments: each program's own generator step emits a constant array of catalogue and group rows, and Driver `register` passes all the arrays to Policy at start-up. State in each lower brief that its findings use this record and its allotted range.

### interfaces-7 (major)

**Defect.** The identity and registry number spaces have no allotment, and one stored format violates Core's hash contract. Core makes every identity 'one kind byte followed by the bytes', but no brief allots kind bytes, so a token array, chunk, trie page, listing, feature set and answer could share a kind and collide. Base kinds are 'registered with a number', and feature slots have 'permanent numbers', but nobody owns either numbering. Base 'knows nothing of compilers' yet lists the first slots (target architecture, binary conventions and others) without the value enumerations that Front `names` and Object must agree on. Front stores `table_hash` values inside the persistent TokenArray, which Core says is 'never stored'.

**Change.** core.md 3.7: add an `IdentityKind` enumeration owned by Core, with ranges reserved per program (as Front does for diagnostics), and require each stored object kind to take its byte from it. base.md 4.1: allot question-kind number ranges per program in the same way. base.md 3.1: state that Base registers only slot numbers and types for the ten first slots, and that their enumerated values are Object's `TargetId` and `ConventionId` values (finding 6), stored as integers. For `table_hash`, either change core.md 3.7 to declare it a frozen, stored-safe function whose constants are part of the format version, or change front.md 2.3 to store the content identity prefix, or nothing, and recompute the table hash at load.

### dialect-selfhost-asm-files (major)

**Defect.** MIR's own source contains assembly files, and the briefs route them through features that M2 would otherwise not need and that one brief does not provide. Core asks for one `.S` file 'written for both the System V and the Windows calling conventions', which implies preprocessor conditionals inside assembly. Insn `asm` accepts only 'already preprocessed' input. Front's lexer has exactly two profiles, C11 and C++20, and none for assembler-with-cpp. In that mode, apostrophes and '#' comments must not produce errors, and the preprocessor may not reinterpret assembly text. So no program owns preprocessing `.S` files. The asm brief also makes M2 depend on its whole surface (Intel syntax, macros, repetition, conditionals, every format's unwind directives), even though MIR's own files need a few dozen directives. The four context-switch routines on three formats need format-specific spellings (ELF `.type`/`.size` and the `.note.GNU-stack` note without which the linked stage-2 image gets an executable stack; the Mach-O underscore prefix and `.private_extern`; COFF `.def/.scl/.endef`). The brief lists none of them, so whoever writes the routines and whoever writes the assembler will disagree.

**Change.** In core.md, require MIR's own assembly to be unpreprocessed `.s` files in GNU syntax (AT&T on x86-64), one file per convention (sysv_x86_64, win_x86_64, aapcs64_elf, aapcs64_macho, win_aarch64), selected by the manifest's `when os/arch`, using only this list: .text, .globl, .p2align, .section with flags, .type/.size and `.section .note.GNU-stack,"",@progbits` on ELF, `.private_extern` and the leading underscore on Mach-O, .def/.scl/.type/.endef on COFF, and no CFI or SEH directives (no unwinding ever passes through these routines). In insn.md 2.4, make this subset the first deliverable of `asm`, before Intel syntax and macros. In front.md (second part, `prep`), add an assembler-with-cpp profile now, owned by Front, for STXlib's `.S` files at M3.

**Adjustment.** As proposed, with the files named `.s`, one per convention, and selected by manifest `when` lines. Each file uses the stated directive subset, with `.note.GNU-stack` on ELF. In insn.md 2.4, make that subset the first deliverable of `asm`. In front.md, give `prep` an assembler-with-cpp profile (no apostrophe or `#`-comment diagnostics, and no expansion inside assembly strings) for STXlib's .S files. Drop the claim that CFI and SEH are never needed, and instead state that the context routines carry none.

### dialect-selfhost-recursion-bounds (major)

**Defect.** Rule 2 forbids recursion over data, but every brief that describes a naturally recursive algorithm omits the work stack, its bound and the refusal. In each of these, a coder's default is recursion, and an unstated bound means each module refuses at a different depth. Tree: the finisher's 'order the schema's traversal visits them', the generated validator, the identity hash, the JSON dump and print, where expression depth over a 300-kilobyte initializer is unbounded. Base: trie insertion, removal with merging, batch application and root difference (depth at most 16, but unstated). Insn: symbol-expression parsing, macro expansion within macros, nested `.rept`/`.if`. Boot: manifest parent closure and cycle rejection in seedbuild, which is also a stage-0 program that must itself be in the dialect. Front: nested selection and plural forms in diagnostic templates. Inside a task the stack is 256 KiB, and deep expression trees in the corpus will overflow it with recursive generated walkers. The result is a stack fault, not the refusal that rule 2 promises.

**Change.** Add one sentence to each section named: the operation runs on a `WorkStack` of a stated bound and returns `Status::limit` naming the construct when that bound is reached. Proposed bounds: Tree traversals 1,048,576 entries, held in the task's arena and not on its stack, with the tree.table generator required to emit only iterative walkers; Base trie 16 levels, a fixed array; Insn expressions 256, macro expansion depth 64, conditional nesting 64; seedbuild a topological sort by Kahn's algorithm over the manifest graph; diagnostic templates 8. Add a test class to Tree: a chunk of depth one million is built, finished, validated, hashed and dumped inside a 256 KiB task.

**Adjustment.** Add rule 2 to core.md section 2 in one sentence: every parse, walk, substitution and evaluation over data runs on a `WorkStack` whose storage is in an arena, never on the task's stack, with a bound named in the operation's declaration, and returns `Status::limit` naming the construct when the bound is reached. In tree.md 2.4, require the generator to emit only iterative walkers, with one bound shared by the finisher, validator, identity and printers. In boot.md 3.4, state that seedbuild orders the manifest graph by Kahn's algorithm and reports the remainder as the cycle.
