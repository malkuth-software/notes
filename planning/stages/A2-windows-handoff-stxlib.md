# STXlib polish for the GUI.Forms Windows handoff

Owner decision, 2026-11-13 (`decisions/2026-11-13-windows-handoff.md`): for
the transition, the GUI.Forms handoff to Windows (the work that finishes and
seals GUI.Forms 1.0 on the Windows host) also takes up STXlib polish. This
list is folded into the GUI.Forms handover tasks by its coordinator. The
STXlib side has no Windows host; everything Windows-specific in STXlib has
so far been checked only in CI (MSYS2 CLANG64, libc++ linked statically, on
GitHub's Windows runners).

STXlib at handoff: malkuth-software/stxlib, the pinned commit GUI.Forms uses
(e6c7d5e or later). Plans and decisions: notes branch `stxlib`
(`planning/`, `decisions/`). House style: `HOUSE_STYLE.md` on notes main.

## How the work comes back

- Branches named `claude/windows-<item>` in a clone of malkuth-software/stxlib.
- Each item is handed to the STXlib coordinator as a branch plus a short
  note (what changed, what ran on the Windows host, what is unproven).
- The STXlib integrator folds it: seven builds on the M4, then CI on all
  three hosts, then main. STXlib main is pushed only by the STXlib side.
- Facts about Windows are cited (Microsoft documentation page and date, or
  the SDK header and line), or marked unconfirmed.
- STXlib's rules apply: no exceptions in release code, failures as data,
  no std:: types in public headers, no subnormals, disciplined IEEE
  (`planning/stages/A1-float-discipline.md`), never change the
  floating-point environment.

## Items, most valuable first

1. **Run the whole suite natively on the Windows host** (CLANG64, Debug and
   Release), including the death tests and both two-module tests (boundary
   and allocator) with real DLLs. Report anything CI did not show.
2. **Console and child processes on a real console:** WriteConsoleW to a
   console against a pipe or a file; the leading-newline fix (mimalloc
   process init under UCRT, MI_MINGW_UCRT64); Child::wait's deadline loop
   against the system timer; children_tests and console_process_tests on a
   real console.
3. **Files and paths (D13 = a) on NTFS:** names with unpaired surrogates
   round trip losslessly (WTF-8); long paths over 260 characters (whether
   `\\?\` is needed, or the manifest's longPathAware); copy_file onto itself
   gives already_exists (FILE_ID_INFO); MOVEFILE_WRITE_THROUGH for the
   durable level; whether `atomic_replace` can report true on current
   Windows (FILE_RENAME_FLAG_POSIX_SEMANTICS, from which version).
4. **Clocks and time zones:** the precise interrupt-time functions through
   mincore (interval and elapsed clocks, across sleep and resume if the host
   allows); host_zone through ICU (`local_time_windows.cpp` writes the ICU
   function type by hand: check it against the ICU header the host has, and
   cite the version).
5. **Threads:** the 4 MiB default stack and guard page under Win32; fail
   fast on recursive locking and foreign unlocks in check builds; the thread
   pool's fixed-chunk reductions give the serial bits.
6. **x86-64 paths:** CPU feature detection (cpuid, XGETBV) and the SIMD
   level choice on the host's real CPU; `stxlib_bit_identity` reproduces the
   frozen values on the host.
7. **Desktop services:** open a file or URL with its default application,
   and reveal in Explorer, on the real shell.
8. **Performance:** the allocation bench (mimalloc, tags off and on)
   against the 2x ceiling, and the row height bench, on the Windows host.
9. **Packaging:** STXlib as GUI.Forms consumes it through the stx package
   on Windows (static libc++, the stxlib_state DLL, install and licence
   files), checked in the GUI.Forms Windows build.

Anything found that needs a decision goes to the STXlib coordinator as
numbered options, not decided on the Windows side.
