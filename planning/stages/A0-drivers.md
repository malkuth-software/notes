# A0: driver coverage for candidate reference boards

Seat sb2, 2026-11-13. Citations are `S:path:line` at freebsd-src
`fb9033d2876dc3ca2a2c56b68d3ce698da1a6269` (`releng/15.2`, BETA2; see
`A0-freebsd-pin.md`). "In tree" means the source is at the pin; "built"
means the pin's kernel configuration or `sys/modules/Makefile` builds it.
Hardware facts about a board (which chip it carries) come from the board
maker, not from FreeBSD, and are marked "(board)".

## 1. Summary

| Board | Ethernet | USB | Wi-Fi | Display for us | Verdict |
|---|---|---|---|---|---|
| Raspberry Pi 4 B / 400 / CM4 | yes, `genet` | yes: USB 3 through PCIe (`bcm2838_pci`, `bcm2838_xhci`), USB-C OTG `dwcotg` | **onboard: no.** USB dongle: yes | `vt_efifb` from U-Boot's GOP; firmware framebuffer `bcm2835_fbd` | **reference candidate** |
| Raspberry Pi 3 B / 3 B+ | yes: `smsc` (3 B), `muge` (3 B+) | USB 2, `dwcotg` | onboard: no. USB dongle: yes | as Pi 4 | fallback; slower, USB 2 |
| Raspberry Pi Zero 2 W | none (board) | USB 2 OTG, `dwcotg` | onboard: no | as Pi 4 | not suitable: no network without a hub |
| Raspberry Pi 5 | **no** (in tree) | **no** (in tree) | no | boots through third-party UEFI (reports) | not suitable at the pin |
| x86-64 with Intel Ethernet and Intel Wi-Fi | yes: `em`, `igc`, `ix` | yes, `xhci` | yes, `iwlwifi` (802.11a/b/g/n/ac), `iwx` | `vt_efifb` | **reference candidate** |
| x86-64 with Realtek Ethernet and Wi-Fi | yes: `re`, `rge` | yes | weak: `rtw88` and `rtw89` limited to 802.11a/b/g | `vt_efifb` | avoid for Wi-Fi |
| QEMU arm64 VM on the M4 (C1) | yes, `vtnet` | emulated `xhci` | none | GOP from the VM's UEFI firmware | bring-up only |

## 2. Raspberry Pi

**SoC support built into arm64 GENERIC:** `SOC_BRCM_BCM2837` (Pi 3, Zero 2 W)
and `SOC_BRCM_BCM2838` (Pi 4 family) (`S:sys/arm64/conf/std.broadcom:6-7`;
included by `S:sys/arm64/conf/GENERIC:34`).

**Pi 4.**
- Ethernet: `genet`, "Raspberry Pi 4 / BCM2711 Gigabit Ethernet controller
  driver", BCM54213PE PHY (`S:share/man/man4/genet.4:32`, 44-45, 120-122;
  `S:sys/conf/files.arm64:569`; `S:sys/arm64/conf/std.broadcom:21`).
- USB 3: the VL805 controller (board) behind PCIe, `bcm2838_pci` and
  `bcm2838_xhci` (`S:sys/conf/files.arm64:591-592`). 15.1 fixed Pi 400
  detection in `bcm2838_xhci` (15.1 release notes). USB-C port: `dwcotg`
  (`S:sys/conf/files.arm64:590`; `S:sys/arm64/conf/std.broadcom:24`).
- SD card: `bcm2835_sdhci`, `bcm2835_sdhost` (`S:sys/conf/files.arm64:583-584`).
- Display: the firmware framebuffer driver `bcm2835_fbd` (`S:sys/conf/files.arm64:576`);
  under U-Boot's UEFI the loader passes the GOP framebuffer and
  `vt_efifb` or `vt_simplefb` attach (`S:sys/arm64/conf/std.dev:51-52`).
- Touch: the official 7-inch display's touch controller has a driver,
  `bcm2835_ft5406.c` (in `sys/arm/broadcom/bcm2835/`); whether it is built
  for arm64 is not confirmed.
- Wi-Fi: the onboard Cypress CYW43455 (board) is an SDIO device. FreeBSD
  has the Linux `brcmfmac` driver in tree (`sys/contrib/dev/broadcom/brcm80211`,
  `sys/modules/brcm80211`), but SDIO is switched off
  (`BRCMFMAC_SDIO= 0`, `S:sys/modules/brcm80211/brcmfmac/Makefile:8`) and
  needs an MMCCAM kernel (33-34); and `brcm80211` does not appear in
  `S:sys/modules/Makefile`, so it is not built at all. **No onboard Wi-Fi on
  any Pi at the pin.**

**Pi 3 B and 3 B+.** USB 2 through `dwcotg`; Ethernet is a USB device:
`smsc` (LAN9514, 3 B) and `muge` (LAN7800, 3 B+)
(`S:sys/arm64/conf/std.broadcom:27-28`). Onboard Wi-Fi is SDIO: as Pi 4, no.

**Pi 5.** Not supported at the pin: no BCM2712 SoC option
(`S:sys/arm64/conf/std.broadcom:6-8`), no BCM2712 or RP1 entry in
`S:sys/conf/files.arm64`, and no Pi 5 device tree in FreeBSD's Pi image
(`S:release/arm64/RPI.conf:6-8`). Community reports (FreeBSD forums,
"Raspberry pi 5 status", posts to October 2026) describe booting through
third-party EDK2 UEFI firmware and an experimental, out-of-tree RP1
Ethernet driver on 16.0-CURRENT. On the Pi 5, Ethernet and the USB ports
sit behind RP1 (board), so a Pi 5 has neither at the pin. It also needs
EDK2 rather than U-Boot, against the owner's Pi path.

## 3. x86-64

**Ethernet** (amd64 GENERIC): `em` (Intel PRO/1000, including the I219
family), `igc` (Intel I225, and I226 by the same driver; the I226 claim is
**unconfirmed**), `ix`, `ixl` (`S:sys/amd64/conf/GENERIC:233-237`), `re`
(Realtek 8169 family, `S:sys/amd64/conf/GENERIC:275`). Realtek 2.5, 5 and
10 GbE (RTL8125, RTL8126, RTL8127) use `rge`, built as a module
(`S:sys/modules/Makefile:354`; `S:share/man/man4/rge.4:11`, 29-37).

**Wi-Fi.** The Linux-derived (LinuxKPI) drivers are built for aarch64,
amd64, i386 and riscv (`S:sys/modules/Makefile:556-563`):
- `iwlwifi`, Intel. Its page lists chips through Wi-Fi 6E (AX200, AX201,
  AX210, AX211) and Wi-Fi 7 (BE200, BE201) (`S:share/man/man4/iwlwifi.4:14`,
  94-246), but the compatibility layer "currently only supports
  802.11a/b/g/n/ac modes", 802.11n/ac only on the 22000 generation and
  later, with 802.11ax/be and 6 GHz "planned"
  (`S:share/man/man4/iwlwifi.4:328-333`). The 15.1 release notes record an
  update from Linux 7.0.
- `iwx`, a native Intel driver, built for amd64 only (`S:sys/modules/Makefile:866`).
- `rtw88` and `rtw89`, Realtek: the compatibility layer supports only
  802.11a/b/g (`S:share/man/man4/rtw88.4:117-119`;
  `S:share/man/man4/rtw89.4:122-124`); `rtw88` is reported unreliable above
  4 GB of memory and some chips have trouble associating (`S:share/man/man4/rtw88.4:104-114`);
  `rtw89` needs ACPI (`S:sys/modules/Makefile:560-563`).
- MediaTek `mt76` is in tree (`sys/contrib/dev/mediatek/mt76`,
  `sys/modules/mt76`) but does not appear in `S:sys/modules/Makefile`, so it
  is not built.
- Older: `ath`, `iwn` in GENERIC (`S:sys/amd64/conf/GENERIC:295`, 303).

**USB:** `ehci`, `xhci`, HID keyboards, mass storage
(`S:sys/amd64/conf/GENERIC:336-342`). **Display:** `vt_efifb`
(`S:sys/amd64/conf/GENERIC:210`).

## 4. USB Wi-Fi dongles (the Pi's Wi-Fi, and a fallback anywhere)

- `rtwn` with `rtwn_usb`: Realtek RTL8188E, RTL8192C, RTL8192E (802.11n),
  RTL8812A and RTL8821A (802.11ac), station and host-AP modes
  (`S:share/man/man4/rtwn.4:27`, 54-98); 55 named adapters
  (`S:share/man/man4/rtwn_usb.4:64` onward). Built when USB is
  (`S:sys/modules/Makefile:712`); its firmware module needs
  `MK_SOURCELESS_UCODE` (`S:sys/modules/Makefile:659`), the default.
- `mtw`: MediaTek MT7601U, 802.11n (`S:share/man/man4/mtw.4:32`).
- `run`, `rsu`, `rum`, `ural`, `urtw`, `zyd`, `upgt`, `uath`: older chips
  (`sys/dev/usb/wlan/`).

## 5. Input and display drivers common to both architectures

`vt`, `kbdmux`, `vt_efifb`, `vt_simplefb` (`S:sys/arm64/conf/std.dev:48-52`);
`evdev` with `EVDEV_SUPPORT` in the legacy drivers (`S:sys/arm64/conf/std.dev:72-73`;
`S:sys/amd64/conf/GENERIC:385-386`); `uinput`; USB HID keyboards (`hkbd`,
`ukbd`) and the HID bus. These are what STXlib's display and input
capabilities sit on (`C-appliance-design.md`, question 2).

## Unconfirmed

- The exact Wi-Fi and Ethernet chips of any x86 machine we might buy: each
  candidate is checked by PCI ID against the driver lists before purchase.
- `igc` on I226; `bcm2835_ft5406` on arm64.
- Real-world Wi-Fi throughput and stability with `iwlwifi` and `rtwn`
  (C3 measures them on the chosen hardware).
