<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Internal Bluetooth and Wi-Fi on Surface 2

On one Surface 2 running Bookworm ARMhf and experimental rc4 build 44, the internal controller powered on and Wi-Fi connected automatically after a full shutdown. Discovery found nearby devices. The Dell Bluetooth mouse paired and gave smooth movement and clicks. An Apple Magic Mouse 2 paired with generic HID. Horizontal movement was usable but uneven, and vertical tracking was poor. The dedicated driver did not resolve that mouse’s tracking issues. A second Magic Mouse 2 tracked smoothly and supported vertical scrolling. See the [driver and cold boot test](magic-mouse.md). Bluetooth audio and suspend remain untested.

## What changed

We followed the [UniSphere radio design](https://unisphere.systems/en/articles/linux-on-surface-2/wifi-bluetooth) and [firmware notes](https://unisphere.systems/en/articles/linux-on-surface-2/firmware). These are experimental findings for this build. The repository does not ship a ready-to-install radio kit.

- Preserve a working USB launcher and the matched stock Wi-Fi modules and firmware. Use a second launcher for testing. Both launchers use the same internal Linux root.
- The stock 88W8797 image on this unit reported 14.68.29.p59 and used Bluetooth over SDIO. The Surface 2 needs UART-D. We enabled its pins and high-speed UART in the second device tree, with serial1 mapped to UART-D. Check that the existing display, touch and power services still match the boot arguments.
- The working firmware came from the first-generation Surface RT driver `mwls97w8arm.sys` in the Windows RT 8.0 recovery image. The extracted FP62_WIN7 BT_UART payload was 434,264 bytes, SHA-256 `97cc4df3d978db1485c3531c13749cc91d12eae7570c38edeabfd2dd9e6d8b74`. The Surface 2 Windows driver contains a different build.
- The second launcher suppresses automatic loading of `mwifiex_sdio` and requests a local systemd service. It checks the kernel and hashes, starts recovery monitoring, then loads matching `mwifiex` and `mwifiex_sdio` modules built with UniSphere's 14.62 compatibility patch. The separate firmware search path must contain no trailing newline. Our first attempt silently loaded the stock image and the Bluetooth reset timed out.
- Confirm version **14.62.17.p215** in the kernel log. After the wireless interface appears, the service runs `btattach -B /dev/ttyTHS1 -P h4 -S 3000000` with hardware flow control. This build supports generic H4. Check UART identity before using that path on another build.

## Recovery and verification

The original launcher omits the radio service flag and uses stock Wi-Fi. The experimental launcher retains the flag even after the trial became persistent. A separate enable file controls whether to load the experimental drivers.

The first timed trial successfully restored stock Wi-Fi. In the persistent version a local monitor checks Wi-Fi association and an IPv4 default route. Four minutes without a connected interface or its default route, including intentional disconnection, triggers a stock driver reload attempt and disables experimental mode for future boots. Service failure also triggers recovery. We simulated the outage logic. A hung radio may still need a cold boot with the original USB. Avoid unloading Wi-Fi over the only SSH connection.

After a cold boot, check `bluetoothctl show`, `nmcli device status` and the kernel firmware version. Stop discovery before mouse tests. Confirm input from the mouse and compare router replies while idle and moving.

## Build 45 internal restart

We re-enabled the combined radio configuration before the test and left automatic Wi-Fi recovery in place. From Windows RT 8.1 we [double-tapped Restart into Debian](internal-fs2.md#restart-into-debian-from-the-windows-desktop), approved the administrator prompt, confirmed with **Y** and let the five-second internal menu count down. Bookworm started without USB on rc4 build 45.

| Time since Linux started | Observation |
| --- | --- |
| 8.65 seconds | The recovery monitor started before NetworkManager was ready and waited for Wi-Fi. |
| 10.82 seconds | The Marvell driver reported firmware **14.62.17.p215** after loading 434,264 bytes. |
| 19.14 seconds | The monitor confirmed Wi-Fi association and an IPv4 default route. |

The Bluetooth controller reported powered and pairable. The Bluetooth service, combined radio helper and recovery monitor were active. We saw no repeat of the earlier packet or command timeout errors during the startup check. This run tested initialization only. It did not test a paired peripheral or sustained use.

On earlier sessions with builds 44 and 45, a receive error was followed by a wireless command timeout. On build 45 the recovery mechanism disabled combined mode for subsequent boots. If Wi-Fi works but Bluetooth is absent, check the recovery state and firmware version before changing any drivers. The cause of the earlier errors remains unresolved.

## Wi-Fi scan timing

We tested on 5 GHz near the configured background scan threshold of −70 dBm. Some scans began about 34 seconds apart and lasted about 3.9 seconds. During one scan all seven missed router replies fell inside the scan interval. A manually requested Wi-Fi scan reproduced the burst of seven losses in 36 probes. We sent two probes per second.

| Test window | Missed router replies |
| --- | --- |
| Dell mouse in use | 13 of 80 |
| Dell paired and idle | 7 of 80 |
| Wi-Fi power saving on | 7 of 90 |
| Wi-Fi power saving off | 7 of 90 |

The access point stayed the same during the Dell comparison. Loss also occurred without mouse input. Scanning explains some interruptions, but the measurements do not establish how much Bluetooth contributes. We restored ordinary Wi-Fi power saving. Firmware deep sleep and changes to roaming policy remain untested. Compare scan timestamps from `iw event -t` with `ping -D -O` to the local gateway before changing network settings.

## Four-hour check on build 45

On internal FS2, before the [taskbar update](upgrades.md#build-45-taskbar-update-on-internal-fs2), we sampled the radios roughly every 30 seconds for four hours. All 476 samples showed Wi-Fi carrier and a default IPv4 route, Bluetooth powered, and the Bluetooth, firmware and recovery services active.

The journal showed no recurrence of the Marvell invalid-packet, SDIO aggregation, command timeout or Bluetooth frame reassembly errors we monitored. Automatic Wi-Fi recovery did not trigger.

Wi-Fi receive and transmit error counters stayed at zero. The receive-drop counter rose from 65 to 2,313. That counter alone cannot identify the cause or measure end-to-end packet loss. Sampling can miss brief interruptions. This run did not continuously ping the router or exercise a Bluetooth peripheral.
