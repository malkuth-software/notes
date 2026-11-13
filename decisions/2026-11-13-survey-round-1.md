# Owner decisions, 2026-11-13: survey rounds 1-3

The owner's answers to the first survey questions, given in chat on
2026-11-13. Quoted answers are the owner's words; the summary under each is
how the plan applies them, and is open to the owner's correction.

## Name

> STXlib. Standard Trustworthy eXtended library.

Applied: display name STXlib; repository, package, directory and namespace
`stxlib` (no vendor in package names, standing rule). The working name
`stx_boundary` is retired.

## D1. Relation to stx_auxlib: replace

> replace. we work in the background, with the intention to eventually swap
> in. towards gui.forms 1.0 we facilitate the staged and seamless exception
> frame shadowing, c++ type boundary, and platform-specific layer. we tell
> them and they anticipate and prepare for it- it is one of the last things
> that happens here before the handoff back to windows to finish up and seal
> the 1.0 release, and it happens before the conformance consumer/rebasing of
> gui.forms applications like playsuite and planpaint. thus we release a
> working early version that is dogfed, and then on the backend we expand out
> the freestanding and capability hosting with taste, and then the formal
> verification sealing/capability comes from and is decided at our end and
> grows bottom up through this library and everything it seals/bounds for
> everyone on top of it, up unto gui.forms, through gui.forms, and then
> gui.forms applications certifications, at an unbound point either before or
> beyond 1.0, depending on how it goes.

Applied:
- STXlib replaces stx_auxlib, built in the background and swapped in.
- Before GUI.Forms 1.0 (one of the last steps before the handoff back to
  Windows to seal 1.0, and before the conformance consumers PlaySuite and
  Plan Paint rebase), STXlib delivers to GUI.Forms: staged, seamless
  exception frame shadowing; the C++ type boundary; the platform-specific
  layer. The GUI.Forms coordinator is told now so it can prepare.
- That early version ships and is dogfed. Then the freestanding form and
  capability hosting grow; then formal verification grows bottom up from
  STXlib, through GUI.Forms, to GUI.Forms application certification, at a
  point not bound to 1.0.
- This supersedes the survey's D15 recommendation (adoption in 1.1): the
  type boundary comes before 1.0.

## D2a. Kernel: our own, BSD; no Genode

> since we'll learn from genode but we wont use genode, we'll need our own
> choice of kernel that supports enough driver hardware needed for a
> freestanding rapid boot in uefi. think winPE. we can discuss this- but
> we'll set a decision now. BSD. we will need to discuss to what extent we
> are creating an operating system and to what extent we are merely creating
> a virtual host to run direct from hardware.
>
> I will want some primitive file managing/write to storage. it needs to be
> able to do anything an appliance can: format an SD card, recognize and
> respect drive partitioning and boot partitions, boot from part of said
> drive while being able to write files to another part, delete files from
> said user part, access files on said part, use a user-editable config file
> to launch a scriptable init section during init handling on boot, and use
> that in turn to bootstrap multiple processes. it will need to do all of
> this very rapidly and concisely. it will need a gui for service
> managing/stopping/restarting/configuring that is immune to any kind of
> contention or crash from userspace. its userspace is minimal. it will need
> hardware support for x86 and arm. it will need to be able to run on a pi.
> it will not need gpu support as gui.forms does not need gpu support. it
> will need usb support, ethernet, and wifi. it will have an ultimate goal of
> booting from cold to a fully running gui.forms application in under 3
> seconds.

Follow-up answer (which BSD): **FreeBSD.**

## D2b. Boot: a UEFI loader hands off to our OS directly

> a uefi bootloader boots our tiny OS and gets there as fast as possible.
> so, likely, we're asking for a rapid handoff, not a program that runs in
> uefi. It could reside at EFI/BOOT/BOOTX64.EFI and launch directly from
> firmware. No GRUB, no Linux, no intermediary kernel.
>
> FreeBSD already does something very close to this. Its loader.efi is a
> native UEFI application that firmware launches directly. It loads the
> FreeBSD kernel, supplies boot information, and transfers control to it. No
> GRUB or intermediate operating system is required.
>
> UEFI can provide the early environment: disk access to load the BSD kernel
> and modules; graphics output for an immediate framebuffer console; memory
> maps and ACPI tables for hardware discovery; filesystem access, networking,
> and input before kernel handoff. You could build a single .efi executable
> incorporating a customized BSD loader and early initialization logic,
> reducing the amount of hardware-specific code needed to reach kernel
> startup.
>
> my objective is simply to go from power-on to a fully functioning BSD
> kernel as quickly as possible, the existing FreeBSD UEFI boot path provides
> an excellent starting point.

Raspberry Pi follow-up: **U-Boot's UEFI layer** (Pi firmware, then U-Boot
EFI, then our loader), the path FreeBSD already uses.

## D2c. Bring-up host: an M4 VM from the start

Applied: a FreeBSD arm64 VM on the M4. The hypervisor (QEMU, UTM or VMware
Fusion) is host software and a download, asked at the time with file, source
and size.

## OS scope: our supervisor, a verified GUI.Forms application

> mix of 1 and 2. our init/supervisor program is a gui.forms application that
> uses our industrial style, is formally verified, and is accessible at all
> times via a kernel level control+alt+F4 keypress, acting as an
> uninterruptable hypervisor- even if everything else short of the kernel
> crashes, you can always get out and forcibly terminate the userspace and
> reset /restart it. it also acts as a primitive version of svchost's
> services.msc equivalent where you can register, say, a game or other server
> program(which must have usb, network, etc access and run in a specific
> folder), start it, and see it running. like router OS we must have this as
> a web interface you can access over a designated port with typical luci
> style security, but total machine configuration does not need to be doable
> on the machine itself.

Follow-up (realisation): **a kernel shim plus a protected process.** A small
FreeBSD kernel module owns the Ctrl+Alt+F4 key, the framebuffer switch,
reserved memory and the forced termination and restart of userspace; the
supervisor is a separate process the kernel guarantees (memory locked, top
priority, never killed for memory, restarted by the shim if it dies).

## Runtime underneath

> mix of 1 and 3. the hypervisor essentially lives inside the kernel in some
> sense, everything else is simply hosted

Applied: the supervisor runs on STXlib's own runtime over the kernel's
system-call interface, not on FreeBSD's libc. Everything else (registered
services, GUI.Forms applications) is hosted on FreeBSD's libc and libc++
through STXlib's FreeBSD interface module.

## D7. Exceptions

> we shadow all exceptions, not sure if that means unwinding, across all ABI,
> for parent developers. in actual release code, we no-exception, and that
> means all subsystem stuff that's ours. in other words- we facilitate full
> visibility, while simultaneously cleaning up.

Applied:
- For developers (debug and development builds), every exception at every
  ABI boundary is shadowed: its information and trace are captured and made
  visible. Whether shadowing requires unwinding across the boundary is open,
  as the owner said; sb1 writes the mechanism as a design note first.
- In release code, everything that is ours is built without exceptions,
  all subsystems included. This reaches into GUI.Forms; its coordinator is
  told.

## D3, D4 (Genode licence and toolchain)

Superseded: Genode is not used. FreeBSD is BSD-licensed and builds with
Clang and libc++, which matches the LLVM 22 pin; the FreeBSD release and its
toolchain version are pinned in B0.

## D18. Seats: all four start now

sb1, sb2, sb3 and sbi.

## Correction, later on 2026-11-13: what is 1.0 and what is 2.0

The owner, in this session, quoting the plan's line that release builds of
everything ours, GUI.Forms included, would use no exceptions:

> this will be a post 1.0. for gui.forms. we will allow gui.forms to hit 1.0
> and formal verification is in 2.0, along with freestanding.

The GUI.Forms coordinator received the same correction from the owner in its
own session.

Applied:
- **Before GUI.Forms 1.0:** the owned boundary types, the platform layer, and
  exception shadowing in development builds. Nothing else is asked of
  GUI.Forms before 1.0.
- **After 1.0:** GUI.Forms release builds without exceptions.
- **GUI.Forms 2.0:** formal verification and the freestanding form (the
  FreeBSD appliance). STXlib's own work on both may proceed earlier, inside
  STXlib, but GUI.Forms takes them up at 2.0.
