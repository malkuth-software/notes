# MIR baseline: how the GUI.Forms ecosystem builds, caches and reuses today

Research study for MIR (2026-12-23). Read-only: files, text search, read-only `gh`, and one read-only
`ssh linux_build ls/du/cat` of the tapeout entry records. Nothing was built, run or changed.
"Measured" means a number from a run log, a release listing, a cache listing or an entry record,
with its source. "Stated" means a number written in a plan or doc. "Estimate" is marked as such.

## Sources and their heads

| Source | Head / state read |
|---|---|
| `~/Developer/work/windows-stx/template_harness` | b2c2c01a8a2e (claude/fold-2026-12-22, 2026-12-22) |
| `~/Developer/work/windows-stx/gui_forms` | d89ec800fb36 (claude/callback-failed, 2026-12-21) |
| `~/Developer/work/windows-stx/gui_forms_tests` | be0df9e5e143 (claude/fold-2026-12-22, 2026-12-22) |
| `~/Developer/work/windows-stx/stxlib` | 1fdfc66d5d3b (claude/fold-2026-12-22, 2026-12-22) |
| `~/Developer/work/windows-stx/stx` | d90ba7fc161f (claude/fold-2026-12-22, 2026-12-22) |
| `~/Developer/work/checkpoint/gui_forms_devkit` | a6a2dc31516e (claude/fold-2026-12-22, 2026-12-22) |
| `~/Developer/work/fix-5-6/build/template_harness` (tapeout code) | 07d3660ec223 (claude/fix-5-6-build, 2026-12-23) |
| `~/Developer/work/fix-5-6/build/gui_forms` | 5931abd8eb83 (claude/fix-5-6-build) |
| `~/Developer/work/paths/projects` (desks) | 58ef901f (2026-12-23) |
| `~/Developer/work/tapeout/PLAN.md`, `~/Developer/work/linux-build/PLAN.md` | not in git; mtimes 2026-12-23 02:57 and 03:54 |
| NUC `~/tapeout/cache{,-fix56}/entries/*/record` | read 2026-12-23 evening |

Runs read through `gh` (all `malkuth-software/*`): gui_forms 50880242871 (PR #547, tree 971511d1),
50908772044 (the main push of the same tree, 37ec230e); gui_forms_tests 50914217785; stxlib
51420293876, 51431011560; stx 51473737661, 51473737594; gui_forms_devkit 48115160517 (last green
lockstep), 50913269053; template_harness 47811588282 (bootstrap proof); plan-paint 47926549568.
Job logs of gui_forms and gui_forms_tests jobs were downloaded to the scratchpad and grepped for
ccache statistics and Ninja edge counts.

---

## 1. The dependency chain and its pins

```
toolchain-cache (LLVM gf1 pkg, lld, runtimes)   LLVM release archives (GitHub), Kitware/ninja/ccache zips
        │ harness/toolchain.lock, harness/windows_toolchain.json
        ▼
template_harness ──harness.lock──▶ stxlib, stx, gui_forms (and every app; devkit carries a vendored copy)
stxlib ──stx/stxlib.lock──▶ stx ──gui_forms/stx.lock──▶ gui_forms
gui_forms ──release test-cache-<sha>, pinned by gui_forms_tests/gui_forms.lock (commit + SHA-256 per archive)──▶ gui_forms_tests
gui_forms ──release build-<sha> (SDK per platform), resolved by devkit.toml (major + floors)──▶ gui_forms_devkit
gui_forms ──commit pins (four different file formats)──▶ plan-paint, swiftedit, games (PlaySuite), books (Pocket Library)
gui_forms main push ──repository_dispatch gui-forms-advanced──▶ devkit lockstep.yml
```

| Link | Pin file | Identity pinned | Fetched by | Cite |
|---|---|---|---|---|
| harness → stxlib, stx | `harness.lock` | template_harness commit (40 hex), both at a778bdf5 | `.github/actions/harness-checkout` in CI; `harness/lock.py checkout` locally | stxlib/harness.lock, stx/harness.lock |
| harness → gui_forms | `harness.lock` | commit e0efe2eb | same; tools/*.py are forwarding shims to harness/ | gui_forms/harness.lock; docs/building/template-harness.md |
| stxlib → stx | `stxlib.lock` | STXlib commit f04c79db | stx `cmake/Stxlib.cmake` FetchContent at configure | stx/stxlib.lock (tail) |
| stx → gui_forms | `stx.lock` | stx commit 535cbdc5; it is the only pin for stx **and** STXlib | gui_forms `cmake/Stx.cmake` builds the "stx package" at configure when its stamp (stx commit, recipe, compilers, flags) changes; CI restores it from Actions cache `gui-stx-package-v1-<platform>-<compiler>-<digest>` (5–6 MB) | gui_forms/stx.lock; docs/building/index.md "Third-party dependencies"; gh cache list |
| gui_forms → tests | `gui_forms_tests/gui_forms.lock` | gui_forms commit 37ec230e **plus SHA-256 of each of 10 archives** (5 platforms × normal/programs) | `tools/fetch_test_cache.py` downloads `test-cache-<commit>` assets, checks the digest, unpacks to `.cache/test-cache/<commit>-<platform>`; `tools/update_lock.py` moves the pin | gui_forms_tests/gui_forms.lock, tools/fetch_test_cache.py |
| gui_forms → devkit (CI) | `devkit.toml` | not a commit: `major = 1`, `minimum = "1.0.6"`, `minimum_revision = fcb2638a`, `channel = "main"`, 4 platforms that must all be present | `harness/resolve_gui_forms.py` lists `build-<sha>` pre-releases, takes the newest carrying every platform's SDK | devkit.toml; devkit harness/harness/resolve_gui_forms.py |
| gui_forms → devkit (in-house) | `gui_forms.lock` (new on claude/fix-5-6-build a6834eea) | commit 5931abd8 (local) | `tapeout.app_pin` | queue/claude__fix-5-6-build.md |
| gui_forms → apps | plan-paint `third_party/gui-forms.lock.json` "commit"; swiftedit `ci/dependencies.json` "revision"; games/books `gui_forms.lock` commit | all still df09d23b (2026-12-09) on main | app CI, or `tapeout_app.py` in-house | queue/claude__fix-5-6-build.md, "cascade, in order"; BUILD_ROADMAP.md |
| harness → toolchains | `harness/toolchain.lock` | per-asset SHA-256 and bytes: lld-23.1.7-gf1 (macOS), runtimes rt1 (3 targets), LLVM release archives for Linux x64/arm64, own LLVM packages per host (only macos-arm64 published; Linux/Windows rows `PLACEHOLDER`) | `pinned_lld.py`, `pinned_runtime.py`, `linux_llvm.py`, `pinned_toolchain.py` | template_harness/harness/toolchain.lock |
| harness → Windows tools | `harness/windows_toolchain.json` | LLVM, CMake 4.4.4, Ninja 1.13.2, ccache 4.14.1 zips, size + SHA-256 | `restore_local.py toolchain`, `.github/actions/windows-tools` | windows_toolchain.json |
| example app | `example_app/gui_forms.lock` | release v1.0.1649 source archive + digest | `fetch_sdk.py` builds GUI.Forms **from source** | template_harness docs/ci.md "Why the cold native build still compiles GUI.Forms" |

Observations that constrain MIR:
- The chain is pinned by commit at every link except the devkit, which floats on "newest green
  build-<sha> with all platforms". A pin bump is a commit in the downstream repository, so every
  bump re-validates the downstream tree from its own caches (template-harness.md, "Changing the harness").
- Pins lag: tests pin 37ec230e (2026-12-21); the apps pin df09d23b (2026-12-09); the integrator holds
  stx 490c17e, gui_forms 827057edf locally until stxlib#40 merges (integrator README).
- The devkit vendors a whole copy of the harness (`gui_forms_devkit/harness/harness/*.py`, ~70
  files including `ci_reuse.py`, `compiler_identity.py`, `publish_cache.py`); its last commit is
  "Harness copy: the landing-pad workaround in llvm.cmake". Two copies of the cache logic exist.

## 2. Every cache and prebuilt artifact

### 2.1 Compiler identity (the key under every CI object cache)

`template_harness/harness/compiler_identity.py` emits two digests:
- `identity` = SHA-256 over: SHA-256 of the `clang` **binary**, `ImageVersion` (runner image),
  `platform.machine()`, `clang --version`, `ccache --version`, on macOS the SDK version and the pinned
  ld64.lld tag + program hash, on Linux `ld.lld`'s hash and version.
- `environment` = the same plus `cmake --version`, `ninja --version` and the **whole installed
  package list** (`brew list --versions`, `dpkg-query -W`), or the digest of
  `windows_toolchain.json` on Windows.

Consequence (measured, gh cache list gui_forms): the linux-x64 identity on the NUC container is
`c6c289a3…` (native job), on GitHub's ubuntu-24.04 it is `760a1bd6…` (deployment job). One
repository, one platform, two identities: NUC objects and GitHub objects never meet.
tapeout/PLAN.md line 28: "two hosts never share one, even where their objects are equal".

### 2.2 The CI cache families (gui_forms native.yml via template_harness)

| Cache | Key | Stores | Size (measured) | Where | Consumer check | Invalidated by |
|---|---|---|---|---|---|---|
| Object cache `gui-objects-v2-<platform>-<identity>-<tree>` (restore keys: PR family `…-pr<N>-`, newest for identity, newest for platform) | identity + git tree | `.ccache/` working set (`ci_cache.py evict` keeps used entries) | 109–127 MB per platform (Cache Size lines, job logs 157089532581, 157110400653, 157089532672) | GitHub Actions cache (NUC jobs: local cache server) | ccache's own hash check (`CCACHE_COMPILERCHECK=content`) | any identity change; content of each TU |
| Deployment objects `gui-deployment-objects-v1-<platform>-<identity>-<digest>` | identity + config digest | `.ccache` of the deployment tree (reference arithmetic OFF) | 98–213 MB (gh cache list) | Actions cache, saved by main and PRs | ccache | identity; falls back to native objects, which never hit (0/1038, log 157100332767) |
| stx package `gui-stx-package-v1-<platform>-<identity>-<digest>` | stx.lock, recipe, toolchain file, platform, compiler | built stx + STXlib install | 4.96–5.99 MB | Actions cache | Stx.cmake stamp | stx.lock, recipe, compiler |
| Toolchains: `toolchain-v1-macos-arm64-1f451cec…` (59 MB), `linux-llvm-v1-x64-…` (582–679 MB), `harness-windows-tools-x64-…` (1.24–1.30 GB), `…-arm64-…` (1.18–1.22 GB), `gui-pinned-lld-…` (23 MB) | pin digests | unpacked toolchains | as listed | Actions cache, **duplicated per repository and per PR ref** | SHA-256 of pin | pin change |
| Runtimes `gui-runtimes-v1-macos-arm64-…` (2.7 MB), `gui-linux-runtimes-v1-…` (2.7 MB), `gui-own-runtime-v2-…` (Windows, 19 MB) | identity + recipe | libc++/libc++abi/libunwind or STXlib's Windows runtime | as listed | Actions cache; also toolchain-cache releases rt1 (1.5 MB each) | runtime manifests | recipe, compiler |
| Linux debs `linux-debs-v1-…` | install script + project file digest | .deb packages | 20–127 MB | Actions cache | — | package list |
| Sanitizer ccache | artifact `gui-sanitize-ccache-linux-x64`, 7 days | `.ccache` | — | artifact (crosses branches by `ci_sanitizer_seed.py`) | ccache | — |

Repository totals (gh api actions/cache/usage, 2026-12-23): gui_forms 9.46 GB (68 entries),
gui_forms_tests 9.82 GB (32), stxlib 11.77 GB (89), stx 12.92 GB (34), devkit 1.61 GB, plan-paint
0.11 GB. Four repositories sit at or above GitHub's 10 GB per-repository cap, so entries evict each
other; 1.2–1.3 GB of each is one Windows tool cache per PR ref.

### 2.3 Exact reuse, promotion and carried jobs (template_harness ci_reuse.py, ci_promote.py, ci_main_coverage.py)

- **Exact reuse**: an older successful run of `native.yml` in the same repository whose receipt
  (schema 2, ≤256 KiB, digest checked) names the same tree, identity, environment and platform: restore
  its `gui-forms-cache-<platform>` artifact and test cache, skip the build. Waits up to 30 min for an
  identical running job (docs/building/reusing-ci-caches.md, "What a native job tries").
- **Promotion** on a push to main: match on platform + tree across ≤500 artifacts; copy the tested
  bytes, rewrite only `cache-manifest.json`.
- **Seed**: objects from the first acceptable of ≤8 recent validated archives with the same identity.
- **Carried jobs**: house-style, source-gates, deployment and docs on main accept a merge-group or PR
  receipt of the same tree.

Measured failure: PR #547 run 50880242871 passed native on tree 971511d1; the main push 50908772044
has the same tree (gh api commits: both 971511d15c46…). `ci_promote.py lookup` printed nothing,
the job said "Run 50880242871 … passed … on tree 971511d…; this push takes its work" and then **rebuilt
every platform with ccache**: 1550–1574 ccache calls at 98.4–100% hits, build step 133–309 s, native
jobs 283–549 s (log 157151208061 and siblings). Same tree, five rebuilds.

### 2.4 Published release assets used as caches (gui_forms)

| Release | Assets | Bytes per commit (measured, 37ec230e) | Retained now | Producer | Consumer |
|---|---|---|---|---|---|
| `build-<sha>` (pre-release, main only) | `gui-forms-cache-<p>.tar.gz` ×5 (115–132 MB: `.ccache` + manifest, macOS adds runtime), `gui-forms-runtime-<p>.tar.gz` ×4 (2.7–19 MB), `gui-forms-sdk-<p>.tar.gz` ×5 (158–194 MB), `gui-forms-sdk-manifest.json` | 1,536,752,412 B (15 assets) | 158 releases, 145.3 GB | `publish_cache.py --platform` when each platform's job passes | devkit `resolve_gui_forms.py`; `restore_local.py cache`; template_harness bootstrap |
| `test-cache-<sha>` | `gui_forms_test_cache-<p>[-programs].tar.gz` ×10 (432–518 MB each) + `.sha256` | 4,768,352,537 B (20 assets) | 50 releases, 131.9 GB | `test_cache.py publish` (main and `checkpoint/*`) | gui_forms_tests `fetch_test_cache.py` |
| `v1.0.<n>` | source SDK `gui-forms-sdk-<v>-source.tar.gz` | 55 MB | ~200 | release.yml | template_harness example app (builds from source) |

`prune_cache_releases.py` is said to keep the five newest `build-*` plus pinned ones
(reusing-ci-caches.md, "Publication"); 158 exist, so pruning is not applied or the pinned list is long.
Download counts on build-37ec230e are 0–16 per asset.

**Per main commit GUI.Forms publishes ≈ 6.3 GB** (1.54 + 4.77), of which the test cache — a full copy
of the built tree per platform and kind — is 76%.

The test cache (gui_forms `tools/test_cache.py`, `cmake/TestCache.cmake`): one archive per tested
commit, platform and kind (normal, sanitize, high-integrity, programs, tsan, profile). Holds
`manifest.json` (format, commit and tree, platform, compiler, linker identity), the loader
`GUIFormsTestCache.cmake` (one IMPORTED target per tree target, objects of object libraries
included), `settings.cmake` (initial cache), `source/` (the whole gui_forms tree minus .github),
`build/` (every target file, generated headers, the stx package) and `prefix/` (installed SDK).
Paths are archive-relative; linker recorded by identity. Consumer validation: SHA-256 against
`gui_forms.lock`, unpacked once, renamed into place, reused while the digest matches.

### 2.5 Toolchain releases (malkuth-software/toolchain-cache)

| Tag | Asset | Bytes |
|---|---|---|
| llvm-23.1.7-gf1 | llvm-23.1.7-gf1-macos-arm64.tar.zst (238 MB unpacked) | 45,705,769 |
| lld-23.1.7-gf1 | lld-23.1.7-gf1-macos-arm64.tar.xz | 16,165,856 |
| llvm-runtimes-23.1.7-rt1 | linux-aarch64, linux-x86_64, macos14-arm64 runtimes | 1.52, 1.54, 1.52 MB |

No Linux or Windows own-compiler package is published (toolchain.lock rows PLACEHOLDER); the gf2
compiler with patches 0010–0013 is source only on claude/fold-2026-12-22 (BUILD_ROADMAP.md). Linux CI
uses LLVM's own release archive (x64 1,201,033,408 B; arm64 1,103,662,193 B); Windows CI uses LLVM's
Windows archive (x64 901,266,728 B; arm64 759,984,804 B) plus CMake (54 MB), Ninja, ccache.

### 2.6 ccache settings

CI: `CCACHE_BASEDIR=<workspace>`, `CCACHE_DIR=<workspace>/.ccache`, `CCACHE_COMPILERCHECK=content`,
`CCACHE_SLOPPINESS=pch_defines,time_macros,locale`, `CCACHE_MAXSIZE=2G`; launchers for C, C++ and
ObjC++ (fast-builds.md, "One compiler cache"). Layout is load-bearing: `gui_forms/` and
`.build/native-<p>/gui-forms/` at fixed relative depth or every compile misses. Local: one shared
cache, `max_size=40G` in its ccache.conf. NUC jobs: `CCACHE_REMOTE_STORAGE=file:/gf-cache/ccache`
shared across all jobs and repositories (linux-build/PLAN.md, "Image slimming and shared ccache").
No sccache anywhere.

Proof (fast-builds.md, "What the cache proves", LLVM 22.1.8, M4, 181-TU fixture): cold 52.3 s,
relocated 0 misses 1.0 s, one .cpp 1 miss 0.5 s, one widely-included header **128 of 181** missed
40.9 s, one option 180 missed 49.8 s. The weekly `cache-proof.yml` was cancelled at its limit five
times in a row (runs 45233356342 … 50828686162); last success 43898189296 on 2026-11-16.

### 2.7 The tapeout (in-house path, NUC)

Code: `fix-5-6/build/template_harness/harness/tapeout.py` (944 lines), `tapeout_app.py`,
`tapeout_store.py`. Parts: `tools` (host form compilers, theme check, icon/font tools; per building
host), `sdk` (per target, `--features all`, STXlib and stx inside, C++ runtime), `runtime` (macOS and
Windows C++ runtime from LLVM source).

Key (`spec_of`): SHA-256 of JSON `{recipe: 3, part, target, minimum_system, compiler: {release,
patchset} from the package's toolchain.json, tree: gui_forms git tree}` + for sdk `features`,
`toolchain_file`, macOS file list; Linux adds sysroot.json SHA-256 and a digest of the runtime's files.
The runtime's key instead names git object ids of an explicit file list (`RUNTIME_SOURCES`: for
Windows all of STXlib `include` and `src`). The host is not in the key. `tools` is keyed on the
**whole gui_forms tree** (PLAN line 75: Ninja's record misses globs, file searches and absent files).

Build: one kept folder per part+target (`folder` = key fields minus tree/sources); git checks out the
new commit (writes only changed files), CMake reconfigures (CMakeCache.txt dropped), Ninja rebuilds,
`ninja -t cleandead`; install prefix emptied each time; compiles counted from `.ninja_log`. The
fix-5-6 branch removed ccache, `compare --compiler-cache`, `--trial`, claims/heartbeats and the ssh
store: one host builds everything, its cache *is* the store (queue entries b7e97999, 251fba06).
Store: `~/tapeout/cache/entries/<part>-<target>-<key24>`; prune keeps newest N.

Entry sizes (measured, `du` on the NUC): sdk linux-x64 354 MB, sdk macos-arm64 271–272 MB, sdk
windows-x64 475–476 MB, tools linux-x64 113 MB, runtime 19–23 MB. Kept work folders: sdk macOS 1.1 GB,
sdk Windows 1.3 GB, tools 692 MB, runtimes 262–289 MB.

## 3. Job-to-job and repository-to-repository reuse

### 3.1 Who compiles what for one GUI.Forms change

| Where | Jobs that compile GUI.Forms sources | Configuration | Measured compiles |
|---|---|---|---|
| gui_forms PR | `native` ×4 (×5 on checkpoint/main) | reference arithmetic ON, test cache | 1184–1210 Ninja edges, 1550–1574 ccache calls |
| gui_forms PR | `compile-shard (linux-x64, k/3)` on NUC | build-time tools' objects | 582 / 1081 / 1081 calls, all hits, 137–218 s each |
| gui_forms PR | `deployment-compile-shard` macOS ×3, Windows ×2 (only if deployment cache cold) | deployment | 33–52 s each here |
| gui_forms PR | `deployment-<p>` ×4–5 | reference arithmetic OFF (every first-party compile differs) | 1027–1038 calls; **0–0.4% hits** on GitHub platforms |
| gui_forms PR | `source-gate` stxc ×3, tidy ×2, analyzer ×4 (NUC) | clang front end / AST over the tree | 92–226 s each |
| gui_forms PR/daily | sanitizers, TSan, state-machine gate, exception graph, code integrity, web (wasm) | each its own tree | separate workflows |
| gui_forms main push | all of the above again with ccache hits (promotion missed) | — | 98–100% hits, 133–309 s build steps |
| gui_forms_tests | compile-shards ×3 per platform (×4 Windows) + `tests` per platform | tests only, against the test cache | ≈2,340 test objects per platform (790+777+773 linux-x64), 99.2–99.6% misses |
| devkit lockstep | cache-proof `gui-forms` rows at R **and R-1**, 4 platforms | GUI.Forms rebuilt | 105–245 s at R; 1367–1692 s at R-1 (run 48115160517) |
| NUC tapeout | tools + sdk per target + runtime | `--features all` | 298–1274 tools, 471–1523 sdk |
| apps | Plan Paint imports "verified toolkit compiler cache" and builds 1546–1981 s; PlaySuite and Pocket Library compile GUI.Forms from source (tapeout/PLAN.md line 29) | app config | — |
| template_harness example app | `fetch_sdk.py` builds GUI.Forms from the v1.0.1649 source SDK | — | 17–35 min cold (harness docs/ci.md) |
| Integrator rounds | full `ci_build.py` on NUC (974 s, fix2), RAVEN, formerly M4 | — | integrator-queue line 429 |

So one GUI.Forms commit is compiled, in full or through ccache, in at least: 5 native, 5 deployment,
3 Linux tool shards, 9 gate shards (front end), 2 sanitizer configurations, wasm, the main-push
repeats, 4–8 devkit cache-proof rebuilds, 3–5 tapeout parts, and the integrator's own rounds. Two
configurations (reference arithmetic on/off) mean no object is shared between test and ship builds.

### 3.2 Cascade and lockstep

Order (BUILD_ROADMAP.md): stxlib → stx → gui_forms (+ gui_forms_tests) → template_harness → devkit →
apps; each stage starts from the merged head of the stage before. GUI.Forms main publishes
`build-<sha>` per platform as each passes; `devkit-dispatch` sends `repository_dispatch
gui-forms-advanced {sha, version}`; devkit `lockstep.yml` builds against exactly that build, runs the
cache proof and publishes `gf-<sha>` (packages + devkit cache 9.6–10.6 MB per platform). Devkit
lockstep failed on every dispatch from 2026-12-18 to 2026-12-21 (8 runs listed by `gh run list`);
the last green one is 48115160517 (2026-12-08, 2461 s wall). A local lockstep for developers
(`template_harness/harness/lockstep.py`) keeps one clone, builds once per (commit, target, toolchain,
features) into `cache/lockstep/gui-forms-<commit>-<target>/` with one shared ccache.

## 4. Measured times and sizes

### 4.1 GUI.Forms CI (run 50880242871, PR #547; run 50908772044, main push)

| Job | Runner | PR job | PR build step | main job | Cache hits |
|---|---|---|---|---|---|
| native linux-x64 | NUC | 415 s | 251 s | 466 s (build 283 s) | 1198 edges, hits ~100% |
| native linux-arm64 | GitHub | 206 s | 111 s | 283 s (133 s) | 1570/1570 |
| native macos-arm64 | GitHub | 373 s | 202 s | 389 s (187 s) | 1555/1556 |
| native windows-x64 | GitHub | 448 s | 309 s | 449 s (250 s) | 1541/1565 |
| native windows-arm64 | GitHub | skipped | — | 549 s (309 s) | 1525/1550 |
| deployment linux-arm64 | GitHub | 1258 s | 1127 s | 58 s (carried) | **0/1027** |
| deployment macos-arm64 | GitHub | 2159 s | 2016 s | 62 s | **0/1038** |
| deployment windows-x64 | GitHub | 2398 s | 2204 s | 124 s | **4/1026** |
| deployment linux-x64 | GitHub | 185 s | 61 s | 71 s | 1027/1027 |
| house-style | NUC | 819 s | — | 34 s | — |
| docs | NUC | 527 s | 477 s | 42 s | — |
| publish (linux-x64) | NUC | — | — | 197 s (54 s artifact download, 52 s test-cache publish) | — |

Run walls: PR **8249 s (2 h 17 min)**; the first job (`changes`, on the NUC) queued **2847 s**, so the
NUC queue, not compilation, set the critical path. Main push 1595 s. Cold macOS deployment is stated
as 867 compiles, 31 min, gui_forms #501 34 m 45 s (native.yml comment, lines 1620–1631).

Floor of the ccache approach: with ~100% hits a native build step still costs 111–309 s for ~1200
edges (preprocessing every TU, hashing, linking, installing, the reference examples, packing the test
cache). Uploading the Linux x64 cache artifact took 22–40 s; test-cache publication 24–80 s per job.

### 4.2 gui_forms_tests (run 50914217785, pin 37ec230e)

| Job | Time | Step | ccache |
|---|---|---|---|
| compile-shard linux-x64 1/2/3 | 599 / 546 / 587 s | compile 512 / 467 / 486 s | 4/790, 4/777, 6/773 hits |
| compile-shard linux-arm64 ×3 | 522–542 s | 410–439 s | — |
| compile-shard macos-arm64 ×3 | 733–969 s | 680–895 s | 5/779 hits |
| compile-shard windows-x64 ×4 | 1027–1192 s | 936–1127 s | 3/707 hits |
| tests linux-x64 | 682 s | build+run 490 s; ctest 249.56 s, 931 tests | 1033/1320 |
| tests macos-arm64 | 1123 s | build+run 995 s; ctest 387.45 s, 934 tests | 792/1330 |
| tests windows-x64 / linux-arm64 | 823 / 491 s | 704 / 405 s | — |

Wall 2423 s. Each shard uploads its `.ccache` as an artifact of 960,470,168–976,261,272 B (≈1 GB per
shard; ~11–13 GB per run, estimate from 12–13 shards). Fetching the pinned test cache took 20–30 s per
job (~436–518 MB each). The tests' object cache is keyed `gui-tests-objects-v1-<p>-<identity>-<gui_forms
commit>-`, saved only off pull requests; the newest entries for the current identities are absent
(the main entries in the cache list are from 2026-12-08 under older identities), so each pin move and
each PR starts cold.

### 4.3 NUC tapeout entries (records on the NUC; times = finished − started)

Old regime (with ccache, work folder named after the key), `~/tapeout/cache`, 2026-12-23 04:24–08:04 UTC:

| Entry | Seconds |
|---|---|
| tools linux-x64 449dbaab / 98053eb0 | 928 / 837 |
| sdk macos-arm64 7e726214 | 1277 |
| sdk linux-x64 1511ae15 | 1247 |
| sdk windows-x64 d45ad9b8 | 2415 |
| tools 53c9b2f1 + sdk macos 97fefc66 after a new gui_forms commit | 2351 + 2557 = **4979** (PLAN line 66) |

Kept-folder regime (fix-5-6), `~/tapeout/cache-fix56`, 2026-12-23 11:21–18:45 UTC:

| Order | Entry | Seconds | Files compiled |
|---|---|---|---|
| 1 | tools linux-x64 ba840a8c (fresh) | 828 | 1274 |
| 2 | runtime macos-arm64 4ea0fe86 | 55 | 83 |
| 3 | sdk macos-arm64 dd86c0fd (fresh) | 1233 | 1523 |
| 4 | tools e28e6484 (next commit) | 428 | **298** |
| 5 | sdk macos-arm64 9621bade (next commit) | 794 | 471 |
| 6 | runtime windows-x64 d4fc82fd | 57 | 138 |
| 7 | sdk windows-x64 bc00172b (fresh) | 1161 | 1516 |
| 8 | tools 51896ad4 | 742 | 743 |
| 9 | sdk macos-arm64 2cbc7f4d | 1138 | 953 |
| 10 | runtime windows-x64 fb9b74d2 (STXlib change) | 44 | 138 |
| 11 | tools 7703fdc4 | 457 | 333 |
| 12 | runtime windows-x64 f077b434 | 42 | 138 |
| 13 | sdk windows-x64 1570dfbd | 1071 | 943 |

These match the queue's "36 min fresh, then 20 min: SDK 471 of 1523 files" (1+2+3 = 2116 s; 4+5 =
1222 s) and "Windows entry 20 min" (6+7 = 1218 s). The "host tools recompile 298 files per GUI.Forms
commit (7 minutes)" of the coordinator's README is entry 4. Machine load during these is not recorded.

### 4.4 Other repositories and consumers

| Measurement | Value | Source |
|---|---|---|
| STXlib PR CI wall | 3221 s; longest jobs tsan-2 1264 s, asan 1167 s (queued 2035 s on NUC), tsan-1 1160 s, linux-musl 990 s, census 888 s | run 51420293876 |
| STXlib main push (carries PR caches) | 106 s | run 51431011560 |
| stx_skia profiles PR | 1090 s (Windows 1074 s, NUC 615 s) | run 51473737594 |
| stx_vorbis PR | Windows 312 s, others 78–119 s | run 51473737661 |
| devkit lockstep (green) | 2461 s wall; devkit build linux-x64 1056 s of which devkit-setup 922 s; other platforms 143–542 s | run 48115160517 |
| devkit cache-proof: GUI.Forms at R from R's cache | 105 s linux-x64, 123 s linux-arm64, 196 s macOS, 245 s windows | run 48115160517 |
| devkit cache-proof: GUI.Forms at R-1 from its cache | 1563 s linux-x64, 1367 s linux-arm64, 1663 s macOS, 1692 s windows | run 48115160517 |
| devkit app build against SDK | 32–228 s build step | run 48115160517 |
| Plan Paint main push | 3878 s wall; app builds 1546–1981 s, packaging 219–298 s | run 47926549568 |
| template_harness bootstrap of gui_forms from nothing | ubuntu 535 s (first 32 s, full with smoke 321 s, again 138 s); macOS 284 s; Windows 349 s | run 47811588282 |
| bootstrap file_manager macOS (cold) | 2170 s (full 1911 s) | run 47811588282 |
| app bootstraps (books, games, swiftedit, plan-paint) | 48–90 s | run 47811588282 |
| local GUI.Forms ci_build.py on NUC | 974 s | integrator-queue-2026-12-21.md line 429 |
| tapeout macos-arm64 (round r2) | 1881 s (tools 742 s/743, sdk 1138 s/953) | integrator-queue line 427 |

### 4.5 Translation units

| Tree | Count | Source |
|---|---|---|
| gui_forms tracked C/C++/ObjC sources / headers | 1194 / 1575 | `git ls-files` |
| gui_forms native CI tree | 1184–1210 Ninja edges; 1550–1574 ccache calls | job logs |
| gui_forms deployment tree | 1175–1196 edges; 1026–1038 compiles | job logs |
| gui_forms build-time tools | 582 + 1081 + 1081 calls in three shards (overlapping) | job logs |
| tapeout tools / sdk macOS / sdk Windows / runtime | 1274 / 1523 / 1516 / 83–138 | NUC records |
| gui_forms_tests sources / compiled objects per platform | 894 files / ≈2,340 objects; tests job 2481–2681 edges | `git ls-files`; logs |
| stxlib / stx sources | 738 / 438 (stx_skia 645 of stx's files) | `git ls-files` |

### 4.6 The CI budget (owner rules, template_harness docs/ci.md "The CI budget")

A run takes 30 min or less; over 50 min is a problem; a test takes 1 min or less; fix by
splitting, clustering or caching, never by raising a limit; no reruns to green; count runs.
`harness/test_ci_budget.py` fails any workflow timeout over 50 min (gui_forms_tests has one
`timeout-minutes: 120` at tests.yml line 1009). Against it: the gui_forms PR run (137 min), Plan Paint
(65 min), STXlib PR (54 min) and the tests run (40 min) are over 30; the cold deployment jobs (19–37
min) and Windows test shards (17–20 min) are single jobs near or over half the run budget.

## 5. December 2026 speed-up work

| Work | What changed | What it measured |
|---|---|---|
| NUC as CI host (linux-build PLAN, 2026-12-13) | Org runner group `gf-nuc`, 2 just-in-time slots, rootless podman `gf-ci-runner-cache:24.04`, org variable `LINUX_X64_RUNNER=gf-nuc` routes same-repository linux-x64 jobs to the NUC; `CI_FREEZE=1` skipped GitHub-hosted jobs | first real jobs 2026-12-13 08:25 |
| Local Actions cache | runner DLL patched so `actions/cache` talks to `gf_cache_server.py` on :8790; v2 service; per-repo, per-ref scope; LRU 12 GiB; `/srv/gf-cache` 16 GB tmpfs persisted every 10 min | REST-API tools (`ci_cache.py` reuse, promotion, prune) do not see it (open risk) |
| Shared ccache on NUC | `CCACHE_REMOTE_STORAGE=file:/gf-cache/ccache`, `CCACHE_BASEDIR` = job workspace | — |
| Git mirror generations (2026-12-21) | `/srv/gf-mirror`, refreshed every 15 min by hard-linked generations, pinned per slot, borrowed through alternates (`init.templateDir`) | fixed the devkit `bad tree object` clone failure |
| Toolchain out of the image (stated) | LLVM ~3.5 GB as a read-only volume keyed by toolchain.lock; trimmed prefix ~2.75 GB; image store in RAM, archives ~316 MB | — (job logs still restore the 582 MB `linux-llvm-v1` Actions cache, log 157110400653) |
| Tapeout (claude/tapeout, 2026-12-22) | one tapeout of GUI.Forms per target on the NUC inherited by every app; key without host | 4979 s per macOS entry after one commit (PLAN line 66) |
| Tapeout ccache (2026-12-23) | 40 GB ccache per host, direct mode off, fixed work folder, runtime as own part | not measured; then removed |
| claude/fix-5-6-build (2026-12-23) | kept folder per part+target, git checkout + Ninja; no ccache, no store, no compare; prune newest N; `.ninja_log` compile counts; app build folders kept; app in-house scripts build every target and make a missing tapeout | macOS fresh 2116 s → next commit 1222 s (SDK 471/1523); Windows 1218 s; tools 298 files 428 s |
| Compile shards (gui_forms, tests) | split cold compiles across 2–4 jobs whose ccache a later job merges | tests shard artifacts ≈1 GB each |
| Merge-queue carry (ci_main_coverage, ci_promote) | main carries PR results | measured to fail for native on #547 |
| Byte test (2026-12-22) | linux-x64 and macos-arm64 Galleries built on M4 and NUC are byte-identical (needs compiler patch 0013) | equivalence-by-bytes memory; tapeout PLAN line 25 |

## 6. Local developer and outsider workflows

**Contributor (template_harness bootstrap):** `sh template_harness/bootstrap.sh --workspace DIR
--project gui_forms` → bootstrap.py: (1) clone the product, check its harness.lock commit out at
`DIR/template_harness`; (2) clone notes; (3) `--in-house` only: the private projects repository; (4)
`restore_local.py`: toolchain, newest usable `build-<sha>` cache and runtime (or build the runtime),
write `.ci/local-build-env.sh`/`.ps1`, name what will miss; (5) the smoke build. Measured from nothing on
GitHub workers: 284–535 s for gui_forms (run 47811588282). Downloads (measured sizes): gui_forms repo
197 MB (GitHub `size`), harness 2.7 MB, cache 115–132 MB, runtime 2.7–19 MB, toolchain (macOS 45.7 MB +
lld 16.2 MB; Linux 1.10–1.20 GB release archive; Windows 0.81–0.96 GB of zips), and stx/STXlib fetched
by CMake at configure (repos 26 MB and 17 MB) unless the stx package is restored. Local hits on CI's
cache are not expected: `CCACHE_COMPILERCHECK=content` and the SDK path outside `CCACHE_BASEDIR`
differ per machine (fast-builds.md, "The loop").

**New app (`new_app.sh`):** eight steps: names; add `projects/APP.toml` to template_harness and push
(that commit is the pin); create the app repository from `templates/app/`; notes branch; projects
desks and seats; `bootstrap.py --in-house`; first verify (plugin validate, house style, lifetime);
starter prompt. It pushes to three org repositories; it is an insider's tool.

**Outsider (gui_forms docs/user/get-started.md):** needs Git, Python ≥3.11, CMake ≥3.25, Ninja, ccache
and, on macOS and Linux, LLVM 23.1.7 on PATH (Windows: the build restores LLVM). Steps: (1) `git clone
gui_forms_devkit` (8.1 MB repository); (2) `sh gui_forms_devkit/harness/bootstrap.sh new-app
hello_forms --license mit`; (3) `cd hello_forms && python3 build.py --jobs 4`, which resolves the pin to
a `build-<sha>`, downloads and checks `gui-forms-sdk-<p>.tar.gz` (158–194 MB), unpacks it at
`.sdk/gui-forms-sdk`, builds the C++ runtime once on macOS/Linux, writes the environment, configures,
builds the app and runs its tests; a CMake build guard stops if GUI.Forms would be compiled; (4) run.
Three commands after the prerequisites. Time: **not measured end to end**; the coordinator's desk lists
"A cold build of an outsider's program on Shadow has never been tried". Proxies: devkit app build
against the SDK 32–228 s (run 48115160517); runtime builds 1–2 min macOS, under 1 min Linux (harness
docs/ci.md).

**Insider local builds:** the M4 is off limits; the integrator builds on the NUC over ssh
(`~/fix56/*.sh`, `setsid nohup`), on RAVEN by scheduled task; SushiBuild runs one build per `.sushi`
root and returns one result block; SushiCI watches PR jobs and fixes known small classes. Neither
caches anything; they serialize use of the build hosts. NUC CI and integrator rounds must not overlap
(integrator README); overlap cost stxlib#40's census its 20-min limit twice.

## 7. The NUC build environment

Host (linux-build/PLAN.md): NUC 11 i7, 8 threads, 61 GiB RAM, 4.5 TB rotational SMR disk, Ubuntu
26.04.1, host clang 21.1.8 (not used for products), `~/build-ram` 24 GiB tmpfs, user `fable` (sudo),
CI user `gfci` (no sudo).

CI job container: `localhost/gf-ci-runner-cache:24.04` = ubuntu:24.04 (glibc 2.39), clang 23.1.7
installed by `linux_llvm.py`, CMake 3.28, Ninja 1.11, ccache 4.9, Python 3.12, gh, rsync, actions/runner
2.339.0; 2 slots (`gf-runner@1`, `@2`), each one job in a fresh container with 4 CPUs, 24 GB memory,
the work folder on disk (not tmpfs, which would count against memory), `--init`; mounts: the shared
ccache at `/gf-cache/ccache`, the git mirror read-only at `/gf-mirror` with alternates, the local
Actions cache via `ACTIONS_RESULTS_URL`. Labels `self-hosted, linux, x64, gf-nuc`; same-repository events
only; no secrets beyond `GITHUB_TOKEN`; `vm.mmap_rnd_bits=28` for TSan. Workspace path
`/home/runner/actions-runner/_work/<repo>/<repo>` (job logs).

Tapeout runs on the host as `fable`, outside the containers: `~/tapeout/{src (bare mirrors), tree,
cache, cache-fix56, sysroots, runtimes, llvm, store}`, config `~/.config/template_harness/tapeout.toml`.

What a build there may assume: x86-64 Linux, glibc 2.39 inside the container, the pinned LLVM 23.1.7
(release archive in CI; the project's own gf1/gf2 package with `toolchain.json` for tapeout), at most 4
cores and 24 GB per CI job (8 threads for the whole host, shared by 2 CI slots, integrator rounds,
tapeout and the Priroda session), a persistent shared ccache, a persistent local Actions cache of 12 GiB,
a local git mirror of every org repository's main and tags, a slow rotational disk, no Apple SDK
(macOS builds use STXlib's generated declarations), and the sysroots it holds (linux-x64; no linux-arm64
sysroot; LLVM source archive missing for macOS/Windows runtimes per tapeout PLAN).

---

## The numbers to beat

| Scenario | Current time | Current bytes moved | Source |
|---|---|---|---|
| GUI.Forms PR, one commit, all CI to green | 8249 s wall (2847 s of it waiting for the NUC) | restores 109–127 MB objects + 59 MB–1.3 GB toolchain per job; uploads incl. ~120 MB cache artifacts | gui_forms run 50880242871 |
| Same tree on main after merge | 1595 s; every native platform rebuilt via ccache (133–309 s build step) | publishes 6.3 GB (build 1.54 GB + test cache 4.77 GB) | run 50908772044; releases build-/test-cache-37ec230e |
| Warm rebuild, unchanged sources, per platform (~1200 edges, ~100% ccache hits) | 111–309 s build step; 206–549 s job | 109–127 MB in | job logs 157089532554/581/672, 157151207896 |
| Cold GUI.Forms deployment tree, GitHub runner | 1127 s linux-arm64, 2016 s macOS, 2204 s windows-x64 (≈1030 compiles) | 98–213 MB cache saved | run 50880242871 |
| GUI.Forms rebuilt one commit later from the previous commit's cache (GitHub) | 1367–1692 s | 115–132 MB cache in | devkit run 48115160517 |
| Tests for one gui_forms pin (4 platforms) | 2423 s wall; ≈2,340 test objects per platform recompiled; ctest 250–388 s | ≈470 MB test cache in per job; ≈1 GB ccache artifact out per shard | gui_forms_tests run 50914217785 |
| Tapeout macOS from empty on the NUC (tools + runtime + SDK) | 2116 s (1274 + 83 + 1523 files) | entry 272 MB + tools 113 MB written | NUC records, cache-fix56 |
| Tapeout macOS after one GUI.Forms commit | 1222 s (tools 298 + SDK 471 files); a later commit 1880 s (743 + 953 files) | same | NUC records |
| Tapeout Windows | fresh 1218 s (runtime 138 + SDK 1516 files); after later commits 1113 s (138 + 943) | entry 476 MB | NUC records |
| Host tools after any GUI.Forms commit | 428–742 s (298–743 files) | 113 MB | NUC records; coordinator README |
| Old tapeout regime, one macOS entry after a commit | 4979 s | — | tapeout PLAN line 66 |
| Contributor bootstrap of gui_forms from nothing | 284 s macOS, 349 s Windows, 535 s Linux (GitHub workers) | ≈0.4 GB (macOS) to ≈1.5 GB (Linux, Windows): repo + cache + toolchain | template_harness run 47811588282; asset sizes |
| Outsider app from nothing via devkit | not measured; app build against SDK 32–228 s | SDK 158–194 MB + toolchain (Linux 1.1–1.2 GB if not installed; Windows 0.8–0.96 GB) | get-started.md; devkit run 48115160517 |
| An app's CI (Plan Paint main) | 3878 s wall; builds 1546–1981 s | — | plan-paint run 47926549568 |
| STXlib PR CI | 3221 s wall | 14–72 MB ccache per config | stxlib run 51420293876 |

## Where current reuse fails

1. **Identity is the binary and the machine, not the semantics.** The compiler identity hashes the
   clang binary, runner image version, ccache version and the whole package list; NUC and GitHub
   linux-x64 jobs of one repository get different identities (`c6c289a3…` vs `760a1bd6…`), so their
   objects never meet, and a runner-image update makes every cache cold.
2. **Two configurations of one tree.** Reference arithmetic ON (tests) and OFF (shipping) changes every
   first-party compile: the deployment tree is compiled from nothing on each GitHub platform per PR
   (0–0.4% hits; 19–37 min), and the tapeout compiles a third configuration (`--features all`).
3. **Same tree, rebuilt anyway.** The main push of PR #547's exact tree promoted nothing and rebuilt
   five platforms through ccache; ccache's floor (preprocess every TU, link, install, pack) is 111–309 s
   per platform even at 100% hits.
4. **Whole-commit keys downstream.** gui_forms_tests keys its objects on the gui_forms commit, saves them
   only off PRs and has no current entries: 99.2–99.6% misses, ≈2,340 test objects per platform per run,
   and ≈1 GB ccache artifacts per shard to stitch shards together.
5. **Coarse invalidation on the in-house path.** The tapeout's tools are keyed on the whole gui_forms tree
   (298–743 files per commit, 7–12 min); a kept Ninja folder still recompiles 471–953 SDK files per commit
   because one header fans out (the cache proof: one header missed 128 of 181 TUs); the Windows runtime
   (138 files) rebuilds on any STXlib `src/` or `include/` change (three times on 2026-12-23).
6. **Artifacts are whole snapshots, never deltas.** 6.3 GB per main commit (test cache 4.77 GB: the whole
   built tree per platform and kind); 158 `build-*` (145 GB) and 50 `test-cache-*` (132 GB) retained;
   tapeout entries are whole installs (272–476 MB each).
7. **Toolchains copied per repository and per ref.** 1.2–1.3 GB Windows tool caches and 0.6–0.7 GB Linux
   LLVM caches repeat in every repository and PR ref; gui_forms, tests, stxlib and stx are at 9.5–12.9 GB
   against GitHub's 10 GB cap and evict each other.
8. **Contention, not compute, sets the PR's critical path.** Two 4-CPU slots on an 8-thread NUC that also
   hosts integrator rounds and tapeout: a 47-minute wait before the first job, a census cancelled at its
   20-minute limit twice, four tests over their 60 s cap beside a CI job.
9. **The cross-repository proofs are red.** The weekly cache proof has been cancelled at its limit five
   times since 2026-11-16, the devkit lockstep has failed every dispatch since 2026-12-18, and the apps
   still pin a 2026-12-09 GUI.Forms; the example app and PlaySuite/Pocket Library build GUI.Forms from source.
10. **Two copies of the cache logic.** The devkit vendors the harness's `ci_reuse`, `compiler_identity`,
    `publish_cache` and friends; GitHub REST-based tools (`ci_cache.py`, promotion, prune) do not see the
    NUC's local cache.
11. **Local and CI caches are disjoint by design** (`CCACHE_COMPILERCHECK=content`, SDK paths outside the
    base directory): a developer's machine does not inherit CI's work, and a Mac and the NUC never share a
    ccache (tapeout PLAN decision 6).

## What a cold consumer must download today

**An outsider building an app with the devkit** (get-started.md; sizes measured):

| Item | Bytes | Note |
|---|---|---|
| gui_forms_devkit clone | ~8.1 MB repository | includes the vendored harness |
| `gui-forms-sdk-<platform>.tar.gz` from a `build-<sha>` | 158,475,265 (macOS) – 194,255,395 (windows-x64) | SHA-256 checked, unpacked to `.sdk/` |
| LLVM 23.1.7 | macOS: own gf1 package 45,705,769 (238 MB unpacked) + lld 16,165,856; Linux: LLVM release archive 1,201,033,408 (x64) / 1,103,662,193 (arm64); Windows: 901,266,728 (x64) / 759,984,804 (arm64) + CMake 54,400,562 + Ninja + ccache | outsider supplies it on macOS/Linux ("on PATH"); Windows restores it |
| C++ runtime | 1.5 MB published (rt1) or built locally (1–2 min) | Windows own runtime ~19 MB |
| Prerequisites | Git, Python ≥3.11, CMake ≥3.25, Ninja, ccache | not downloaded by the tooling |

**A contributor building GUI.Forms itself** additionally: the gui_forms repository (~197 MB), the
harness at its pin (~2.7 MB), the notes repository, `gui-forms-cache-<platform>.tar.gz` (115–132 MB),
`gui-forms-runtime-<platform>.tar.gz` (2.7–19 MB), and stx (~26 MB) plus STXlib (~17 MB) fetched and
built by CMake at configure unless a stx package is restored.

**The gui_forms_tests CI per platform**: one test cache of 436–518 MB (plus the `programs` kind of the
same size where used), the toolchain, the runtime, and no usable object cache.
