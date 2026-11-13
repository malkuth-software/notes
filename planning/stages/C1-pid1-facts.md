# C1: kernel facts PID 1 depends on

Facts about FreeBSD at the pin (releng/15.2, fb9033d2876d) that `stxinit`
(runtime/init/stxinit.cpp) relies on, each with its source and how it was
found. They are behaviour of the kernel, not defects, and are re-checked at
every re-pin.

## 1. The kernel discards a SIG_DFL signal sent to PID 1

`issignal()` returns `SIGSTATUS_IGNORE` for a signal whose action is
`SIG_DFL` when `p->p_pid <= 1` ("Don't take default actions on system
processes", `sys/kern/kern_sig.c:3257-3271`). `kern_sigtimedwait()` finds
pending signals through `cursig()`, hence `issignal()`, so a blocked signal
taken with `sigtimedwait` is discarded too. PID 1 therefore needs a handler
(any, even one that never runs) on every signal it waits for.

Found in C1 step S1, run 3 (2026-11-13): the ACPI power button reached the
guest (`acpi_button0: power button pressed`, `hw.acpi.verbose=1`),
`shutdown_nice(RB_POWEROFF)` sends SIGUSR2 to init
(`sys/kern/kern_shutdown.c:313-356`, through `taskqueue_fast`), and stxinit,
which had handlers only on SIGCHLD and SIGWINCH, never saw it. Fixed in
7bb5942: the do-nothing handler is installed on SIGCHLD, SIGUSR2, SIGWINCH,
SIGUSR1 and SIGINT; the signals stay blocked.

## 2. Shutdown requests arrive as signals to init

`shutdown_nice_task_fn` (`sys/kern/kern_shutdown.c:313-334`): RB_POWEROFF
sends SIGUSR2, RB_POWERCYCLE SIGWINCH, RB_HALT SIGUSR1, anything else
SIGINT. On arm64 the ACPI power button calls `shutdown_nice(RB_POWEROFF)`
directly (`sys/dev/acpica/acpi.c:3931-3949`); on amd64 and i386 it goes
through the `acpi_sleep_event` handler and the power button's sleep state.

## 3. kill(-1, ...) spares PID 1

`kill(-1, sig)` from PID 1 reaches every process but PID 1, system
processes and the caller (`sys/kern/kern_sig.c:1810-1811`), which is how
stxinit's shutdown ends userspace.

## 4. The uptime clock starts at 1 s

`sys/kern/kern_tc.c:91`; the boot marker subtracts it
(`appliance/vm/bootstages.py`, `UPTIME_ORIGIN_SECONDS`).
