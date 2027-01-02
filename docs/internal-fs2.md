<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# USB-free Bookworm startup from internal storage

On one Surface 2 (Tegra 4), Windows RT 8.1 **Restart** opened a second Microsoft boot menu. After five seconds it selected **Debian Linux Bookworm** automatically. Raspbian GNU/Linux 12 reached the graphical desktop on the experimental ARMv7 kernel 5.17.0-rc4 build 45. No USB device was attached.

**Windows is still first in firmware.** The second menu defaults to Debian whenever that menu is launched. Only the firmware request to visit it was one-time. We repeated the USB-free restart using a Windows desktop shortcut. Normal power-on still starts Windows. We have not established a permanent interactive selector.

## What needs to be in place

This is a field report for an already converted device. Start with the [Windows prerequisites](boot.md#before-changing-windows) and [kernel and device tree notes](prerequisites.md). We used an early restored Windows RT installation. Compatibility with fully updated stock firmware is unknown. The repository does not supply Microsoft binaries, a boot database or a ready-to-flash image.

Before changing startup, back up the EFI files, both boot configuration databases (BCD) if present, and firmware listing off-device. Verify an independent [USB recovery boot](usb.md#starting-linux-with-a-usb-20-drive). Do not format or resize partitions for this test.

| Location on the test tablet | Role |
| --- | --- |
| Windows EFI system partition | Original Microsoft manager and Windows BCD. Leave both intact. |
| FS2, an existing 4 GiB internal FAT32 transfer partition | Separate Microsoft launcher, its own BCD and build 45 startup files. FS2 is a nickname. Identify the volume on your own device. |
| Internal 20 GiB ext4 partition | Existing Linux root, selected by its own PARTUUID. |

## How the test was set up

1. We matched the Microsoft ARM32 launcher (6.3.9600.18233), menu and fonts from our working USB backups. The original internal Windows manager was 6.3.9600.16415. A menu using the original manager had previously rejected the Debian entry with error 0xc0000428.
2. On FS2 the separate launcher was at `\EFI\Boot\bootarm.efi`. Its menu was at `\EFI\Microsoft\Boot\BCD` with the matching Fonts directory. The Debian entry referred to `\test.efi` on the boot volume. The existing FS2 root contained `boot.efi` (the build 45 kernel), `cmdline.txt`, `initrd` and `s2-usb-pad1.dtb`. The command line matched our working build 45 card apart from the marker `s2test.fs2=45`. We kept the tablet-specific root identifier. The direct GRUB recovery USB uses a different boot.efi on the stick and depends on the kernel on FS2.
3. We created a separate firmware entry by copying the Windows manager entry and changing only the new entry's description, device and path. We checked that it pointed to the transfer partition and its launcher, with the original Windows manager still first. The first one-time test displayed both choices and timed out to Windows after ten seconds.
4. Because the keyboard could not select Debian, we backed up the FS2 BCD and set **only that store** to default to Debian after five seconds. We verified the original Windows entry and both menu entries before requesting the FS2 firmware entry once.

## Restart into Debian from the Windows desktop

The following steps worked on Windows RT 8.1 with the separate FS2 entry and a locally configured shortcut. The shortcut and its helper contain device-specific references and are not distributed here. Without a shortcut, use the [manual procedure below](#repeat-the-restart-on-an-already-configured-tablet).

1. Save your work. Disconnect USB storage. On the Windows desktop, double-tap **Restart into Debian**. Windows requested administrator approval automatically on our Surface 2. Approve the prompt. If that route fails, right-click the shortcut and choose **Run as administrator**. We also tested that route successfully.
2. At the helper's confirmation prompt, type **Y** and press Enter. Pressing Enter without Y cancels before the one-time request. Let the helper initiate the restart.
3. When the second menu appears, **leave it untouched for five seconds**. Debian Linux Bookworm should start automatically. See [verification](#verify-the-result) below.

We confirmed build 45, the FS2 marker, the internal Linux root, an active display manager and no USB devices beyond the root hubs. We checked the installed shortcut and confirmed that its **Run as administrator** flag was set. On the double-tap test, [Bluetooth and Wi-Fi initialized automatically](bluetooth.md#build-45-internal-restart) with the radio configuration already enabled.

### How the local shortcut works

The link requests administrator privileges and launches a helper stored in an administrator-protected directory. The helper checks the tablet, partition, launch files, menu defaults and firmware order. It refuses to replace a pending boot request. After confirmation it rechecks the settings, sets the firmware boot sequence for one restart, verifies the selection and requests a restart without forcing applications closed. If Windows blocks a restart, check for a pending selection before trying again. Use your own identifiers from the procedure below.

### If the countdown stops

On this tablet, pressing a volume button moved the highlight and cancelled the countdown. Power, the Windows bezel button and touch did not confirm a selection. The keyboard cover worked at the USB menu but did not navigate the internal menu. A wired USB keyboard connected even after the menu appeared let us press Enter on the highlighted entry. We found no supported setting to restart the timer after navigation.

## Repeat the restart on an already configured tablet

In an elevated Windows Command Prompt, inspect the entries first. Substitute the actual FS2 drive letter for X. Stop if either partition, file path, default or identifier is uncertain, or another one-time selection is pending.

```bat
bcdedit /enum firmware /v
bcdedit /store X:\EFI\Microsoft\Boot\BCD /enum all /v
```

Confirm that Windows is first in the firmware list, the separate FS2 entry points to X: and its launcher, and the FS2 store defaults to Debian with timeout 5. The two identifiers serve different purposes. Use the **firmware entry** for FS2 in the following template, never the Debian menu identifier. Replace the placeholder with the local GUID including braces.

```bat
bcdedit /set {fwbootmgr} bootsequence {FS2-FIRMWARE-GUID}
bcdedit /enum firmware /v
```

Check that bootsequence contains just the FS2 entry and the permanent order still begins with Windows. Disconnect USB storage, choose **Restart** in Windows and leave the keyboard and volume buttons alone. The five-second countdown starts when the menu appears.

## Verify the result

```sh
uname -a
cat /proc/cmdline
findmnt -no SOURCE,FSTYPE /
lsblk -o NAME,TRAN,FSTYPE,LABEL,MOUNTPOINT
lsusb
systemctl is-active lightdm surface-touch surface-display-reset surface-uefi-poweroff
```

We saw build #45 and the FS2 marker. The complete running command line matched the file on FS2 byte for byte. The microSD was mounted as data and had a different command line. Only USB root hubs were present. The root filesystem was internal ext4. LightDM ran and the delayed touch, display reset and UEFI shutdown services reached active status. Service status alone does not establish physical touch or shutdown behaviour.

## Recovery

If the menu times out to Windows, check the two BCD stores separately before another attempt. The firmware request is consumed once. Normal startup should return to Windows. Avoid interrupting Windows update screens. If necessary use the independent USB launcher with Volume Down and Power. Restore only the affected store from its own backup. Never copy the FS2 BCD over the Windows BCD.
