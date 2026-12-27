<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Boot layout and recovery

## Scope

Start with a Surface 2 already able to launch a compatible Linux kernel from USB. See the [Open Surface documentation](../SOURCES.md) for background. Secure boot preparation, Windows recovery creation and disk resizing are outside the example scripts. Have a verified recovery copy on separate storage, a working Windows boot and a known-good USB fallback before changing anything.

## Layout used on one 64 GB tablet

| Location | Role |
| --- | --- |
| Internal Windows, EFI and recovery partitions | Retained |
| 4 GiB FAT32 transfer space | Staged compressed filesystem chunks |
| 20 GiB internal ext4 partition | Linux root |
| USB EFI partition | Existing launcher, kernel, device tree and command line |

A USB root stalled after firmware handed control to Linux. An unpowered hub and disabling USB autosuspend did not restore the drive. A small RAM shell could see internal storage. The working route was to stage a compressed ARMhf **partition image**, verify each chunk, reconstruct it into the reserved Linux partition and verify the result before growing ext4. The image was prepared with a matching root entry in fstab, no dependency on a USB firmware mount and no automatic USB expansion script. A partition image written to a whole disk would destroy the partition layout.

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
