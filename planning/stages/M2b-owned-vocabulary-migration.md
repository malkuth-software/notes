# M2b: moving GUI.Forms' C++ surface to STXlib's owned vocabulary

Written by sb1 on 2026-11-15, for the GUI.Forms coordinator. The STXlib
coordinator passes it on.

The owner chose **D15 before 1.0**
(`notes decisions/2026-11-15-roadmap-choices.md`, choice 5). Before 1.0,
STXlib's own containers, strings and ownership pointers replace
std::vector, std::string and std::shared_ptr at GUI.Forms' C++ surface.

This plan says:
- what STXlib now provides;
- which GUI.Forms headers change, in what stages;
- what stays std:: inside the implementations;
- why the C ABI and the C# side are unaffected;
- the decisions taken on its questions (section 6).

It edits nothing in GUI.Forms. Every change below is GUI.Forms' work,
carried out by its seats, under its coordinator.

**Status.** The STXlib side is written on stxlib
`claude/interfaces-owned-vocabulary` (sb1). It has not been built yet: no
compiler runs on the seat's machine. Q1, Q2 and Q4 are the owner's
decisions (`notes decisions/2026-11-15-hand-in-questions.md`); Q3 is GUI.Forms'
answer, through its coordinator (section 6).

---

## 1. What STXlib provides

Every type below has these properties:
- its layout is defined, and its public header holds no std:: name;
- every operation that allocates returns `Status` or `Result`, and a refused
  allocation is `out_of_memory` with nothing changed (D8 = a);
- nothing throws;
- access is through `(*p).member` or `get()`. There is no `operator->`
  (house style, section 11).

| std:: at the surface | STXlib | Header | Differences a call site sees |
|---|---|---|---|
| `std::vector<T>` | `Vector<T>` | `vector.hpp` | `push`, `push_copy`, `emplace`, `insert`, `reserve`, `resize` and `append_copies` return `Status`. Copying is ordinary: the copy constructor and copy assignment are noexcept and fail fast if the allocator refuses (owner, 2026-11-16, `decisions/2026-11-16-vocabulary-copy.md`); `copy()` and `copy_of(View)` return `Result` for a caller that handles exhaustion. There is no `initializer_list` constructor (it needs `<initializer_list>`): copy from an array through `View`. Range-for works through `begin()`/`end()`. Elements need a non-throwing move and destructor; they are relocated by construction, never by assignment |
| `std::string` | `Utf8String` | `text.hpp` | Always well-formed UTF-8, with a NUL after the text (`c_text()`). It is edited through `assign`, `append`, `append_code_point`, `insert`, `erase`, `replace` and `truncate` (each returns `Status`); offsets must be sequence boundaries. There is no `operator+`; build text with `append`. Up to 15 bytes are held inline. Compare with `equals`, `==` or `compare_text` (code point order) Copies as `std::string` does (noexcept; exhaustion fails fast; `copy()` reports it) |
| `std::string_view` | `TextView` (exists) | `text_view.hpp` | Validated UTF-8. A literal is checked at compile time; foreign bytes go through `validate_utf8` |
| `std::span<T>` | `View<T>`, `MutableView<T>` (exist) | `view.hpp` | Read-only by default, bounds-checked indexing |
| `std::optional<T>` | `Optional<T>` | `optional.hpp` | `none()`, `of()`, `present()`, `value()` (null when absent), `value_or`, `take`, `set`, `reset`. It is assignable, and trivially copyable when `T` is. No implicit conversion from `T` |
| `std::shared_ptr<T>`, `std::make_shared` | `Shared<T>`, `Shared<T>::make` | `shared.hpp` | `make` returns `Result`. Converts to a base type; `static_shared_cast` and `dynamic_shared_cast`. The object is destroyed as the type `make` built (no virtual destructor needed) |
| `std::weak_ptr<T>` | `Weak<T>` | `shared.hpp` | `lock()` and `expired()` as in std |
| `std::enable_shared_from_this<T>` | `SharedFromThis<T>` | `shared.hpp` | `shared_from_this()` returns an empty `Shared` instead of throwing `bad_weak_ptr` |
| `std::unique_ptr<T>`, `std::make_unique` | `Unique<T>`, `Unique<T>::make` | `unique.hpp` | `make` returns `Result`; converts to a base type |

All memory comes from STXlib's allocator. A block is released only by
STXlib, so a GUI.Forms object never holds memory that a foreign `free`
could reach.

---

## 2. The size of the change

The counts are occurrences in source at GUI.Forms `3a68f178a`. "Surface" is
`include/gui_forms/`: 706 headers, 455 of which export with `GUI_FORMS_API`.
"Whole" adds `src/`, without `src/host/`.

| Name | Surface (headers using it) | Whole |
|---|---|---|
| `std::string` | 1,743 (265) | 5,777 |
| `std::vector` | 1,315 (234) | 4,164 |
| `std::optional` | 1,033 (183) | 3,186 |
| `std::string_view` | 879 (197) | 4,512 |
| `std::span` | 838 (227) | 2,651 |
| `std::shared_ptr` | 756 (175) | — |
| `std::unique_ptr` | 145 (72) | — |
| `std::function` | 138 (22) | 238 |
| `std::weak_ptr` | 94 (46) | 360 |
| `std::make_shared` | 15 | 309 |
| `shared_from_this()` | 4 | 272 |
| `std::dynamic_pointer_cast`, `std::static_pointer_cast` | 0 | 123 |

These are lexical counts: comments are removed, and qualified names only.
They size the work; they prove nothing.

Audit B (`sb1/dev/notes/audits/B-std-capabilities.md`, GUI.Forms
`401001da7`) counted the whole families: about 10,000 container uses and
10,000 string uses.

The checked calls are what make the change large:
- 2,493 `push_back`, 903 `insert`, 622 `reserve` and 256 `resize` in the
  whole tree become `Status`-returning calls;
- 309 `make_shared` become `Result`s;
- string building with `+=` (1,428) and `+ std::string` becomes `append`.

Where each of these calls sits, inside an implementation or at the surface,
decides how much of the change the surface forces. Section 4 keeps
implementations on std:: wherever they do not cross the surface.

The programs build on GUI.Forms' C++ API. They migrate once, after V6, at
their conformance rebase (Q3). Includes of `gui_forms/...` headers, counted
by `git grep`, size that one move:

| Program | Includes |
|---|---|
| PlaySuite | 434 |
| plan-paint | 114 |
| books | 36 |
| template_harness | 28 |
| swiftedit | 22 |
| pocket-bible | 8 |

---

## 3. Principles

1. **The surface is what a C++ client compiles against:**
   `include/gui_forms/`, except `include/gui_forms/c/` (the C ABI). At the
   end, no D15 type is named there, nor `std::optional`, `std::string_view`
   or `std::span` (Q2); V6 ends with a check that fails on any
   reintroduction.
2. **Implementations may keep std::** (house style, section 11, admits
   `std::vector` and standard strings). Conversion happens where a value
   crosses the surface, through one GUI.Forms adapter header (V0).
3. **The C ABI and the C# side are unaffected.**
   - `gf_abi.h` holds only C types: fixed-width integers, `gf_utf8_view` in,
     caller-supplied buffers out (its header, "Text is UTF-8").
   - Its implementation in `src/` converts from whatever the C++ layer
     holds, as it does now.
   - No C ABI record changes, and the C# bindings call only the C ABI.
   - `tools/abi_audit.py` runs at every stage as a gate: a stage that
     changes `manifests/abi/gf_abi.json` is wrong.
4. **Failure is a value.** A surface operation that allocates returns
   `Status` or `Result` (D8 = a), from V3 on (Q1, decided), although
   GUI.Forms keeps exceptions until after 1.0 (D7). A3 then has nothing left
   to change at these signatures.
5. **One ownership model.** `Control::Ptr` becomes `Shared<Control>`,
   `Control::WeakPtr` becomes `Weak<Control>`, and `Control` derives from
   `SharedFromThis<Control>`. The aliases already concentrate most of the
   ownership spelling.
6. **Each stage is one body of work per seat, folded once,** built on the
   M4 with GUI.Forms' whole suite and the ABI audit (cadence decision).
7. **The products move once (Q3, decided).** Each stage keeps the old std::
   overloads as deprecated inline wrappers for one stage, for GUI.Forms'
   own tests, examples and tools; the stage after removes them. The
   products (the programs) do not follow stage by stage: they migrate once,
   onto the finished vocabulary after V6, at their conformance rebase. After
   V6 no wrapper remains.

---

## 4. Stages

| Stage | What changes | Surface occurrences | Notes |
|---|---|---|---|
| **V0. Ready** | STXlib's branch folds. GUI.Forms adds `src/.../stxlib_adapt.hpp`, private, with the conversions (`TextView` to and from `std::string_view`, `Utf8String` from `std::string` as a `Result`, `Vector` to and from `std::vector` as named copies, `View` to and from `std::span`). It also adds a surface census to CI (per-name counts in `include/gui_forms/`, ratcheted: a fold may not raise one) | none | GUI.Forms' seat; small |
| **V1. Optional in plain records** | `std::optional` fields and returns become `Optional` (the theme, semantics and layout records first: `theme_types.hpp` 35, `semantic_types.hpp` 28) | 1,033 | No allocation semantics change, so it is mechanical. `Optional` is trivially copyable for trivial `T`, so records stay plain data |
| **V2. Text in** | Parameters `std::string_view` and `const std::string&` become `TextView` | about 879 plus the `const std::string&` parameters | No allocation. Text arriving from a foreign source is validated once, at its source (`validate_utf8`) |
| **V3. Text stored and returned** | `std::string` members and returns become `Utf8String`. A return that allocates becomes `Result<Utf8String>` (Q1) | about 1,743 less the V2 parameters | Measure against the two-times ceiling here: libc++ holds 22 bytes inline, `Utf8String` holds 15 |
| **V4. Sequences** | `std::vector` members and returns become `Vector`; `std::span` becomes `View` and `MutableView` | 1,315 + 838 | Returns that allocate become `Result<Vector<T>>` (Q1) |
| **V5. Ownership** | `Control::Ptr`, `WeakPtr` and `enable_shared_from_this` switch; `std::make_shared` becomes `Shared<T>::make`; the casts become `static_shared_cast` and `dynamic_shared_cast`; `std::unique_ptr` becomes `Unique` | 756 + 94 + 145 (whole tree: 309 `make_shared`, 272 `shared_from_this()`, 123 casts) | One class family per fold, `Control` last: its aliases reach 175 headers |
| **V6. Close** | The census reaches zero for the D15 names and Q2's (`std::optional`, `std::string_view`, `std::span`), and the last deprecated wrappers go (Q3). GUI.Forms adopts R4's `check_std_rules.py` (STXlib's governance check, offered to consumers), configured for `include/gui_forms/`, so the build fails on any reintroduction | 0 | Then the products migrate once, at their conformance rebase (Q3) |

Order rationale:
- V1 and V2 change no ownership and no failure path, so they are the safest
  first folds and shrink the later diffs.
- V3 and V4 change what can fail (Q1: they return `Status` or `Result`).
- V5 changes object lifetimes, so it goes last and is folded per class
  family.

---

## 5. What stays std::

- **Implementations** (`src/`) and private headers keep their std::
  containers, strings, `std::function`, `<chrono>` and algorithms, except
  where a value crosses the surface.
- **The C ABI implementation** and **the window-system hosts**
  (`src/host/`) keep std::. Their boundary is the C ABI and the host APIs,
  not the C++ surface.
- **Fixed-size and compile-time vocabulary** stays std:: at the surface
  too. Audit B classifies it *leave*: exact, and it never allocates:
  - `std::array`;
  - the integer types and type traits;
  - `std::strong_ordering`;
  - `std::index_sequence`, `std::tuple` in templates.
- **Tests** keep std::. A model in std:: is how the vocabulary itself is
  tested.

---

## 6. Decisions

Q1, Q2 and Q4 were asked of the owner through the STXlib coordinator and
are recorded in `notes decisions/2026-11-15-hand-in-questions.md`. Q3 was
put to the GUI.Forms coordinator, whose answer the STXlib coordinator
relayed on 2026-11-15.

- **Q1, failure at the surface before A3:** the surface returns `Status` or
  `Result` from every operation that allocates, from V3 on (owner). The
  alternative, wrappers that throw `std::bad_alloc`, was not chosen.
- **Q2, scope:** the four named families plus `std::optional`,
  `std::string_view` and `std::span` (owner).
- **Q3, the programs during the stages:** GUI.Forms' coordinator chose
  deprecated inline wrappers kept for one stage, with one change: they serve
  GUI.Forms' own tests, examples and tools, while the products migrate once,
  onto the finished vocabulary after V6, at their conformance rebase. After
  V6 no wrappers remain (principle 7).
- **Q4, `std::function`, `std::unordered_map`, `std::chrono`:** stay at the
  surface until 1.1 (owner). STXlib's forms for later are `CallbackTarget`,
  `FrozenMap` and `FrozenTextMap` (R5; frozen, so they serve the maps built
  once) and `Duration`.
- **The surface check:** GUI.Forms adopts R4's `check_std_rules.py` (V6).

---

## 7. What STXlib still owes the migration

Written on the same branch after the vocabulary, as ordered:
- `FrozenMap` and `FrozenTextMap` (R5, `frozen_map.hpp`, in
  `stxlib::algorithms`): ordered maps built once, u64 or text keys to u64
  values, for the `map` fields that are filled once (a field that changes
  after construction stays std:: in the implementation, or keeps a sorted
  `Vector`);
- ASCII helpers (R2, `ascii.hpp`) and text search on `TextView` (R3,
  `search.hpp`: `find`, `find_last`, `starts_with`, `ends_with`, the ASCII
  case-insensitive forms, `TextPieces` for splitting), which take over from
  `std::string` members such as `find`;
- public transcoding (R15, `transcode.hpp`) for the Windows hosts' UTF-16;
- the deterministic heap and priority queue (R6, `heap.hpp`).

Every type states, at each call into consumer code, the early-exit form it
uses (owner, 2026-11-15, `notes decisions/2026-11-15-early-exit-integrity.md`).
One case is not form 1 or 2: `Vector` insert before the end and erase, for
an element type without a nothrow move assignment, rely on the noexcept
boundary. GUI.Forms element types with a move assignment take the form-1
path automatically.

Open but not ordered:
- a text builder that formats numbers straight into a `Utf8String`
  (`numeric_text`'s `TextWriter` writes into a fixed buffer today);
- a stable sort over `Vector`.

---

## 8. Evidence on the STXlib side

`proofs/REPORT.md`, batch M2b, states each property and its domain. In
brief, once the integrator's build passes:
- `Vector` is proved for every sequence of up to 4 operations against a
  `std::vector` model, each operation also run with its allocation refused;
- `Utf8String` is proved for every replacement over a stated
  multi-byte-text domain, across inline and heap storage;
- `append_code_point` is proved for every scalar value;
- `Optional`, `Shared` and `Weak` are proved over bounded operation
  sequences against std models;
- the growth policy is proved for 8-bit operands by exhaustion; the 64-bit
  ESBMC harness is written and not yet run;
- `Shared` across threads is sampled only;
- ASCII classes on all 256 bytes, text search against a naive search on
  bounded alphabets, the heap over every operation sequence up to 9, every
  scalar value and every surrogate pair through transcoding, and both
  frozen maps against a sorted model on stated key families.

Nothing on the branch has been compiled yet.

## Ordinary copies (owner, 2026-11-16)

The owner's direction, `decisions/2026-11-16-vocabulary-copy.md`, is on
STXlib branch `claude/vocab-copy`. It gives ordinary noexcept copy
construction and copy assignment to:
- `Utf8String`;
- `Vector<T>`, for any T with a nothrow copy;
- `Buffer`, `Path` and `PriorityQueue`.

An allocation that a copy cannot have fails fast. `copy()` and `copy_of()`
still report exhaustion.

`Optional<T>`'s rule is unchanged: it is copyable when T's copy is nothrow,
so `Optional<Utf8String>` copies. What this means for the migration:
- V3 records with text fields stay copyable, and so do the about 172
  `std::optional` uses that hold text.
- V1 and V3 call sites that copy need no `copy()` rewrite. A copy that must
  survive exhaustion still uses `copy()`.

`Unique`, `FrozenMap`, `FrozenTextMap`, `Result` and the host-resource
objects stay move-only.

