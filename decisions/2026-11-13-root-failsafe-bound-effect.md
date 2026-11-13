# Owner decisions, 2026-11-13: the root, failsafe boot, updates; bounded effect

Given in chat to the STXlib coordinator on 2026-11-13. The quoted text is
the owner's words; the lists under it are how the plan applies them, open
to the owner's correction.

## The system root, failsafe boot and updates

> system root question box question: yes. read only ufs2. I am looking for
> my raspberry pi now and a hub. we'll be able to attempt to provision and
> boot a unit soon. I want to essentially failsafe it- if it fails to boot
> up, it will log to the writable partition why it failed, it will have
> ethernet and ssh up. maybe we use a virtual machine to test it first. for
> it to be read-only we cant fix bugs, so if possible the bootable must
> actually be able to write back to it as sectors, and then reboot. or
> something. so, while an in-memory image consumes memory, in reality, our
> root partition is tiny, isnt it? its like, under 64mb.

Applied:
- **Root:** a small read-only UFS2 partition (S4).
- **Failsafe boot:** if the appliance fails to come up, the reason is
  logged to the writable user partition, and Ethernet and SSH are brought
  up so the unit can be reached. This needs an SSH server and network
  configuration in the root; both come from the pinned FreeBSD base, with no
  download.
- **Updatable while read-only:** the running system can write a new root
  image to disk sectors and reboot into it. The concrete design (for
  example two root slots, A and B, with fallback to the previous slot when
  a new one fails to boot) is put to the owner as options.
- **Size:** the root is expected to be small, under 64 MB as the owner
  says (kernel about 8 MB, PID 1 and the supervisor about 1.4 MB, plus sshd
  and its libraries). It is measured when built, and an in-memory root is
  reconsidered if the size makes it cheap.
- **Order:** in the M4 VM first, then on the owner's Raspberry Pi 4 (C3).
  The Pi's firmware and U-Boot are downloads, asked when listed.

## Bounded effect: arithmetic is not control flow

On ESBMC timing out on solver-hard arithmetic (wide multiply and divide,
`__int128`, floating point):

> On timeouts on math: see, this is why i say, bound effect. so float math
> doesnt factor, because its not meaningfully part of *control* flow. cant
> eat us on time, then.

Applied: numeric computation is treated as an effect with stated bounds,
not as control flow. Verifying control flow abstracts an arithmetic result
to any value within its stated bounds, so solver-hard arithmetic cannot make
a control-flow proof time out. The numeric accuracy of those functions is
established separately (exhaustive enumeration where the domain allows, or
the D-stage tools for the rest). B1 adds this as a configuration for the
arithmetic rows after phase B, and the distance record states it.

## Power off and on

> power off power on is good. we're doing great on that.

Recorded.

## Updating the root (later the same day)

Asked how the read-only root is updated (sb2's options: 1 A/B slots with
the loader counting tries; 2 A/B with PID 1 counting plus a watchdog; 3 one
root plus a staging memory disk):

> A/B, loader counts

Applied: option 1. Two read-only UFS2 root slots, A and B. The Lua loader
picks the slot from a small file on the ESP, with no C patch. A newly
written slot is tried, and after 3 failed boots the loader falls back to
the last good slot. The try count is written before PID 1: in a UEFI
variable on edk2, and through U-Boot's boot counter on the Pi. That the
loader at the pin can write the UEFI variable is being checked against the
source. A boot is good when the supervisor has registered, the init section
and services have run 60 s without entering the failsafe path, and the
network is up; the supervisor then marks the slot good on the ESP.

## The Pi 4 image (later the same day)

Asked to download the FreeBSD 15.2 Raspberry Pi image
(`FreeBSD-15.2-BETA1-arm64-aarch64-RPI.img.xz`, 592,451,824 bytes, with its
CHECKSUM file of 1,231 bytes, from
download.freebsd.org/releases/arm64/aarch64/ISO-IMAGES/15.2/, or the newest
15.2 build on the day):

> Download it

Applied: the integrator fetches it to the M4's `/Volumes/Storage`, checks it
against the release's checksum file, and records it in PROVENANCE.md. Only
the Pi firmware and U-Boot are taken from its FAT partition; the loader and
everything else are ours.

## Where the loader keeps the try count (coordinator, same day)

sb2 found that the loader at the pin can write neither a UEFI variable
(`efi-set` calls SetVariable only under `ENABLE_UPDATES`, defined nowhere:
stand/efi/libefi/env.c:42-58, 927-995) nor a file on the FAT ESP (libsa's
dosfs write is null_write: stand/libsa/dosfs.c:68). It can rewrite an
existing UFS file in place (stand/libsa/ufs.c:797-823), as the stock
nextboot does (stand/lua/config.lua:486-499).

Applied by the coordinator, within the owner's choice (A/B, the loader
counts): the try count lives in a fixed-size file on a tiny UFS2
boot-control partition (about 1 MB), rewritten in place by our Lua loader
before the kernel starts, and reset by the supervisor once a boot proves
good. The slot file stays on the ESP, read only by the loader. No build
flag, no unvalidated loader code; the same on edk2 and on the Pi, so
U-Boot's boot counter is not needed. Open to the owner's correction.

The checksum file approved with the image covers only the generic arm64
images; the Pi image's hash is in
`CHECKSUM.SHA256-FreeBSD-15.2-BETA1-arm64-aarch64-RPI` (120 bytes, same
directory). Asked whether to download it:

> Download it

Applied: the integrator fetches it to the M4 once GUI.Forms' timing pause
ends, verifies the image against it, and records both in PROVENANCE.md.
