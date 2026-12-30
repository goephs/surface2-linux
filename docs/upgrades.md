<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Updating Bookworm on the Surface 2

This procedure was tested on a Raspberry Pi OS Bookworm armhf installation adapted for Surface 2, using a custom rc4 build 44 kernel on USB and an internal ext4 root. It covers package updates within Bookworm. It does not upgrade the distribution or the custom kernel.

## Why the upgrade stopped

During an APT upgrade, raspi-firmware expected /boot/firmware to be a mount point. The directory existed but was empty. Both the firmware installer and the initramfs update hook failed. Five dependent packages were left unconfigured as well.

The [optional mount unit](../systemd/boot-firmware.mount) gives Raspberry Pi package scripts a directory on the Linux root filesystem. It used about 114 MiB after setup. The Surface continues to start via the USB launcher. **Keep the Windows EFI partition and the USB launcher out of /boot/firmware.**

## One-time setup for this layout

Back up the launcher, Windows EFI files and working Linux configuration. Run these checks from the repository root.

```sh
findmnt -T /boot/firmware
ls -la /boot/firmware
systemctl cat boot-firmware.mount
cat /etc/fstab
df -h /
sudo dpkg --audit
```

Proceed only if the target is an empty, ordinary directory on the Linux root and there is no existing unit or fstab entry for it. A missing unit is expected on first setup. If the unit already exists, verify its source before updating. Do not use this workaround on a Raspberry Pi or a system that boots from this directory.

```sh
sudo mkdir -p /var/lib/surface2-raspi-firmware
sudo install -m 0644 systemd/boot-firmware.mount /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now boot-firmware.mount
findmnt -M /boot/firmware
```

Confirm the source is the internal Linux root with the subdirectory /var/lib/surface2-raspi-firmware. Stop if the mount failed or points elsewhere.

## Repair used on the test tablet

Only for the same seven incomplete packages reported by dpkg, after the mount is active, we ran the following.

```sh
sudo dpkg --configure raspi-firmware libraspberrypi0:armhf libraspberrypi-bin libraspberrypi-doc libraspberrypi-dev sense-hat initramfs-tools
sudo dpkg --audit
sudo apt-get check
```

Allow several minutes for the Raspberry Pi initramfs images to finish. All seven packages configured successfully. The audit returned no entries and the dependency check passed.

## Routine updates

Use one interface at a time. Check the mount before updating and keep a verified copy of the USB launcher available.

- **Terminal** — Run `sudo apt-get update`, then `apt-get -s upgrade` to preview changes. Review the plan before running `sudo apt-get upgrade`. Packages held back may need separate review.
- **Desktop** — Open the LXPanel update icon, choose **Show Updates** and review the list before **Install Updates**. The plugin uses PackageKit with the APT backend. Cache refresh and update discovery succeeded after reboot. Installation through the button has not been tested. The package selection can differ from the terminal preview.

After either route, run the audit and dependency checks above. If either reports errors, investigate before rebooting. After a clean upgrade, use the [USB startup procedure](../README.md#tested-startup-procedure). Check the mount again, run `uname -r` and follow the [hardware checks](usb.md#starting-linux-with-a-usb-20-drive).

Our post-upgrade boot retained build 44. The desktop, touch, keyboard, touchpad, speakers, Wi-Fi and USB worked. The power-off module reported armed. All 422 USB launcher files matched the pre-upgrade checksums.

## Before updating a Bluetooth-enabled system

The [Bluetooth configuration](bluetooth.md) checks the original Wi-Fi firmware and module hashes before loading the experimental stack. On our installation, `firmware-libertas` owns `/lib/firmware/mrvl/sd8797_uapsta.bin`. PackageKit listed that package even when `apt-get -s upgrade` proposed no changes. A separate `apt-get -s dist-upgrade` simulation proposed removals and Raspberry Pi kernel packages. That simulation does not predict the exact desktop transaction.

Review the proposed changes before installing. Preserve both launchers, the original firmware, matching drivers and audio settings. If a file changes, verify the new stock radio and recovery path before accepting a new checksum. Keep a local way to recover if SSH drops.

## Undo the mount

When no package operation is running, use `sudo systemctl disable --now boot-firmware.mount`. The package files remain in the source directory. Future firmware or initramfs updates may fail again while the mount is disabled.
