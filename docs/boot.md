<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Boot layout and recovery

## Scope

## Before changing Windows

The owner reports that the Surface 2 was fully updated as of 2024, then restored Windows RT 8.1 to an early, unupdated state before the Linux conversion. We could not confirm which tutorial the owner used. Restoring Windows alone does not establish that the tablet can boot Linux.

The community [Tegra Jailbreak USB guide](https://windows-rt-devices.gitbook.io/windows/tools/tegra-jailbreak-usb) covers the Surface 2. It reports that updates after October 2016 can block the Golden Keys method, even after a reset from the built-in recovery partition. It lists selective update removal as a possible alternative to a full recovery. We tested neither route as part of this project. We have no verified procedure that keeps all updates installed.

If your tablet already boots a compatible Linux kernel from USB, skip Windows recovery. Otherwise, stop before repartitioning. A full recovery can erase personal files and an older Windows installation lacks security fixes. Back up your data and verify separate recovery media first.

## Boot prerequisites

Start with a Surface 2 already able to launch a compatible Linux kernel from USB. See the [Open Surface documentation](../SOURCES.md) for background. Secure boot preparation, Windows recovery creation and disk resizing are outside the example scripts. Have a verified recovery copy on separate storage, a working Windows boot and a known-good USB fallback before changing anything.

## Layout used on one 64 GB tablet

| Location | Role |
| --- | --- |
| Internal Windows, EFI and recovery partitions | Retained |
| 4 GiB FAT32 transfer space | Staged compressed filesystem chunks |
| 20 GiB internal ext4 partition | Linux root |
| USB EFI partition | Existing launcher, kernel, device tree and command line |

A USB root stalled after firmware handed control to Linux. A [later USB experiment](usb.md) confirmed storage reads through a hub after booting from internal storage. An unpowered hub and disabling USB autosuspend did not restore the drive. A small RAM shell could see internal storage. The working route was to stage a compressed ARMhf **partition image**, verify each chunk, reconstruct it into the reserved Linux partition and verify the result before growing ext4. The image was prepared with a matching root entry in fstab, no dependency on a USB firmware mount and no automatic USB expansion script. A partition image written to a whole disk would destroy the partition layout.

Do not infer partition numbers from this example. On the test system the following read-only checks identified the mounted root and its partition identifier.

```sh
lsblk -o NAME,SIZE,FSTYPE,PARTUUID,MOUNTPOINT
findmnt -no SOURCE,FSTYPE /
uname -r
```

Keep identifiers local. The following illustrates the single line in the USB launcher's cmdline.txt. Replace the placeholder with the ext4 partition's PARTUUID. Do not use the filesystem UUID in that position. The device-tree filename is also a condition in the touch service.

```text
dtb=s2-panel-test.dtb root=PARTUUID=<LINUX-PARTUUID> rootfstype=ext4 rootwait rw console=tty1 cpuidle.off=1 usbcore.autosuspend=-1 panic=0 systemd.unit=multi-user.target consoleblank=0 loglevel=8 ignore_loglevel systemd.show_status=1
```

These were diagnostic settings. The systemd timer separately starts LightDM. A kernel command line selecting multi-user mode alone does not prevent that timer from firing.

## Recovery sequence

- Save the original command line and its matching kernel and tree together. Keep the original filenames. Test changes under a new tree filename.
- If touch fails, disable the [touch service](setup.md#rollback). Selecting an earlier tree also skips the service.
- For a dark screen, first check SSH. A running desktop can still have a dark physical panel. Disable the desktop timer for a console boot. Switching the display to a different controller interrupted remote access in one test.
- If Linux becomes unreachable, shut down safely if possible. Restore the saved USB launcher settings on a separate computer. To try Windows, start without the USB launcher. No internal EFI changes are needed for this layout.
