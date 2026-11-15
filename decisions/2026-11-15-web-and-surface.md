# Emscripten family and the appliance surface interface (2026-11-15)

Asked after the GUI.Forms coordinator's request for its web host
(`desks/coordinator/queue/claude__cp34-web-host.md`, claude/cp34-web-host).

## 1. An Emscripten platform family

GUI.Forms' web host needs from STXlib: clocks; a file system (MEMFS, IDBFS
or OPFS) with a close hook; threads (the pthread pool, limits reported as
capabilities); the allocator; entropy; environment; fail-fast; SIMD128; page
protection.

Options: in 1.0 after M3 (recommended); after 1.0; not planned.
**Answer: in 1.0, after M3.** sc1 writes it as one more hosted family.
Building it needs emsdk on the M4; that installation is a download asked
separately (file, source, size) when the code is ready to build.

## 2. A surface interface for the appliance

GUI.Forms asks for an interface matching its SurfaceHost (one surface, input
events, present), driven by GUI.Forms' shared in-surface window manager:
the framebuffer host GUI.Forms had proposed for after 1.0.

Options: after 1.0 (recommended); in 1.0 (M4).
**Answer: in 1.0 (M4).** sb2 adds it to the appliance image. This revises
choice 17 (display and input: FreeBSD's stock interfaces only) for 1.0: the
foreground target can also be driven through the surface interface.

## Emscripten family hand-in (sc1, claude/interfaces-emscripten 94daa39)

- **Pointer width (owner): wasm32.** (wasm64 was recommended: STXlib's types
  and proofs assume 64-bit; memory64 support in Safari and node unconfirmed.)
  STXlib on the web builds as wasm32, after an audit that drops the
  `sizeof(void*) == 8` requirement where it is not essential and reruns the
  proofs and bit-identity items for 32-bit pointers. GUI.Forms' cp34
  toolchain needs no `-m64`.
- **Download approved (owner):** emsdk 6.0.13 for macOS arm64 to the M4's
  `/Volumes/Storage`: `wasm-binaries-arm64.tar.xz` (286,147,016 B),
  `node-v24.19.0-darwin-arm64.tar.gz` (52,234,372 B),
  `python-3.13.3-0-macos-arm64.tar.gz` (44,280,478 B) from
  storage.googleapis.com/webassembly/emscripten-releases-builds/ (release
  eb132757325583b787fe9414b09afea9442b72ad), and the emsdk scripts at tag
  6.0.13 from github.com/emscripten-core/emsdk. Each archive is checked
  against emsdk's published hashes. One install serves STXlib and GUI.Forms.
- **Coordinator (technical, as recommended):** js file system (MEMFS/IDBFS)
  by default; STXlib owns the pool link flags; EXIT_RUNTIME off for pages,
  on for tests; IDBFS refuses durable; memory volumes accept every level;
  main_thread false/unsupported under PROXY_TO_PTHREAD; clock monotonicity
  across threads documented as unconfirmed; children reuse children_posix
  (ENOSYS); a CI web job after the first green M4 web run.

## wasm32 done (sc1, a36f4da)

Audit of 64-bit assumptions: nothing essential; six places fixed with tests
(types.hpp allows 32-bit pointers on `__wasm32__` only; trampoline handle
generations; AtomicPool size wrap; optimal-tree triangle wrap from 92,681
keys; tree_packing loop; pe_image offset wrap). No bit-identity value depends
on pointer width. Coordinator (technical, as sc1 recommended): other 32-bit
targets stay refused (no consumer asks); wasm32 maximum memory stays at
GUI.Forms' 2 GB default.
