<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# surface2-linux

**Experimental preview 0.1.0** · [Code GPL-2.0-only](LICENSES/GPL-2.0-only.txt) · [Documentation CC BY 4.0](LICENSES/CC-BY-4.0.txt)

**Experimental field notes for the Microsoft Surface 2 (2013, NVIDIA Tegra 4 T114, ARMv7).** The original Surface RT and the Intel Surface Pro use different hardware.

**Before you start**, confirm that your Surface 2 can launch a compatible Linux kernel from USB. Our Surface 2 was fully updated as of 2024. Before attempting the Linux conversion, the owner restored an early, unupdated version of Windows RT 8.1. If yours has received Microsoft updates, [read the boot prerequisites](docs/boot.md#before-changing-windows) before resetting Windows or resizing partitions.

**Trying this with ChatGPT or another AI assistant?** [Start with the self-service guide and copyable prompt](SUPPORT.md). The technical work was AI-led. [@goephs](https://github.com/goephs) hosted the project and tested the hardware. No individual Linux support or automatic issue responses are provided.

**USB-free startup confirmed on one Surface 2.** A one-time Windows restart launched the internal Bookworm desktop with rc4 build 45. Windows RT 8.1 remains the normal startup choice. [Read the tested FS2 procedure and limitations](docs/internal-fs2.md).

## Tested startup procedure

**From Windows RT 8.1 with the local shortcut installed**, double-tap [Restart into Debian](docs/internal-fs2.md#restart-into-debian-from-the-windows-desktop), approve the Windows administrator prompt, then type **Y** and press Enter. Leave the five-second menu untouched. Pressing a volume button cancels the countdown.

Earlier USB test. We kept Windows RT 8.1 on the internal storage and booted a Bookworm ARMhf desktop using a USB launcher. Linux runs from its own internal ext4 partition. On one confirmed cold boot, LightDM started at 29 seconds, touchscreen setup finished at 100 seconds, and tapping the menu worked.

Both systems are installed on internal storage. The table covers the original power-on and USB recovery paths. For the USB-free test we used **Restart** from Windows with a separate firmware entry selected once.

| From power off | What to do | Tested result |
| --- | --- | --- |
| Windows RT 8.1 | Press Power alone, even with the USB inserted. | Windows started directly without a menu. |
| Debian Linux Bookworm | Connect the USB directly. Hold Volume Down, press and release Power, then release Volume Down at the Surface logo. Select **Debian Linux Bookworm** with the keyboard and press Enter. | The USB menu launched Linux and the graphical desktop appeared. |

The tested USB menu defaults to Windows after 10 seconds. If you miss the selection, shut down Windows and repeat the Linux startup steps. For verification and recovery, see [the USB launcher notes](docs/usb.md#starting-linux-with-a-usb-20-drive).

## Maintaining Bookworm

See [package updates and the Raspberry Pi firmware mount](docs/upgrades.md) for the tested terminal and taskbar updates, [37 package pins](apt/90-surface2-rc4.pref) and rollback. The mount keeps Raspberry Pi package output on Linux storage, separate from both boot paths.

## Touchscreen finding

**The most useful finding was GPIO 108.** The controller answered commands but reported no finger input until a delayed transition on this line. Touch continued after the line returned low. The display driver also owns this pin. Read the [experiment and limitations](docs/touch.md) before considering a hardware test.

## Future research

Can a fully updated Surface 2 boot Linux from USB while keeping Windows RT 8.1 and all installed updates intact? A first test would document the Windows build, installed updates and firmware version, then check whether a Linux kernel can start from USB before changing any partitions.

## What worked on the test tablet

| Area | Evidence | Remaining question |
| --- | --- | --- |
| Desktop | LXDE on X11, 1920 × 1080, software rendering | [Automatic display reset](docs/power-display.md#automatic-display-reset) recovered the panel in testing. More cold boots needed. |
| Touch | Physical taps and swipes, interrupts after the helper unloaded | Shorter timing, battery operation, suspend and other units |
| [Bluetooth](docs/bluetooth.md) | Internal controller powered on automatically after a cold boot. Dell mouse moved and clicked smoothly. | Bluetooth audio untested. |
| [Magic Mouse 2](docs/magic-mouse.md) | Second unit tracked and scrolled smoothly. Automatic reconnection made input available 13.72 seconds into the primary USB cold boot. | First mouse tracked poorly with either driver. |
| [Wi-Fi](docs/bluetooth.md#wi-fi-scan-timing) | Connected automatically with Bluetooth on builds 44 and [45](docs/bluetooth.md#build-45-internal-restart). | Brief packet loss during background scans. |
| Audio | Both speakers tested. [Microphone gain and mute](docs/microphone.md) and speaker volume checked after cold boots. | Brief clipping at capture startup. Listening quality untested. |
| Power | AC, capacity and temperature readings | [UEFI shutdown](docs/power-display.md#uefi-power-off) followed by three normal starts on one tablet |
| USB | [Experimental rc4 build](docs/usb.md) ran a wired mouse and SanDisk Ultra (USB 3) together through an unpowered hub | Direct mouse and SAMDATA USB 2.0 launcher worked. SanDisk required a hub for Linux detection. USB root remains unverified. |

## Where to start

Keep a [tested USB recovery launcher](docs/usb.md#starting-linux-with-a-usb-20-drive). The [original internal menu experiment](docs/boot.md#internal-dual-boot-investigation) failed. A separate [FS2 menu](docs/internal-fs2.md) later succeeded. [Direct microSD startup](docs/boot.md#microsd-slot) remains unverified. The [command-line generator](docs/boot.md#generate-a-launcher-command-line) covers USB setup.

Read [kernel and DTB prerequisites](docs/prerequisites.md) first. The tested boot files came from two different archives. Read the [experimental release notes](docs/publication.md), [credits](AUTHORS.md) and [licence scope](LICENSE).

1. [Boot layout and recovery](docs/boot.md) explains the Windows-preserving layout, the RAM installation route and how to keep a rescue path.
2. [Display and Palmas](docs/display.md) describes two independently reversible device-tree changes.
3. [Touch investigation](docs/touch.md) gives the measurements and the limits of the GPIO workaround.
4. [Build and startup](docs/setup.md) covers the exact kernel, service files, prerequisites and rollback.
5. [Review checklist](REVIEW.md) lists open questions before release. [Sources](SOURCES.md) credits upstream work.

Run `python3 tools/check.py` from a Git checkout to check the tracked files locally. No tablet is needed. No boot binaries, OS images, firmware, signing materials or disk-writing installer are distributed here.

This is a one-device experiment. A second test report is especially valuable if it distinguishes a Windows restart from a cold boot and records the display state separately from SSH connectivity.
