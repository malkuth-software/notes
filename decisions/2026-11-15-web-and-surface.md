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
