# SwiftEdit's command and editing system: what was decided, and what was never done

Written 2026-12-30 from a review, at the owner's request, of these SwiftEdit notes against:
- the owner's decisions;
- the owner's directions in the local sessions on the Windows machine;
- the current code.

The current focus is the command-line command system that agents use, and the editing system under it. Other SwiftEdit items are listed briefly at the end.

**Sources.**
- **Decisions.** `planning/SWIFTEDIT_OBJECTIVES.md` on this branch: the ledger of the owner's interview of 2026-09-30, frozen here on 2026-10-27. The coordinator's ruling of 2026-11-22 calls that interview canon.
- **Code.** `malkuth-software/swiftedit`, main at d49f173 (2026-12-29). Open branches: `claude/port-forward` (port and CI) and `claude/audit-1229-fixes`; neither touches the session, the CLI, the terminal or the editor's text model.
- **Coordination.** `malkuth-software/projects`, main at ff2ac60a (2026-12-28):
  - `desks/coordinator/DECISIONS_2026-11-24.md`;
  - `desks/coordinator/queue/claude__gf-knowledge-prototype.md` and `claude__docs-gf.md`.
- **Local sessions.** The owner's own messages in every local session that mentions SwiftEdit. Little about the command system was decided locally: those decisions are the interview's.
- **Local SwiftEdit markdown.** Every markdown file on the Windows machine that SwiftEdit's design or documentation produced, compared by content against every version committed to SwiftEdit, its old local history and this branch.
  - Six orchestrator records had no shared copy. They are now in `records/orchestrator/` (section 3a).
  - The rest are committed somewhere, or are packaged copies (`dist/`) or GUI.Forms documentation.

## 1. What the owner decided for commands and edits

From the ledger:
- **One set of text operations.** The GUI, a conventional nano-like terminal and the AI share the same text operations, with no semantic summaries.
- **Automated edits.**
  - An edit names exact before, old and after context.
  - An ambiguous match is chosen explicitly.
  - Every edit is previewed, then explicitly committed, and stale work is refused.
- **Line metadata.** Only blank lines get `CR CR L<number> CR CR`, and a marker never becomes content.
- **Preservation.** Existing line endings and whitespace are kept. Conversion is explicit only, and new documents get native endings.
- **Undo.** Undo goes back only to the last successful save. A separate command returns to the document as opened, and that state is forgotten on close.
- **Large files.** Files of 16 MB or more load in pages, read-only, and slow work can be interrupted.
- **Bytes.**
  - Illegal bytes are opened, not hidden. They block saving, and Save Text Copy replaces each one with a space.
  - Unicode controls stay real, visible, inert content.
- **Selection.** Ctrl/Cmd+drag makes a discontiguous selection. Equal-length parts take parallel edits; unequal-length parts allow copying only.
- **Search.** A single-character wildcard slot is flagged; punctuation stays literal; there is no regex.

The ruling of 2026-11-25 (`DECISIONS_2026-11-24.md`, "MCP help and search" and "The socket follows OpenWrt UCI"):
- A program registers its commands and tools and documents them normally. GUI.Forms generates one help from that, and a user and an agent get the same text.
- The interaction is a chained sequence of commands on program-owned state.
- A search approach for help and tools was to be discussed with the owner the following week. Its inputs were to include "SwiftEdit's command-line functionality, and the decisions behind each".

## 2. What exists

- **`swiftedit-cli`**: protocol 1, stdin and stdout, one document per process. The full table is in `docs/COMMAND_PROTOCOL.md`.
  - `preview` / `commit` with one-use tokens and the session revision; a newer preview, an edit, an open or a save expires the earlier tokens.
  - `context` / `context-next` with blank-line marker rows, kept apart from the source.
  - Paged read-only opening at 16 MiB.
  - Streaming search, word count and source copying, each in cooperative start / next / cancel steps.
  - `undo`, `redo` and `restore-opened`.
  - `save`, `save-as` (never replaces a file) and `save-text-copy`.
  - CSV get, set, clear, calculate and convert-to-value, every change going through preview and commit.
  - `rtf-to-markdown`.
- **The shared-session terminal** on Windows, macOS and Linux (`docs/TERMINAL.md`). It has paged reading, find and F3, Replace All as one undoable session edit, row and page selection, and cooperative copying.
- **gf**, a Python prototype of the agent's command tool: one MCP tool, `cli(command)`, in Pocket Reference `tools/gf`. Its `gf_edit.py` ports SwiftEdit's editing session: one-step replace, tokens, stale-token and stale-revision refusal, save-as that never overwrites, a disk check, and CSV. It is the oracle for a planned C++ version in Pocket Reference.

## 3. Substantial things never done

1. **The GUI never moved onto the shared session.** This is the first item of the ledger's own development order, and it is still open.
   - `src/editor.cpp` includes `session.hpp` but uses nothing from it. The GUI edits through GUI.Forms' TextBox and its history.
   - `docs/KNOWN_GAPS.md` (updated 2026-11-09) still says "the GUI has not yet migrated to it".
   - So the owner's "GUI, terminal and AI share text operations" holds for the terminal and the CLI only.
   - An agent can edit only a document opened in its own `swiftedit-cli` process. It cannot preview or commit an edit in a document the user has open in the SwiftEdit window.
2. **SwiftEdit's commands are not program tools.** The repository has no MCP or tool registration (a search of main finds none).
   - Under the 2026-11-25 model, the editing verbs would be registered as program tools: preview, commit, context, search, undo, restore-opened, the saves and CSV. Help for them would come from the same documentation.
   - That way an agent working through the program's doors (stdio, the command folder, the socket) would reach the same session the user sees.
   - Not found in the projects repository: a record that the owner discussion of help and tool search, due the following week, took place.
3. **Discontiguous selection and parallel edits exist only as a policy class.**
   - `src/selection_set.*` holds the rule: equal lengths edit in parallel, unequal lengths copy only.
   - Only tests include it. No caller exists in the GUI, the terminal or the CLI, and protocol 1 has no multi-range verb.
   - The ledger names the reason: the text provider has one anchor and caret.
4. **Line-ending conversion has no command.**
   - The ledger's preservation row says "explicit LF/CRLF commands" exist in the command session. Protocol 1 has none.
   - Conversion is reachable only from the GUI: `editor.cpp` and the save review.
   - So an agent can preserve endings but cannot explicitly convert them, which the owner's "explicit conversion" requires to be possible.
5. **The GUI still has the development limits.**
   - **Size:** 1 MiB of UTF-8 and 4,096 bytes per line; larger files are refused. Paged read-only opening at 16 MiB exists only in the CLI and the terminal.
   - **Bytes:** the GUI's visible-control glyph view and its illegal-byte view are pending, so the decisions on illegal bytes and controls hold fully in the session but not in the window.
6. **The gf port left three parts of the editing system behind.** Recorded in the gf queue entry as "Not ported from SwiftEdit":
   - CRCR blank-line metadata;
   - streaming search tasks;
   - cooperative copies.

   Also:
   - **Large files:** gf refuses a replaced file of 16 MiB or more instead of following its open handle, because a one-line command cannot hold one.
   - **Not pushed:** the gf branch exists only in a laptop worktree (pocket_reference 70fcb529). Nothing of `tools/gf` is on any remote branch of pocket_reference, and the docs page (gui_forms draft #553) links to files that do not exist yet.
7. **The command documents stopped in October.**
   - `docs/COMMAND_PROTOCOL.md` is last changed 2026-10-27; `docs/TERMINAL.md` and `docs/IMPLEMENTATION_TRACKER.md` 2026-10-26.
   - `docs/KNOWN_GAPS.md` still cites release v0.3.3; the latest is v0.4.242.
   - These notes (`planning/` here) are the 2026-10-27 copy and record none of the directions below.

## 3a. The editing system's planned route, from the local orchestrator records

`records/orchestrator/negotiations/SWIFTEDIT_DOCUMENT_VIEW_2026-10-01.md` is how the GUI was to move onto the session (item 1 above). It also covers the owner's multi-range editing (item 3). Its stages:

| Stage | What | Where it stopped |
|---|---|---|
| D1 | Bounded document/view projections: absolute source-byte offsets apart from display offsets, revision-bound pages, mapping spans, complete-token publication and mapping, inert labels and CRLF as atomic units | Reconciled for development; the consumer model landed (`bb61f68`) |
| D3a / D2a | Prepared layout, then a retained read-only view | Partial convergence; the seam stayed CANDIDATE; private proofs and paint receipts only |
| D3b | Long-line and context continuation | Not done. The 16 KiB long-paragraph refusal is recorded as "an open product requirement, not an accepted owner line/document limit" |
| D4 | Selection sets and atomic edit intents: primary range, direction, overlap rule, equal-length eligibility counted in source graphemes, consumer acknowledgement before the view changes | Not started. The consumer's `replace_ranges` (ordered, disjoint, one undoable publication) exists in SwiftEdit's session; no view or selection reaches it |
| P1 | Native print and layout preview | Consumer accepted, with counters; provider reply pending |

- The negotiation's last note says what remains open: wrapping, tabs, long-line continuation, exact global scroll extent, visual caret and bidi affinity, pointer and multiple selection, editing and P1 printing.
- It also records that CSV cells, formula displays and Markdown-derived content need their own projection mappings.
- This route predates the GUI.Forms 0.5 reform; its types were never public. Whatever moves the GUI onto the session now has to settle the same questions, or re-decide them.

## 4. Other owner directions since 2026-10-27, and where they stand

| Direction (owner, date) | State on main |
|---|---|
| SwiftEdit revised to the new standard and interface, with syntax highlighting at least for CSS (2026-11-09) | Done: GUI.Forms 0.5 migration (1f553ca), the Language menu (Plain, CSS, Form), styled runs (e411177), then XML for .form and .control |
| The theme editor builds on SwiftEdit: rules impacting a clicked control highlighted; Compile shows whether it is legal; a small save, undo, redo, search and find bar (2026-11-09) | Done in SwiftEdit's `swiftedit_code_editor` (command bar, rule offsets, diagnostics). A full "rules matching a control" query was open: `Theme::provenance` gives only the winning rule per field |
| Stale docs: "Until GUI.Forms' text controls paint styled runs…" (2026-11-09) | Fixed in e411177 |
| Autohinting: completions of properties and of the values after the `:` ("for later", 2026-11-09) | Not started |
| SwiftEdit's file picker rewritten to the new paradigms (2026-10-26) | Superseded: the picker was removed (e411177), and a file-exploring dialog is written fresh (2026-11-24) |
| "They need a port, not a mere conformance check" (2026-11-03) | Done in stages: the conformance port reached main; the port to GUI.Forms main is open on `claude/port-forward` |
| A user can override a program's theme from the command line, a universal capability (2026-11-11) | Done in GUI.Forms (`--theme`, user_themes.cpp) |
| SwiftEdit "is due a rename" (2026-11-24) | Not done |
| The theme editor's needed SwiftEdit parts move to MIT; SwiftEdit's text lessons are scavenged into STXlib and GUI.Forms over time (2026-11-24) | Not done: SwiftEdit is still PolyForm Noncommercial, and `swiftedit_highlight` and `swiftedit_code_editor` live there |
| The highlighter on `stxlib::syntax` (track highlighter_to_stxlib, item 1) | `claude/stxlib-syntax` 09dacd6 is on the remote, unmerged and unbuilt; it needs a GUI.Forms pin whose STXlib has `stxlib::syntax` |

## 5. Questions for the owner

1. Should the command system's next step be (a), (b) or (c)? My recommendation is (a), because item 2 depends on it and it is the ledger's own first item.
   - **(a)** Move the GUI onto the session, so one session serves the window, the terminal and the agent.
   - **(b)** Register the session's verbs as SwiftEdit program tools first, over a document the GUI holds separately.
   - **(c)** Carry the C++ gf, rather than SwiftEdit, forward as the agent's editing tool.
2. Is the help-and-tool-search discussion of 2026-11-25 still to be had, or was it settled where this review could not see?
