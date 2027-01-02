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
- **Desktop** — Open the LXPanel update icon, choose **Show Updates** and review the list before **Install Updates**. The plugin uses PackageKit with the APT backend. We verified installation after applying the [package rules](#protecting-the-working-configuration) and [repairing the installer dialog](#repairing-the-taskbar-dialog). The package selection can differ from the terminal preview.

After either route, run the audit and dependency checks above. If either reports errors, investigate before rebooting. After a clean upgrade, use the [USB startup procedure](../README.md#tested-startup-procedure). Check the mount again, run `uname -r` and follow the [hardware checks](usb.md#starting-linux-with-a-usb-20-drive).

Our post-upgrade boot retained build 44. The desktop, touch, keyboard, touchpad, speakers, Wi-Fi and USB worked. The power-off module reported armed. All 422 USB launcher files matched the pre-upgrade checksums.

## Before updating a Bluetooth-enabled system

The [Bluetooth configuration](bluetooth.md) checks the original Wi-Fi firmware and module hashes before loading the experimental stack. On our installation, `firmware-libertas` owns `/lib/firmware/mrvl/sd8797_uapsta.bin`. PackageKit listed that package even when `apt-get -s upgrade` proposed no changes. A separate `apt-get -s dist-upgrade` simulation proposed removals and Raspberry Pi kernel packages. That simulation does not predict the exact desktop transaction.

Review the proposed changes before installing. Preserve both launchers, the original firmware, matching drivers and audio settings. If a file changes, verify the new stock radio and recovery path before accepting a new checksum. Keep a local way to recover if SSH drops.

## Protecting the working configuration

The [37 APT rules](../apt/90-surface2-rc4.pref) reflect one Bookworm ARMhf installation on rc4 build 44. Each gives the tested version priority 990. The ARM64 Pi v8 image was installed alongside ARMhf packages on this machine. The Pi package versions do not identify the running Surface kernel.

Protecting just firmware, kernel packages, networking and audio still allowed four desktop package removals in a full-upgrade simulation. The published set also covers pending camera, graphics, desktop and updater changes. These preferences can delay security fixes. Review them regularly and test newer versions with a recovery launcher available. They cannot block every new dependency, removal or explicit version request.

From the repository root, compare the sample with your installed versions. This Bash check stops on a missing or different version. Adapt a local copy for a different installation instead of forcing old versions.

```bash
(
  set -eu
  policy=apt/90-surface2-rc4.pref
  count=0
  while read -r pkg ver; do
    pkg=${pkg%:any}
    actual=$(dpkg-query -W -f='${Status} ${Version}' "$pkg")
    [ "$actual" = "install ok installed $ver" ] || {
      echo "Review $pkg ($actual), expected $ver"
      exit 1
    }
    count=$((count+1))
  done < <(awk '/^Package:/ {p=$2} /^Pin: version/ {print p,$3}' "$policy")
  [ "$count" -eq 37 ]
  apt-get -s -o Dir::Etc::preferences="$PWD/$policy" dist-upgrade
)
```

The simulation substitutes the main preferences file and retains the preferences directory. Check existing local policy first. Only proceed after reviewing the entire plan. For a matching installation with no existing file at this destination, run the following separately.

```sh
sudo cp -n apt/90-surface2-rc4.pref /etc/apt/preferences.d/90-surface2-rc4.pref
cmp apt/90-surface2-rc4.pref /etc/apt/preferences.d/90-surface2-rc4.pref
apt-cache policy firmware-libertas libspa-0.2-bluetooth linux-image-rpi-v8:arm64
apt-get -s dist-upgrade
```

Check that installed and candidate versions agree. Reopen **Show Updates**. Stop if the desktop list contains unexpected packages. To undo only this policy, move the file you added out of the preferences directory with `sudo mv -n /etc/apt/preferences.d/90-surface2-rc4.pref /root/90-surface2-rc4.pref.disabled`. Verify the move and preview changes again. This does not uninstall applications.

## Repairing the taskbar dialog

On LXPanel with `lxplug-updater` 0.17, **Install Updates** closed the list twice without starting an installation. The LXDE session log at `~/.cache/lxsession/LXDE-pi/run.log` reported a GTK error opening `/usr/share/lxpanel/ui/lxpanel-modal.ui`. The installed `wf-panel-pi` package supplied the same dialog in a different directory.

Only use this workaround for that missing file. Confirm the source belongs to the expected package with `dpkg-query -S /usr/share/wf-panel-pi/ui/lxpanel-modal.ui`. We verified that GTK 3 could load the window, message, progress bar and both buttons.

```sh
src=/usr/share/wf-panel-pi/ui/lxpanel-modal.ui
dst=/usr/share/lxpanel/ui/lxpanel-modal.ui
test -r "$src" && sudo ln -sT "$src" "$dst"
```

The command leaves an existing destination alone. Reopen **Show Updates**, review the list, click **Install Updates** once and authenticate locally. Monitor with `journalctl -fu packagekit` and `tail -f /var/log/dpkg.log`. A successful simulation alone does not prove installation. Verify package versions and run `dpkg --audit` and `sudo apt-get check`.

To undo the workaround, remove only the matching symbolic link while the installer is closed.

```sh
dst=/usr/share/lxpanel/ui/lxpanel-modal.ui
[ "$(readlink "$dst")" = /usr/share/wf-panel-pi/ui/lxpanel-modal.ui ] && sudo unlink "$dst"
```

## Verified application updates

| Route | Installed versions | Package changes |
| --- | --- | --- |
| Terminal, targeted install with removals blocked and recommendations omitted | Firefox 142.0.1, Chromium 156.0.8078.159, VLC 3.0.24 | 13 upgrades, nine new dependencies, zero removals |
| LXPanel via PackageKit after pinning | PiClone 0.32, Raspberry Pi Imager 2.0.11, Scratch 3 3.30.9 | Three upgrades, eight new dependencies, zero removals |

After the terminal update, an unrestricted full-upgrade simulation proposed 38 upgrades, 101 new packages and five removals. With the 37 rules active, PackageKit's preview matched the actual desktop transaction. The installer spent over a minute unpacking Scratch 3. The transaction completed successfully in about 158 seconds.

All 37 protected versions still matched. Package checks passed, the running rc4 kernel and USB boot files were unchanged, Wi-Fi remained connected and Bluetooth stayed powered. Speaker volume remained at 51% and the microphone stayed muted. These checks were made in the running session. Application use and a post-update cold boot are separate tests.

## Build 45 taskbar update on internal FS2

After the [four-hour radio check](bluetooth.md#four-hour-check-on-build-45), we used **Show Updates** on the Bookworm taskbar. With the 37 package rules and LXPanel dialog workaround in place, we reviewed the two offered packages and clicked **Install Updates** once. PackageKit reported success after 18.5 seconds.

| ARM package | Previous version | Installed version |
| --- | --- | --- |
| `libsrt1.5-gnutls` | `1.5.1-1+deb12u2` | `1.5.1-1+deb12u3` |
| `wpasupplicant` | `2:2.10-12+deb12u3` | `2:2.10-12+deb12u5` |

To check a similar update, look for the completed transaction in `journalctl -b -u packagekit`, check installed versions with `dpkg -l libsrt1.5-gnutls wpasupplicant` and run `dpkg --audit`. Review the offered packages again on each run.

The audit was clean. Wi-Fi received all three replies from the local gateway. Bluetooth was powered and pairable, and the Wi-Fi recovery service remained active. These checks covered the running session only. Reboot and Bluetooth peripheral use were outside this update test.

## Undo the mount

When no package operation is running, use `sudo systemctl disable --now boot-firmware.mount`. The package files remain in the source directory. Future firmware or initramfs updates may fail again while the mount is disabled.
