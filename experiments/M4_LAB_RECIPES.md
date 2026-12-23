# M4 lab recipes for GUI.Forms

Moved here unchanged from gui_forms' `AGENTS.md` (at e9a038d52) on
2026-12-23. The commands run on the M4 through `m4build`; the workspace and
baseline names are those of the checkouts they were written for.

## M4 checks for private sequences

Run from this worktree on the laptop. The helper selects the M4 and mirrors
the current checkout. The baseline supplies the gf1 toolchain and pinned
STX package. The second directory holds a separate Ninja tree and logs.
Use a distinct output directory for each worktree.

```sh
baseline=/Volumes/Storage/gui_forms_integration/san-399797694/.build/native-macos-arm64/gui-forms-sanitize
workspace=/Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136
~/.local/bin/m4build -- bash tools/sequence_checks/check.sh "$baseline"
~/.local/bin/m4build -- python3 tools/sequence_checks/rebuild.py "$baseline" "$workspace"
```

The owner checks exercise both borrowing modes, including two intentional
checked failures. The kernel checks run native arm64, portable C++ and
x86-64 under Rosetta. The rebuild reads the recorded configuration and
writes `configure.log` and `build.log` in the separate workspace.

The optional checks below run the Z3 arithmetic obligations, report the
median kernel times, inventory the remaining declarations and build the
selected sanitizer consumers against a fresh local test cache. Run the
consumer after a successful rebuild. The test checkout is a private clone
of the pinned baseline. Its logs stay under the isolated workspace.

```sh
~/.local/bin/m4build -- bash tools/sequence_checks/prove.sh
~/.local/bin/m4build -- bash tools/sequence_checks/measure.sh
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/sequence_checks/audit.py --lint --summary
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/sequence_checks/consumer.py "$baseline" "$workspace"
```

For one supervised run, the following command stops on the first failed
stage and prints its diagnostics. The logs stay on the M4. The two
expected stale-borrow aborts must emit their specific diagnostics.

```sh
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/sequence_checks/supervise.py "$baseline" "$workspace" --consumer pack
```

Omit `--consumer` for just the library, kernels, arithmetic and audit.
For private implementation changes with the same configuration, SDK
and dependencies, `--consumer relink` refreshes the extracted local
sources and static libraries. Use a fresh pack for a checkpoint.

To compare owners and views with libc++ on an idle M4, use the pinned
compiler and a Release package with matching STXlib storage headers.
The CSV at `.build/sequences/comparison.csv` on the Mini contains three
process runs with eleven alternating samples per operation and size.

```sh
release=/Volumes/Storage/gui_forms_integration/r2/.build/native-macos-arm64/gui-forms
~/.local/bin/m4build -- bash tools/sequence_checks/compare.sh "$baseline" "$release"
~/.local/bin/m4build -- bash tools/sequence_checks/growth.sh "$baseline" "$release"
```

The growth run writes `.build/sequences/growth.csv`. Each process reports
the median of eleven samples. The cold columns describe a separate first
fill, including for the reuse rows. Peak bytes count simultaneously live
heap requests, excluding allocator rounding, inline slots and the common
input. Relocation counts existing element bytes transferred during growth
or flattening. Standard vector requests follow observed capacity changes.
STXlib grants are cross-checked with its vocabulary counter. A bulk call
has no individual append timing. Individual clock samples include timer
noise and scheduling. They provide observations only, never a time bound.

For the single-threaded vector publication experiment, use the same
baseline and release paths as above. This runs ASan, UBSan and integer
checks before measuring three release processes. The output is
`.build/sequences/publication.csv`.

```sh
~/.local/bin/m4build -- bash tools/sequence_checks/publication.sh "$baseline" "$release"
```

The I/O window and ticketed lane experiment uses the same build paths.
The script checks sanitizer and release configurations and writes
`.build/sequences/io_window.csv`.

```sh
~/.local/bin/m4build -- bash tools/sequence_checks/io_window.sh "$baseline" "$release"
```

After the supervised library checks, build all pinned sanitizer consumers
and run unfiltered CTest against a fresh pack with the same paths.

```sh
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/sequence_checks/consumer.py "$baseline" "$workspace" --full
```

The separate workspace holds full-build.log, full-tests.log and full-tests.xml.

## M4 host checks

Use the existing sanitizer workspace for this checkout. First sync the
matching gui_forms_tests checkout with m4build -- pwd and set tests to the
mirror it prints. Run from the gui_forms root. The graph supplement exits
nonzero on outstanding callback or exception findings. It leaves the Linux
ledger and baseline intact. Run timing separately on an idle M4.

```sh
workspace=/Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136
tests=<the gui_forms_tests mirror that m4build -- pwd printed>
~/.local/bin/m4build -- bash tools/host_audit/run.sh "$workspace"
~/.local/bin/m4build -- env PATH=/opt/homebrew/bin:/usr/bin:/bin /opt/homebrew/bin/python3 -B tools/host_audit/relink.py "$workspace" "$tests"
~/.local/bin/m4build -- env PATH=/opt/homebrew/bin:/usr/bin:/bin /opt/homebrew/bin/python3 -B tools/host_audit/probe.py "$workspace" "$tests"
```

The graph and the negative scheduler compiles use .build/host-audit in the
mirror. The relink helper only replaces the listed archive members in fresh
copies for this change. It assumes the remaining objects match the checkout
and the layout is unchanged. The probe uses a temporary instrumented copy
of the view source and writes cost-new.log and caret-new.log. The timing
run succeeds only if both experiments accept all four intervals.

Preview availability (PublicationGate, FramePublication, LiveSurfacePacer)
is covered by gui_forms_tests' gui_forms_publication_tests and the pacer
tests, which replace the standalone FrameUpdate check.

For the attachment pilot on the M4, use the host audit compile database
above. Rebuild the isolated members after header edits with
`~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/attachment.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136 refresh suite`.
From the same checkout, index ownership sites with
`python3 -B tools/host_audit/ownership.py > /tmp/forms-ownership.csv`.
Run the syntax-only conversion sample with
`~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/conversion_cost.py`.
For the optimized pilot, rebuild `gui_forms_core` in the isolated
`attachment-opt/build` below that M4 workspace, then substitute `optimized`
for `refresh suite`. This configuration keeps checked borrows and the
existing instrumented STX dependencies.

For SVG and CSS layout checks use the host audit database above. Sync
the sibling stx worktree first by running `~/.local/bin/m4build -- pwd`
there. For this pair of checkouts the returned directory is the sibling
`stx-23523073032d` on the M4. Use the actual path if the mirror changes.
Run in gui_forms:

```sh
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/svg.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136 ../stx-23523073032d/stx_svg icons
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/svg.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136 ../stx-23523073032d/stx_svg bench
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/svg.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136 ../stx-23523073032d/stx_svg replay
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/flex.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136 suite
```

The SVG benchmark rebuilds the pinned reader from the sanitizer cache and
the candidate at O3 against the same STXlib. Run these commands serially.
The layout and SVG probes are isolated relinks. A regular build of this
pair needs `-DFETCHCONTENT_SOURCE_DIR_GUI_FORMS_STX=/absolute/path/to/stx`
and a fresh package until the new reader is published and pinned. Rebuild
C++ consumers together with the layout records.

For the valid XML timing pass, sync stxlib and stx with
`~/.local/bin/m4build -- pwd` in each checkout. In gui_forms use

```sh
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/xml_perf.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136 ../stxlib-0fccd0572158 before parser after checked surface
```

The original STXlib mirror snapshot is `.build/xml-before-6790bc26`
under the stxlib mirror. The Forms reference is
`.build/xml-perf/form_model.cpp` under the Forms mirror. On a new machine,
stage the reference checkout's include and src trees and run the
`save-reference` mode once against the original form model. The `parser`
mode links the updated XML code with the original Forms builder. The
`after` and `checked` modes use the current pair. The `surface` mode
checks the bounded objects' imports.

For the valid JSON reader timing pass, sync the sibling `stx` and `stxlib`
checkouts with `~/.local/bin/m4build -- pwd` in each. Then run from this
checkout

```sh
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/json_perf.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136
```

The baseline adapter was captured once in the isolated M4 mirror with the
same command followed by `save`. The script compares it against the current
adapter and the pinned STX JSON document. Its inputs are generated valid
documents and three repository JSON files. It checks equal value tree
fingerprints. This is a timing pass, not a substitute for the JSON suites.

For the bridge control pilot run these from the Forms checkout. The demo
uses the installed Mac and Windows SDKs on the M4. The checked gauge
probe compiles current source against the host audit workspace above.

```sh
~/.local/bin/m4build -- bash examples/bridge_touch/m4.sh both
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/gauges.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136
```

The demo's --check is an offscreen simulation. Physical touch must be
verified separately. The optional stage-mac.sh stages a signed local
Helm Dial application on the M4 desktop only when no such app exists.

For the paint cost comparison use the isolated M4 compile database above.
Save the original LCD, bitmap and stock icon sources once with the first
command before applying the patch. The second command uses that snapshot.
The reference directory on this M4 already exists.

```sh
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/paint_cost.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136 save
~/.local/bin/m4build -- /opt/homebrew/bin/python3 -B tools/host_audit/paint_cost.py /Volumes/Storage/gui_forms_integration/codex-forms-8e714b3ce136 before after checked
```

The valid fixtures compare binary output at O3 and with address and
undefined behaviour sanitizers. The executor probe uses the Skia link
settings and compares its palette output directly to Bitmap::adjusted.
