# MIR build manifests, format 1: a TOML surface over one canonical JSON document

Status: final specification for the Coordinator, 2026-12-24, on the foundation of `planning/FOUNDATION.md`. It supersedes `planning/draft/MANIFEST.md`, which was written on the earlier foundation and assumed two readers; what changed is listed in section 12. Nothing was changed or run to write it. It replaces the surface syntax of `mir/boot/MANIFEST.md` (status "frozen, version 2"), which MIR.Boot's integrator has reduced to the model, pointing here, with the `mir-program` kind's dialect words restated there under FOUNDATION.md's rule 3. It leaves that document's model as it is: blocks in declaration order, exhaustive public headers, sources with operating-system and architecture conditions, parents, link texts and link words, tests with data, tools, and generate steps with literals, including `@epochs`. The model becomes the `mir-program` kind of section 3.12. The same format also describes the owner's other repositories and outside packages. Amended on 2026-12-24 by the Coordinator's rulings on headers and package rules, which change format 1 itself, and then by the Coordinator's rulings on the open items of section 13, which are format 1 itself as well, and then by the Coordinator's rulings on items 22 to 27 of section 13 with three corrections of wording, and then by the Coordinator's rulings on items 23, 29 and 30 of section 13 (section 12, last four parts), and then by the Coordinator's ruling W5, which names the exported description of a package the export record (section 12, last part).

## Inputs

- The owner's ruling, as the Coordinator relayed it: "I would accept a port but it requires maintaining another script language. CMAKE is a well established choice. I dont know how to proceed here, but i recognize the need to replace CMAKE/MAKE type configuration with something at the very least somewhat philosophically similar to cargo." Then: "How about a TOML-alike specification but internally its actually JSON?"
- The Coordinator's reading of that ruling: people write a strict subset of TOML; a reader turns it into one canonical JSON document; every tool works from the JSON and never from the text; it is never a script language.
- The owner's standing rulings: no package registry and no package manager; dependencies are Git repositories pinned by revision; prebuilt answers arrive as layer files moved by Git, rsync or a release.
- Read for this specification: `planning/MIR.md` sections 1, 3, 4.2, 4.25 and 9; the commission of 2026-12-23; `mir/boot/MANIFEST.md` version 2 in full; `mir/core/mir.manifest` as it stands today; the findings boot-command-kinds, boot-generator-protocol, boot-include-granularity, boot-parent-revision, boot-test-data, boot-epochs-stages-witness, interfaces-8, interfaces-9 and dialect-selfhost-recursion-bounds in `planning/briefs/boot.md`; the closing sections of `studies/mir-invocation-census.md`; section 1 and "Where current reuse fails" of `studies/mir-build-cache-baseline.md`; section 3.1 of `planning/briefs/base.md`.
- Not read: GUI.Forms's CMake files. Section 8 maps GUI.Forms from the census alone.
- The owner's rulings on the foundation, as `planning/FOUNDATION.md` records them: "we have our own json reader in sxtlib, and if you dont dogfood stxlib then there's no point doing MIR"; and "if you want to rewrite or demand certain behaviors of our JSON reader like having an option for it to not allow recursion then that's alright. But I expect everything- everything to use STX's allocator, transcendentals, and to make good use of the available algorithms in it."
- The owner on the format: "We have a JSON and XML reader already. I'm going for JSON for now because its easier to configure, but ironically, XML is harder to mess up." The Coordinator took this as a requirement of strictness: one canonical form, every key checked against the schema, an unknown key or a wrong type refused with an error, nothing half-read.
- The Coordinator's statement of the new bootstrap: the seed builder is written on STXlib, and stage 0 is a pinned list of seed-compiler commands that builds the needed part of STXlib and the seed builder, so there is exactly one reader, used by the seed builder, by MIR.Build and by every tool.
- Read for this revision: `planning/FOUNDATION.md` in full; `studies/mir-on-stxlib.md` sections 1.6, 3 and 4; in STXlib (`~/Developer/work/windows-stx/stxlib`), `include/stxlib/json.hpp`, `json_tape.hpp`, `error.hpp`, `result.hpp`, the heads of `text.hpp`, `search.hpp`, `frozen_map.hpp`, `ordered_map.hpp` and `settings.hpp`, and the head of `src/algorithms/json/DESIGN.md`. Not read: the JSON reader's and writer's sources (`src/algorithms/json/*.cpp`). Statements about STXlib's behaviour below come from its headers alone.
- The Coordinator's rulings of 2026-12-24, amending format 1 itself because no manifest exists in the format yet (there is no format 2): (1) a library key `system_headers`, unconditioned file entries under one directory, the include name being the path below that directory, with a member `place` of the closed vocabulary `first` (ahead of every other system directory, libc++'s included; the default) and `c_library` (after libc++ and the compiler's own headers, where a C library's headers stand), staged by the engine as one directory and given that place, as a system directory, in every compile whose closure holds the library, in every package; its need is STXlib's own `math.h`, which works by `#include_next <math.h>`, and later STXlib's own C runtime and Windows API headers at the second place; (2) a library key `internal_headers`, unconditioned file entries whose include name is the path below the package's `src/`, visible to every target of the same package whose closure holds the library and to no other package; its need is STXlib's sources including private headers and `.inc` tables by `src/`-relative paths from several libraries of the one package; (3) two closed-vocabulary keys on `[package]`, `rules` (`ordinary`, the default, or `house`, applied as engine policy: exactly what STXlib's build sets at the pinned revision, transcribed into the engine's policy table, which is its warning set as warnings, with thread-safety and dangling as errors, mathematical functions not setting the error number, the strong stack protector, hidden visibility for symbols and for inline functions, and position-independent code; as corrected by the Coordinator, strict arithmetic and the frame pointer are not words of `house`, see the last bullet) and `exceptions` (`true`, the default, or `false`), selecting the feature slots a package's sources compile under; they are slots, not words, no compile word appears in any manifest, and section 5's exclusions stand; (4) no schema change for generated headers.
- The owner's requirements that govern the whole specification, as the Coordinator restated them with those rulings: it is never a script language (no variables, functions, loops, includes, arithmetic or general conditionals), it is in Cargo's manner, and it is strict: every key is in the schema, an unknown key or a wrong type is one named error at one position, nothing is half-read.
- The Coordinator's rulings of 2026-12-24 on the open items of section 13, also format 1 itself: items 11 and 12 (`system_headers` is `{ directory, files, place }`, `files` non-empty with `headers`' extensions and no extensionless names, entries under the directory as 3.9 defines; the one-line limit stands, a long list being one `tree` entry); items 13 to 15 (include-name collisions are refused, never ordered: two system headers at one place, a system header against a public, internal or generated header visible in the same compile, an internal header against a public header of any package in the closure, a generated header against internal headers; one name at the two places is the overriding chain; system directories at one place in bytewise order of `<package>.<library>`); item 16 (a file a `sources` tree and an `internal_headers` entry both reach is an internal header); item 17 (installed system headers in a directory of their own per library and place); item 18 (a library holding any header key is not `empty-target`); item 19 (fragments may not add or alter `system_headers` or `internal_headers`); item 20, FOUNDATION.md's ruling 29 (the qualifier `stxlib` in a `mir-program`'s `uses`, STXlib as row 0 of the program table, its revision pinned in `mir-lock.json` at the root of stx_build); item 21 (the words of `rules` and `exceptions` in one table, which that ruling gave to MIR.Driver and later rulings made the one file `mir/boot/policy.toml`, section 4a; an export record carries neither); item 3 (settled outside the format); item 4 (done by MIR.Boot's integrator).
- Read for the check of this revision: the same headers, and `hash_map.hpp`, `ordered_map.hpp`, `frozen_map.hpp`, `inline_vector.hpp`, `ascii.hpp`, `files.hpp` (`read_file`, `write_file`), `numeric_text.hpp` and `path.hpp`, so that every STXlib name used below was found as named; and, in `src/algorithms/json/tape_reader.cpp`, the value loop's depth check, which counts every value, scalars included (2.7).
- The Coordinator's rulings of 2026-12-24 on items 22 to 27 of section 13, with three corrections of wording, also format 1 itself: (A1) `rules = "house"` is exactly what STXlib's build sets at the pinned revision, transcribed into the engine's policy table (its warning set as warnings, with thread-safety and dangling as errors, mathematical functions not setting the error number, the strong stack protector, hidden visibility for symbols and inline functions, position-independent code), not "the house warning set as errors"; strict arithmetic (no contraction, no fast-math) is MIR's rule for every compile under any `rules`; the frame pointer follows the `instrument` slot and the target, as rows of the same policy table; (A2) one file under a union of conditions across slots is said with a feature of the package, since two entries for one path are `duplicate-path`; (A3) `system_headers` takes no `when` by ruling: a C library's headers for one system are a library of their own, conditioned as a target, with `place = "c_library"`, and the overriding layer is another library; item 22 (the reader compares only headers of the same kind within one manifest; a system header against a public, internal or generated header is found in layer 3 only, in every case; one place of report per kind of collision); item 23 (the lock of MIR's programs is section 4's lock unchanged in form with exactly one repository entry, whose `url` equals that of row 0 of the program table, any other shape being `lock-invalid`; `requested` the branch the revision was taken from; its digests those of any entry; written by `seedbuild lock --stxlib <revision>` from the yard's mirror and by nothing else until MIR.Build's `mir lock` writes the same bytes; a tree at another revision or digest refused with section 4's class for a fetched tree that does not match its entry; an epoch records STXlib's revision as it records a parent program's commit, for every module whose closure holds a library of STXlib); item 24 (a `stxlib.<library>` must be exported, else the class of a cross-package reference to an unexported library; STXlib's libraries stand after every module of every MIR program in the global sequence, in STXlib's own order of dependence, dependents before what they depend on); item 25 (a `system_headers.files` tree and a `sources`, `headers` or `internal_headers` tree naming one directory, or one inside the other, are `duplicate-path` at the later); item 26 (the inner class in `fragment-invalid` is `unknown-key`); item 27 (the policy table is one file in MIR.Boot's tree from the first day, read by the seed builder and later by MIR.Driver, never two tables, its rows held in the seed builder's source until the reader of the TOML subset exists).
- The Coordinator's rulings of 2026-12-24 on items 23, 29 and 30 of section 13, also format 1 itself: item 23 (row 0 of the program table carries STXlib's repository URL and a branch, today `mir/requests`; MIR's programs declare, only through row 0 and in no manifest, the one dependency `stxlib = { git = <row 0 url>, branch = <row 0 branch> }`, whose normalized object `{"branch":..,"features":{},"git":..,"package":"stxlib"}` is the one element of the array that `declared` digests, and so what the reading step that finds `lock-stale` compares; `seedbuild lock --stxlib <revision>` writes row 0's branch as `requested` and refuses a revision not reachable from that branch in the yard's mirror; MIR.Build's `mir lock` takes the same implicit declaration from the same table compiled into it, and so writes the same bytes; when row 0's branch changes by a commit to the table, every such lock is `lock-stale` until rewritten); item 29 (the policy table is the file `mir/boot/policy.toml`, in the TOML subset, read by the one reader, its identity entering every object key, with the schema, errors and canonical form of section 4a; its rows are not part of this specification, except that the rows for `rules = "house"` are transcribed from STXlib's build at the pinned revision and strict arithmetic is a row that constrains no `rules`; whether a fifth phase for link words joins stays open); item 30 (conventional trees count in 3.6's refusal of overlapping trees, the check that includes them being in layer 3 over the canonical document, reported at the target's `[[target]]` header; two trees whose directories are equal or nested only under ASCII case folding are `path-case-collision`, as literal paths are; in P1 step 4, among written trees, the tree check stands after the comparison of literal paths, because a literal repeat is the more specific error).

## 0. Shape

A person writes `mir.toml`. Every valid manifest is valid TOML 1.0 with the same data, so editors, highlighters and formatters treat it as TOML. The converse does not hold. The reader turns the file's bytes into one canonical JSON document, which is the manifest's only meaning. Every tool reads that JSON: seedbuild, MIR.Build, MIR.Base (which stores it and keys on its BLAKE3), generator steps and their fragments, and the query tools. None of them reads the text.

There is exactly one reader. Seedbuild, MIR.Build and every tool call the same code, and no program of MIR carries a second one (section 10).

The reader works in three steps:

1. **Syntax layer.** It turns the bytes into a *plain tree*: the TOML data, unchanged. The plain tree is an STXlib `JsonDocument`, and the syntax layer is STXlib's, requested of STXlib as the surface reader (section 10.2).
2. **Schema layer.** It checks the plain tree against the schema of section 3. This is MIR's, in MIR.Boot's `manifest` module.
3. **Normalization.** It runs only when every check has passed. It expands shorthands, fills defaults, orders condition sets and writes the canonical bytes through STXlib's `JsonWriter`. This is MIR's, in the same module.

The reader either gives the whole canonical document or fails with one named error at one position. Nothing is half-read: no partial tree, no partial document and no second error leaves the reader (section 1.5).

The reader is a pure function of the file's bytes and never touches the file system. Path existence, directory listings, other manifests and the request are checked afterwards by the engine, which is layer 3 (section 3.15).

There are no variables, functions, loops, includes, arithmetic or general conditionals. The only condition is `when`: a conjunction of memberships in closed vocabularies. A need the manifest cannot express is met by one rule (section 6): a host tool, run by a generate step, emits code or a JSON fragment.

The lock (`mir-lock.json`), fragments and export records are canonical JSON themselves, and one strict parser reads all of them: STXlib's JSON reader, followed by MIR's canonical-form check (section 2.7).

## 1. Surface grammar

### 1.1 Files

| File | Place | Meaning |
|---|---|---|
| `mir.toml` | the root of a package | a package manifest |
| `mir/<program>/mir.toml` | one per MIR program; replaces `mir/<program>/mir.manifest` | a manifest of kind `mir-program` |
| `mir.toml` holding `[workspace]` | the root of a workspace | a workspace of packages |
| `mir-lock.json` | beside the root manifest of a request; for MIR's programs, at the root of stx_build | the lock (section 4). It is not named `mir.lock`, because Boot's compiler lock already has that name |
| `mir/boot/policy.toml` | MIR.Boot's tree | the policy table (section 4a), not a manifest |

MIR's programs have no workspace manifest. The plan's table of programs and admitted parents stays compiled into the builder (section 3.12).

### 1.2 TOML 1.0 constructs, admitted and excluded

| TOML 1.0 construct | Status | Reason |
|---|---|---|
| UTF-8 text | admitted, well-formed, U+10FFFF at most, no surrogates | as MANIFEST.md |
| Byte-order mark | excluded (`byte-order-mark`) | positions stay byte-exact |
| LF line ending | admitted | |
| CRLF line ending | admitted; the CR belongs to the terminator | identity is over the JSON, and Windows checkouts may convert |
| Lone CR | excluded (`bad-byte`) | one meaning per byte |
| Final line terminator | optional | as TOML |
| Empty file | excluded (`missing-format`) | a manifest states its format |
| Comment `#` to the end of a line, on its own line, after a value, or inside a multi-line array | admitted, tabs included | people annotate |
| Space and tab as whitespace between tokens | admitted | layout is free, so formatters work |
| Bare keys `A-Za-z0-9_-` | admitted, 1 to 64 bytes | schema words, identifiers and environment names. The schema narrows them further |
| Quoted keys `"a"`, `'a'`, `""` | excluded (`quoted-key`) | one spelling per key |
| Dotted keys `a.b = 1` | excluded (`dotted-key`) | implicit table creation is where TOML readers disagree most |
| Key/value pairs before the first header (root keys) | excluded (`root-key`), except the one required `format` line | every value lives in a named section |
| Standard table header `[k]` | admitted, one bare key, whitespace inside the brackets allowed | `[package]`, `[workspace]`, `[features]`, `[dependencies]` |
| Dotted or quoted headers `[a.b]`, `[[a.b]]`, `["a"]` | excluded (`dotted-header`, `quoted-key`) | headers stay at depth one, so a reader keeps no implicit-table state |
| Defining a super-table after a sub-table | excluded by the line above | |
| Array-of-tables header `[[k]]` | admitted, one bare key | `[[target]]`, `[[profile]]`, `[[install]]` |
| Basic string `"..."` | admitted, single line, at most 4,096 content bytes, no tab or control byte | |
| Escapes `\"` and `\\` | admitted | the only two characters that need one |
| Escapes `\b \t \n \f \r \e \uXXXX \UXXXXXXXX` and the line-ending backslash | excluded (`bad-escape`) | control bytes are banned and non-ASCII is written raw, so canonical string bytes are the source bytes |
| Literal strings `'...'`; multi-line `"""..."""` and `'''...'''` | excluded (`unsupported-string`) | one string spelling and no continuation lines |
| Decimal integer | admitted: `0` or a non-zero digit followed by at most 15 digits, value at most 9,007,199,254,740,991 | counts, seconds and the format number. Every JSON reader holds the value exactly |
| Signs, `_` separators, leading zeros, hexadecimal, octal, binary | excluded (`bad-number`) | one spelling, and nothing is negative |
| Floats, exponents, `inf`, `nan` | excluded (`bad-number`, `expected-value`) | plan rule 1 forbids host floating point, and nothing needs one |
| Offset date-time, local date-time, local date, local time | excluded (`bad-number`) | nothing in a build is a time (determinism) |
| Booleans `true`, `false` | admitted | |
| Arrays, single-line or multi-line, with comments and a trailing comma | admitted as the value of a key/value line | lists are the substance of a manifest |
| Arrays inside inline tables | admitted, on the inline table's line | `when = { os = ["linux", "macos"] }` |
| Arrays of arrays | excluded (`nested-array`, at the inner `[`) | no schema value is a matrix |
| Mixed-type arrays | admitted (TOML 1.0 allows them); the schema says which mixes are valid | `"src/a.cpp"` beside `{ path = ..., when = ... }` |
| Inline tables `{ k = v, ... }` | admitted, entirely on one line, no trailing comma | entries with conditions, dependencies, features |
| Inline tables across lines, even through an array inside them | excluded (`newline-in-inline-table`) | TOML 1.0 forbids it, and some readers reject the array exception |

### 1.3 Grammar

The grammar is ABNF over bytes (RFC 5234, with RFC 7405 `%s` for case-sensitive literals). `DIGIT` is %x30-39 and `DQUOTE` is %x22. `utf8-multi` is a well-formed UTF-8 sequence of 2, 3 or 4 bytes (RFC 3629), with no overlong form, no surrogate and nothing above U+10FFFF, exactly as in MANIFEST.md version 1, section 1.

```abnf
manifest     = *( lead nl ) format-unit *( nl unit )   ; a final empty unit allows a final terminator
lead         = ws [ comment ]                          ; blank or comment lines before the format line
format-unit  = ws %s"format" ws "=" ws integer ws [ comment ]
unit         = ws [ ( header / keyval ) ws ] [ comment ]
nl           = %x0A / %x0D.0A
ws           = *( %x20 / %x09 )
comment      = "#" *( %x09 / %x20-7E / utf8-multi )
header       = array-hdr / table-hdr
table-hdr    = "[" ws key ws "]"
array-hdr    = "[[" ws key ws "]]"
keyval       = key ws "=" ws value
key          = 1*64( %x41-5A / %x61-7A / DIGIT / "-" / "_" )
value        = string / integer / boolean / array / inline-table
array        = "[" *aws [ element *aws *( "," *aws element *aws ) [ "," *aws ] ] "]"
aws          = %x20 / %x09 / [ comment ] nl
element      = string / integer / boolean / inline-table           ; never an array
inline-table = "{" ws [ ikeyval ws *( "," ws ikeyval ws ) ] "}"     ; no trailing comma
ikeyval      = key ws "=" ws ivalue
ivalue       = string / integer / boolean / iarray / inline-table
iarray       = "[" ws [ element ws *( "," ws element ws ) [ "," ws ] ] "]"   ; never spans lines
string       = DQUOTE *( unescaped / %x5C DQUOTE / %x5C %x5C ) DQUOTE
unescaped    = %x20-21 / %x23-5B / %x5D-7E / utf8-multi
integer      = "0" / %x31-39 *15DIGIT                              ; value <= 9007199254740991
boolean      = %s"true" / %s"false"
```

Rules that the context-free grammar does not carry:

1. A physical line is at most 4,096 bytes, not counting its terminator.
2. Table semantics, as in TOML:
   - `[k]` defines root key `k` as a table. It is an error when `k` already exists in any form.
   - `[[k]]` appends a new table to the root array `k`. It is an error when `k` was defined by `[k]`.
   - Each key/value line belongs to the most recent header.
   - A key appears at most once in a table or an inline table.
3. Depth: the root is 1, and each array, table or inline table is one deeper. The bound is 8.
4. The `format` line is the root's only key/value pair. It precedes every header.

Every manifest this grammar and these rules accept is a TOML 1.0 document with the same data.

### 1.4 Bounds

| Bound | Value | Error |
|---|---|---|
| File | 1,048,576 bytes | `too-large` |
| Physical line | 4,096 bytes before the terminator | `line-too-long` |
| Key | 64 bytes | `bad-key` |
| String content | 4,096 bytes | `string-too-long` |
| Integer | 9,007,199,254,740,991 | `bad-number` |
| Depth | 8 | `depth-limit` |
| Elements of one array | 65,536 | `count-limit` |
| Keys of one table or inline table | 256 | `count-limit` |
| Values in the document (scalars and containers) | 262,144 | `count-limit` |
| Canonical output | 16,777,216 bytes | `canonical-too-large` |

Schema counts, checked by the schema layer as `count-limit`:

| Count | Bound |
|---|---|
| Targets | 4,096 |
| Entries of one list | 16,384. In `mir-program`, at most 4,096 entries in all the lists of one target together, which is MANIFEST.md's record limit |
| Generate inputs, and generate outputs | 4,096 each. In `mir-program`, 256 each |
| Features | 256 |
| Values of one feature | 64 |
| Profiles | 64 |
| Dependencies | 256 |
| Workspace members | 256 |
| Runs of one test | 64 |

Bounds outside the reader:

| Count | Bound | Error |
|---|---|---|
| Fragment waves | 8 | `wave-limit` (layer 3) |
| Repositories in a lock | 1,024 | `lock-limit` |
| MIR programs reached by one request | 30 | `limit`, as MANIFEST.md |

The bounds of the first table are the surface reader's limits (section 10.2), given to it by the caller as `JsonLimits` are given to the JSON reader. With them the reader's blocks are sized from the input's size alone and come from STXlib's allocator, and its work is linear in the input. The canonical-output bound is the byte limit of the `JsonWriter` that normalization writes through. How STXlib stores the tree and finds repeated keys is STXlib's; this specification fixes only the detection points of 1.5.

### 1.5 Syntax errors and their order

**Message form.** A reader error is one line:
- syntax: `<file>:<line>:<column>: <class>`
- schema: `<file>:<line>:<column>: <class>: <keypath>`

`<file>` is the name the caller gives, relative to the source root (for MIR, `mir/<program>/mir.toml`). Lines and columns count from 1, and columns count bytes. The CR of a CRLF terminator is not a column of its line. STXlib's `JsonPosition` counts its column in Unicode scalar values; the manifest's column is the byte column, which the surface reader reports beside it (section 10.2, request J3).

**Record form.** The line is a rendering. What the reader returns is STXlib's form of a failure: a read result that holds either the canonical document or the failure, never both, in the manner of `JsonReadResult`. The failure is MIR's manifest failure: the class, the position (an STXlib `JsonPosition`: byte offset, line, column) and, for a schema or reference error, the keypath. For a caller that reports through `OperationStatus` or `OperationResult`, the failure converts to one STXlib `ErrorRecord`, as `json_failure_record` converts a `JsonFailure`:

| Field of `ErrorRecord` | Value |
|---|---|
| `kind()` | `limit_exceeded` for `too-large`, `line-too-long`, `bad-key`, `string-too-long`, `depth-limit`, `count-limit` and `canonical-too-large`; `unsupported` for `unsupported-format`; `invalid_argument` for every other class |
| `operation()` | `mir.manifest.read` for a manifest; `mir.canonical.read` for a lock, a fragment or an export record (2.7) |
| `code()` | the position's byte offset, 0 for a failure at 0:0 |
| `message()` | the class name, for example `duplicate-key` |

The record holds no file name and no keypath, because an `ErrorRecord` holds no pointer into other storage; MIR's finding record carries them, and renders the line above. A failure that belongs to no input is not a class of this specification. MIR makes its record itself, with the operation above: `out_of_memory` for an allocation refused (STXlib's `out_of_memory`, or an index's `refused` insertion), and `internal_failure` for a defect (STXlib's `internal`, `misuse`, `block_too_small` or `invalid_limits`, which fixed limits and STXlib-sized blocks rule out). `json_failure_record` is not used for these, because it gives `invalid_argument` for every error that is not a limit or `out_of_memory`. No document is given, and the manifest has no meaning until it is read again.

**Order at one detection point.** Where several classes are detected at one byte, the grammar's class is reported first, then `duplicate-table`, then `count-limit` (the member count, then the element count, then the value count), then `depth-limit`. A header's checks all run at its closing bracket, in that order, and are reported at its first `[`. The table that `[[k]]` opens is a container at depth 3 (the root table 1, the array 2). A member a header defines is positioned at the key of its first header. A bare word that is not exactly `true` or `false`, such as `truex`, is `expected-value` at its first byte. In the count of values against the limit of 262,144 the root table is value 1 and a member's name is not a value. `format = 1.0` and `format = +1` are `bad-format` at the value's first byte. A header with no key (`[ ]`) and an inline table whose first pair is missing (`{ , }`) are `expected-key` at the byte where the key should begin. A backslash that ends a line inside a string is `bad-escape` at the backslash, found before the line end's `unterminated-string`.

**One error.** The reader reports exactly one error: the first one detected. Detection follows this order, and every error has a fixed detection point (the table below). The error is therefore a property of this specification, not of the code that implements it, and the conformance corpus (section 10.4) fixes it.

1. **Whole file, before any line is read:**
   1. more than 1,048,576 bytes gives `too-large` at 0:0;
   2. a file beginning `EF BB BF` gives `byte-order-mark` at 1:1.
2. **Each line in turn, from line 1.** Line k is finished completely before line k+1 is examined.
   1. **Length.** A line longer than 4,096 bytes gives `line-too-long` at column 4,097.
   2. **Bytes, left to right.** The first ill-formed UTF-8 sequence gives `bad-utf8` at its first byte. The first byte in 00–08, 0B–0C, 0E–1F or 7F, or a CR not followed by LF, gives `bad-byte` at that byte. Whichever comes first is reported. A tab passes this step.
   3. **Grammar and structure**, continuing the parser state from the previous line.
3. **End of file:** `unexpected-end`, `missing-format`.

| Class | Condition | Detected at | Reported at |
|---|---|---|---|
| `too-large` | file over 1,048,576 bytes | start | 0:0 |
| `byte-order-mark` | file begins `EF BB BF` | start | 1:1 |
| `line-too-long` | a line's 4,097th byte | that byte | that byte |
| `bad-utf8` | an ill-formed sequence | its first byte | same |
| `bad-byte` | a forbidden control byte, a lone CR, or a tab inside a string | that byte | same |
| `missing-format` | the first unit that is not blank or a comment is another key, a header or a quoted key, or the file has no such unit. A first unit `format.x` is `dotted-key`, since its key is `format` | the first non-whitespace byte of that unit, or end of file | same |
| `bad-format` | the `format` value does not match `integer`, or the line ends with no value | the value's first byte, or the line end | same |
| `unsupported-format` | the `format` integer is not 1. The reader stops and examines no later byte, because a later format may use a later grammar | the end of the integer | the integer's first byte |
| `root-key` | a key/value pair after the format line and before the first header | the key's first byte | same |
| `expected-key` | where a key, header, comment or line end is expected, a byte that starts none of them | that byte | same |
| `quoted-key` | a key or header key starting with `"` or `'` | that byte | same |
| `bad-key` | a key reaching its 65th byte | that byte | same |
| `dotted-key` | a key followed (after whitespace) by `.` | the `.` | same |
| `dotted-header` | a header key followed by `.` | the `.` | same |
| `expected-bracket` | after a header key (and whitespace), a byte or line end that is not the header's closing `]` or `]]` and not `.`: `[k x]`, `[k` at a line end, `[[k] ]` | that byte, or the line end | same |
| `expected-equals` | after a key and whitespace, a byte other than `=` | that byte | same |
| `duplicate-key` | a key already present in its table or inline table | the `=` after the key | the key's first byte |
| `duplicate-table` | `[k]` with `k` already defined; `[[k]]` with `k` defined by `[k]` | the closing `]` or `]]` | the first `[` |
| `expected-value` | where a value is expected, a byte that starts no value (this includes `inf`, `nan` and a misspelt boolean) | that byte | same |
| `unsupported-string` | a value starting with `'` or `"""` | its first byte | same |
| `bad-escape` | `\` followed by anything but `"` or `\` | the `\` | same |
| `unterminated-string` | a line end or end of file inside a string | the terminator or end of file | same |
| `string-too-long` | the 4,097th content byte of a string. Unreachable under format 1's limits, since a string lies on one line and `line-too-long` is found first; it stays a class because the reader's limits are its caller's, and the corpus holds no manifest case for it | that byte | same |
| `bad-number` | a value starting with a digit, `+` or `-` whose longest run of `[0-9A-Za-z_.:+-]` is not `integer` or is out of range (sign, `_`, leading zero, float, hex, date) | the end of the run | the run's first byte |
| `nested-array` | `[` where an array element is expected | that `[` | same |
| `expected-separator` | after an array element, neither `,` nor `]`; after an inline-table pair, neither `,` nor `}` | that byte | same |
| `newline-in-inline-table` | a line end, or a `#` outside a string, inside an inline table. A `#` inside a string is string content | that byte | same |
| `trailing-comma` | `}` directly after `,` (whitespace aside) in an inline table | the `}` | same |
| `trailing-content` | after a header or a value, a byte other than whitespace, a comment or a line end | that byte | same |
| `depth-limit` | a container at depth 9 | its `[` or `{` | same |
| `count-limit` | the 65,537th array element, the 257th key of a table, or the 262,145th value | its first byte | same |
| `unexpected-end` | end of file inside an array or inline table | end of file | one past the last byte: the next column, or the next line at column 1 after a terminator |

### 1.6 The plain tree

The syntax layer produces a tree:
- the root object holds `format` and one member per header name;
- `[k]` gives an object;
- `[[k]]` gives an array of objects in header order;
- an inline table gives an object;
- an array gives an array in written order;
- a scalar gives the same scalar: an integer is a number node holding its text, which the grammar already makes shortest decimal; a string is its bytes between the quotes with the two escapes resolved, `\"` to `"` and `\\` to `\`, as every string of a `JsonDocument` is decoded. The canonical writer writes them back as `\"` and `\\` (2.3), so a string's canonical bytes are still its source bytes.

The tree is an STXlib `JsonDocument`, so every query the schema layer makes is one of `JsonDocument`'s (`kind`, `member`, `first_child`, `next_sibling`, `key`, `unsigned_integer`, `text`). Object members keep document order in the tree, and only output sorts them. A root member made by several `[[k]]` headers that other headers interleave is still one array whose elements are in header order; the tape that holds it is laid out in tree order, so every subtree is contiguous as `JsonDocument::subtree_end` requires. Each value and each member name records the position of its first byte (request J2), for error reporting:
- a key/value pair's member name, at its key;
- a table from `[k]` or an element from `[[k]]`, at that header's first `[`;
- the array a run of `[[k]]` headers makes, at the first such header's first `[`;
- an inline table at its `{`, an array at its `[`, a scalar at its first byte;
- the root at 1:1.

Comments, whitespace, line breaks and the interleaving of differently named headers leave no trace in the tree.

**TOML conformance property.** For every valid manifest of the conformance corpus, the reader's plain tree written in the canonical serialization of section 2.3 equals `json.dumps(tomllib.loads(text), sort_keys=True, separators=(",", ":"), ensure_ascii=False)`. That oracle runs on the NUC, never on the laptop. Normalization is tested separately against expected canonical bytes.

## 2. Data model and canonical JSON

### 2.1 Values

| Type | Rule |
|---|---|
| object | members with unique ASCII keys |
| array | ordered |
| string | well-formed UTF-8, no byte below 0x20, no 0x7F, at most 4,096 bytes; compared bytewise with no Unicode normalization |
| integer | 0 to 9,007,199,254,740,991 |
| boolean | `true` or `false` |

There is no null, no float and no time.

### 2.2 Mapping from the surface

| Surface | JSON |
|---|---|
| the file | the root object |
| `format = 1` | root member `"format":1` |
| `[k]` | root member `"k"`: an object holding the key/value lines up to the next header |
| each `[[k]]` | root member `"k"`: an array; each header appends one object holding the key/value lines up to the next header |
| `key = value` | a member of the current table |
| `{ k = v, ... }` | an object |
| `[ e, ... ]`, single-line or multi-line | an array of the elements in written order |
| `"s"` | a string: the same bytes between the quotes |
| `123` | the integer |
| `true`, `false` | the boolean |
| comments, blank lines, spacing, line endings, key order within a table, the interleaving of different headers | nothing |

Dotted keys and dotted headers are not admitted, so they have no mapping.

### 2.3 Canonical bytes

```abnf
json    = object
value   = object / array / jstring / jint / %s"true" / %s"false"
object  = "{" [ member *( "," member ) ] "}"   ; keys in strictly increasing byte order
member  = jstring ":" value
array   = "[" [ value *( "," value ) ] "]"     ; elements in meaning order (2.4)
jstring = DQUOTE *( unescaped / %x5C DQUOTE / %x5C %x5C ) DQUOTE
jint    = "0" / %x31-39 *15DIGIT
```

- There is no whitespace outside strings, no byte-order mark and no trailing LF.
- Object members are in strictly increasing bytewise order of their keys. The keys are ASCII, so this is code-point order.
- `"` is written `\"` and `\` is written `\\`. Nothing else is escaped: non-ASCII is raw and `/` is never escaped.
- The surface admits exactly these two escapes, so a string's canonical bytes are its source bytes between the quotes, copied verbatim.
- Integers are written in shortest decimal.

These are the rules of RFC 8785 (the JSON Canonicalization Scheme) restricted to this value model: with no control byte in any string, no float and ASCII keys, RFC 8785's output for a document of 2.1 is exactly these bytes. STXlib's `JsonWriter` writes them in its canonical mode (request W1).

### 2.4 Where order means something

Arrays keep their written order everywhere, and no array is ever sorted by the reader except a condition set (normalization step N3). Order carries meaning in these places:

| Array | Meaning of its order |
|---|---|
| `target` | Declaration order, a topological order of same-package references. It is also MANIFEST.md 2.8's order across kinds, and the tie-break of Kahn's order |
| `sources` | Compile order and archive-member order. A `{ generated }` entry compiles its step's source outputs at its own position |
| `link`, `link_words` | Link order within the global sequence |
| `defines`, `public_defines` | Command order |
| `args`, `inputs`, `outputs` of a step | Argument-vector order |
| `runs` | Run order |
| `install`, and `files` of an install entry | Placement order |
| `workspace.members` | Member numbering |
| `values` of an enumerated feature | Vocabulary order; the default is named separately |

`headers`, `internal_headers`, the `files` of `system_headers`, `uses`, `data` and `labels` keep their written order, but their meaning does not depend on it. Reordering them still changes identity, and that is accepted. Tables whose order carries no meaning (`dependencies`, `features`, `env`) are objects and so are sorted.

### 2.5 Normalization

Normalization runs only after every check of section 3.14 has passed, so no inserted node can ever carry an error.

1. **N1, shorthands expand:**
   - a string entry of a file list becomes `{"path":..}`;
   - a string in `uses` becomes `{"ref":..}`;
   - a string in `defines` or `public_defines` becomes `{"define":..}`;
   - a string in `link_words` becomes `{"word":..}`;
   - an output string becomes `{"name":..,"role":<by extension>}`;
   - a single condition value becomes a one-element array, except the value of a boolean feature;
   - a boolean feature `f = b` becomes `{"default":b}`.
2. **N2, defaults fill.** Every key the schema gives a default for the target's kind is present, with its default where it was not written. Conventions are included. A key with no default (`when`, `program`, `runner`, `external`, `exports`, `system_headers`) appears only when written. A key the kind forbids is absent. The keys of the rulings of 2026-12-24 fill as follows, and in no other way:
   - `[package]` of kind `package`: `rules` becomes `"ordinary"` and `exceptions` becomes `true` where not written; in `mir-program` both are forbidden and absent;
   - a library of a package: `internal_headers` becomes `[]` where not written;
   - a written `system_headers`: its `place` becomes `"first"` where not written; `directory` and `files` are required and have no default.

   N1 has already expanded each string entry of `internal_headers` and of `system_headers.files` to `{"path":..}`, as it does in every file list.
3. **N3, condition sets are reordered** into vocabulary order. For an enumerated feature, that is the order of its declared `values`.
4. **N4, serialize** as in section 2.3, through a `JsonWriter` in canonical mode (request W1) with a byte limit of 16,777,216. The normalizer gives each object's members in increasing bytewise order of their names: for an object whose keys the schema fixes, from the schema's own key table, an STXlib `FrozenTextMap` built once, which keeps its keys in byte order; for an object whose keys the author names (`dependencies`, `features`, `env`, a profile's `features` and `dependencies`, a `when`'s `features`), through an STXlib `OrderedTextIndex`, walked in order. The writer refuses a key out of order, so a fault in the normalizer cannot produce a document that is not canonical.

**Defaults belong to the format.** The table of defaults and conventions is part of format 1. Changing any default, or adding a key with a default, needs a new format number. A manifest's identity therefore moves only when its author changes its `format` line, which is a deliberate act. The keys `system_headers`, `internal_headers`, `rules` and `exceptions`, and their defaults, were added to format 1 itself by the Coordinator's rulings of 2026-12-24, not as format 2, because no manifest existed in the format, so no identity could move.

**Output bound.** For every kind, normalization refuses canonical bytes past 16 MiB with `canonical-too-large`: the writer's byte limit is met, it fails with `limit_exceeded`, and the reader reports the class at 1:1 in the syntax form of the message, with no keypath. The writer's string grows through STXlib's allocator, so no output buffer is sized in advance. A writer failure other than the byte limit (`out_of_memory`, or `invalid_argument` from the canonical mode's key order, which only a defect of the normalizer can cause) is no class of this specification and is reported as 1.5's "Record form" states for failures that belong to no input.

**Unreachable for a manifest.** `canonical-too-large` is unreachable for a manifest under format 1's limits: a text of at most 1,048,576 bytes within the schema's counts (1.4) cannot normalize to more than 16,777,216 bytes, as `string-too-long` is unreachable in the syntax (1.5). It stays a class, reachable for a fragment or an export record, and the corpus holds no manifest case for it.

For a `mir-program` manifest of n bytes declaring T targets, the canonical document is at most 4n + 128(T + 1) bytes, so `canonical-too-large` never applies to one:
- each written node's canonical form is at most four times its source bytes, separators included (the worst case is `"a"` becoming `{"path":"a"}`);
- each target gains at most 128 bytes of filled empty lists;
- the root gains at most 128 bytes.

This is a property of the format, checked by the corpus, not the size of a buffer.

### 2.6 Identities, and which consumer keys on which

| Identity | Over | Used by |
|---|---|---|
| Manifest identity | BLAKE3-256 of the canonical bytes, written as 64 lower-case hex digits | MIR.Base stores the document under it; the reading of a `mir.toml` is a MIR.Base question keyed by the file's content identity, whose answer is the canonical bytes or the error line; lock `manifests`; `seedbuild describe` and `mir describe` print the bytes |
| Target identity (packages) | BLAKE3-256 of the canonical bytes of one element of `target` | MIR.Build's action keys observe it, together with the slots their conditions read (base.md 3.1), so editing one target leaves another's actions valid. A compile action also observes its package's `rules` and `exceptions` slots, which live in `package` and not in any element of `target` |
| Model epoch (`mir-program`) | MANIFEST.md 3.7's definition, over the model of section 3.12, never over JSON or text. For every module whose closure holds a library of STXlib, the epoch records STXlib's revision as pinned in `mir-lock.json` (section 4), exactly as it records a parent program's commit An epoch digests the contents of files, so it is no function of the manifest alone: the builder computes it (the seed builder, then MIR.Build), not the `manifest` module | `seedbuild epochs`, the `@epochs` array linked into `mir`, MIR.Base rule epochs. MIR.Build reproduces it by the same rule (interfaces-8) |
| Lock seal | BLAKE3-256 of the canonical bytes of the lock's `lock` value | lock integrity (section 4) |
| `declared` | BLAKE3-256 of the canonical array of dependency declarations; for MIR's programs, of the one implicit declaration that row 0 of the program table makes (section 4) | lock staleness (section 4) |
| Policy identity | BLAKE3-256 of the canonical bytes of `mir/boot/policy.toml` (section 4a) | every object key |

Comments and layout move none of these. Step names enter the manifest identity but not the model epoch, because MANIFEST.md's model has no step names.

### 2.7 The canonical-JSON parser

Lock files, fragments and export records are read by one strict parser. It accepts exactly the grammar of section 2.3:
- no whitespace;
- keys strictly increasing;
- only the two escapes;
- the integer range;
- depth 8, counted as 1.3's rule 3 counts it (containers only);
- input ending at the final closing byte.

Anything else is `not-canonical` at its byte offset. A document is one line, so a position is written `<name>:1:<offset + 1>`. The parser checks syntax only. Each consumer applies its own schema to what it reads, and every consumer's schema refuses unknown and missing members through the member-set check (request M1), as the manifest schema does.

**How it is built.** The parser is STXlib's JSON reader followed by MIR's canonical-form check, in this order; the first failure is the one reported:

1. **Read.** `JsonDocument::read` with `JsonLimits` of input 16,777,216 bytes, depth 9, values 1,048,576, members 65,536, string bytes 4,096 and number bytes 16, and `JsonOptions` of duplicates refused and `refuse_nul`. A `JsonFailure` that belongs to an input is `not-canonical` at its position's byte offset; `out_of_memory`, `invalid_limits`, `block_too_small`, `misuse` and `internal` are reported as 1.5's "Record form" states. STXlib's reader already refuses a byte order mark, ill-formed UTF-8, lone surrogates, raw control bytes, a repeated name and content after the value, and bounds the depth; none of that is requested.
   - The depth is 9, not 8, because `JsonLimits::depth` counts every value, a scalar inside a container one deeper than the container (`json_tape.hpp`; the value loop of `tape_reader.cpp` checks it before each value), while the depth of 1.3's rule 3 counts containers only. Depth 9 admits every scalar of a container at depth 8; a container at depth 9 is refused in step 2.
   - Values are the JSON reader's default, 1,048,576, not the manifest's 262,144: that bound counts a manifest's text, and normalization adds values to it. Each consumer's schema bounds its own document's counts.
2. **Value model.** A walk of the tape in document order, with an STXlib `InlineVector` of at most 9 open containers as its stack. The first of these is `not-canonical` at the offending value's or name's byte offset (request J2):
   - a root that is not an object (2.3: `json = object`);
   - an array or object at depth 9;
   - a `null`;
   - a number that `unsigned_integer` does not read, or that is above 9,007,199,254,740,991;
   - a string or name whose decoded text holds a byte below 0x20 or 0x7F;
   - a member name holding a byte above 0x7F (2.1: keys are ASCII, which is what makes bytewise order RFC 8785's order);
   - a member name not bytewise greater than the previous member name of its object.
3. **Form.** The document is written again by `JsonWriter::copy` in canonical mode (request W1). The bytes must equal the input. Otherwise the error is `not-canonical` at the offset of the first byte at which they differ, or at the shorter one's length.

No consumer sees the document until all three steps have passed. The second step makes the third exact: once the values are in the model of 2.1 and the members are in order, the canonical bytes of the value read are unique, so a difference is whitespace or an escape the form does not use (JSON's grammar already refuses leading zeros, and step 2 refuses every other number spelling). The integer range is MIR's check over `unsigned_integer`, not a request of STXlib.

## 3. Schema

### 3.1 Words, paths and vocabularies

| Word | Rule |
|---|---|
| name | `[a-z][a-z0-9_]*`, at most 64 bytes. Used for packages, targets, steps, features, profiles, dependencies, runs, labels and runner groups |
| feature value | `[a-z0-9][a-z0-9_]*`, at most 64 bytes |
| reference | `name` (a target of this package) or `<qualifier>.<name>`. The qualifier is a key of `[dependencies]` or a workspace member; a qualifier that is neither is `unknown-dependency`, found in layer 3 (3.15), since the reader sees one manifest's bytes and only the engine knows the workspace's members (3.3); in `mir-program` it is another program, or, in `uses` only, `stxlib`, naming a library of STXlib's package (`stxlib.<library>`, 3.12). In `mir-program` the single value `@epochs` is also a reference (section 3.10) |
| environment key | `[A-Z_][A-Z0-9_]*`, not `PATH`, and not beginning `MIR_`, `QEMU_`, `ASAN_`, `UBSAN_`, `TSAN_` or `LSAN_` (`reserved-name`). The builder sets `PATH`, `MIR_TEST_DATA`, `MIR_TEST_TMP`, `MIR_CORPUS`, `MIR_ORACLE`, the emulation variables and the sanitizer options |
| define | `NAME` or `NAME=VALUE`. NAME is `[A-Za-z_][A-Za-z0-9_]*`; VALUE is bytes 0x21–0x7E |
| word (`link_words`, step `args`, run `args`) | non-empty, no space, no control byte. A step literal is never exactly `--in` or `--out` (`bad-value`), so a tool can find where its literals end |
| URL | begins `https://`, `ssh://` or `file://`, with no space |
| revision | 40 or 64 lower-case hex digits |

**Paths.** A path is relative to the manifest's folder and lies inside it:
- segments are separated by `/`, and no segment is empty, `.` or `..`;
- it does not begin with `/` or `-`;
- its bytes are 0x21–0x7E or `utf8-multi`, excluding `"`, `\`, `#`, `<`, `>`, `:`, `|`, `?` and `*`;
- no segment ends in `.`;
- no segment's stem (before its first `.`), compared case-insensitively, is CON, PRN, AUX, NUL, COM1–COM9 or LPT1–LPT9;
- it is at most 1,024 bytes, and a segment at most 255.

A violation is `bad-path`. The Windows exclusions make every valid manifest usable on every system. An output name follows the path rules and contains no `/`.

**Vocabularies of format 1.** These are closed: extending one is a format revision.

| Slot (base.md 3.1) | Values, in vocabulary order | In `when` |
|---|---|---|
| `os` (target system) | `linux`, `macos`, `windows` | yes |
| `arch` (target architecture) | `x86_64`, `aarch64` | yes |
| `instrument` (instrumentation) | `none`, `address_undefined`, `thread`, `profile` | yes |
| `opt` (optimization tier) | `o0`, `o1`, `o2` | no; profiles only |
| `debug` (debug policy) | `none`, `lines`, `full` | no; profiles only |
| `rules` (build rules) | `ordinary`, `house` | no; selected by `[package]` only (3.3) |
| `exceptions` (C++ exceptions) | `true`, `false` (booleans, not strings) | no; selected by `[package]` only (3.3) |
| project features | as each package declares them | yes, under `features` |
| language | from the extension (section 3.6) | no |
| conventions | engine policy derived from the target | no |

One closed vocabulary of format 1 is not a slot: the `place` of a library's `system_headers` (3.9), `first` then `c_library`, in that order. Nothing conditions on it.

A request names its target `<arch>-<os>`.

The kind sets the language dialect, as engine policy:
- `mir-program` sources compile with the kind's dialect words, which `mir/boot/MANIFEST.md` restates under FOUNDATION.md's rule 3. A program's closure holding STXlib's libraries (3.12) does not change them.
- Package sources compile as ordinary C11 and C++20, with MIR's libc++, under the slots their package's `rules` and `exceptions` select (3.3): with exceptions unless `exceptions = false`, and under the house rules when `rules = "house"`. The compile words each slot value stands for are engine policy, written in one people-edited policy table in the TOML subset, `mir/boot/policy.toml` (section 4a); its rows are not in this specification, and no manifest names a word. The words of `rules = "house"` are exactly what STXlib's build sets at the pinned revision, transcribed into the policy table (3.3). How the two slots are named and numbered in MIR.Base belongs to Base's brief.
- Strict arithmetic, no contraction and no fast-math, is MIR's rule for every compile under any `rules`; it is not a word of `house`, but a row of the policy table that constrains no `rules` (4a). The frame pointer is not a word of `house` either: it follows the `instrument` slot and the target, as rows of the same policy table.

**The policy table** is one file in the repository from the first day, `mir/boot/policy.toml` in MIR.Boot's tree, read by the one reader; the seed builder reads it when it writes stage 0's commands for STXlib, and MIR.Driver later reads the same file. There are never two tables. Until the reader of the TOML subset exists, the seed builder holds the same rows in its source, and the file replaces them in the commit that converts the manifests. Its schema, errors, canonical form and identity are section 4a's.

### 3.2 Root sections

| Section | Surface | Required / canonical default | `mir-program` |
|---|---|---|---|
| `format` | first key/value | required, exactly 1 | yes |
| `package` | `[package]` | required unless `workspace` | yes |
| `workspace` | `[workspace]` | absent | forbidden |
| `features` | `[features]` | `{}` | forbidden, and absent from canonical |
| `dependencies` | `[dependencies]` | `{}` | forbidden, and absent from canonical |
| `profile` | `[[profile]]` | `[]` | forbidden, and absent from canonical |
| `target` | `[[target]]` | `[]` | yes |
| `install` | `[[install]]` | `[]` | forbidden, and absent from canonical |

- A manifest has exactly one of `package` and `workspace` (`conflicting-keys` at the later header).
- A workspace manifest admits only `format`, `workspace` and `profile`; in a workspace manifest any other section, `features`, `dependencies`, `target` and `install` among them, is `unknown-section` (3.14, step 1). `package` beside `workspace` is already `conflicting-keys` at step 0.1.
- Any other root name is `unknown-section`.

### 3.3 `[package]` and `[workspace]`

| Key | Type | Default | `mir-program` | Meaning |
|---|---|---|---|---|
| `name` | name | required | yes | The package name, and the qualifier others use. In `mir-program` it equals the folder name and is a program of the table, never row 0's `stxlib` (layer 3, 3.12) |
| `kind` | `"package"` or `"mir-program"` | `"package"` | yes | `mir-program` restricts the schema to MANIFEST.md's model (section 3.12) |
| `rules` | `"ordinary"` or `"house"` | `"ordinary"` | forbidden | The build rules the package's sources compile under, a slot (3.1). `house`, applied as engine policy, is exactly what STXlib's build sets at the pinned revision, transcribed into the engine's policy table (3.1, 4a): its warning set as warnings, with thread-safety and dangling as errors, mathematical functions not setting the error number, the strong stack protector, hidden visibility for symbols and for inline functions, and position-independent code. Strict arithmetic and the frame pointer are not words of `house` (3.1). `ordinary` is 3.1's ordinary compile |
| `exceptions` | boolean | `true` | forbidden | Whether the package's sources compile with C++ exceptions, a slot (3.1) |

- `kind` is checked first (P0 step 0.2), so the kind that admits or forbids `rules` and `exceptions` is known before they are.
- They are keys of `[package]` only. Written on a target, in a profile, in a dependency entry or in `[workspace]` either is `unknown-key`, and in a `when` it is `bad-condition` (3.7, 3.14): there is no per-target, per-source, per-profile or per-request form.
- Both keys apply to every source of the package, host builds included (3.4), and to no other package's sources: a package's compile never takes a dependency's `rules` or `exceptions`, and an export record does not carry them (3.11). In `mir-program`, STXlib's `rules` and `exceptions` remain STXlib's and do not reach a program whose closure holds STXlib's libraries (3.12).
- Neither is a compile word. Each is one value of a slot that format 1 declares, and the words it selects are engine policy, in the policy table (3.1, 4a, section 5).

Canonical, packages: `{"exceptions":..,"kind":"package","name":..,"rules":..}`, both filled by N2 (`{"exceptions":true,"kind":"package","name":"p","rules":"ordinary"}` when neither is written). Canonical, `mir-program`: `{"kind":"mir-program","name":..}`.

| `[workspace]` key | Type | Default | Meaning |
|---|---|---|---|
| `members` | array of paths, at least one, distinct | required | Member folders, each holding a member's `mir.toml`. A member's name is its `package.name`. Members reference each other's targets as `<member>.<target>` without a dependency, and see every target, exported or not. A cycle among members is `package-cycle` (layer 3) |

Canonical: `{"members":[..]}`. The lock and the honoured profiles live at the workspace root.

### 3.4 Features, profiles and the request

**`[features]`.** Each key is a feature name, which may not be `os`, `arch`, `instrument`, `opt`, `debug`, `rules`, `exceptions` or `features` (`reserved-name`), so that no feature shares a name with a slot of 3.1. Its value is one of:

| Value | Meaning | Canonical |
|---|---|---|
| `true` or `false` | a boolean feature with that default | `{"default":true}` |
| `{ values = ["a", "b"], default = "a" }` | an enumerated feature. `values` is non-empty and distinct; `default` is one of them and required | `{"default":"a","values":["a","b"]}` |

No feature implies another. Each feature becomes the MIR.Base slot `<package>.<feature>`, which MIR.Base's feature registry numbers permanently.

**`[[profile]]`.** Each element is one profile. A profile is `release` with the keys it writes overridden.

| Key | Type | Default | Meaning |
|---|---|---|---|
| `name` | name, not `release` or `sanitize` (`reserved-name`) | required | Names are distinct (`duplicate-name`) |
| `opt` | `o0` / `o1` / `o2` | `"o2"` | optimization tier |
| `debug` | `none` / `lines` / `full` | `"none"` | debug policy |
| `instrument` | `none` / `address_undefined` / `thread` / `profile` | `"none"` | instrumentation |
| `features` | inline table: own feature → boolean or value | `{}` | own feature values |
| `dependencies` | inline table: dependency or member → inline table of feature → boolean or value | `{}` | feature values of other packages |

Canonical: `{"debug":..,"dependencies":{..},"features":{..},"instrument":..,"name":..,"opt":..}`.

Two built-in profiles always exist. They never appear in a document:

| Profile | opt | debug | instrument | Matches |
|---|---|---|---|---|
| `release` | o2 | none | none | seedbuild's ordinary tree |
| `sanitize` | o1 | full | address_undefined | seedbuild's sanitized tree |

Profiles count only in the root manifest of a request. A dependency's profiles are ignored.

**The request** is (root manifest, target `<arch>-<os>`, profile, products). The profile is `release` unless named. It yields one complete feature set per package:
- `os` and `arch` come from the target;
- `opt`, `debug` and `instrument` come from the profile;
- `rules` and `exceptions` come from the package's own `[package]` (3.3), and no profile, dependency entry or request sets them;
- each project feature starts at its default. It is overridden by the `features` of the dependency entries that reach the package, then by the root profile's `features` and `dependencies`.

Two dependents setting one feature differently, without the root profile settling it, is `feature-conflict` (layer 3).

**Host builds.** Tools, and every library in a tool's closure, are built for the machine that runs the build, never instrumented:
- for packages: that machine's os and arch, the `release` slots, the request's project features, and the package's own `rules` and `exceptions`;
- for `mir-program`: MANIFEST.md 3.4's rule, the `x86_64-linux` tree of the seed's lock, never sanitized.

### 3.5 `[dependencies]`

Each key is a dependency name. Its value is an inline table:

| Key | Type | Default | Meaning |
|---|---|---|---|
| `git` | URL | required | The repository |
| `branch`, `tag`, `rev` | string; exactly one is required: none is `missing-key` naming `branch`, the first of the three; two is `conflicting-keys`, reported at the later key | — | What `mir lock` follows; `rev` (a revision) is a hard pin |
| `package` | name | the dependency name | The package within the repository: its root package, or the workspace member with that name |
| `features` | inline table: feature → boolean or value | `{}` | Feature values set on the dependency |
| `when` | condition over this package's slots and features | absent | The dependency exists only where the condition holds. It is locked whatever the condition |

Canonical keys: `branch`, `features`, `git`, `package`, `rev`, `tag`, `when`, each only as written or defaulted.

**Repository identity** is the URL with its scheme and host lower-cased and one trailing `/` and then one trailing `.git` removed. There are no versions, ranges, registry or path dependencies. A working checkout replaces a dependency only by the request option `--override <name>=<dir>`, never by a manifest key. That option generalizes boot-parent-revision's `--parents-from-root`.

### 3.6 File entries and extensions

| Form | Surface | Canonical |
|---|---|---|
| path | `"p"` or `{ path = "p", when = {..} }` | `{"path":"p"}`, with `"when"` only when written |
| tree | `{ tree = "d", when = {..} }` | `{"tree":"d"}` (+`when`) |
| generated | `{ generated = "step" }`, or `{ generated = "step", output = "name" }` | `{"generated":..}` or `{"generated":..,"output":..}` |
| splice point | `{ fragment = "step" }` | `{"fragment":..}` |

**Where each form is admitted:**
- **Conditioned positions** (`when` admitted): `sources`, `data`, `link`.
- **Unconditioned positions:** `headers`, `internal_headers`, `system_headers.files`, generate `inputs`, `exports`, `install.files`. `internal_headers` and `system_headers.files` admit path and tree entries only, as `headers` does; generated headers keep their own route (3.10).
- **Whole-step references** `{ generated = step }`, without `output`, are admitted only in `sources`.
- **Single-output references** `{ generated, output }` are admitted in `data`, `exports`, `inputs` and `install.files`.
- **Splice points** are admitted only in `sources` and `data`.
- **`mir-program`** admits only path entries and whole-step references.

**Include paths.** A `sources`, `link` or `data` path beginning `include/` is `source-in-include`, in packages as in `mir-program` (3.12).

**Trees.** A `tree` entry names a directory. The engine expands it at build time from a directory listing, which is an observation. It contributes, in bytewise order of path, every regular file beneath it whose extension its position admits, except:
- files beneath another tree of the same package that lies inside it, except as the next paragraph but one states for a `sources` tree and an `internal_headers` tree;
- files that a path entry anywhere in the package names.

A file named by a conditioned path entry inside a tree is therefore never also taken unconditionally. Names beginning with `.` and symbolic links are skipped.

A file that a `sources` tree and an `internal_headers` entry (path or tree) both reach, each admitting its extension, is an internal header and is not also a private include: the `internal_headers` entry takes it and the `sources` tree does not, whichever of two trees lies inside the other or if both name one directory. Between those two positions this replaces the first exception above, so an `internal_headers` tree takes the header files beneath a `sources` tree that lies inside it; a file beneath a third tree inside both is taken by neither, by the first exception. This is not an error. It is the ordinary shape of a package whose private headers live beside its sources under `src/`, the conventional `sources` of a library named after its package being `src` (3.13), and nothing is lost, because an internal header is visible to its own target as to every other target of the package (3.8).

A `system_headers.files` tree and a `sources`, `headers` or `internal_headers` tree that name one directory, or one inside the other, are refused: `duplicate-path`, reported at the later (3.14, P1 step 4). A system directory holds system headers and nothing else. Two such trees whose directories are equal, or one inside the other, only under ASCII case folding are `path-case-collision`, as literal paths are. Conventional trees (3.13) count. Since they exist only after normalization, the check that includes them is in layer 3, over the canonical document, reported at the target's `[[target]]` header (3.15's rule for defaulted values); the check among written trees is the reader's, in P1 step 4.

**Extensions by position:**

| Position | Packages | `mir-program` |
|---|---|---|
| `sources`, compiled | `.c` (C11), `.cpp` `.cc` `.cxx` (C++20), `.cppm` (C++20 module interface), `.S` (assembly through the preprocessor), `.s` (unpreprocessed GNU assembly, compiled with the target's compile words alone) | `.c` `.cpp` `.S` `.s` |
| `sources`, private include | `.h` `.hpp` `.hh` `.hxx` `.inc` | `.h` `.hpp` |
| `headers` | `.h` `.hpp` `.hh` `.hxx` `.inc` | `.h` `.hpp` |
| `internal_headers`, `system_headers.files` | `.h` `.hpp` `.hh` `.hxx` `.inc`; a name without an extension is not admitted, and a tree does not take one | forbidden |
| `link` | `.tbd` (requires `when.os` exactly `["macos"]`); `.def` (requires exactly `["windows"]`); `{ system = "name", when }`, a system library linked by name, with name `[A-Za-z0-9_.+-]+` | `.tbd`, `.def` |
| `data`, `inputs`, `install.files`, `exports` | any | `data`, `inputs`: any |

Anything else is `bad-extension`. A `.tbd` or `.def` without its system is `link-without-os`. `.m`, `.mm` and `.rc` are absent: MIR compiles C, C++ and assembly only, and MIR.Link has no resource input.

### 3.7 Conditions: `when`

`when` is an inline table holding any of:
- `os`, `arch`, `instrument`: a string, or an array of distinct strings, from that slot's vocabulary;
- `features`: an inline table of `<own feature> = <value>`. The value is a boolean for a boolean feature, and a string or an array of distinct strings for an enumerated feature. A value of the wrong type for its feature, or naming a value the feature does not declare, is `bad-condition`, found in P1 (3.14, step 2), not in P0.

**Meaning.** The condition is a conjunction: for every key present, the request's value of that slot is in the set. An absent key does not constrain, and an absent `when` means "always". That is the whole semantics. There is:
- no negation (a complement over a closed vocabulary is itself a set);
- no disjunction across slots. Two entries name two files, since two entries for one path are `duplicate-path` (3.14, P1 step 4); one file under a union of conditions across slots is said with a feature of the package (3.4);
- no comparison and no nesting beyond `features`;
- no named or referenced condition;
- no condition on the build machine or the environment.

`opt`, `debug`, `rules` and `exceptions` are slots but not condition keys (3.1): a `when` naming one is `bad-condition`, as any key other than `os`, `arch`, `instrument` and `features` is.

Evaluating a condition reads exactly the slots it names, one at a time, as MIR.Base observations (base.md 3.1). An entry with no `os` key therefore never observes the system. An empty `when` (`{}`) or an empty set is `bad-condition`.

**Where `when` is admitted:**
- on targets of every kind except `generate`;
- on entries of `sources`, `data` and `link`;
- on entries of `uses`, `defines`, `public_defines` and `link_words`;
- on runs, install entries and dependencies.

**In `mir-program`:**
- `when` holds only `os` and `arch`, each a single string, because the model has no disjunction;
- it appears only on `sources`, `link` and `link_words` entries.

This is MANIFEST.md 2.6's condition exactly, and the seed evaluates it with two equality comparisons.

Canonical form: `{"arch":[..],"features":{..},"instrument":[..],"os":[..]}`, holding only the keys written, each array in vocabulary order.

### 3.8 Targets

`[[target]]` is one array holding every kind, so declaration order across kinds survives into the JSON. Every element has:
- `kind`, validated first: one of `library`, `executable`, `tool`, `test`, `test_set`, `generate`;
- `name`, unique across all targets of the package (`duplicate-name`).

Every reference to a target of the same package names an element declared earlier (`declared-later`). That keeps `target` a topological order.

**Keys shared by every kind except `generate`:**

| Key | Type | Meaning | Default (package) | `mir-program` |
|---|---|---|---|---|
| `when` | condition | the target exists only where it holds | absent | forbidden |
| `sources` | file entries | compiled sources and private includes, in compile order | convention (3.13) | admitted, paths and whole-step entries; default `[]` |
| `uses` | references, or `{ ref, when }` | Libraries whose public headers this target sees, whose usage requirements it takes and whose objects it links, transitively | `[]` | admitted, strings only; default `[]` |
| `defines` | `"NAME[=VALUE]"` or `{ define, when }` | definitions for this target's own sources | `[]` | forbidden |
| `link` | link entries | link texts and system libraries for every image whose closure holds this target | `[]` | admitted on `library`; default `[]` |
| `link_words` | `"word"` or `{ word, when }` | Linker-driver words, verbatim, in order, without removal of repeats, entering every image whose closure holds this target | `[]` | admitted on `library`; default `[]` |

**Usage requirements.** The closure of a target is the target plus the transitive closure of its `uses`, across packages. Every use is transitive, as every MIR parent is.

A target compiles with:
- an include view holding exactly the declared and generated public headers of the libraries in its closure, its own generated private headers, and its own private sources (MANIFEST.md 3.2);
- in packages, the internal headers (`internal_headers`) of the libraries in its closure that belong to its own package, at their include names below `src/`, in the same include view;
- the system headers (`system_headers`) of every library in its closure, whichever packages the library and the compiling target belong to, each library's staged as one directory and given its `place` as a system directory: `first` ahead of every other system directory, libc++'s included; `c_library` after libc++'s and the compiler's own headers. Several such directories at one place stand in bytewise order of `<package>.<library>`, so that command lines are deterministic; the order carries no meaning, because names at one place never collide (below);
- its own `defines`;
- the `public_defines` of its closure.

**Who sees which header**, side by side:

| Kind of header | Seen by |
|---|---|
| declared public (`headers`) and generated `header` outputs of a library | every target, of any package, whose closure holds the library |
| private include (an include extension in `sources`), generated `private` outputs, and a generated `header` of a non-library owner | the owning target's own sources only |
| internal (`internal_headers`) | every target of the same package whose closure holds the library; no target of any other package, even one whose closure holds the library |
| system (`system_headers`) | every compile whose closure holds the library, in every package, as a system directory at its `place` |

The three rows other than the system one are found by include name in the include view; a system header is found by the compiler's search of its system directories, which is how `#include_next` from a `first` header reaches libc++'s and the C library's header of the same name.

A file that a `sources` tree and an `internal_headers` entry both reach is in the internal row only, not also in the private-include row (3.6); its own target still sees it, as every target of the package whose closure holds the library does.

**Collisions are refused, never ordered.** No order of the include view settles a collision anywhere in the format. Each of these is `include-name-collision`:
- within one closure, two system headers at the same `place` with the same include name. It is found in layer 3, since it spans packages, and by the reader (3.14, P1 step 3) where both libraries are in one manifest and in one closure on every request (below). Two libraries never in one closure, such as one per system each reached under its own `when`, do not collide. The same include name at the two different places is admitted: that is the overriding chain, `first` over `c_library`;
- a system header's include name equal to a public, internal or generated header's include name visible in the same compile, found in layer 3 only, in every case, even where every file concerned is in one manifest;
- an internal header's include name equal to a public header's include name of any package in the closure of a target that sees the internal header, found in layer 3. A library's generated `header` outputs are public headers here, as 3.10's roles and the table above make them, so an internal header is compared with another package's generated public headers too;
- a generated header's include name equal to a declared public header's or an internal header's of its package (3.10), found by the reader;
- any other two distinct files visible in one compile under one include name, public headers of two packages in one closure among them, found in layer 3.

"In one closure on every request", for the reader, means that one target of the manifest holds both libraries in its closure, the target itself counting, through same-package `uses` entries none of which has a `when`, and neither library has a `when`. Every other case of two system headers at one place is left to layer 3, which sees the closure of the request.

There is one place of report per kind of collision, the one its case above names. The reader compares only headers of the same kind within one manifest, in the two cases above that name it (3.14, P1 step 3); every other collision is found in layer 3 only.

An image links, in order:
- its objects;
- the archives of its closure, in the reverse of the global sequence;
- the `link` entries and `link_words` of its closure, in global sequence and entry order.

A shared library in the closure is linked as its image (or its import library), in place of its own static closure.

**Global sequence:**
- in `mir-program`, MANIFEST.md 3.1's Kahn order, with STXlib's libraries standing before every module of every MIR program, in STXlib's own order of dependence, what a library depends on before it, as row 0 stands below every row of the program table (3.12). The sequence stays a topological order of every closure, so the link rule above is unchanged: STXlib's archives come last on the link line, each before the archives it depends on, and STXlib's link entries and link words come first among theirs;
- in packages, dependencies before dependents, ordered topologically with ties broken by package name, and targets in declaration order within a package.

### 3.9 The kinds

**`library`** (a static or shared library; in `mir-program`, a module)

| Key | Type | Meaning | Default | `mir-program` |
|---|---|---|---|---|
| `headers` | unconditioned file entries | Public headers, an exhaustive list (boot-include-granularity). The include name is the path with the leading `include/` removed. Every header path begins `include/` (`header-outside-interface`) | convention | admitted; paths only; each begins `include/mir/<program>/`; default `[]` |
| `internal_headers` | unconditioned file entries: paths and trees | Headers internal to the package. The include name is the path with the leading `src/` removed. Every entry lies under `src/` (`header-outside-interface`). Visible to every target of the same package whose closure holds this library, and to no other package (3.8) | `[]` (no convention, 3.13) | forbidden |
| `system_headers` | inline table `{ directory, files, place }` | Headers staged by the engine as one directory and given `place`, as a system directory, in every compile whose closure holds this library, in every package (3.8). `directory` is a path of a directory; `files` is unconditioned file entries, paths and trees, at least one, each lying under `directory` (`header-outside-interface`); the include name is the path below `directory`. `place` is `"first"` (ahead of every other system directory, libc++'s included) or `"c_library"` (after libc++'s and the compiler's own headers, where a C library's headers stand) | absent; within it, `place` defaults to `"first"`, and `directory` and `files` are required | forbidden |
| `public_defines` | as `defines` | also applied to every target whose closure holds this one | `[]` | forbidden |
| `type` | `"static"` or `"shared"` | | `"static"` | forbidden |
| `export` | boolean | visible to other repositories, and installed | `false` | forbidden |
| `whole` | boolean | images link every member (whole archive) | `false` | forbidden |
| `bundle` | boolean | the archive also carries every member of its same-package static closure, in global order (a merged archive) | `false` | forbidden |
| `exports` | one unconditioned file entry: a path, or `{ generated, output }` | Required for, and admitted only on, a shared library. The export list holds one C symbol per line, LF-terminated, with `#` comment lines. MIR.Link writes the ELF version script, the Mach-O exported-symbols list or the COFF `.def` from it; every other symbol is hidden | none | forbidden |
| `abi_version` | integer 1–999 | Shared only: `lib<base>.so.<v>` with link name `lib<base>.so`; `lib<base>.<v>.dylib` with install name `@rpath/`; `<base>.dll` with import library `<base>.lib` | `1` (shared only) | forbidden |

- `whole` and `bundle` are false on a shared library (`conflicting-keys`).
- The archive or image base name is `<package>` when the target name equals the package name, else `<package>_<name>`. In `mir-program`, MANIFEST.md 3.5's names stand.
- `system_headers` takes no `when`, by ruling and not only by the grammar: a C library's headers for one system are a library of their own, conditioned as a target, with `place = "c_library"`, and the overriding layer is another library.
- `system_headers` is one inline table, so by 1.2 it lies on one physical line of at most 4,096 bytes, its `files` array included. A long list is written as one `tree` entry for the directory.
- "Under" for the two new keys: a path entry's path begins `src/` (or `<directory>/`) and has at least one segment below it; a tree entry's path is `src` (or `directory`) itself or begins `src/` (or `<directory>/`).
- Canonical keys, packages: `abi_version` and `exports` (shared only), `bundle`, `defines`, `export`, `headers`, `internal_headers`, `kind`, `link`, `link_words`, `name`, `public_defines`, `sources`, `system_headers` (if written), `type`, `uses`, `when` (if written), `whole`.
- Canonical `system_headers`: `{"directory":..,"files":[..],"place":..}`, with `place` filled as `"first"` when not written (`{"directory":"d","files":[{"tree":"d"}],"place":"first"}`). Canonical `internal_headers`: an array of file entries, `[]` when not written.
- Canonical keys, `mir-program`: `headers`, `kind`, `link`, `link_words`, `name`, `sources`, `uses`.

**`executable`** (a product for the target; packages only)

| Key | Type | Meaning | Default |
|---|---|---|---|
| `install` | boolean | placed under `bin/` in the installed layout | `true` |

The image is `<base>` (`.exe` on Windows). Canonical keys: `defines`, `install`, `kind`, `link`, `link_words`, `name`, `sources`, `uses`, `when` (if written).

**`tool`** (a host tool: an executable built for the machine that runs the build; section 3.4)

| Key | Type | Meaning | Default | `mir-program` |
|---|---|---|---|---|
| `export` | boolean | usable by dependents' generate steps, and installed to `bin/` | `false` | forbidden |
| `external` | program name `[A-Za-z0-9_.+-]+` | Not built. The program is looked up in the request's named `tools` root, never on PATH. That root is identified by the content digest of its whole tree, which enters the key of every step that runs the tool. `sources` and `uses` must be absent (`conflicting-keys`), and canonical fills them as `[]`. The scripts and modules the program reads are declared step `inputs`: the step sees only those, so an undeclared import fails rather than going unkeyed. This is the route for Python, Meson and NASM | absent | forbidden |

- In `mir-program`, the image is `mir-<program>` when the tool is named after its program, else `mir-<program>-<tool>`. A tool referenced by a step needs a source for `x86_64-linux` (`tool-not-host-buildable`, layer 3).
- Canonical keys, packages: `defines`, `export`, `external` (if written), `kind`, `link`, `link_words`, `name`, `sources`, `uses`, `when` (if written).
- Canonical keys, `mir-program`: `kind`, `name`, `sources`, `uses`.

**`test`** (one test program)

| Key | Type | Meaning | Default | `mir-program` |
|---|---|---|---|---|
| `data` | conditioned file entries | Files read at run time, delivered under their manifest-relative paths in the folder `MIR_TEST_DATA` names (boot-test-data). Not under `include/` | `[]` | admitted; paths only; default `[]` |
| `program` | reference to a tool or executable | Run that program instead of building one. Then `sources` and `uses` are absent (`conflicting-keys`) | absent | forbidden |
| `runner` | name | Every test of one runner group is linked into one runner image, which dispatches on its first argument; MIR.Link renames each test's `main` | absent | forbidden |
| `runs` | inline tables `{ name, args, env, labels, timeout, when }` | One run each, in order | `[{}]` | forbidden |

- Run defaults: `name` `""`, `args` `[]`, `env` `{}`, `labels` `[]`, `timeout` `60` (seconds, 1 to 3,600; the owner's one-minute test rule).
- Canonical run: `{"args":[],"env":{},"labels":[],"name":"","timeout":60}`, with `when` if written.
- Run names are distinct within a test: a repeated run name, two unnamed runs included, is `duplicate-value`. A run's id is `<package>.<test>`, or `<package>.<test>/<run>`.
- The request maps labels to wrappers (for example xvfb on a Linux host).
- In `mir-program` a test is MANIFEST.md 2.4 exactly: `sources`, `uses` and `data`. The filter, regeneration and `--env` values (for example `MIR_SIMD`) are request options of `seedbuild test`.
- Canonical keys, packages: `data`, `defines`, `kind`, `link`, `link_words`, `name`, `program` and `runner` (if written), `runs`, `sources`, `uses`, `when` (if written).
- Canonical keys, `mir-program`: `data`, `kind`, `name`, `sources`, `uses`.

**`test_set`** (a directory of test programs; packages only)

| Key | Type | Meaning | Default |
|---|---|---|---|
| `tree` | path of a directory | Each compiled file beneath it is one test program. Its name is its tree-relative path without extension, with `/`, `-` and `.` mapped to `_`; it must be a name (`bad-derived-name`, layer 3) and unique (`test-name-collision`, layer 3). Its id is `<package>.<set>.<derived>` | `tests/<name>` |
| `sources` | file entries | helper sources compiled once and linked into every program of the set | `[]` |
| `uses`, `defines`, `data`, `link`, `link_words`, `runner`, `runs`, `when` | as for `test` | apply to every program of the set | as for `test` |

Canonical keys: `data`, `defines`, `kind`, `link`, `link_words`, `name`, `runner` (if written), `runs`, `sources`, `tree`, `uses`, `when` (if written).

**`generate`** (a step: a generator run or a custom action). It has no `when`, because outputs are independent of the target (MANIFEST.md 2.3).

| Key | Type | Meaning | Default | `mir-program` |
|---|---|---|---|---|
| `tool` | reference to a `tool` | A tool of this package, of a workspace member, or exported by a dependency. In `mir-program`: a tool declared earlier, a tool of an admitted parent program (`<program>.<tool>`, never `stxlib`, 3.12), or `@epochs` | required | admitted |
| `args` | words | Literals, first in the argument vector | `[]` | admitted |
| `inputs` | unconditioned file entries: paths, trees, or `{ generated, output }` of an earlier step | Declared inputs, each at most once (`duplicate-path`). The step sees nothing else | `[]` | admitted; literal paths of the program's folder only, never generated files |
| `outputs` | `"name"` or `{ name, role }`, at least one | Unique across all steps of the package (`duplicate-output`) | required | admitted; strings only; roles from the extension |

Canonical keys: `args`, `inputs`, `kind`, `name`, `outputs`, `tool`. Canonical output: `{"name":..,"role":..}`.

### 3.10 Generate steps: roles, ownership, protocol

**Roles.** A role not written comes from the extension:

| Role | Meaning | Default for |
|---|---|---|
| `source` | compiled at the owner's `{ generated = step }` entry, in output order | `.c` `.cpp` `.cc` `.cxx` `.cppm` `.S` `.s` |
| `header` | a public header of an owning library; for any other owner, a header visible only to the owner's sources | `.h` `.hpp` `.hh` `.hxx` |
| `private` | an include file visible only to the owner's sources | `.inc` |
| `archive` | a foreign-built static library linked into every image of the owner's closure | `.a` `.lib` |
| `exports` | an export list, named by a shared library's `exports` | none; written explicitly |
| `data` | a file for `data`, `install.files` or a later step's `inputs` | every other extension |
| `fragment` | a description fragment (section 6.2) | none; written explicitly |

`mir-program` admits only `source` and `header`, by extension (MANIFEST.md 2.3).

**Ownership:**
- A step's owner is the single target whose `sources` holds the whole-step entry `{ generated = "<step>" }`. A second such entry anywhere is `step-owned-twice`.
- The owner receives the step's `source`, `header`, `private` and `archive` outputs.
- A step with no owner is *free*. Its outputs can be named only by single-output references (`data`, `exports`, `inputs`, `install.files`) or by a splice point. A free step with a `source`, `header`, `private` or `archive` output is `unowned-output`.
- A step with a `fragment` output has exactly that one output (`bad-value`) and is always free.
- In `mir-program`, every step has an owner, a library, and its entry stands at the position of MANIFEST.md's `generate` record. A step with no owner, or owned by a target that is not a library, is `unowned-output`. This is how a header-only module that generates headers is written: its `sources` holds only the whole-step entry.

**Include names of generated headers.** A generated header's include name is `<prefix>/<output>`, where the prefix is:
- `mir/<program>` in `mir-program`;
- `<package>` for an owner named after its package;
- otherwise `<package>/<owner>`.

It differs from every declared public header's include name and from every internal header's include name of its package (`include-name-collision`, found by the reader, 3.14 P1 step 3). A library's generated `header` output is a public header, so the collisions of 3.8 that span packages (against another package's internal or public headers, or a system header) apply to it in layer 3.

**Protocol.** Seedbuild and MIR.Build use the same protocol (MANIFEST.md 3.4):

1. **Tool build.** The tool is built for the host (section 3.4).
2. **Folder.** The step runs in a fresh, empty folder, `OUT/gen-work/<program>.<module>.<k>/` in `mir-program`, or `OUT/gen-work/<package>.<step>/` in a package. The folder holds each input as a symbolic link at its manifest-relative path. A generated input is linked at `gen/<step>/<output>`.
3. **Command.** The argument vector is `<tool> <literals...> --in <inputs...> --out <outputs...>`. Inputs are manifest-relative paths; outputs are bare names. A tree input contributes its expanded files, in order.
4. **Environment.** The environment is `PATH=/usr/bin:/bin` only.
5. **Success.** The exit status is 0, every declared output then exists as a regular file, and there is no other new file. Otherwise the error is `generate-failed`, `generate-output-missing` or `generate-output-extra`.
6. **Key.** The step's key covers the tool's identity (the built image's digest, or the external program plus the `tools` root digest), the argument words after the tool, and the inputs' digests, including the listings of tree inputs.
7. **Placement.** Outputs are produced once per build and serve every tree. They go under `OUT/gen/<program>/` (MANIFEST.md 3.4's layout) or `OUT/gen/<package>/<step>/`. Generated files are never committed.

**`@epochs`** (`mir-program` only) is the builder itself, as in MANIFEST.md 3.4. Its step has:
- exactly one literal, a decimal from 0 to 255 (`bad-epochs-step`);
- no input;
- exactly two outputs, one `.hpp` and one `.cpp`.

In a package, `tool = "@epochs"` is `bad-value`.

### 3.11 Install and export

**Conventional installed layout.** For packages:
- the archive or image of every exported library, and of every library in its link closure, goes to `lib/`. On Windows a `.dll` goes to `bin/` and its import library to `lib/`;
- public headers go to `include/` at their include names;
- internal headers are never installed and enter no export record, since no other package sees them (3.8);
- system headers of an exported library, or of a library in its closure, are seen by other repositories' compiles (3.8), so the export record carries each such library's staged directory and its `place`. Installed, they go in a directory of their own per library and place, apart from the public include root `include/`, so that no public include path ever exposes them as ordinary headers. The exact names belong to the export record's schema (section 13, item 9);
- exported tools, and executables with `install = true`, go to `bin/`;
- the export record goes to `lib/mir/<package>.json`. It is canonical JSON written by MIR.Build: each exported target, with its usage requirements (include names, public defines, link texts and words, system libraries), its product paths and the package's feature values. It does not carry the package's `rules` or `exceptions`, because no consumer's compile takes them (3.3). Another repository's MIR.Build reads it with the strict parser and then checks every object of it against the export record's schema through the member-set check (request M1), refusing an unknown or missing member or a wrong type as `export-invalid` before using any of it. It replaces CMake package configs and GUI.Forms's test-cache description.

**`[[install]]`** places further files. Each rule is applied in order:

| Key | Type | Meaning | Default |
|---|---|---|---|
| `to` | path of a directory under the install prefix | where the files go | required |
| `files` | unconditioned file entries | A path goes to `<to>/<file name>`. A tree goes to `<to>/<path below the tree>`. A single-output reference goes to `<to>/<output>` | required, non-empty |
| `when` | condition | the rule applies only where it holds | absent |

Canonical: `{"files":[..],"to":..}` (+`when`). Two rules placing one destination is `install-collision` (layer 3).

### 3.12 The `mir-program` kind: MIR's thirty programs

`kind = "mir-program"` restricts the schema to the model of MANIFEST.md version 2. Anything else is `mir-program-forbids` at its key or entry. What it admits:

| Part | Admitted |
|---|---|
| Sections | `format`, `package`, `target` |
| `package` keys | `name`, `kind` |
| Target kinds | `library` (a module), `test`, `tool`, `generate` |
| `library` keys | `kind`, `name`, `headers`, `sources`, `link`, `link_words`, `uses` |
| `test` keys | `kind`, `name`, `sources`, `uses`, `data` |
| `tool` keys | `kind`, `name`, `sources`, `uses` |
| `generate` keys | `kind`, `name`, `tool`, `args`, `inputs`, `outputs` |
| Entries | path entries and whole-step entries only; `uses` as strings, each a target of the program, `<program>.<module>`, or `stxlib.<library>`; outputs as strings |
| Conditions | `os` and `arch`, single strings, on `sources`, `link` and `link_words` entries only |
| Conventions | none: every list is explicit, and an absent list is `[]` |

Further rules:
- Every header path begins `include/mir/<program>/`.
- A `sources`, `link` or `data` path beginning `include/` is `source-in-include`, as in packages (3.6).
- A module holds at least one header, source or whole-step entry; a test holds at least one source and at least one use; a tool holds at least one source (`empty-target`).
- Every generate step has exactly one owner, a library (`unowned-output`, `step-owned-twice`); a step owned by a target that is not a library is `unowned-output`.

**The keys of the rulings of 2026-12-24 are forbidden** (`mir-program-forbids` at the key), as the Coordinator has confirmed by ruling: `rules` and `exceptions` on `[package]`, and `system_headers` and `internal_headers` on a library. The reason is 3.12's own rule, that `mir-program` admits MANIFEST.md's model and nothing else. Beyond it: MIR's own programs are written on STXlib and inherit by module, so no program declares system headers of its own, and a program's compiles take STXlib's through `uses` of `stxlib.<library>` (below); the build rules and exceptions of `mir-program` sources are the kind's engine policy (3.1), not a package's choice; and a program's private includes are `sources` entries of its module, MANIFEST.md 3.2's model, which has no package-wide internal header. None of them enters the model of MANIFEST.md 2, so none could enter an epoch.

**STXlib in a program's closure** (FOUNDATION.md, ruling 29). In `uses` the qualifier `stxlib` is admitted, naming a library of STXlib's package: `uses = ["stxlib.<library>"]`, whose canonical entry is `{"ref":"stxlib.<library>"}`, as every qualified reference is. The builder resolves it from STXlib's own manifest, never from anything in the program's manifest. The reference must name a library STXlib's manifest exports. A reference to a library STXlib's manifest does not declare is `unknown-dependency`, found in layer 3; a name that STXlib's manifest gives to a target of another kind is such a reference, since it names no library. A reference to a library STXlib's manifest declares and does not export is `not-exported`, found in layer 3, the class the format uses for a cross-package reference to an unexported library. `stxlib` qualifies nothing else: row 0 of the program table (below) is not a program, so `stxlib` as the qualifier of a generate step's `tool`, or as the `name` of a `mir-program` manifest, is `unknown-program` (layer 3).
- A module's closure then holds those libraries, transitively, as every use is.
- Their public headers, `system_headers`, `public_defines` and link entries reach every compile and image of the program with no other word.
- STXlib's `internal_headers`, `rules` and `exceptions` remain STXlib's own and do not reach the program, whose sources keep the kind's own policy (3.1).
- In a program image's global sequence STXlib's libraries stand before every module of every MIR program, in STXlib's own order of dependence, what a library depends on before it, so that its archives link last (3.8).
- STXlib's revision is the one pinned in `mir-lock.json` at the root of stx_build (section 4), and that revision is what the output tree and the epochs record (2.6).

**The program table stays in the builder.** Seedbuild holds the plan's table of programs and admitted parents compiled in, and `--table <file>` replaces it in tests of seedbuild only (MANIFEST.md 3.1). MIR.Build holds the same table compiled in. The table holds STXlib as row 0: the parent every program may name, and that names none of them, so the lower triangle of the programs is unchanged. Row 0 carries STXlib's repository URL, which the one entry of the lock of MIR's programs must equal, and a branch, today `mir/requests`. Through row 0 only, and in no manifest, MIR's programs declare the one dependency `stxlib = { git = <row 0 url>, branch = <row 0 branch> }`, which is what the lock's `declared` digests (section 4). No manifest can widen the lower triangle, add a row or choose STXlib's revision.

**From JSON to the model.** Validation, views, commands, keys, archives, images, tests and epochs (MANIFEST.md 3.1–3.7) work from the model, which is read from the canonical JSON as follows:

| Canonical JSON | Model (MANIFEST.md 2) |
|---|---|
| `package.name` | the program name |
| an element of `target` of kind `library`, `test` or `tool` | a block of kind module, test or tool, in array order |
| an element of kind `generate` | no block. It is the `generate` record of its owner, at its entry's position |
| `{"ref":r}` in a library's `uses` | a `parent` record; for `stxlib.<library>`, its parent is row 0's library |
| `{"ref":r}` in a test's or tool's `uses` | a `uses` record; likewise for `stxlib.<library>` |
| `headers`, `sources`, `link`, `link_words`, `data` entries | `header`, `source`, `link`, `link-word` and `data` records, with the `when` values as the record's condition |

**Record order of a block**, which MANIFEST.md 3.7 digests as "each record in order", is fixed:
1. its `header` records, in array order;
2. its `sources` entries in array order, each whole-step entry giving the step's `generate` record at that position;
3. its `link` records;
4. its `link-word` records;
5. its `parent` or `uses` records;
6. its `data` records.

The record count is the total, generate records included. A `generate` record's literals, inputs, outputs and tool are those of its step. Step names do not enter the model, so they enter no epoch.

### 3.13 Conventions: what an absent key means (packages only)

Convention fills keys of declared targets and never declares a target. Writing a key replaces its default entirely.

| Kind | `sources` default | `headers` default |
|---|---|---|
| library named after its package | `[{"tree":"src"}]` | `[{"tree":"include/<package>"}]` |
| other library | `[{"tree":"src/<name>"}]` | `[{"tree":"include/<package>/<name>"}]` |
| executable named after its package / other | `[{"tree":"src"}]` / `[{"tree":"src/<name>"}]` | — |
| tool, not external | `[{"tree":"tools/<name>"}]` | — |
| external tool | `[]` | — |
| test without `program` | `[{"tree":"tests/<name>"}]` | — |
| test with `program` | `[]` | — |
| test_set | `[]`; its `tree` defaults to `tests/<name>` | — |

- `internal_headers` and `system_headers` have no convention: absent means `[]` and absent respectively. A conventional `sources` tree such as `src` does not also take a file that `internal_headers` or `system_headers.files` names, by the tree rule of 3.6 (a path entry anywhere in the package, or a tree inside it, excludes the file), nor a file that an `internal_headers` tree reaches, even `{ tree = "src" }` itself: that file is an internal header (3.6).
- A conventional tree whose directory is absent counts as empty.
- A conventional tree counts in 3.6's refusal of a `system_headers.files` tree and a `sources`, `headers` or `internal_headers` tree naming one directory, or one inside the other; that check is found in layer 3, at the target's `[[target]]` header (3.6, 3.15).
- A written tree whose directory is absent is `path-missing`.
- A target whose sources and headers resolve to nothing on every target is `empty-target` (layer 3). For a library, `headers`, `system_headers` and `internal_headers` all count as its headers: a library holding any of them is not an `empty-target`.

The remaining defaults are in the tables of 3.3–3.11.

### 3.14 Schema checking order and errors

The first error wins. Its position is the first byte of the offending key or value. For `missing-key` it is the first byte of the enclosing header (`[`/`[[`) or inline table (`{`), and 1:1 for the root. The keypath is written as in `target[3].sources[5].when.os` or `dependencies.gui_forms.git`, with array indices from 0. The schema layer embeds this order; it is the one implementation, and the conformance corpus fixes it.

**P0, local checks.** P0 walks the plain tree with an explicit stack: an STXlib `InlineVector` of at most 8 frames, since the tree's depth is bounded by 8, so nothing recurses (FOUNDATION.md, rule 3).

C1 and C5 are answered by STXlib's member-set check (request M1). For each table, the schema layer gives the check the table's admitted names (every key of format 1 for that table and kind, each marked with the kinds that admit it) and its required names. The check answers, for each member in document order, the index of its name in the set or that it is unknown, and the required names that are absent, without reporting either; the schema layer then reports them in the order below. The schema's key tables are in bytewise order, so the absent required names come in the order C5 reports them. So the order of C1 to C7 is kept exactly, and every key of every table, the root's sections included, is checked against the schema.

| Step | Where | Check, in order |
|---|---|---|
| 0.1 | root | Neither `package` nor `workspace`: `missing-key` (`package`, 1:1). Both: `conflicting-keys` at the later header |
| 0.2 | `package.kind` | `wrong-type`; then `bad-value`. The other keys of `[package]`, `rules` and `exceptions` among them, are then checked by step 2 |
| 1 | root sections, in document order | `unknown-section`, in a workspace manifest for any section but `format`, `workspace` and `profile` (3.2); `mir-program-forbids`; `wrong-type` at the header for a section written in the other header form (`[[package]]`, `[target]`), since 3.2 fixes each section's form |
| 2 | in each table or inline table, its keys in document order, except that a target's `kind` is checked first (`missing-key` at the header when absent, then `wrong-type`, then `bad-value` or `mir-program-forbids`) | C1 to C4 for each key, then C5 to C7 for the table |
| C1 | key | `unknown-key`, or `mir-program-forbids` |
| C2 | value | `wrong-type`, including which entry forms a list admits at that place |
| C3 | value | `bad-name`, `reserved-name`, `bad-path`, `bad-extension`, `bad-value`, `bad-condition`, `duplicate-value` |
| C4 | children | the same checks, in document order |
| C5 | table | `missing-key`, for the required keys in bytewise order |
| C6 | table | `conflicting-keys` |
| C7 | table, by its kind | `link-without-os`, `header-outside-interface`, `source-in-include` (every kind, 3.6), `bad-epochs-step`, `empty-target` (`mir-program`), `count-limit`, which covers a `mir-program` target's entry total; the classes are tried in the order listed, and within one class the entries are walked in canonical key order (the table's keys in bytewise order, each key's entries in array order), so an entry to which two classes apply is reported under the earlier class: a `.tbd` under `include/` with no `os` is `link-without-os` |

In a dependency entry (3.5), none of `branch`, `tag` and `rev` is C5's `missing-key` naming `branch`, the first of the three, at the entry's `{`; two of them are C6's `conflicting-keys`, reported at the later key; with all three written, at the second of the three in document order.

Run names (3.9) are compared in P0, as C3 of the `runs` value after each run's own keys: a repeat is `duplicate-value` at the later run's `name` value, and for two unnamed runs at the later run's `{`. A profile's own `features` are checked in P1: an undeclared name is `unknown-feature`, and a value of the wrong type or one the feature does not declare is `bad-value`, since a profile sets a feature and does not condition on it. A `tree` entry under `include/` in `sources`, `link` or `data` is `source-in-include` as a `path` entry is. Among one step's `inputs`, literal paths, trees and `{ generated, output }` entries are each compared with every earlier one: an exact repeat, two identical `{ generated, output }` entries included, and a tree equal to or nested in another are `duplicate-path`; two that differ only in ASCII case are `path-case-collision`; each is reported at the later, and nothing is compared across steps.

**Where the keys of the rulings of 2026-12-24 fail in P0**, each at the first byte of the offending key, value or entry:

| Violation | Step | Class |
|---|---|---|
| `rules`, `exceptions`, `system_headers` or `internal_headers` in `mir-program` | C1 | `mir-program-forbids` |
| in a package: `system_headers` or `internal_headers` on a target that is not a library; `rules` or `exceptions` on a target, in a profile, in a dependency entry or in `[workspace]`; a key of `system_headers` other than `directory`, `files` and `place`; a `when` (or any key but `path` or `tree`) in an entry of `internal_headers` or `system_headers.files`, at that key (C1 of the entry) | C1 | `unknown-key` |
| `rules` or `exceptions` as a key of a `when` | C3 | `bad-condition` |
| `rules`, `place` or `directory` not a string; `exceptions` not a boolean; `system_headers` not an inline table; `internal_headers` or `files` not an array; an entry of either list not a string or a path or tree entry | C2 | `wrong-type` |
| `rules` outside `ordinary`, `house`; `place` outside `first`, `c_library` | C3 | `bad-value` |
| `directory`, or an entry's path, breaking 3.1's path rule | C3 | `bad-path` |
| an entry whose extension 3.6 does not admit there, a path with no extension among them | C3 | `bad-extension` |
| `system_headers` without `directory` or `files` | C5 (of the `system_headers` table, at its `{`) | `missing-key` || `files` empty | C3 | `bad-value` |
| an `internal_headers` entry not under `src/`; a `system_headers.files` entry not under its `directory` (3.9) | C7 of the library, at the entry; the keys in canonical order (`headers`, then `internal_headers`, then `system_headers.files`), entries in array order | `header-outside-interface` |

P1 runs only when P0 passes.

**P1, package-wide checks.**

| Step | Check |
|---|---|
| 1 | `duplicate-name`: each target in array order against all earlier ones; then profile names; then dependency and member names |
| 2 | Each element of `profile`, then each dependency, then each target in array order, then each install entry. Within an element, keys in canonical order and entries in array order: references (`unknown-reference`, `declared-later`, `wrong-kind`, `self-reference`, `duplicate-reference`, `qualified-own-package`), then `unknown-feature`, then `bad-condition` for a `when`'s `features` value of the wrong type for its feature or naming a value the feature does not declare (3.7), then `unknown-step`, `step-owned-twice`. An undeclared qualifier is not found here: it is `unknown-dependency`, found in layer 3 |
| 3 | The reader's whole share of 3.8's collisions; a system header against a public, internal or generated header is never compared here. Each step in array order: `unowned-output`, `duplicate-output`, `include-name-collision` when a generated header's include name (3.10) equals the include name of a literal public header (below `include/`) or of a literal internal header (below `src/`) of any library of the package. Then each library with `system_headers` in array order, each literal path of its `files` in array order: `include-name-collision` when its include name (below its `directory`) equals that of a literal system header of an earlier library of the manifest at the same `place`, the two libraries being in one closure on every request as 3.8 defines it, reported at the later one |
| 4 | `duplicate-path` and `path-case-collision`: each literal path in `sources`, `headers`, `internal_headers`, `system_headers.files`, `link` and `data`, compared with every earlier one under ASCII case folding, reported at the later one. The walk is in canonical key order: targets in array order, within a target its keys in bytewise order (`data`, `headers`, `internal_headers`, `link`, `sources`, `system_headers`), each key's entries in array order. In the same walk, at a step's `inputs`, an input named twice in one `generate` step is `duplicate-path`, reported at the later one; inputs are compared only within their step. Then, among written trees, `duplicate-path` for each written `tree` entry of a `system_headers.files` and each written `tree` entry of a `sources`, `headers` or `internal_headers` list that name one directory, or one inside the other (3.6), and `path-case-collision` where they do so only under ASCII case folding, reported at the later one; this check stands after the comparison of literal paths, because a literal repeat is the more specific error. A conventional tree is not in the plain tree, so its share of the check is layer 3's (3.6, 3.15). Since an internal header's include name is its path below `src/`, two libraries of one package whose internal headers share an include name share a path, so the collision is `duplicate-path`, or `path-case-collision` when the names differ only in case |
| 5 | `canonical-too-large` |

P1 finds names through an STXlib `HashTextIndex` per name space (targets, steps, outputs, features, dependencies and members, profiles), filled in array order, so that `duplicate-name` and `declared-later` fall out of the order of insertion. `duplicate-path` and `path-case-collision` insert each literal path, and its fold by STXlib's `ascii_lower` (`ascii.hpp`), into a `HashTextIndex` of their own, so "every earlier one" is one lookup and not a scan.

Features and targets of other packages are unknown to the reader, and so are the workspace's members: the reader sees one manifest's bytes, and a workspace member names a sibling as a qualifier without a dependency (3.3). A qualifier, or a profile's `dependencies` key, that is neither a dependency nor a member is therefore `unknown-dependency`, found in layer 3. A dependency feature named in a profile, or a qualified reference to another package (in `mir-program`, to another program or to `stxlib`), is checked in layer 3. So are the collisions of 3.8 that need a closure or span packages (a system header against a public, internal or generated header visible in the same compile, in every case, even within one manifest; an internal header against a public header, declared or generated, of any package in the closure of a target that sees it; two system headers at one place from different manifests, or from one manifest but not in one closure on every request; any other two files under one include name in one compile), and the collisions of step 3 among header files reached through `tree` entries, which only a directory listing shows, with two such names equal under ASCII case folding being `path-case-collision`; and 3.6's refusal of overlapping trees where one of the two is a conventional tree (3.13), over the canonical document, `duplicate-path` or `path-case-collision` as among written trees.

**Reader errors** (syntax classes are in 1.5):

| Class | Name | Meaning |
|---|---|---|
| capability | `unsupported-format` | a format number this reader does not implement |
| schema | `unknown-section` | a root name the schema does not define; in a workspace manifest, any section but `format`, `workspace` and `profile` |
| schema | `unknown-key` | a key not admitted for its table and kind |
| schema | `mir-program-forbids` | a construct admitted in format 1 but not in `mir-program`. The schema's key tables hold the name of every key of format 1, marked by kind, so a key of format 1 in a `mir-program` manifest gives this rather than `unknown-key` |
| schema | `wrong-type` | a value of the wrong type or entry form |
| schema | `missing-key` | a required key is absent |
| schema | `conflicting-keys` | mutually exclusive keys or sections are both present |
| schema | `bad-name`, `reserved-name` | a name breaks 3.1, or is reserved |
| schema | `bad-path` | a path or output name breaks 3.1 |
| schema | `bad-extension` | an extension its position or role does not admit |
| schema | `bad-value` | outside an enumeration or range (a `rules` or `place` outside its vocabulary among them); a malformed URL, revision, define or word; a literal `--in`/`--out`; a feature default not among its values; an empty `system_headers.files` |
| schema | `bad-condition` | an unknown slot or a slot `when` does not admit (`opt`, `debug`, `rules`, `exceptions`), a value outside its vocabulary, an empty `when` or set, or in `mir-program` an array value; found in P1, a `features` value of the wrong type for its feature or naming a value the feature does not declare (3.7) |
| schema | `duplicate-value` | a repeat in a condition set, `labels`, `values` or `members`; a repeated run name of one test, two unnamed runs included |
| schema | `link-without-os` | a `.tbd` without exactly `os = macos`, or a `.def` without exactly `os = windows` |
| schema | `header-outside-interface` | a header outside the directory that gives its include name: a public header outside `include/`, or outside `include/mir/<program>/` in `mir-program`; an internal header outside `src/`; a system header outside its `system_headers.directory` |
| schema | `source-in-include` | a source, link or data path under `include/`, in packages as in `mir-program` |
| schema | `bad-epochs-step` | an `@epochs` step that breaks 3.10 |
| schema | `empty-target` | a `mir-program` target lacks what 3.12 requires |
| schema | `count-limit` | a schema count of 1.4 is exceeded |
| reference | `duplicate-name` | two targets, profiles, dependencies or members share a name |
| reference | `unknown-reference` | a reference names nothing in this package |
| reference | `declared-later` | a reference names a target declared after its user |
| reference | `wrong-kind` | `uses` names a non-library; `tool` names a non-tool; `program` names neither a tool nor an executable |
| reference | `self-reference` | a target names itself |
| reference | `duplicate-reference` | one list names the same target twice |
| reference | `qualified-own-package` | a reference qualified by the manifest's own name |
| reference | `unknown-feature` | a condition or profile names an own feature that is not declared |
| reference | `unknown-dependency` | a qualifier, or a profile's `dependencies` key, is neither a dependency nor a member, found in layer 3 only, since only the engine knows the workspace's members. Also a `mir-program`'s `stxlib.<name>` naming no library STXlib's manifest declares (one it declares and does not export is layer 3's `not-exported`) |
| reference | `unknown-step` | `generated` or `fragment` names no step, or `output` names no output of that step |
| reference | `step-owned-twice` | two whole-step entries name one step |
| reference | `unowned-output` | a free step has an output that needs an owner, or a `mir-program` step has no owner or is owned by a target that is not a library |
| reference | `duplicate-output` | two steps declare one output |
| reference | `include-name-collision` | a generated header's include name equals a declared public or internal header's of its package; two system headers of one manifest at one `place`, in one closure on every request (3.8), share an include name. In layer 3 also every other collision of 3.8 |
| reference | `duplicate-path`, `path-case-collision` | a literal path declared twice, or an input named twice in one `generate` step, or two paths or include names equal under ASCII case folding; this covers two libraries of one package declaring internal headers of one include name. `duplicate-path` also: a `system_headers.files` tree and a `sources`, `headers` or `internal_headers` tree naming one directory, or one inside the other; `path-case-collision` also: two such trees doing so only under ASCII case folding. In layer 3 also both, where one of the two trees is conventional (3.6) |
| limit | `canonical-too-large` | the canonical bytes would exceed 16 MiB; unreachable for a manifest under format 1's limits, reachable for a fragment or an export record (2.5) |
| canonical | `not-canonical` | a lock, fragment or export record not in the form of 2.3 |

### 3.15 Layer 3: engine checks

These need the file system, other manifests or the request. They are found from the JSON after reading. They are reported all at once, as `<manifest>:<line>:<column>: <name>: <keypath>`, ordered by program number or package order and then position. Line and column come from the positions the plain tree records (1.6, request J2), which the read result keeps beside the canonical document for this purpose. An error about a defaulted value is placed at its target's `[[target]]` header.

| Group | Names |
|---|---|
| MANIFEST.md's file-system checks, applied to written and conventional paths and trees | `manifest-missing` (now `mir/<program>/mir.toml`), `path-missing`, `path-not-regular`, `path-through-link` |
| MANIFEST.md's program checks | `program-folder-mismatch`, `unknown-program`, `program-not-parent`, `parent-program-invalid`, `parents-missing`; `unknown-dependency` for a `stxlib.<name>` naming no library STXlib's manifest declares, `not-exported` for one naming a library STXlib's manifest declares and does not export, and `unknown-program` for `stxlib` anywhere but a `uses` entry or as a program's name (3.12) |
| MANIFEST.md's graph checks | `cycle` (Kahn's algorithm, naming the remainder), `tool-depends-on-user`, `tool-not-host-buildable` |
| Headers, every kind | `include-name-collision`: every collision of 3.8 the reader does not find (those that need a closure or the request, or span packages, and a system header against a public, internal or generated header in every case), and those of 3.14 P1 step 3 among headers reached through trees; `path-case-collision` among headers reached through trees |
| Packages | `package-cycle`, `not-exported`, `unknown-dependency` (a qualifier, or a profile's `dependencies` key, naming neither a dependency nor a workspace member, 3.14), `unknown-dependency-target`, `unknown-feature` (a feature of another package), `feature-conflict`, `empty-target`, `install-collision`, `bad-derived-name`, `test-name-collision`, `export-invalid` (an export record that breaks its schema, 3.11); `duplicate-path` and `path-case-collision` for a conventional tree (3.13) and a `system_headers.files` tree naming one directory, or one inside the other, over the canonical document, at the `[[target]]` header of the target whose tree is conventional (3.6) |
| Fragments | `fragment-name-collision`, `fragment-invalid` (among its causes a fragment's `system_headers` or `internal_headers`, with the inner class `unknown-key`, 6.2), `wave-limit` |
| Lock | `lock-missing`, `lock-invalid` (a lock that breaks section 4's schema; at the root of stx_build also a lock with no repository entry, an entry whose `url` is not row 0's, or more than one entry), `lock-stale` (for MIR's programs also every lock whose `declared` no longer digests row 0's implicit declaration, as after a commit to the table changes row 0's branch, section 4), `lock-seal`, `revision-unreachable` (`seedbuild lock --stxlib` given a revision not reachable from row 0's branch, section 4), `lock-mismatch` (a fetched tree that does not match its lock entry; for MIR's programs also STXlib's tree at a revision or digest other than the lock's, section 4), `revision-conflict`, `lock-limit`; for packages, and for the workspace of MIR's programs with its one entry, STXlib's (section 4) |
| Build, as MANIFEST.md 4 | `unsupported-target`, `empty-for-target`, `compile-failed`, `outside-view`, `generate-failed`, `generate-output-missing`, `generate-output-extra`, `archive-failed`, `import-library-failed`, `link-failed`, `test-failed`, and the new `test-timeout` |

## 4. The lock: `mir-lock.json`

**Place.** The lock is `mir-lock.json` beside the root manifest of a request (the workspace root, or a lone package's folder), and it is committed. A request with no dependencies needs none, except a request of MIR's programs (below). `seed.lock`, `witness.lock` and `mir.lock` remain compiler locks in their own format.

**MIR's programs.** Their parent programs come from `~/mir/main/` at the commit that `mirror --main` records (boot-parent-revision). STXlib, row 0 of the program table (3.12), is pinned in `mir-lock.json` at the root of stx_build. That lock is this section's lock unchanged in form, for the `mir-program` workspace (which has no workspace manifest, 1.1), holding exactly one repository entry:
- The entry is "named `stxlib`" in this sense: its `url` equals the repository URL that row 0 of the program table carries. A lock at the root of stx_build with no repository entry, with an entry whose `url` is not row 0's, or with more than one entry is `lock-invalid` (reading step 2).
- Its `requested` is `{"branch":..}`, the branch the revision was taken from, which is row 0's branch; its `rev` is that revision; its digests are what this section declares for any entry, so `manifests` holds the manifest identity of STXlib's package manifest at `rev`.
- Its declaration is implicit. Row 0 of the program table carries STXlib's repository URL and a branch, today `mir/requests` (3.12), and MIR's programs declare, only through row 0 and in no manifest, the one dependency `stxlib = { git = <row 0 url>, branch = <row 0 branch> }`. It is digested in the one shape every lock uses, as though one manifest declared it: the array that `declared` digests holds the one `dependencies` object `{"stxlib":{"branch":..,"features":{},"git":..,"package":"stxlib"}}`, and so what reading step 4 compares (`lock-stale`).
- It is written by the seed builder's own command, `seedbuild lock --stxlib <revision>`, from the yard's mirror of STXlib at that revision, and by nothing else until MIR.Build exists. The command writes row 0's branch as `requested`, and refuses a revision not reachable from that branch in the yard's mirror. MIR.Build's `mir lock` then takes the same implicit declaration from the same table compiled into it, and so writes the same bytes.
- When row 0's branch changes by a commit to the table, every such lock is `lock-stale` until rewritten.
- The seed builder and the yard's mirror take STXlib's revision from it. A tree whose revision or digest differs from the lock's is refused as `lock-mismatch`, the class reading step 5 uses for a fetched tree that does not match its lock entry. No manifest names or chooses the revision, and `--override` (3.5) does not admit a tree at another revision.
- That revision is what the output tree and the epochs record (2.6).
- The reading checks below apply to it as to any lock.

`seedbuild lock`'s refusal of a revision not reachable from row 0's branch is the class `revision-unreachable`, reported as `mir-lock.json:0:0: revision-unreachable: <revision>`, with nothing written.

**JSON.** The lock is canonical JSON on one line:

```json
{"lock":{"declared":"<64 hex>","format":1,"repositories":[{"manifests":{"<package>":"<64 hex>"},"requested":{"branch":"main"},"rev":"<40 or 64 hex>","url":"<normalized url>"}]},"seal":"<64 hex>"}
```

| Field | Meaning |
|---|---|
| `declared` | BLAKE3-256 of the canonical JSON array of the normalized `dependencies` objects of the root manifest, then of each member, in member order; for the lock of MIR's programs, the array holding the one `dependencies` object of row 0's implicit declaration (above), so that one shape holds |
| `repositories` | every repository of the closure exactly once, sorted by `url` |
| `requested` | the governing declaration's `branch`, `tag` or `rev` |
| `rev` | the pinned commit, full and lower-case |
| `manifests` | the manifest identity (2.6) of each package used from that repository at `rev` |
| `seal` | BLAKE3-256 of the canonical bytes of the `lock` value; a matching seal shows the file is complete as written |

**What it pins.** The lock pins revisions only:
- not the compiler, because every answer is already keyed by the compiler's identity, and a compiler pin would make every MIR release a commit in every repository (the lockstep that baseline failure 9 records);
- not layers, because a layer's answers validate themselves by their keys. Where layers come from is a request option (`--layer <dir or file>`).

**Writing.** Only `mir lock` and `mir lock --update <name>...` write the lock, and for MIR's programs, until MIR.Build exists, `seedbuild lock --stxlib <revision>` (above); a build never does. They work iteratively over a worklist of declarations, in breadth-first declaration order, bounded at 1,024 repositories; for MIR's programs the declaration is row 0's one implicit declaration (above):

1. Normalize each URL (3.5).
2. A repository that the root or a member declares takes that declaration for the whole closure. This is the override.
3. Any other repository takes the revision recorded in its declaring dependency's own `mir-lock.json`, at the revision pinned for that dependency, so that an application builds with the stx that GUI.Forms was built and cached with. Two such pins that differ are `revision-conflict`. The message names both repositories that declare it, and the cure is a root declaration.
4. Resolve a `branch` or `tag` with Git, unless the entry is already locked with an equal declaration and is not being updated.
5. Fetch each needed manifest at its revision, read it, and record its identity. The manifest's own dependencies continue the walk.
6. Write the lock through STXlib's `write_file` (`files.hpp`) with `Durability::durable`, which writes a temporary sibling, flushes it and renames it into place.

**Reading.** Every build reads the lock with the strict parser and checks it in this order:
1. `not-canonical`;
2. the schema (`lock-invalid: <keypath>`): through the member-set check (request M1), the root holds exactly `lock` and `seal`; `lock` exactly `declared`, `format` and `repositories`; each repository exactly `manifests`, `requested`, `rev` and `url`; `requested` exactly one of `branch`, `tag` and `rev`. Every value has the type and form the table above gives it (64 lower-case hex digits, a revision of 3.1, a normalized URL, `format` exactly 1, package names as 3.1's `name`), `repositories` is sorted by `url` with no repeat, and it holds at most 1,024 entries (`lock-limit`); at the root of stx_build, `repositories` holds exactly one entry and its `url` is row 0's (above). Nothing of the lock is used before this passes;
3. the seal (`lock-seal`);
4. `declared` against the current declarations (for MIR's programs, row 0's implicit declaration, from the program table compiled into the builder that reads the lock), and every reached repository present with no entry extra (`lock-stale`);
5. after each fetch by `rev`, the manifest identity (`lock-mismatch`); for MIR's programs, the revision and the manifest identity of the STXlib tree the seed builder or the yard's mirror is given (`lock-mismatch`).

Positions. `lock-seal` is reported at the member `seal`. `lock-stale` is reported at `lock.declared` for a changed declaration and at `lock.repositories` for a missing or extra entry.

A missing lock where dependencies exist, or at the root of stx_build for MIR's programs, is `lock-missing`. A build never resolves a revision itself, so the same tree and lock give the same packages on every host.

## 4a. The policy table: `mir/boot/policy.toml`

**The file.** The policy table (3.1) is the file `mir/boot/policy.toml`, in the TOML subset of section 1, read by the one reader. It is not a manifest: section 3's schema does not apply to it, and this section's does. Its identity, the BLAKE3 identity of its canonical bytes, enters every object key (2.6).

**Schema.**
- The root admits only `format`, the integer 1, and `row`, an array of tables written `[[row]]`.
- A row holds exactly:
  - `phase`, one of `language`, `target`, `optimization`, `instrument`;
  - `when`, an inline table;
  - `words`, a non-empty array of words under 3.1's word rule.
- Rows apply in file order within a phase, and the phases in the order just given.
- `when` may hold only these slots, each a string or an array of distinct strings from that slot's vocabulary, and for `exceptions` a boolean or an array of booleans:

| Slot | Vocabulary, in vocabulary order |
|---|---|
| `kind` | `mir-program`, `package` |
| `rules` | `ordinary`, `house` (3.1) |
| `exceptions` | `true`, `false` (3.1) |
| `instrument` | as 3.1 |
| `opt` | as 3.1 |
| `debug` | as 3.1 |
| `language` | `cpp`, `c`, `asm_pp` |
| `os` | as 3.1 |
| `arch` | as 3.1 |

- An absent slot does not constrain. An empty `when` is admitted here, unlike 3.7, and means every compile.
- A row holds words for the compiler only. A word that names a file, a directory, or a definition (a word that begins `-D`, `-U`, `-I`, `-L`, `-l`, `-i` or `--sysroot`, which covers `-include`, `-isystem`, `-isysroot`, `-iquote` and `-idirafter` whether the operand is joined or apart, or any word holding `/` or `\`) is `bad-value`: those come from manifests and the engine's staging, never from policy.

**Errors.** They are the reader's classes over this file's keypaths, `unknown-section`, `unknown-key`, `wrong-type`, `missing-key`, `bad-value`, `bad-condition` and `duplicate-value`, reported as `policy.toml:<line>:<column>: <class>: <keypath>`.

**Canonical form.** `{"format":1,"row":[{"phase":..,"when":{..},"words":[..]}]}`, rows in file order, `when` keys bytewise and each array in vocabulary order as 3.7 has it. A slot written as a single value is a one-element array in the canonical form, as N1 makes it in a manifest's `when` (2.5), `exceptions` included.

**Rows.** The table's rows are not part of this specification. It states only that the rows for `rules = "house"` are transcribed from STXlib's build at the pinned revision, and that strict arithmetic is a row that constrains no `rules` (3.1). There are four phases and no phase for link words: an image's link words are the compiler lock's link records and the manifests' `link` and `link_words`. The schema's checks are code of MIR.Boot's `manifest` module, and its cases join the conformance corpus of 10.4.

## 5. Deliberately absent

Nobody adds these by accident. Each needs a new format number and a ruling.

- Variables, interpolation, includes of other manifests, inheritance of keys from a workspace, functions, macros, loops, arithmetic.
- Globs, wildcards and regular expressions. A `tree` names a directory, not a pattern.
- Negation, disjunction across slots, comparisons, version predicates, named conditions, and conditions on the build machine, the environment, `opt` or `debug`. What a target contains never depends on the optimization tier or the debug policy.
- Feature implications and feature unification.
- Raw compile words, per-source or directory-scoped options, include directories other than declared headers, language or standard selection, toolchain files, sysroot and SDK selection, link launchers, rule-template overrides. Every compile word is engine policy derived from slots. This exclusion has no exceptions, and the keys of the rulings of 2026-12-24 are none:
  - `system_headers` and `internal_headers` are declared headers: exhaustive file entries whose include names follow from their paths, as `headers`' do. The engine stages and places them; no manifest names an include directory, a search flag or an order beyond the two values of `place`.
  - `rules` and `exceptions` are slots, each a closed vocabulary that format 1 declares, like `opt` or `instrument`. Their words are engine policy, in the one policy table (3.1), `mir/boot/policy.toml` in MIR.Boot's tree (4a), which the seed builder and MIR.Driver read and whose rows hold words for the compiler only; no manifest writes a word, and nothing selects per source, per target or per directory. `house` holds exactly what STXlib's build sets at the pinned revision; strict arithmetic and the frame pointer are not words of it (3.1).

  Float discipline is unrepresentable rather than checked (census construct 4): strict arithmetic is MIR's rule for every compile under any `rules` (3.1). A need such as vendored code's warning exception (stx_skia, the codecs) is met by registering a slot in the policy table and MIR.Base and adding its key in a new format, never by a word in a manifest.
- Configure-time probes, try-compile and compiler detection. Targets are declared and never detected (plan rule 6).
- Version numbers, version requirements, a registry, a package manager, semver resolution, path dependencies, optional dependencies (use `when`), dev or build dependency tables (use `uses` and tools).
- Private (non-transitive) uses. Every use is transitive, as MIR parents are.
- Nested configure-time builds, ExternalProject and FetchContent. They are replaced by dependencies and tools; foreign build systems run only as `external` tools in steps.
- Precompiled headers, object libraries and unity builds. Objects are shared answers in the database.
- Post-build commands, phony always-run targets, install scripts, permissions and symbolic links in installed layouts.
- Test fixtures, ordering between tests, setup and teardown, and per-test wrappers.
- Windows resources (`.rc`), Objective-C and Objective-C++ (`.m`, `.mm`), macOS bundle descriptions, and code signing.
- Any read of the environment, the clock or the network by a description. Steps have no network.
- `null`, floats, dates, literal and multi-line strings, quoted and dotted keys and headers, nested arrays, and multi-line inline tables.
- Compiler, toolchain and layer pins in the lock.

## 6. The one rule, and fragments

### 6.1 The rule

A need the manifest cannot express is met by a host tool: a `tool` target of the package, of a member or of a dependency, or an `external` tool. It runs in a `generate` step over declared inputs and writes declared outputs, which are either:
1. **Code joined to the step's owner.** A configuration header replaces a probe or a flag; a generated table replaces a computed list; embedded records replace `cmake -P` embedding. Or:
2. **A description fragment**, an output of role `fragment` (6.2).

Nothing else extends a description. The schema grows only by a format number.

### 6.2 Fragments

A fragment is JSON in the syntax of 2.3, read by the strict parser:

```json
{"data":{"<target>":[<file entries>]},"format":1,"sources":{"<target>":[<file entries>]},"target":[<target elements>]}
```

Every member except `format` is optional. A producer writes the plain form (shorthands admitted, defaults not filled), serialized with sorted keys and no whitespace. The consumer checks it against the package schema, in the order of 3.14 and through the member-set check (request M1), except that the schema a fragment's library is checked against does not hold `system_headers` or `internal_headers`; so a root member other than these four, an unknown key or a wrong type in it is `fragment-invalid`, and only then normalizes it; nothing of a fragment is used before its check passes. A producer therefore needs only a sorted, compact JSON writer, not this specification's defaults.

| Rule | Statement |
|---|---|
| What it fills | `sources` and `data` fill splice points. A manifest entry `{ fragment = "<step>" }` in that target's list is replaced, at its position, by the given entries; an unfilled splice point contributes nothing. A fragment may name only targets that hold a splice point for its own step |
| What it adds | `target` appends new elements of kinds `library`, `executable`, `tool`, `test`, `test_set` and `generate`, after the manifest's own, wave by wave. Their names are new to the package (`fragment-name-collision`) |
| What it may reference | Fragment targets may reference manifest targets and earlier fragment targets. A manifest target reaches a fragment's products only through a splice point |
| What it may not do | Change an existing target, or add a dependency, feature, profile, install rule or lock entry. Add or alter `system_headers` or `internal_headers`: a fragment's library carrying either as written, an empty list included, is `fragment-invalid` with the inner class `unknown-key`, since the schema a fragment's library is checked against does not hold either key, found before normalization, so N2's filling of `"internal_headers":[]` in the normalized fragment adds nothing. The overriding layer and the private include root exist only where a person wrote them in a manifest |
| Errors | A schema error in a fragment is `fragment-invalid: <step>/<output>:1:<column>: <class>: <keypath>`. A fragment is a JSON document and has no sections: a root member other than `data`, `format`, `sources` and `target` carries the inner class `unknown-key`. Normalizing an admitted fragment is the engine's, not the reader's. An export record is strictly parsed only until its schema is written (section 13, item 9); `export-invalid` is checked from then |
| Waves | A fragment target's own fragment steps run in the next wave, at most 8 waves (`wave-limit`) |
| `mir-program` | admits no fragments: the seed builder has no waves |

Every effect a fragment can have is visible at a named place in the manifest: a splice point, or the step that writes it.

## 7. Worked examples

**Display convention.** Each canonical document below is shown with line breaks between tokens. Removing every LF byte gives the exact canonical bytes, because no canonical string contains LF. The bytes were derived by hand from this specification. **No canonical bytes in any example of this section are authoritative until the reader has produced them**: the reader must regenerate them, the conformance corpus records its output, and where the two differ the reader's output is checked against this specification and the example corrected. Identities were not computed.

### 7.1 MIR.Core: `mir/core/mir.toml`, converted from an earlier revision of `mir/core/mir.manifest` by section 9

**An earlier revision.** The input of this example is an earlier revision of MIR.Core's manifest: it has a `tool core` block and a last lead comment that today's `mir/core/mir.manifest` lacks. The conversion's authoritative case is the corpus's `converted/core.toml` in MIR.Boot's tree (10.4), whose bytes replace this example when the reader produces them.

**Illustrative of the conversion only.** This example shows what section 9 does to a real line-syntax manifest. It is not MIR.Core's manifest: under FOUNDATION.md, MIR.Core's contents change (its `memory`, `containers`, `text`, `simd`, `hash`, `thread` and `os` facilities become contributions to STXlib, and what remains is `number`, `cli`, `test`, `finding` and the identity rules, rewritten onto STXlib's types), so the targets below will not survive as written. It enters the conformance corpus only as a conversion case, `converted/core.toml` (above), with the input it was converted from. For the same reason it holds no use of STXlib; a program's `uses` of STXlib is shown in 7.4.

The converter copies comments byte for byte, so the first comment still says "version 1" and needs one hand edit.

```toml
format = 1

[package]
name = "core"
kind = "mir-program"

# MIR.Core (notes: planning/briefs/core.md), in the format of mir/boot/MANIFEST.md version 1.
# Modules in inheritance order; a module includes only the headers of its declared parents.
# tools/observe_os.c, tools/float_oracle.c and tools/text_oracle.c are compiled with a vendor's
# headers on that vendor's system by the integrator and are not built from here.
# Modules still being written (number, context) join when they merge; tools/check_baseline.py
# runs on the build host over the objects of a build.

[[target]]
kind = "library"
name = "base"
headers = ["include/mir/core/base.hpp"]
sources = ["src/base.cpp", "src/base_runtime.cpp"]

[[target]]
kind = "library"
name = "os"
headers = [
  "include/mir/core/os.hpp",
  "include/mir/core/os_facts_linux_x86_64.hpp",
  "include/mir/core/os_facts_linux_aarch64.hpp",
  "include/mir/core/os_facts_macos_x86_64.hpp",
  "include/mir/core/os_facts_macos_aarch64.hpp",
  "include/mir/core/os_facts_windows_x86_64.hpp",
  "include/mir/core/os_facts_windows_aarch64.hpp",
]
sources = [
  "src/os_foreign_posix.hpp",
  "src/os_foreign_linux.hpp",
  "src/os_foreign_macos.hpp",
  "src/os_foreign_windows.hpp",
  "src/os_posix.cpp",
  { path = "src/os_linux.cpp", when = { os = "linux" } },
  { path = "src/os_macos.cpp", when = { os = "macos" } },
  { path = "src/os_windows.cpp", when = { os = "windows" } },
  { path = "src/os_windows_chkstk_x86_64.S", when = { os = "windows", arch = "x86_64" } },
  { path = "src/os_windows_chkstk_aarch64.S", when = { os = "windows", arch = "aarch64" } },
]
link = [
  { path = "os_link_macos.tbd", when = { os = "macos" } },
  { path = "os_link_windows_kernel32.def", when = { os = "windows" } },
  { path = "os_link_windows_ntdll.def", when = { os = "windows" } },
]
link_words = [
  { word = "-nostdlib", when = { os = "macos" } },
  { word = "-nostdlib", when = { os = "windows" } },
  { word = "-Wl,/entry:mir_entry", when = { os = "windows" } },
  { word = "-Wl,/subsystem:console", when = { os = "windows" } },
]
uses = ["base"]

[[target]]
kind = "library"
name = "memory"
headers = ["include/mir/core/memory.hpp"]
sources = ["src/memory.cpp"]
uses = ["base", "os"]

[[target]]
kind = "library"
name = "containers"
headers = ["include/mir/core/containers.hpp"]
sources = ["src/containers.cpp"]
uses = ["base", "memory"]

[[target]]
kind = "library"
name = "text"
headers = ["include/mir/core/text.hpp"]
sources = ["src/text.cpp"]
uses = ["base"]

[[target]]
kind = "library"
name = "simd"
headers = ["include/mir/core/simd.hpp", "include/mir/core/simd_tiers.hpp"]
sources = [
  "src/simd.cpp",
  { path = "src/simd_avx2.cpp", when = { arch = "x86_64" } },
  { path = "src/simd_x86_64.S", when = { arch = "x86_64" } },
]
uses = ["base", "os"]

[[target]]
kind = "library"
name = "hash"
headers = ["include/mir/core/hash.hpp"]
sources = [
  "src/hash_blake3.hpp",
  "src/hash.cpp",
  { path = "src/hash_avx2.cpp", when = { arch = "x86_64" } },
]
uses = ["base", "simd"]

[[target]]
kind = "library"
name = "finding"
headers = ["include/mir/core/finding.hpp"]
uses = ["base", "memory", "containers", "hash"]

[[target]]
kind = "library"
name = "thread"
headers = ["include/mir/core/thread.hpp"]
sources = ["src/thread.cpp"]
uses = ["base", "os", "memory"]

[[target]]
kind = "library"
name = "cli"
headers = ["include/mir/core/cli.hpp"]
sources = ["src/cli.cpp"]
uses = ["base", "os", "memory", "containers", "text"]

[[target]]
kind = "library"
name = "test"
headers = ["include/mir/core/test.hpp"]
sources = ["src/test.cpp", "src/test_generator.cpp", "src/test_golden.cpp"]
uses = ["base", "os", "memory", "containers", "text"]

[[target]]
kind = "test"
name = "all"
sources = [
  "tests/all.cpp",
  "tests/base_test.cpp",
  "tests/os_test.cpp",
  "tests/memory_test.cpp",
  "tests/containers_test.cpp",
  "tests/text_test.cpp",
  "tests/simd_test.cpp",
  "tests/hash_test.cpp",
  "tests/hash_vectors.cpp",
  "tests/thread_test.cpp",
  "tests/cli_test.cpp",
  "tests/test_test.cpp",
]
uses = [
  "base",
  "os",
  "memory",
  "containers",
  "text",
  "simd",
  "hash",
  "finding",
  "thread",
  "cli",
  "test",
]

[[target]]
kind = "tool"
name = "core"
sources = [
  "tools/commands.hpp",
  "tools/main.cpp",
  "tools/command_base.cpp",
  "tools/command_os.cpp",
  "tools/command_memory.cpp",
  "tools/command_containers.cpp",
  "tools/command_text.cpp",
  "tools/command_simd.cpp",
  "tools/command_hash.cpp",
  "tools/command_test.cpp",
]
uses = [
  "base",
  "os",
  "memory",
  "containers",
  "text",
  "simd",
  "hash",
  "finding",
  "thread",
  "cli",
  "test",
]
```

Canonical JSON:

```
{"format":1,"package":{"kind":"mir-program","name":"core"},"target":[
{"headers":[{"path":"include/mir/core/base.hpp"}],"kind":"library","link":[],"link_words":[],"name":"base","sources":[{"path":"src/base.cpp"},{"path":"src/base_runtime.cpp"}],"uses":[]},
{"headers":[
{"path":"include/mir/core/os.hpp"},
{"path":"include/mir/core/os_facts_linux_x86_64.hpp"},
{"path":"include/mir/core/os_facts_linux_aarch64.hpp"},
{"path":"include/mir/core/os_facts_macos_x86_64.hpp"},
{"path":"include/mir/core/os_facts_macos_aarch64.hpp"},
{"path":"include/mir/core/os_facts_windows_x86_64.hpp"},
{"path":"include/mir/core/os_facts_windows_aarch64.hpp"}],"kind":"library","link":[
{"path":"os_link_macos.tbd","when":{"os":["macos"]}},
{"path":"os_link_windows_kernel32.def","when":{"os":["windows"]}},
{"path":"os_link_windows_ntdll.def","when":{"os":["windows"]}}],"link_words":[
{"when":{"os":["macos"]},"word":"-nostdlib"},
{"when":{"os":["windows"]},"word":"-nostdlib"},
{"when":{"os":["windows"]},"word":"-Wl,/entry:mir_entry"},
{"when":{"os":["windows"]},"word":"-Wl,/subsystem:console"}],"name":"os","sources":[
{"path":"src/os_foreign_posix.hpp"},
{"path":"src/os_foreign_linux.hpp"},
{"path":"src/os_foreign_macos.hpp"},
{"path":"src/os_foreign_windows.hpp"},
{"path":"src/os_posix.cpp"},
{"path":"src/os_linux.cpp","when":{"os":["linux"]}},
{"path":"src/os_macos.cpp","when":{"os":["macos"]}},
{"path":"src/os_windows.cpp","when":{"os":["windows"]}},
{"path":"src/os_windows_chkstk_x86_64.S","when":{"arch":["x86_64"],"os":["windows"]}},
{"path":"src/os_windows_chkstk_aarch64.S","when":{"arch":["aarch64"],"os":["windows"]}}],"uses":[{"ref":"base"}]},
{"headers":[{"path":"include/mir/core/memory.hpp"}],"kind":"library","link":[],"link_words":[],"name":"memory","sources":[{"path":"src/memory.cpp"}],"uses":[{"ref":"base"},{"ref":"os"}]},
{"headers":[{"path":"include/mir/core/containers.hpp"}],"kind":"library","link":[],"link_words":[],"name":"containers","sources":[{"path":"src/containers.cpp"}],"uses":[{"ref":"base"},{"ref":"memory"}]},
{"headers":[{"path":"include/mir/core/text.hpp"}],"kind":"library","link":[],"link_words":[],"name":"text","sources":[{"path":"src/text.cpp"}],"uses":[{"ref":"base"}]},
{"headers":[{"path":"include/mir/core/simd.hpp"},{"path":"include/mir/core/simd_tiers.hpp"}],"kind":"library","link":[],"link_words":[],"name":"simd","sources":[
{"path":"src/simd.cpp"},
{"path":"src/simd_avx2.cpp","when":{"arch":["x86_64"]}},
{"path":"src/simd_x86_64.S","when":{"arch":["x86_64"]}}],"uses":[{"ref":"base"},{"ref":"os"}]},
{"headers":[{"path":"include/mir/core/hash.hpp"}],"kind":"library","link":[],"link_words":[],"name":"hash","sources":[
{"path":"src/hash_blake3.hpp"},
{"path":"src/hash.cpp"},
{"path":"src/hash_avx2.cpp","when":{"arch":["x86_64"]}}],"uses":[{"ref":"base"},{"ref":"simd"}]},
{"headers":[{"path":"include/mir/core/finding.hpp"}],"kind":"library","link":[],"link_words":[],"name":"finding","sources":[],"uses":[{"ref":"base"},{"ref":"memory"},{"ref":"containers"},{"ref":"hash"}]},
{"headers":[{"path":"include/mir/core/thread.hpp"}],"kind":"library","link":[],"link_words":[],"name":"thread","sources":[{"path":"src/thread.cpp"}],"uses":[{"ref":"base"},{"ref":"os"},{"ref":"memory"}]},
{"headers":[{"path":"include/mir/core/cli.hpp"}],"kind":"library","link":[],"link_words":[],"name":"cli","sources":[{"path":"src/cli.cpp"}],"uses":[{"ref":"base"},{"ref":"os"},{"ref":"memory"},{"ref":"containers"},{"ref":"text"}]},
{"headers":[{"path":"include/mir/core/test.hpp"}],"kind":"library","link":[],"link_words":[],"name":"test","sources":[{"path":"src/test.cpp"},{"path":"src/test_generator.cpp"},{"path":"src/test_golden.cpp"}],"uses":[{"ref":"base"},{"ref":"os"},{"ref":"memory"},{"ref":"containers"},{"ref":"text"}]},
{"data":[],"kind":"test","name":"all","sources":[
{"path":"tests/all.cpp"},
{"path":"tests/base_test.cpp"},
{"path":"tests/os_test.cpp"},
{"path":"tests/memory_test.cpp"},
{"path":"tests/containers_test.cpp"},
{"path":"tests/text_test.cpp"},
{"path":"tests/simd_test.cpp"},
{"path":"tests/hash_test.cpp"},
{"path":"tests/hash_vectors.cpp"},
{"path":"tests/thread_test.cpp"},
{"path":"tests/cli_test.cpp"},
{"path":"tests/test_test.cpp"}],"uses":[{"ref":"base"},{"ref":"os"},{"ref":"memory"},{"ref":"containers"},{"ref":"text"},{"ref":"simd"},{"ref":"hash"},{"ref":"finding"},{"ref":"thread"},{"ref":"cli"},{"ref":"test"}]},
{"kind":"tool","name":"core","sources":[
{"path":"tools/commands.hpp"},
{"path":"tools/main.cpp"},
{"path":"tools/command_base.cpp"},
{"path":"tools/command_os.cpp"},
{"path":"tools/command_memory.cpp"},
{"path":"tools/command_containers.cpp"},
{"path":"tools/command_text.cpp"},
{"path":"tools/command_simd.cpp"},
{"path":"tools/command_hash.cpp"},
{"path":"tools/command_test.cpp"}],"uses":[{"ref":"base"},{"ref":"os"},{"ref":"memory"},{"ref":"containers"},{"ref":"text"},{"ref":"simd"},{"ref":"hash"},{"ref":"finding"},{"ref":"thread"},{"ref":"cli"},{"ref":"test"}]}]}
```

The model is the one the line syntax gives for that revision. Every block's records were already grouped in the order of 3.12 (headers, sources, links, link words, parents or uses), so every epoch of Core is unchanged by the conversion. The two `-nostdlib` words cannot be merged in `mir-program`, because a condition there is a single value.

### 7.2 A small application on GUI.Forms

The example assumes that GUI.Forms's future manifest exports a library `application` and a tool `form_compiler`, and declares a boolean feature `reference_arithmetic`. The URL is a placeholder.

```toml
format = 1

# hello_forms: one window on GUI.Forms.

[package]
name = "hello_forms"

[dependencies]
gui_forms = { git = "https://git.example/gui_forms", branch = "main" }

[[profile]]
name = "shipping"
dependencies = { gui_forms = { reference_arithmetic = false } }

[[target]]
kind = "generate"
name = "main_window"
tool = "gui_forms.form_compiler"
inputs = ["forms/main_window.form"]
outputs = ["main_window_form.hpp"]

[[target]]
kind = "executable"
name = "hello_forms"
sources = [{ tree = "src" }, { generated = "main_window" }]
uses = ["gui_forms.application"]

[[install]]
to = "share/licenses/hello_forms"
files = ["LICENSE"]
```

Canonical JSON:

```
{"dependencies":{"gui_forms":{"branch":"main","features":{},"git":"https://git.example/gui_forms","package":"gui_forms"}},"features":{},"format":1,"install":[{"files":[{"path":"LICENSE"}],"to":"share/licenses/hello_forms"}],"package":{"exceptions":true,"kind":"package","name":"hello_forms","rules":"ordinary"},"profile":[{"debug":"none","dependencies":{"gui_forms":{"reference_arithmetic":false}},"features":{},"instrument":"none","name":"shipping","opt":"o2"}],"target":[
{"args":[],"inputs":[{"path":"forms/main_window.form"}],"kind":"generate","name":"main_window","outputs":[{"name":"main_window_form.hpp","role":"header"}],"tool":"gui_forms.form_compiler"},
{"defines":[],"install":true,"kind":"executable","link":[],"link_words":[],"name":"hello_forms","sources":[{"tree":"src"},{"generated":"main_window"}],"uses":[{"ref":"gui_forms.application"}]}]}
```

What happens:
- `form_compiler` is built for the host from the locked GUI.Forms revision, in the same store. That replaces the census's "host tree of the same commit".
- The step runs `form_compiler --in forms/main_window.form --out main_window_form.hpp`. Its owner is the executable, so the header is private to it and is included as `hello_forms/main_window_form.hpp`.
- The application sees the headers and public defines of `application`'s closure and links its archives.
- `mir-lock.json` pins `gui_forms` from `main`. stx's revision is taken from GUI.Forms's own lock at that commit. This replaces `stx.lock`, `stxlib.lock` and the four app pin formats of the baseline.
- Prebuilt answers for that GUI.Forms revision arrive as layer files, so nothing of GUI.Forms recompiles.
- Under `shipping`, GUI.Forms is built with reference arithmetic off. The lock is the same under every profile.

### 7.3 A library with a generator step and per-platform sources

```toml
format = 1

# Glyph tables: a host tool builds them from a text file; one source per system family.

[package]
name = "glyphs"

[features]
simd_kernels = true

[[target]]
kind = "tool"
name = "table_gen"            # sources by convention: tools/table_gen/

[[target]]
kind = "generate"
name = "tables"
tool = "table_gen"
args = ["--width", "16"]
inputs = ["data/glyphs.txt"]
outputs = ["glyph_table.cpp", "glyph_table.hpp"]

[[target]]
kind = "library"
name = "glyphs"
export = true
sources = [
  { tree = "src" },
  { generated = "tables" },
  { path = "platform/glyphs_windows.cpp", when = { os = "windows" } },
  { path = "platform/glyphs_posix.cpp", when = { os = ["macos", "linux"] } },
  { path = "platform/glyphs_avx2.cpp", when = { arch = "x86_64", features = { simd_kernels = true } } },
]
public_defines = ["GLYPHS_STATIC=1"]

[[target]]
kind = "test"
name = "glyphs_test"          # sources by convention: tests/glyphs_test/
uses = ["glyphs"]
data = ["tests/glyphs_test/expected.txt"]
runs = [{ labels = ["unit"], timeout = 30 }]
```

Canonical JSON:

```
{"dependencies":{},"features":{"simd_kernels":{"default":true}},"format":1,"install":[],"package":{"exceptions":true,"kind":"package","name":"glyphs","rules":"ordinary"},"profile":[],"target":[
{"defines":[],"export":false,"kind":"tool","link":[],"link_words":[],"name":"table_gen","sources":[{"tree":"tools/table_gen"}],"uses":[]},
{"args":["--width","16"],"inputs":[{"path":"data/glyphs.txt"}],"kind":"generate","name":"tables","outputs":[{"name":"glyph_table.cpp","role":"source"},{"name":"glyph_table.hpp","role":"header"}],"tool":"table_gen"},
{"bundle":false,"defines":[],"export":true,"headers":[{"tree":"include/glyphs"}],"internal_headers":[],"kind":"library","link":[],"link_words":[],"name":"glyphs","public_defines":[{"define":"GLYPHS_STATIC=1"}],"sources":[
{"tree":"src"},
{"generated":"tables"},
{"path":"platform/glyphs_windows.cpp","when":{"os":["windows"]}},
{"path":"platform/glyphs_posix.cpp","when":{"os":["linux","macos"]}},
{"path":"platform/glyphs_avx2.cpp","when":{"arch":["x86_64"],"features":{"simd_kernels":true}}}],"type":"static","uses":[],"whole":false},
{"data":[{"path":"tests/glyphs_test/expected.txt"}],"defines":[],"kind":"test","link":[],"link_words":[],"name":"glyphs_test","runs":[{"args":[],"env":{},"labels":["unit"],"name":"","timeout":30}],"sources":[{"tree":"tests/glyphs_test"}],"uses":[{"ref":"glyphs"}]}]}
```

What happens:
- The step runs `table_gen --width 16 --in data/glyphs.txt --out glyph_table.cpp glyph_table.hpp`.
- `glyph_table.cpp` compiles at the second position of `sources`, after the files of `src/` and before the platform files.
- `glyph_table.hpp` is a public header with include name `glyphs/glyph_table.hpp`, checked against the headers of `include/glyphs/` for collisions.
- `["macos", "linux"]` is written in vocabulary order in the JSON.
- The AVX2 file is compiled only for x86_64 targets with `simd_kernels` on. Its compile observes the `arch` slot and the feature slot; the other sources observe neither.
- `expected.txt` under `tests/glyphs_test/` is delivered as data and not compiled, because its extension is not a source extension.

### 7.4 A MIR program on STXlib

**Illustrative only.** The example assumes that STXlib's manifest declares and exports a library `algorithms`; the program is named `core` only so that its header paths are concrete, and its module and file names are placeholders: this is not MIR.Core's manifest.

```toml
format = 1

[package]
name = "core"
kind = "mir-program"

[[target]]
kind = "library"
name = "number"
headers = ["include/mir/core/number.hpp"]
sources = ["src/number.cpp"]
uses = ["stxlib.algorithms"]

[[target]]
kind = "test"
name = "number_test"
sources = ["tests/number_test.cpp"]
uses = ["number"]
```

Canonical JSON:

```
{"format":1,"package":{"kind":"mir-program","name":"core"},"target":[
{"headers":[{"path":"include/mir/core/number.hpp"}],"kind":"library","link":[],"link_words":[],"name":"number","sources":[{"path":"src/number.cpp"}],"uses":[{"ref":"stxlib.algorithms"}]},
{"data":[],"kind":"test","name":"number_test","sources":[{"path":"tests/number_test.cpp"}],"uses":[{"ref":"number"}]}]}
```

What happens:
- The reader admits the qualifier `stxlib` in `uses` and writes the entry `{"ref":"stxlib.algorithms"}`, as it writes every qualified reference. The model holds a `parent` record of `number` naming it (3.12).
- The builder resolves `stxlib.algorithms` from STXlib's own manifest, at the revision pinned in `mir-lock.json` at the root of stx_build, never from anything in this manifest. Had STXlib's manifest declared no library `algorithms`, layer 3 would report `unknown-dependency`; had it declared one without exporting it, `not-exported`.
- The closures of `number` and `number_test` hold `algorithms` and its closure, so their public headers, `system_headers` (STXlib's `math.h` at `first`, if a library of that closure declares it), `public_defines` and link entries reach both targets' compiles and the test's image with no other word.
- STXlib's `internal_headers`, `rules` and `exceptions` do not reach them: the program's sources compile with the kind's dialect words (3.1).
- In the test's image, `algorithms` and its closure stand before every module of every MIR program in the global sequence, and so last on the link line (3.8).
- The output tree and the epochs of `number` record STXlib's revision, as they record a parent program's commit (2.6).

## 8. How the owner's repositories fit (census, closing constructs)

| Census construct | Expression |
|---|---|
| 1, toolchain as code; 2, configure-time probes | Absent. Targets are declared, and toolchains, sysroots and the `tools` root are named roots of the request. A probe still needed becomes a tool emitting a header |
| 3, usage requirements and generator expressions | The `uses` closure, `public_defines`, `link`, `link_words` and `when`. Package-private headers included by `src/`-relative paths become `internal_headers`; headers that must be found as a system directory ahead of libc++'s, or where a C library's headers stand, become `system_headers` with its `place`. Neither names an include directory or a search order (section 5). BUILD versus INSTALL interface becomes the include view versus the installed layout and the export record. Profiles and features replace CONFIG |
| 4, policy checks over flags | Unrepresentable: there are no raw compile words. The build rules STXlib's build sets at the pinned revision become `rules = "house"`, and a package built without exceptions `exceptions = false`: slots whose words are engine policy, in the policy table (3.1, 4a). Strict arithmetic is MIR's rule for every compile, and the frame pointer follows `instrument` and the target |
| 5, host tools, and cross builds importing them | `tool` targets and `generate` steps. Every tool is built for the build machine from the same description and store, so HostTools.cmake disappears |
| 6, custom commands, `cmake -P` | `generate` steps with declared inputs and outputs; `cmake -P` scripts become C++ tools or `external` steps; chains use `{ generated, output }` inputs; `.inc` outputs take role `private` |
| Per-document form, control and schema generation | One step per document, listed by a tool from a `{ tree = "forms" }` input, as a fragment filling `{ fragment = "forms_scan" }` in the owning library's `sources` |
| 7, nested stx build, FetchContent, ExternalProject | `[dependencies]` pinned in `mir-lock.json`. The Clang-plugin ExternalProjects become native MIR capabilities |
| 8, whole-archive, merged archives, one shared library with export lists, implibs, link-by-name | `whole`, `bundle`, `type = "shared"` with one `exports` list (generated by a step if needed), `{ system = "X11" }`. Import libraries and archive formats are MIR.Link's |
| 9, variants (deployment, sanitize, tsan, profile, high-integrity) | `[[profile]]` over `instrument` and project features such as `reference_arithmetic` and `high_integrity`. Each action reads only the slots it uses, which addresses baseline failures 2 and 4 |
| 10, C++20 modules; PCH | `.cppm` sources (scanning is the engine's); PCH absent |
| 11, export and import of built trees; test cache | `export`, the installed layout, the export record, layer files |
| 12, executor queries | MIR.Build query and explain tools over the JSON and the store |
| 13, GT's 752 programs, 833 tests, labels, timeouts, runners, xvfb | `test_set` with `runner` groups; `runs` for labels, timeouts and several argument sets; the request maps labels to wrappers |
| 14, Meson, NASM (Plan Paint codecs) | An `external` tool in a step, with `archive` and `header` outputs owned by a library |
| Transitional Python build scripts | `external` tools from the pinned `tools` root, with their scripts as declared inputs |
| GUI.Forms's Windows link system | `.def` link entries and `link_words`, as Core uses them |
| Inexpressible | the Objective-C++ macOS host, Windows `.rc` and `.manifest` resources, bundles and signing, FreeBSD, Haiku, web and musl targets, per-source warning exceptions for vendored code until their slots are registered, and sources compiled with exceptions, or twice with different definitions, inside one package. STXlib meets the last two outside the format: its two sources that need exceptions are not in the configuration MIR builds, and its kernels compiled twice become two sources in STXlib that each select a variant and include the shared text (STXlib's request R20) |

## 9. Conversion from `mir.manifest` line syntax to `mir.toml`

Section 9 converts what the line syntax can say. The line syntax has no literals for a `generate` step (step 8 below), so a step needing literals, an `@epochs` step among them, is written in the TOML form and is not a conversion.

The converter reads a manifest that is valid under MANIFEST.md's line syntax and writes LF-terminated output:

1. Write `format = 1` and one blank line.
2. Write `program <p>` as `[package]`, `name = "<p>"`, `kind = "mir-program"`.
3. If comment lines precede the first block, write one blank line and then those lines, byte for byte.
4. Drop blank lines of the input.
5. For each block opener (`module`, `test`, `tool`), in order: write one blank line, `[[target]]`, `kind = "library"` (for `module`), `"test"` or `"tool"`, then `name = "<n>"`. Then write the block's own comment lines, in their original order.
6. Group the block's records into keys, keeping record order within each key:
   - `header` → `headers`;
   - `source` and `generate` → `sources`;
   - `link` → `link`;
   - `link-word` → `link_words`;
   - `parent` and `uses` → `uses`;
   - `data` → `data`.

   Write the keys in exactly that order, and omit empty keys.
7. Write entries:
   - A record without a condition becomes `"<arg>"`.
   - A conditioned `source` or `link` becomes `{ path = "<arg>", when = { os = "<os>" } }`, `{ path = "<arg>", when = { arch = "<arch>" } }` or `{ path = "<arg>", when = { os = "<os>", arch = "<arch>" } }`, with `os` before `arch` whatever the input's order.
   - A `link-word` writes `word` in place of `path`.
   - In a word, `"` becomes `\"` and `\` becomes `\\`.
8. The k-th `generate <tool> <inputs> -> <outputs>` record of module `<m>` (k from 1) becomes:
   - a target written immediately before the module's `[[target]]`: one blank line, `[[target]]`, `kind = "generate"`, `name = "<m>_gen<k>"`, `tool = "<tool>"`, `inputs = [...]` (omitted when empty), `outputs = [...]`; and
   - the entry `{ generated = "<m>_gen<k>" }` at the record's position among the module's `source` records.

   The tool precedes the module in the input, so it also precedes the step. A step name equal to an existing block name stops conversion for hand repair. The names are part of this rule, so the manifest identity of a converted file is fixed. They do not enter epochs (3.12).
9. List layout:
   - A list whose entries are all plain strings, and whose line `key = [<entries joined by ", ">]` is at most 100 bytes, is written on one line.
   - Otherwise each entry goes on its own line, indented two spaces and followed by `,`, between `key = [` and `]`.
   - Inline tables are written `{ k = v, k = v }`, one space inside each brace.
10. Stop for hand repair on a path that breaks 3.1's path rule, which MANIFEST.md's line syntax admitted: one holding `"`, `\`, `#`, `<`, `>`, `:`, `|`, `?` or `*`, beginning with `-`, having a segment ending in `.`, or having a Windows device-name stem.
11. Verify: read the output with the new reader, and compare its model (3.12) with the line syntax's model, record for record. They must be equal, and so must every epoch when the input's records were already in grouped order. Any other difference is a converter fault. Where an input interleaved record kinds differently, the converter reports that the block's epoch moves.

**Error names carried over:**

| MANIFEST.md | This specification |
|---|---|
| `unknown-block` | `unknown-reference` |
| `not-a-module` | `wrong-kind` |
| `not-a-tool` | `wrong-kind` |
| `self-parent` | `self-reference` |
| `qualified-own-program` | `qualified-own-package` |
| `empty-block` | `empty-target` |
| `limit` | `count-limit`, or the syntax bounds |

The line-syntax grammar errors (`bad-space`, `unknown-keyword`, `missing-program`, `misplaced-record`, `bad-arguments`) are replaced by section 1.5. File-system, program, graph and build errors keep their names in layer 3.

## 10. The one reader and conformance

### 10.1 One reader, and where each part lives

There is one reader of manifests, one parser of canonical JSON and one canonical writer. Seedbuild, MIR.Build, MIR.Base's reading question, the converter's verification (section 9, step 11), the consumers of fragments and export records, and the query tools all call the same code. Seedbuild is itself written on STXlib (FOUNDATION.md, "The bootstrap"), so the reader it uses is the one MIR.Build uses, and it reads every kind: the thirty `mir-program` manifests, and STXlib's own package manifest, from which it writes stage 0's pinned list of seed-compiler commands and resolves the programs' `stxlib.<library>` references (3.12). The same reader reads the policy table, `mir/boot/policy.toml`, under section 4a's schema.

Where each part lives follows FOUNDATION.md's rule 2: a general facility is STXlib's, and where STXlib falls short the shortfall is a request of STXlib; MIR keeps only what belongs to no program but the one that owns manifests.

| Part | Lives in | Uses from STXlib |
|---|---|---|
| Reading the file's bytes | the caller | `read_file` (`files.hpp`) with a limit of 1,048,576 bytes. Its refusal of a larger file (`limit_exceeded`, `too_long`, before anything is allocated) is reported as `too-large` at 0:0, the line the reader gives for bytes over its own input limit, so the class does not depend on who met the bound |
| Syntax layer: bytes to the plain tree (1.2–1.6) | **STXlib**: the surface reader, a new facility beside `json.hpp` (request S1) | its own sources in `src/algorithms/json/`, `validate_utf8` (`text.hpp`), STXlib's allocator |
| The plain tree | STXlib `JsonDocument` | positions (request J2, J3) |
| Schema layer, P0 and P1 (3.14) | MIR.Boot's `manifest` module | the member-set check (request M1), `FrozenTextMap`, `HashTextIndex`, `InlineVector`, `ascii.hpp` |
| Normalization N1 to N4 (2.5) | MIR.Boot's `manifest` module | `JsonWriter` in canonical mode (request W1), `FrozenTextMap`, `OrderedTextIndex`; N3 walks the vocabulary in its order and writes each value the set holds, found through a `HashTextIndex` of the set's values, so no sort is written |
| Identities (2.6) | MIR.Boot's `manifest` module | BLAKE3 (`hash.hpp`), already requested by FOUNDATION.md; the 64 hex digits through `format_unsigned` (`numeric_text.hpp`, lower-case hexadecimal, two digits a byte) |
| Canonical-JSON parser (2.7) | MIR.Boot's `manifest` module | `JsonDocument::read`, positions (J2), `InlineVector`, `JsonWriter::copy` in canonical mode (W1); each consumer's schema through the member-set check (M1) |
| Layer 3 (3.15) | the engine: seedbuild and MIR.Build | STXlib's `Path` (made from each manifest path, which 3.1 already holds to a stricter rule), files and listings, `write_file` for the lock, child processes for generate steps and Git (FOUNDATION.md's R8), hashing and containers |

The schema and normalization are MIR's because nothing like them belongs in STXlib: they are format 1 of MIR's build description, and STXlib is "the interfacing library between GUI.Forms and everything outside it … It is not a standard library" (STXlib's `AGENTS.md`, as `studies/mir-on-stxlib.md` section 3 quotes it). The surface reader is STXlib's because it is not about builds: it reads a text people write into the JSON document every STXlib consumer already reads, under bounds, with named refusals, as STXlib's JSON and XML readers do.

MIR.Boot's `manifest` module is in the part of MIR that stage 0 builds, so the part of STXlib that stage 0 builds must hold `src/algorithms/json/` with the surface reader (section 13).

### 10.2 Requests of STXlib

Each is a behaviour, stated as STXlib states its own: function objects, failures as data, no standard type in a public header, every block from STXlib's allocator or from the caller, nothing recursing. Each is one branch of STXlib, handed in to STXlib's integrator through GUI.Forms' Coordinator's queue, with STXlib's kind of tests (FOUNDATION.md, rule 2). Names are proposals; STXlib's integrator settles them.

**S1. The surface reader** (`include/stxlib/json_toml.hpp`, beside `json.hpp`; sources in `src/algorithms/json/`, compiled into `stxlib::algorithms`). It reads a strict subset of TOML 1.0 into a `JsonDocument`:
- The input is the grammar of 1.3 with the rules after it, the constructs of 1.2 and the bounds of 1.4's first table, and the tree is that of 1.6. Every input it accepts is a TOML 1.0 document with the same data.
- It is one flat state machine with an explicit stack of at most `depth` frames, as `JsonTapeReader` is; nothing recurses. Its depth counts containers as 1.3's rule 3 does: the root table is 1, each array, table or inline table one deeper, and a scalar adds none, so a container at depth 9 is `depth_exceeded`. This differs from `JsonLimits::depth`, which counts every value (2.7). It reads in the same two forms as the JSON reader: over caller blocks (prepare, then read, the blocks sized from the input's size alone), and allocating through STXlib's allocator into a document that owns its blocks.
- Its limits are a `JsonTomlLimits` given by the caller: input bytes, line bytes, key bytes, string bytes, depth, elements of one array, keys of one table, values in the document. Each, exceeded, gives its own error.
- It has no option that widens or narrows its grammar: the limits and the version line are its only options. Floats, signs, dates, other escapes, quoted or dotted keys, literal or multi-line strings and multi-line inline tables are refused whoever calls it. A later format that needs a later grammar is a later request, so no caller of STXlib can grow the grammar MIR's format 1 names.
- A version line is an option: the caller names the key (`format`) and the numbers it accepts (`1`). With it, the first unit that is not blank or a comment must be `<key> = <integer>`, and it is the only key/value pair before the first header. A number not accepted fails `unsupported_version` at the integer, and the reader examines no later byte. MIR always gives this option, with `format` and `1`. STXlib's settings file likewise opens with a versioned first line (`stxlib.settings 1`, `settings.hpp`).
- It reports exactly one failure, a `JsonTomlFailure` of a `JsonTomlError` and a `JsonPosition`: the first in the detection order of 1.5 (the whole file; then each line in turn, its length, then its bytes, then its grammar; then the end of the file), at the detection and reporting points of 1.5's table. On failure the caller gets no document. Each error has a stable lower-case name (`json_toml_error_text`), and `json_toml_failure_record` makes an `ErrorRecord` of a failure as `json_failure_record` does: `limit_exceeded` for a limit, `unsupported` for `unsupported_version`, `invalid_argument` for the rest, the byte offset as the code and the error's name as the message.
- Every value and member name of the document it gives carries its position (J2), placed as 1.6 states.
- It builds the `JsonDocument` itself, as `JsonReader` does (the document's tape is private to STXlib), keeping the tape's invariants that `json_tape.hpp` and `json.hpp` state: one node per value and per member name, a member's name the node just before its value, every subtree contiguous in tree order, children linked in written order. Since several `[[k]]` headers interleaved with others make one array (1.6), the tape is laid out in tree order, not text order; how it gets there is STXlib's, within the input-size bound on its blocks.
- Its tests are STXlib's: the syntax cases of the conformance corpus (10.4) handed in with it, and, if it gains vector kernels, the comparison of scalar and vector forms on every case, as the JSON reader's fuzz targets compare them.

The errors, and the class of this specification each one is:

| `JsonTomlError` | Class (1.5) |
|---|---|
| `input_too_large` | `too-large` |
| `byte_order_mark` | `byte-order-mark` |
| `line_too_long` | `line-too-long` |
| `invalid_utf8` | `bad-utf8` |
| `forbidden_byte` | `bad-byte` |
| `missing_version` | `missing-format` |
| `invalid_version` | `bad-format` |
| `unsupported_version` | `unsupported-format` |
| `root_key` | `root-key` |
| `expected_bracket` | `expected-bracket` |
| `expected_key` | `expected-key` |
| `quoted_key` | `quoted-key` |
| `key_too_long` | `bad-key` |
| `dotted_key` | `dotted-key` |
| `dotted_header` | `dotted-header` |
| `expected_equals` | `expected-equals` |
| `duplicate_name` | `duplicate-key` |
| `duplicate_table` | `duplicate-table` |
| `expected_value` | `expected-value` |
| `unsupported_string` | `unsupported-string` |
| `invalid_escape` | `bad-escape` |
| `unterminated_string` | `unterminated-string` |
| `string_too_long` | `string-too-long` |
| `invalid_number` | `bad-number` |
| `nested_array` | `nested-array` |
| `expected_separator` | `expected-separator` |
| `line_end_in_inline_table` | `newline-in-inline-table` |
| `trailing_comma` | `trailing-comma` |
| `content_after_value` | `trailing-content` |
| `depth_exceeded` | `depth-limit` |
| `element_limit_exceeded`, `member_limit_exceeded`, `value_limit_exceeded` | `count-limit` |
| `unexpected_end` | `unexpected-end` |
| `invalid_limits`, `out_of_memory`, `block_too_small`, `misuse`, `internal` | none: no input's fault (1.5, "Record form") |

**J2. Positions of values** (`json.hpp`). A `JsonDocument` answers, for any value, the `JsonPosition` of its first byte in the text it was read from, and for a member value also the position of its name; the JSON reader records them when the caller's options ask, and the surface reader always.

**J3. The byte column** (`json_tape.hpp`). `JsonPosition` carries, beside its column in Unicode scalar values, the column counted in bytes from the start of its line, from 1, with the CR of a CR LF not a column of its line.

**M1. The member-set check** (`json.hpp`; FOUNDATION.md's R16). Given an object of a document and a set of names, each marked required or not, it answers for each member in document order the index of its name in the set or that it is unknown, and the required names that are absent, in the set's order; a convenience form refuses the first unknown member, then the first absent required name, as an `ErrorRecord` of `invalid_argument` whose code is the member's byte offset.

**W1. Canonical writing** (`json.hpp`). A `JsonWriter` in canonical mode writes RFC 8785's form: no whitespace; strings escaping only `"` and `\` (and the control characters, as RFC 8785 does), with U+007F, U+2028, U+2029 and `/` written raw; integers in shortest decimal; and a key not bytewise greater than the previous key of its object refused as `invalid_argument`. `copy` honours the mode.

**Already in STXlib, and not requested.** Read from the headers:
- No recursion, and a depth limit: the reader is one flat state machine ("Nothing recurses", `json_tape.hpp`), and `JsonLimits::depth` bounds nesting, set to 9 by 2.7 because it counts scalars too. These are the owner's offered option "not allow recursion", which exists. The surface reader's depth (S1) counts containers only, as 1.3 does.
- Refusal of a repeated name: `JsonDuplicates::refuse`, the default.
- Limits on input bytes, values, members, string bytes and number bytes, each with its own error.
- Refusal of a byte order mark, ill-formed UTF-8, lone surrogates, raw control bytes and content after the value; `refuse_nul` for an escaped U+0000.
- Exact integers: `unsigned_integer` reads a number written without fraction or exponent exactly when it fits. The bound 2^53 − 1 is MIR's check over it (2.7), not a request.
- The writer's byte limit, which is `canonical-too-large` (2.5).

**Requested elsewhere and used here.** BLAKE3 (`hash.hpp`), requested by FOUNDATION.md, gives every identity of 2.6. The byte-classification kernels (FOUNDATION.md's R12) serve S1's per-line length and byte checks if STXlib chooses to scan lines with them; that is STXlib's choice, not a requirement of this specification.

### 10.3 What MIR keeps

MIR.Boot's `manifest` module holds the schema of section 3 as constant key tables, P0 and P1 in the order of 3.14, normalization N1 to N4, the identities, the canonical-form check of 2.7, the manifest failure and its rendering, and the model of 3.12. It is written on STXlib under FOUNDATION.md's rules: every allocation through STXlib's allocator, every container, map and index STXlib's, failures as data, and no recursion over data. The rest of seedbuild (validation, views, commands, keys, epochs) works from the model of 3.12. `seedbuild describe <program>` and `mir describe` print the canonical bytes.

### 10.4 Conformance

There is one corpus, `mir/boot/manifest-conformance/`. It holds:
- **valid manifests**, each with its expected canonical bytes and its manifest identity (2.6) in 64 lower-case hex digits;
- **invalid manifests**, each with its expected error line (1.5) and the `ErrorKind` of its record;
- **canonical documents**: valid locks, fragments and export records, and invalid ones with their `not-canonical` position, covering each step of 2.7, and with their `lock-invalid`, `fragment-invalid` or `export-invalid` line for an unknown or missing member or a wrong type;
- **conversion cases**: a line-syntax manifest and the `mir.toml` section 9 writes from it, of which `converted/core.toml` is the first; 7.1 shows an earlier revision of that case.

It covers every reachable error class (`string-too-long` and, for a manifest, `canonical-too-large` are unreachable under format 1's limits, and a fragment case reaches the second), every detection point of 1.5, every row of the order in 3.14 and every step of 2.7.
- The one reader must reproduce every case byte for byte: canonical bytes, identity, error line and kind. It does so on every system the builder runs on (Linux, macOS and Windows, x86-64 and AArch64), and the results are compared by bytes.
- The syntax cases are also STXlib's tests of the surface reader (S1), so a change of STXlib that moved one would fail in STXlib's own tests first.
- The TOML oracle of 1.6 runs over the valid set on the NUC.
- The examples of section 7 enter the corpus as the reader prints them, and their identities are computed then.

## 11. Decisions

1. One `[[target]]` array for every kind: it keeps MANIFEST.md 2.8's declaration order across kinds and Kahn's tie-break, which per-kind arrays lose.
2. Generate steps are targets placed by `{ generated = step }` in `sources`: outputs compile at the record's position, as MANIFEST.md 2.3 requires, and a step with hundreds of inputs stays readable on many lines.
3. Generator argument vector `<tool> <literals...> --in <inputs...> --out <outputs...>`: this is MANIFEST.md version 2's frozen protocol.
4. A literal may not be exactly `--in` or `--out`: this refuses only manifests that no tool could parse.
5. `@epochs` is a reserved `tool` value in `mir-program`, validated as MANIFEST.md 3.1 states: the builder's own step needs a spelling.
6. `.s` and `.S` are both admitted: MANIFEST.md version 2 admits `.s` as MIR's unpreprocessed assembly.
7. `.rc`, bundle descriptions and signing are left out: MIR compiles C, C++ and assembly only, and no program owns resources or signing.
8. A required first line `format = 1`, with an unknown number refused as `unsupported-format` before any later byte is read: a reader can tell the format from the text, and a later format may change the grammar.
9. One lenient grammar (tabs, CRLF, comments in arrays) for both populations: ordinary editors and formatters work, and a second, stricter grammar would mean a second reader.
10. Defaults are filled into the canonical JSON, and the defaults table belongs to the format number: no consumer re-derives convention, and an identity moves only on a deliberate format change.
11. `when` has no default, and absent means always: it avoids padding every entry.
12. Keys a kind forbids are absent from the canonical JSON: a MIR program's document carries only MANIFEST.md's model.
13. Fragments are written in plain form and normalized by the consumer: producers need a sorted JSON writer, not the defaults table.
14. Fragments act only through splice points and new targets: every effect is visible at a named place in the manifest.
15. The program table and the admitted parents stay compiled into seedbuild and MIR.Build, with `--table` for seedbuild tests only: manifests cannot widen the lower triangle. *Changed.* The table gains STXlib as row 0 (decision 75), carrying STXlib's repository URL and a branch (decision 94).
16. Epochs stay MANIFEST.md 3.7's definition over the model, and this specification fixes the record order derived from the JSON: the frozen definition stands, and MIR.Build can reproduce it (interfaces-8).
17. Step names enter manifest identity but not epochs, and the converter's names `<m>_gen<k>` are part of the conversion rule: the model has no step names.
18. *Removed.* The draft's seed reader implemented only the `mir-program` schema and refused other kinds with `unsupported-kind`, to keep stage 0 within about 900 lines. There is one reader, which reads every kind, and seedbuild must read STXlib's package manifest.
19. The reader reports the first error only, and layer 3 reports all of its errors: a malformed manifest fails with one named error at one position and nothing is half-read, and error recovery would make the second and later errors a property of the implementation.
20. Syntax errors use a detection-point table and a per-line order (length, then bytes, then grammar): the error becomes a property of the specification, not of the reader.
21. Only the escapes `\"` and `\\`: canonical string bytes equal source bytes, and link words may still hold `"` and `\`, as MANIFEST.md allows.
22. Integers run from 0 to 2^53−1: nothing needs a sign, and every JSON reader holds the range exactly.
23. A condition is a conjunction of set memberships, with features in their own `features` sub-table: it cannot compute, and feature names never mix with slot names.
24. In `mir-program`, conditions take single values only: MANIFEST.md's model has no disjunction, so there is one spelling.
25. Packages may write condition sets in any order, and the reader puts them in vocabulary order: people need not know the vocabulary order.
26. `opt` and `debug` are not condition slots: a target's contents never depend on them.
27. Boolean features take booleans, and enumerated features take strings: values have their natural types.
28. Profiles are `[[profile]]` tables, not nested inline tables: multi-line and readable, with no dotted headers.
29. Dependencies are a `[dependencies]` map of inline tables, with no path dependencies and a request `--override`: this is Cargo's familiar form within the owner's rule of Git pinned by revision.
30. The lock is canonical JSON on one line, read by the one strict parser, self-sealed, with a `declared` digest and per-package manifest identities: one parser, and integrity and staleness are both checkable.
31. Transitive revisions come from each dependency's own lock, the root overrides, and `revision-conflict` names both repositories that declare it: applications inherit the stx that GUI.Forms was cached with.
32. Repository identity is a normalized URL: one repository is not split by trivial spelling differences.
33. The lock pins revisions only, not the compiler and not layers: answers are keyed by compiler identity and validate themselves.
34. External tools come from a pinned `tools` root identified by content, with scripts as declared inputs: GUI.Forms's Python, Meson and NASM steps can move, and their keys are complete.
35. `test_set` and `runner` cover GT's programs, and labels are mapped to wrappers by the request, with no wrapper key: the smallest form that meets census construct 13.
36. `mir-program` tests are `sources`, `uses` and `data` only: MANIFEST.md 2.4's model, with `--env`, `--filter` and `--regenerate` as request options.
37. Builder-set environment names are reserved (`PATH`, `MIR_`, `QEMU_`, `ASAN_`, `UBSAN_`, `TSAN_`, `LSAN_`): a manifest cannot override the test contract.
38. Every use is transitive, and there are no private uses: this matches MIR parents, and a private relation can come in a later format.
39. No raw compile words, and the route for a needed word is a registered slot in a new format: action identity reads slots. *Changed.* The slots `rules` and `exceptions` (decision 61) were added to format 1 itself by the Coordinator's ruling, because no manifest existed in the format; the route stands for every later need.
40. No `include_root`, `version` or `license` keys: no stated need, so they stay out.
41. The kind sets the dialect: `mir-program` uses MANIFEST.md's words, and packages are ordinary C++20 with libc++. This is engine policy, not a key. *Changed.* Whether a package compiles with exceptions, and under ordinary or house rules, is now selected by its `[package]` slots (decision 61); the language and standard stay the kind's.
42. An absent conventional directory counts as empty: `headers = []` need not be written.
43. The path rule excludes bytes and names illegal on Windows: every valid manifest works on every system.
44. Exactly one of `package` and `workspace` per manifest: one meaning per file.
45. A step has at most one owner, and free steps feed data, exports, installs and later steps: header and source ownership is never ambiguous.
46. *Changed.* The draft bounded the seed's output by 4n + 128(T + 1) bytes so that its emitter could write into a fixed buffer. There is no fixed buffer: the canonical writer's string grows through STXlib's allocator, and `canonical-too-large` at 16 MiB applies to every kind. The bound stays as a property of `mir-program` manifests (2.5): none of them can reach `canonical-too-large`.
47. The TOML oracle checks the plain tree before normalization, on the NUC: a free and independent check of the syntax layer.
48. The lock is named `mir-lock.json`: `mir.lock` is already a compiler lock.
49. One reader, used by seedbuild, MIR.Build and every tool: seedbuild is written on STXlib, so nothing requires a smaller second reader, and one implementation cannot disagree with itself.
50. The syntax layer is STXlib's surface reader, requested of STXlib, and the plain tree is a `JsonDocument`: reading a text people write into a JSON document is a general facility (FOUNDATION.md, rule 2), and the schema layer then queries the same document type every STXlib consumer reads.
51. The schema and normalization are MIR's, in MIR.Boot's `manifest` module: they are format 1 of MIR's build description, which belongs in no library.
52. The canonical-JSON parser is STXlib's JSON reader followed by MIR's value-model check and a comparison with the canonical rewrite: it uses STXlib's reader and writer as they are, plus positions and the canonical mode, and asks STXlib for no canonical-input mode.
53. Every table's members are checked against the schema's full name set through STXlib's member-set check, which classifies without reporting, so the order of 3.14 stands unchanged: the strictness the owner asked for, with one canonical form, every key checked, and an unknown key or a wrong type refused.
54. A failure is a read result holding the document or the failure, never both, and converts to one STXlib `ErrorRecord` whose code is the byte offset and whose message is the class: STXlib's form, as `JsonReadResult` and `json_failure_record` give it.
55. Columns count bytes, and STXlib's `JsonPosition` carries the byte column beside its scalar-value column (request J3): the manifest's positions stay byte-exact, as the byte-order-mark rule of 1.2 intends.
56. No canonical bytes in any example are authoritative until the reader has produced them, and 7.1 shows the conversion only: MIR.Core's contents change with the foundation.
57. Every canonical document a consumer reads, the lock, a fragment or an export record, passes the strict parser and then its own schema through the member-set check before any of it is used (`lock-invalid`, `fragment-invalid`, `export-invalid`): the strictness asked of manifests holds for every document MIR reads, and a seal or digest proves only that bytes are unchanged, not that they mean anything.
58. The canonical-JSON parser reads at `JsonLimits::depth` 9 and refuses a container at depth 9 itself: STXlib's depth counts scalars and format 1's counts containers, so neither 8 nor 9 alone is exact.
59. A library key `system_headers`, file entries under one directory staged as one system directory at a `place` of `first` (the default) or `c_library`, seen by every compile whose closure holds the library, in every package: the Coordinator's ruling of 2026-12-24, for STXlib's own `math.h`, which works by `#include_next <math.h>` and so must be a real system directory searched before libc++'s and the C library's, and later for STXlib's own C runtime and Windows API headers at the second place.
60. A library key `internal_headers`, file entries under `src/` named by their path below it, seen by every target of the same package whose closure holds the library and by no other package: the Coordinator's ruling of 2026-12-24, for STXlib's sources, which include private headers and `.inc` tables by `src/`-relative paths from several libraries of the one package.
61. Two closed-vocabulary keys on `[package]`, `rules` (`ordinary` by default, or `house`) and `exceptions` (`true` by default, or `false`), selecting slots the package's sources compile under, with the house rules applied as engine policy: the Coordinator's ruling of 2026-12-24. They are slots, not words, and section 5's exclusion of raw compile words, per-source options and undeclared include directories stands without exception.
62. No schema change for generated headers: the Coordinator's ruling of 2026-12-24. Generated headers keep 3.10's roles, ownership and include names, and the new header keys admit path and tree entries only.
63. The four keys are amendments of format 1, not format 2: the Coordinator's ruling of 2026-12-24, since no manifest exists in the format and so no identity can move (2.5).
64. All four keys are forbidden in `mir-program`: 3.12 admits only MANIFEST.md's model, which has no place for them, and MIR's own programs, written on STXlib, inherit by module (3.12). *Changed.* The Coordinator has since confirmed this as a ruling, and a program's closure holds STXlib through `uses` of `stxlib.<library>` (decision 75).
65. A `system_headers` entry outside its directory and an `internal_headers` entry outside `src/` are `header-outside-interface`, and an internal header colliding with a public one is `include-name-collision`, with two libraries' internal headers of one name being `duplicate-path` or `path-case-collision`: each violation is the existing class whose meaning already covers it, so no class is added.
66. `system_headers` is `{ directory, files, place }`, `files` non-empty, its entries taking `headers`' extensions and no extensionless name, each under its directory as 3.9 defines: the Coordinator's ruling of 2026-12-24 (item 11), confirming what was provisional, since without a stated directory "the path below" is ambiguous.
67. The one-line limit of 1.2 holds for `system_headers`, and a long list is one `tree` entry for the directory: the Coordinator's ruling (section 13, former item 12), since one tree suffices and one grammar of inline tables stays.
68. Collisions of include names are refused as `include-name-collision`, never settled by an order of the include view, anywhere in the format: the Coordinator's rulings (section 13, former items 13 to 15), so that no order of directories carries meaning.
69. Two system headers at one `place` with one include name, within one closure, are refused, in layer 3 and in the reader where both are in one manifest (read in 3.8 as both libraries in one closure on every request, so that the reader refuses nothing the ruling admits), while one name at the two places is admitted: the Coordinator's ruling (section 13, former item 13), since `first` over `c_library` is the overriding chain that `#include_next` walks.
70. Several system directories at one place stand in bytewise order of `<package>.<library>`: the Coordinator's ruling (section 13, former item 13), since names at one place never collide, so the order only makes command lines deterministic.
71. A system header colliding with a public, internal or generated header visible in the same compile, and an internal header colliding with a public header of any package in the closure of a target that sees it (layer 3), are refused, and a generated header is compared with internal headers as with public ones: the Coordinator's rulings (section 13, former items 13 to 15), each being a collision.
72. A file a `sources` tree and an `internal_headers` entry both reach is an internal header, not also a private include, and not an error: the Coordinator's ruling (section 13, former item 16), since it is the ordinary shape of private headers beside sources under `src/`, and an internal header is visible to its own target anyway.
73. Installed system headers go in a directory of their own per library and place, apart from the public include root: the Coordinator's ruling (section 13, former item 17), so that no public include path exposes them as ordinary headers.
74. A library holding any of `headers`, `system_headers` or `internal_headers` is not an `empty-target`, and a fragment may not add or alter `system_headers` or `internal_headers` (`fragment-invalid`): the Coordinator's rulings (section 13, former items 18 and 19), the second because the overriding layer and the private include root exist only where a person wrote them in a manifest.
75. In `mir-program` the qualifier `stxlib` is admitted in `uses`, resolved from STXlib's own manifest, with STXlib as row 0 of the compiled program table, its public headers, `system_headers`, `public_defines` and link entries reaching the program and its `internal_headers`, `rules` and `exceptions` not, and an undeclared library being `unknown-dependency` in layer 3: FOUNDATION.md's ruling 29, as the Coordinator stated it (section 13, former item 20), since MIR is built on STXlib and the lower triangle stays unchanged. *Changed.* The library must also be exported, else `not-exported` (decision 89).
76. STXlib's revision is pinned in `mir-lock.json` at the root of stx_build as the one repository entry `stxlib`, from which the seed builder and the yard's mirror take it, refusing a tree at any other, and which the output tree and the epochs record: the Coordinator's ruling (section 13, former item 20), so that one pinned revision governs every program. *Changed.* The entry is "named `stxlib`" in that its `url` equals row 0's, and a tree at another revision or digest is `lock-mismatch` (decisions 85 and 87).
77. The words `rules = "house"` and `exceptions = false` select live in one people-edited table of MIR.Driver in the TOML subset, transcribed from what the owner's repositories build with today, and an export record carries neither key: the Coordinator's ruling (section 13, former item 21), since they are engine policy and no consumer's compile takes them. *Changed.* The table is one file in MIR.Boot's tree, which the seed builder and later MIR.Driver read (decision 93), the file `mir/boot/policy.toml` (decision 98), and the words of `house` are exactly what STXlib's build sets at the pinned revision (decision 80).
78. A library's generated `header` outputs count as public headers in the collisions of 3.8, and any two files visible in one compile under one include name are `include-name-collision`, public headers of two packages included: the Coordinator's ruling that collisions are refused, never ordered, anywhere in the format (section 13, former item 14), applied to the cases the itemized rulings do not name.
79. Row 0 of the program table is not a program: `stxlib` qualifies only a `uses` entry of a `mir-program`, and as a step's tool qualifier or a program's name it is `unknown-program`; a `stxlib.<name>` naming a target of STXlib's manifest that is not a library is `unknown-dependency`: the ruling admits the qualifier in `uses` only, naming a library, so nothing else may reach through it.
80. `rules = "house"` is exactly what STXlib's build sets at the pinned revision, transcribed into the policy table: its warning set as warnings, with thread-safety and dangling as errors, mathematical functions not setting the error number, the strong stack protector, hidden visibility for symbols and inline functions, and position-independent code: the Coordinator's correction of wording, since "the house warning set as errors" was not what STXlib's build sets.
81. Strict arithmetic (no contraction, no fast-math) is MIR's rule for every compile under any `rules`, and the frame pointer follows the `instrument` slot and the target as rows of the same policy table, neither being a word of `house`: the Coordinator's correction of wording, since neither depends on which build rules a package selects.
82. One file under a union of conditions across slots is said with a feature of the package, not with two entries: the Coordinator's correction of wording, since two entries for one path are `duplicate-path`.
83. `system_headers` takes no `when` by ruling, not only by the grammar; a C library's headers for one system are a library of their own, conditioned as a target, with `place = "c_library"`, and the overriding layer is another library: the Coordinator's correction of wording, so that a condition on system headers is always a target's condition.
84. The reader compares only headers of the same kind within one manifest, a system header against a public, internal or generated header is found in layer 3 only, in every case, and each kind of collision has one place of report: the Coordinator's ruling (section 13, former item 22), since finding it earlier would move the reported error, not whether the manifest is refused.
85. The lock of MIR's programs is section 4's lock unchanged in form, with exactly one repository entry whose `url` equals row 0's (no entry, another or more than one being `lock-invalid`), `requested` the branch the revision was taken from, and the digests of any entry: the Coordinator's ruling (section 13, former item 23), so that one form and one reading serve every lock.
86. That lock is written by `seedbuild lock --stxlib <revision>` from the yard's mirror of STXlib at that revision, and by nothing else until MIR.Build exists, whose `mir lock` then writes the same bytes: the Coordinator's ruling (former item 23), since the seed builder runs before MIR.Build exists.
87. A tree of STXlib whose revision or digest differs from the lock's is `lock-mismatch`: the Coordinator's ruling (former item 23), since section 4 already uses that class for a fetched tree that does not match its lock entry, so no class is added.
88. An epoch records STXlib's revision exactly as it records a parent program's commit, for every module whose closure holds a library of STXlib: the Coordinator's ruling (former item 23), since STXlib is row 0, a parent as the programs are.
89. A `stxlib.<library>` reference must name a library STXlib's manifest exports, one declared and not exported being `not-exported` (layer 3): the Coordinator's ruling (section 13, former item 24), since that is the class the format already uses for a cross-package reference to an unexported library.
90. In a program image's global sequence STXlib's libraries stand before every module of every MIR program, in STXlib's own order of dependence, what a library depends on before it, so that its archives link last: the Coordinator's ruling (former item 24), as row 0 stands below every row.
91. A `system_headers.files` tree and a `sources`, `headers` or `internal_headers` tree that name one directory, or one inside the other, are `duplicate-path`, reported at the later: the Coordinator's ruling (section 13, former item 25), since a system directory holds system headers and nothing else.
92. The inner class carried in the `fragment-invalid` line for a fragment's `system_headers` or `internal_headers` is `unknown-key`: the Coordinator's ruling (section 13, former item 26), since the schema a fragment's library is checked against does not hold either key.
93. The policy table is one file in the repository from the first day, in MIR.Boot's tree, read by the seed builder when it writes stage 0's commands for STXlib and later by MIR.Driver; until the reader of the TOML subset exists the seed builder holds the same rows in its source, and the file replaces them in the commit that converts the manifests: the Coordinator's ruling (section 13, former item 27), since there are never two tables.
94. Row 0 of the program table carries STXlib's repository URL and a branch, today `mir/requests`, and MIR's programs declare, only through row 0 and in no manifest, the one dependency `stxlib = { git = <row 0 url>, branch = <row 0 branch> }`, whose normalized object `{"branch":..,"features":{},"git":..,"package":"stxlib"}` is the one element of the array `declared` digests and so what reading step 4 compares: the Coordinator's ruling (section 13, item 23), since a `mir-program` has no `[dependencies]` (3.2) and the lock still needs a declaration to be stale against.
95. `seedbuild lock --stxlib <revision>` writes row 0's branch as `requested` and refuses a revision not reachable from that branch in the yard's mirror: the Coordinator's ruling (item 23), since the command names only the revision and the table names the branch.
96. MIR.Build's `mir lock` takes the same implicit declaration from the same table compiled into it: the Coordinator's ruling (item 23), so that it writes the same bytes as the seed builder.
97. When row 0's branch changes by a commit to the table, every lock of MIR's programs is `lock-stale` until rewritten: the Coordinator's ruling (item 23), since `declared` digests the branch.
98. The policy table is the file `mir/boot/policy.toml`, in the TOML subset, read by the one reader, and its identity, the BLAKE3 identity of its canonical bytes, enters every object key; its schema stands in section 4a, after the lock: the Coordinator's ruling (section 13, item 29), since every compile's words come from it, and section 4a renumbers no later section.
99. The table's root holds only `format` and `[[row]]` rows of exactly `phase`, `when` and `words`, applied in file order within a phase and the phases in the order `language`, `target`, `optimization`, `instrument`, with `when` over nine closed slots and an empty `when` admitted as every compile: the Coordinator's ruling (item 29), since a row such as strict arithmetic's constrains no slot.
100. A policy word that names a file, a directory or a definition is `bad-value`: the Coordinator's ruling (item 29), since those come from manifests and the engine's staging, never from policy.
101. The table's errors are the reader's classes over its keypaths, reported as `policy.toml:<line>:<column>: <class>: <keypath>`, and its canonical form keeps rows in file order with `when` ordered as 3.7 orders a condition: the Coordinator's ruling (item 29), since the one reader reads it and row order is application order.
102. The table's rows are not part of this specification, which states only that the rows for `rules = "house"` are transcribed from STXlib's build at the pinned revision and that strict arithmetic is a row that constrains no `rules`: the Coordinator's ruling (item 29), since the words are engine policy (decision 39).
103. Conventional trees count in 3.6's refusal of overlapping trees, the check that includes them being in layer 3 over the canonical document, reported at the target's `[[target]]` header: the Coordinator's ruling (section 13, former item 30), since they exist only after normalization.
104. Two trees whose directories are equal or nested only under ASCII case folding are `path-case-collision`: the Coordinator's ruling (former item 30), as literal paths are.
105. In P1 step 4, among written trees, the tree check stands after the comparison of literal paths: the Coordinator's ruling (former item 30), because a literal repeat is the more specific error.
106. An undeclared qualifier in a reference, and a profile's `dependencies` key naming neither a dependency nor a member, are `unknown-dependency`, found in layer 3, and P1 step 2 no longer lists the class: the Coordinator's ratification of the implementer's reading, since the reader sees one manifest's bytes and only the engine knows the workspace's members (3.3).
107. Section 9 converts what the line syntax can say, and a step needing literals, an `@epochs` step among them, is written in the TOML form and is not a conversion: the Coordinator's ratification, since the line syntax has no literals for a `generate` step.
108. 7.1 shows an earlier revision of MIR.Core's manifest, and the conversion's authoritative case is the corpus's `converted/core.toml` in MIR.Boot's tree, whose bytes replace the example when the reader produces them: the Coordinator's ratification, since the example has a `tool core` block and a last lead comment that today's file lacks.
109. `canonical-too-large` is unreachable for a manifest under format 1's limits and stays a class, reachable for a fragment or an export record, with no manifest case in the corpus: the Coordinator's ratification, since a text of at most 1,048,576 bytes within the schema's counts cannot normalize to more than 16,777,216 bytes, as `string-too-long` is unreachable in the syntax.
110. A Git dependency with none of `branch`, `tag` and `rev` is `missing-key` naming `branch`, the first of the three, and with two is `conflicting-keys` at the later key: the Coordinator's ratification, since "exactly one is required" named both classes and neither key nor position.
111. Repeated run names of one test, two unnamed runs included, are `duplicate-value`: the Coordinator's ratification, since distinct names were required and no class was named.
112. A `when` feature value of the wrong type, or naming a value the feature does not declare, is `bad-condition`, found in P1: the Coordinator's ratification, since the reader knows a feature's type and values only from `[features]`.
113. `source-in-include` applies in packages as in `mir-program`: the Coordinator's ratification, since the class was stated only among `mir-program`'s rules.
114. Canonical key order governs the order of C7's checks and of P1 step 4's walk: the Coordinator's ratification, since neither order was stated and the corpus fixes the first error.
115. An input named twice in one `generate` step is `duplicate-path`: the Coordinator's ratification, since 3.9 named the class and P1 step 4 did not check it.
116. In `mir-program`, a step owned by a target that is not a library is `unowned-output`: the Coordinator's ratification, since 3.12 requires a library as owner and named no class for another owner.
117. In a workspace manifest, any section other than those its schema names is `unknown-section`: the Coordinator's ratification, since 3.2 admitted only three sections there and named no class for the rest.
118. The exported description of a package that 3.11 defines is the export record, its class `export-invalid`, and "distillate" is no word of this specification: the Coordinator's ruling W5, since that word names only MIR.Cache's attachable stack of layers, which this specification does not define.

## 12. Changes from the draft

The grammar (1.2, 1.3), the bounds, the error classes and their order (1.5, 3.14), the canonical JSON rules (2.1–2.4), normalization's steps, the identities, the schema (3.1–3.13, 3.15), the lock (4), what is absent (5), the rule about host tools and fragments (6), the conversion rule (9) and every decision but 9, 18, 19 and 46 stand as the draft wrote them.

**Removed, because each existed only to make a second reader small:**
- The seed reader inside header-free `seedbuild.cpp`, its line budget of about 900 lines and its parts table (draft section 10).
- Its capability refusal: step 0.3 of P0 and the class `unsupported-kind` (draft 3.14), and decision 18.
- The fixed output buffer that the bound 4n + 128(T + 1) sized (draft 2.5). The bound itself stays, as a property (2.5 and decision 46).
- The fixed storage of 1.4: a node arena fixed by the value bound, a container stack as a fixed array of 8, duplicate keys found by a linear scan of at most 256 keys. The bounds themselves stay, as the surface reader's limits.
- The two-reader conformance scheme: both readers reproducing every `mir-program` case and every case before the kind gate, and the seed answering `unsupported-kind` on the rest (draft section 10).
- MIR.Build's reader as a second implementation "over MIR.Core's containers".
- Rationales that argued from the second reader: "neither reader decodes escapes" (1.2), "it costs one lexer state" (1.2), "Two readers therefore agree without sharing any recovery code" (1.5), "Both readers embed this order" (3.14), "The seed embeds the name of every key" (3.14), and the clauses of decisions 9 and 19 that cited the seed reader's size or two readers. Each rule they supported stands, with its remaining reason.

**Changed, because the foundation or the strictness requirement forces it:**
- Section 0: one reader; the syntax layer is STXlib's, the schema and normalization MIR's; nothing half-read.
- 1.5: the record form of a failure (STXlib's read-result pattern and `ErrorRecord`), and the byte column beside `JsonPosition`'s.
- 1.6: the plain tree is a `JsonDocument`; strings hold the two escapes resolved, which leaves canonical bytes unchanged; where each position is placed is stated.
- 2.3: the note that these bytes are RFC 8785's on this value model.
- 2.5: N4 writes through `JsonWriter` in canonical mode, ordering members with STXlib's maps; `canonical-too-large` applies to every kind, and its position, which the draft did not state, is 1:1.
- 2.7: how the parser is built from STXlib's reader and writer, and therefore exactly which byte offset `not-canonical` names.
- 3.14: C1 and C5 through STXlib's member-set check, keeping the order; P0's stack and P1's indices are STXlib's.
- Section 7: no canonical bytes in an example are authoritative until the reader produces them; 7.1 is illustrative of the conversion only.
- Section 10, rewritten: where each part lives, the requests of STXlib, what MIR keeps, and a corpus that the one reader reproduces.
- Decisions 49 to 58, added.

**Changed in the check of this revision, for strictness or because STXlib's headers show otherwise:**
- 1.5: a failure that belongs to no input gets MIR's own record (`out_of_memory` or `internal_failure`), because `json_failure_record` would give `invalid_argument`.
- 2.5: `canonical-too-large` is rendered without a keypath; the draft's bound 4n + 128(T + 1) for `mir-program` is kept as a property of the format, no longer as a buffer size.
- 2.7: `JsonLimits::depth` is 9, with a container at depth 9 refused in the value-model step; values are the reader's default; the value-model step also refuses a root that is not an object and a non-ASCII member name; failures that belong to no input are not `not-canonical`.
- 3.11, 4 and 6.2: the export record, the lock and fragments are checked against their schemas through M1 before use, with the new classes `lock-invalid` and `export-invalid` (3.15); the lock is written through `write_file`.
- 3.14: step 1 refuses a section in the wrong header form as `wrong-type`; the member-set check's names are in bytewise order; path collisions are found through a `HashTextIndex`.
- 3.15: positions come from the plain tree's (J2).
- 10.1 and 10.2: `read_file`'s refusal is `too-large`; hex digits through `format_unsigned`; N3 without a sort; S1's depth counts containers, S1 has no grammar option, and S1 builds the `JsonDocument` with its tape's invariants.

**Changed by the Coordinator's rulings of 2026-12-24, which amend format 1 itself (no manifest exists in the format; there is no format 2):**
- Status and Inputs: the rulings, and the owner's governing requirements as restated with them.
- 2.4: `internal_headers` and `system_headers.files` keep written order without meaning.
- 2.5: N2 fills `rules` `"ordinary"`, `exceptions` `true`, `internal_headers` `[]` and `place` `"first"`; `system_headers` has no default; the defaults paragraph records that these entered format 1 itself, and that a later change of defaults needs a new format number.
- 2.6: a compile action observes its package's `rules` and `exceptions` slots, which no target identity covers.
- 3.1: the slots `rules` and `exceptions`, the vocabulary of `place`, and package sources compiling under the selected slots.
- 3.3: `rules` and `exceptions` on `[package]`, forbidden in `mir-program`, and on `[package]` only; the canonical `package` object.
- 3.4: `rules` and `exceptions` come from the package, in requests and host builds; they are reserved feature names.
- 3.6: the new keys as unconditioned positions, path and tree entries only, with `headers`' extensions.
- 3.7: `opt`, `debug`, `rules` and `exceptions` in a `when` are `bad-condition`.
- 3.8: the include view gains internal and system headers; a table of who sees which header.
- 3.9: `internal_headers` and `system_headers` on `library`, their canonical forms, and the meaning of "under".
- 3.10: a generated header is checked against declared public headers; against internal headers was left open (since ruled, next part).
- 3.11: internal headers are never installed; the export record carries system header directories and their place.
- 3.12: `package` keys of `mir-program`; the four keys forbidden, and why.
- 3.13: no convention for the new keys.
- 3.14: step 0.2's note; the P0 table of where the new keys fail, `rules` and `exceptions` outside `[package]` and `when` in a header entry included; P1 steps 3 and 4 cover internal headers; tree-reached collisions go to layer 3; the meanings of `bad-value`, `header-outside-interface`, `include-name-collision`, `duplicate-path` and `path-case-collision` widened. No class is added.
- 3.15: layer 3's package group gains the tree-reached header collisions.
- 5: the exclusion of raw compile words restated, with the new keys shown to be declared headers and slots, not exceptions to it.
- 7.2 and 7.3: the canonical `package` objects gain `exceptions` and `rules`, and 7.3's library gains `"internal_headers":[]`. 7.1, a `mir-program`, is unchanged.
- 8: constructs 3 and 4, and the inexpressible row.
- 11: decisions 39 and 41 changed; decisions 59 to 65 added.
- 13: item 3 restated; items 11 to 21 added.

**Changed by the Coordinator's rulings of 2026-12-24 on the open items of section 13, also format 1 itself:**
- Status and Inputs: the rulings; `mir/boot/MANIFEST.md` reduced to the model by MIR.Boot's integrator, pointing here, with the kind's dialect words restated there (item 4).
- 1.1: `mir-lock.json` also at the root of stx_build.
- 2.6: the epochs record STXlib's revision.
- 3.1: the qualifier `stxlib` in a `mir-program`'s `uses`; the `mir-program` dialect words as restated in `mir/boot/MANIFEST.md`; the slots' words in MIR.Driver's one table, their naming and numbering in MIR.Base left to Base's brief.
- 3.3: an export record does not carry `rules` or `exceptions`; STXlib's do not reach a program.
- 3.6: no extensionless name in the two new header keys; a file a `sources` tree and an `internal_headers` entry both reach is an internal header, which replaces the inner-tree exception between those two positions only.
- 3.8: such a file in the internal row only; several system directories at one place in bytewise order of `<package>.<library>`; "collisions are refused, never ordered", with the collisions it names and a closing case for any other two files under one include name in one compile, a library's generated `header` outputs counting as public, and the reader's share of two system headers at one place limited to libraries in one closure on every request; the place of STXlib's libraries in the global sequence open.
- 3.9: `system_headers` on one line, a long list as one tree.
- 3.10: a generated header is compared with internal headers too, within its package by the reader; across packages it is a public header for 3.8's layer-3 collisions.
- 3.11: installed system headers in a directory of their own per library and place; an export record carries no `rules` or `exceptions`.
- 3.3 and 3.12: the four keys forbidden by ruling; STXlib in a program's closure; `stxlib.<name>` naming no library of STXlib's manifest, a target of another kind included, is `unknown-dependency`; row 0 is not a program, so `stxlib` as a step's tool qualifier or a program's name is `unknown-program`; no manifest adds a row or chooses STXlib's revision; STXlib as row 0 of the program table; the model's `parent` and `uses` records for `stxlib.<library>`.
- 3.13: the `sources` tree and `internal_headers`; header keys count against `empty-target`.
- 3.14: P1 step 3 compares generated headers with internal ones and system headers at one place within one manifest (for libraries in one closure on every request), and no longer compares internal headers with public ones in the reader, since item 14 places that check in layer 3 over a closure; the paragraph on layer 3's share; the meanings of `unknown-dependency` and `include-name-collision`.
- 3.15: a group for header collisions of every kind; `unknown-dependency` and `unknown-program` for the qualifier `stxlib`; fragments' new cause of `fragment-invalid`; the lock of MIR's programs.
- 4: STXlib pinned in `mir-lock.json` at the root of stx_build, the lock applying to the `mir-program` workspace with that one entry, needed though no `[dependencies]` exists (`lock-missing`), and not replaced by `--override` at another revision.
- 5: the slots' words in MIR.Driver's table.
- 6.2: a fragment may not add or alter `system_headers` or `internal_headers`, checked on the fragment as written, before N2 fills `internal_headers`.
- 7.1 notes that it holds no use of STXlib; 7.4 added, its canonical bytes hand-derived and not authoritative.
- 8: the inexpressible row says how STXlib meets its two constructs (item 3).
- 10.1: seedbuild resolves `stxlib.<library>` from STXlib's manifest.
- 11: decisions 15 and 64 changed; decisions 66 to 79 added.
- 13: items 3, 4 and 11 to 21 removed as settled, item 17's constraint joined to item 9, items 6 and 9 restated, items 22 to 27 added, with item 22 reduced and item 24's first point settled by the rulings' own words. Numbers of settled items are not reused.

**Changed by the Coordinator's rulings of 2026-12-24 on items 22 to 27 of section 13, with three corrections of wording, also format 1 itself:**
- Status and Inputs: the rulings; the earlier rulings' bullet corrected on `house`.
- 2.6: an epoch records STXlib's revision as it records a parent program's commit, for every module whose closure holds a library of STXlib.
- 3.1: the words of `house` are exactly what STXlib's build sets at the pinned revision; strict arithmetic is MIR's rule for every compile; the frame pointer follows `instrument` and the target; the policy table is one file in MIR.Boot's tree, read by the seed builder and later by MIR.Driver, its rows in the seed builder's source until the reader of the TOML subset exists.
- 3.3: `house`'s row corrected.
- 3.6: a `system_headers.files` tree and a `sources`, `headers` or `internal_headers` tree naming one directory, or one inside the other, are `duplicate-path`; the example of a third tree inside both removed, since that shape is now refused.
- 3.7: "no disjunction across slots" corrected: two entries name two files, and one file under a union of conditions across slots is said with a feature.
- 3.8: a system header against a public, internal or generated header is found in layer 3 only, in every case; one place of report per kind of collision; STXlib's libraries in the global sequence before every module of every MIR program (the Coordinator's first wording, "after", named the link line and was corrected).
- 3.9: `system_headers` takes no `when` by ruling, and why.
- 3.12: `stxlib.<library>` must be exported, else `not-exported`; STXlib's place in the global sequence; row 0 carries STXlib's repository URL.
- 3.14: P1 step 3 is the reader's whole share of 3.8's collisions; P1 step 4 refuses the overlapping trees as `duplicate-path`; the paragraph on layer 3's share; the meanings of `unknown-dependency` and `duplicate-path`.
- 3.15: `not-exported` for `stxlib.<library>`; the system-against-other collisions in every case; the inner class of a fragment's header keys; `lock-invalid` and `lock-mismatch` for the lock of MIR's programs.
- 4: the lock of MIR's programs, its one entry, `requested`, its digests, its writer, and `lock-mismatch` for a tree at another revision or digest.
- 5: the policy table, the words of `house`, strict arithmetic.
- 6.2: a fragment's library is checked against a schema without `system_headers` and `internal_headers`, so the inner class is `unknown-key`.
- 7.4: STXlib's library exported; its place in the global sequence; the epochs of `number`.
- 8: construct 4 corrected.
- 11: decisions 75, 76 and 77 changed; decisions 80 to 93 added.
- 13: items 22, 24, 25, 26 and 27 removed as settled; item 23 reduced to what its ruling leaves; item 6 restated; items 29 and 30 added, each a further choice the rulings force and do not make; item 28 (STXlib's place in the sequence against the link order) was raised and settled the same day by correcting the ruling's wording.

**Changed by the Coordinator's rulings of 2026-12-24 on items 23, 29 and 30 of section 13, also format 1 itself:**
- Status and Inputs: the rulings; the record of item 21 notes that the table it gave to MIR.Driver is now `mir/boot/policy.toml`.
- 1.1: `mir/boot/policy.toml` in the table of files.
- 2.6: `declared` for MIR's programs digests row 0's implicit declaration; a row for the policy table's identity, which enters every object key.
- 3.1: the policy table is `mir/boot/policy.toml`, read by the one reader, its schema in 4a; strict arithmetic is a row that constrains no `rules`.
- 3.3: pointers to 4a.
- 3.6: two overlapping trees equal or nested only under ASCII case folding are `path-case-collision`; conventional trees count, found in layer 3 at the target's `[[target]]` header.
- 3.12: row 0 carries a branch, today `mir/requests`, and makes MIR's programs' one implicit declaration.
- 3.13: a conventional tree counts in 3.6's refusal of overlapping trees.
- 3.14: P1 step 4's tree check among written trees, with `path-case-collision`, stands after the comparison of literal paths, no longer provisionally; the paragraph on layer 3's share gains conventional trees; the meanings of `duplicate-path` and `path-case-collision`.
- 3.15: the package group gains overlapping trees where one is conventional; `lock-stale` for MIR's programs when row 0's implicit declaration changes.
- 4: the implicit declaration of row 0, `declared` over it, `requested` row 0's branch, `seedbuild lock`'s refusal of an unreachable revision, `mir lock`'s input, and `lock-stale` after a change of row 0's branch; the worklist and reading step 4 for MIR's programs.
- 4a, added: the policy table's file, schema, errors, canonical form and identity.
- 5: the policy table named, its rows holding words for the compiler only.
- 8: construct 4 points to 4a.
- 10.1: the one reader also reads the policy table.
- 11: decisions 15 and 77 changed; decisions 94 to 105 added.
- 13: item 30 removed as settled; items 23 and 29 settled the same day: the refusal's class is `revision-unreachable`; the table has four phases and no link phase; a single value in a row's `when` is a one-element array; the forbidden words are stated by prefix.

**Changed by the Coordinator's ratification on 2026-12-24 of the implementer's readings, where the specification was silent or wrong:**
- 2.5: `canonical-too-large` is unreachable for a manifest under format 1's limits, reachable for a fragment or an export record, with no manifest case in the corpus.
- 3.1: an undeclared qualifier is `unknown-dependency`, found in layer 3.
- 3.2: in a workspace manifest any section but `format`, `workspace` and `profile` is `unknown-section`.
- 3.5: a Git dependency with none of `branch`, `tag` and `rev` is `missing-key` naming `branch`; with two, `conflicting-keys` at the later key.
- 3.6: `source-in-include` in packages as in `mir-program`.
- 3.7: a `when` feature value of the wrong type, or naming an undeclared value, is `bad-condition`, found in P1.
- 3.9: repeated run names, two unnamed runs included, are `duplicate-value`.
- 3.10 and 3.12: a `mir-program` step owned by a target that is not a library is `unowned-output`; 3.12's `source-in-include` points to 3.6.
- 3.14: step 1's `unknown-section` in a workspace manifest; C7's checks in canonical key order, and `source-in-include` in every kind; the dependency entry's `missing-key` and `conflicting-keys`; P1 step 2 no longer lists `unknown-dependency` and gains the feature value's `bad-condition` after `unknown-feature`; P1 step 4's walk in canonical key order, with an input named twice in one step as `duplicate-path`; the layer-3 paragraph gains the undeclared qualifier; the meanings of `unknown-section`, `bad-condition`, `duplicate-value`, `source-in-include`, `unknown-dependency`, `unowned-output`, `duplicate-path` and `canonical-too-large`.
- 3.15: the package group gains `unknown-dependency`.
- 7.1: its heading and a note: an earlier revision of MIR.Core's manifest, the authoritative case being the corpus's `converted/core.toml`.
- 9: what the conversion covers; a step needing literals is written in the TOML form.
- 10.4: the first conversion case is `converted/core.toml`.
- 11: decisions 106 to 117 added.

**Changed by the Coordinator's ruling W5 of 2026-12-24:**
- Inputs, 0, 1.5, 2.5, 2.7, 3.3, 3.11, 3.14, 6.2, 8, 10.1, 10.4, 11, 12 and 13: the export distillate is the export record and `distillate-invalid` is `export-invalid`, in prose, tables, decisions 57, 77 and 109, the entries of this section and items 2 and 9; decision 118 added.

## 13. Open

Items 3, 4, 11 to 22, 24 to 27 and 30 were settled by the Coordinator's rulings of 2026-12-24 and are removed, and so were items 23, 28 and 29 as they arose; the remaining items keep their numbers.

1. **The requests' names and shapes.** S1, J2, J3, M1 and W1 are stated as behaviours. Their names, and whether STXlib takes S1 as a facility of its own, are for STXlib's integrator. If STXlib refuses S1 as outside its scope, FOUNDATION.md's rule 2 puts it in MIR.Boot's `manifest` module, written on STXlib, and nothing else in this specification changes.
2. **The offset `not-canonical` names.** By 2.7 it is the first failure of three steps in turn, so a reader or value-model failure late in a document is reported before whitespace earlier in it. It is deterministic and the corpus fixes it. Naming the first departing byte in reading order instead would need a canonical-input mode in STXlib's JSON reader, which is not requested. Locks, fragments and export records are written by MIR's own canonical writer, so a non-canonical one is a defect or a hand edit.
5. **Stage 0's part of STXlib.** Checked against `studies/mir-on-stxlib.md` section 5.2: its subset already holds `stxlib_state` and `stxlib_boundary` whole (so `files`, `text` and `error`), `json/{allocating, document, number, tape_reader, writer}`, `hash`, `hash_map`, `ordered_map`, `frozen_map` and `numeric_text`; `inline_vector.hpp` and `ascii.hpp` are header-only. What stage 0 must add is the surface reader's source (S1) and BLAKE3 once it lands. Settled, except that the list moves with S1's file names.
6. **Seedbuild and packages.** Seedbuild reads every kind with the one reader, but how much of the package engine (conventions over trees, layer 3 for packages) it needs in order to read STXlib's manifest is not settled. Dependencies it needs not at all, since STXlib has none in stage 0. The lock it does need: it writes it (`seedbuild lock --stxlib <revision>`) and takes STXlib's revision from `mir-lock.json` at the root of stx_build (section 4), and writes that lock.
7. **Positions in the JSON reader.** J2 asks the JSON reader to record positions when asked. Whether that costs a side table per read or is an option is STXlib's choice; the canonical-JSON parser of 2.7 asks for them.
8. **The examples.** Every canonical document of section 7 is hand-derived and every identity uncomputed until the reader exists.
9. **The export record's schema.** 3.11 lists what an export record holds, and its reader now refuses unknown and missing members and wrong types (`export-invalid`), but its key tables are not written in this specification, as the draft did not write them. They belong here before MIR.Build exports anything. They include the exact names of the installed directories of system headers, open under the ruled constraint (3.11): one directory per library and place, apart from the public include root, so that no public include path ever exposes them as ordinary headers.
10. **J3 or a computed column.** The byte column is the byte offset less the offset of its line's start, plus one, which MIR could compute from the text it holds. J3 asks STXlib to carry it in `JsonPosition` so that every STXlib reader reports positions one way; if STXlib's integrator refuses J3 for the size it adds to every `JsonFailure`, MIR's finding record computes the column and nothing else changes.
