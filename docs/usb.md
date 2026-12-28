<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# USB 2.0 on the Surface 2

**A wired mouse and a SanDisk Ultra worked together through an unpowered four-port Genesys Logic hub (05e3:0608).** The same drive plugged directly into the tablet did not appear in Linux. This was one Tegra 114 tablet running Bookworm ARMhf from internal storage.

## Starting Linux with a USB 2.0 drive

The final launcher is a SAMDATA USB 2.0 drive labelled SURFACE2 with an active MBR FAT32 partition. The label helps identify the drive. The [startup procedure](../README.md#tested-startup-procedure) was tested with the same drive connected for both boots. Pressing Power alone started Windows directly. Volume Down plus Power opened the USB menu, where selecting Debian started Linux.

On the final Linux boot we checked the USB boot manager, menu store, launcher, kernel, device tree and command line against saved checksums. The running command line matched the USB copy. The X11 session was active and the display reset, delayed touchscreen initialization and UEFI power-off services all reported success. To check a similar installation, run these read-only commands after the desktop appears.

```sh
findmnt -no SOURCE,FSTYPE /
lsblk -o NAME,TRAN,LABEL,FSTYPE,MOUNTPOINT
systemctl is-active lightdm surface-display-reset surface-touch surface-uefi-poweroff
```

Look for an internal eMMC partition mounted as the ext4 root and a separate USB drive. The touch service may still be starting when the desktop appears. Check again after two minutes and try a tap on the glass.

The SAMDATA test reached the graphical desktop on rc4 build 44. The running command line matched the launcher, and Linux mounted its root filesystem from internal eMMC. The firmware did not expose an independent record of the launcher path. Linux detected the drive about 1.5 seconds into startup and mounted its FAT32 partition. After startup, eject that volume before unplugging the drive to free the port.

The SanDisk could start Linux even when Linux could not detect it directly afterwards. Firmware boot and Linux device detection are separate tests. After a disconnect during a later backup, all 427 launcher files still matched their SHA-256 checksums. We have not established long-term reliability or identified why the two drives behaved differently.

## What worked

After boot we connected the empty hub, inserted the drive into port 2, then plugged the mouse into port 1. Linux attached both to the host at `7d008000`. Bus numbers can change between boots.

| Connection | Observation |
| --- | --- |
| SAMDATA USB 2.0 directly connected | usb-storage at 480 Mbit/s on host 7d008000, no external hub |
| Wired optical mouse directly connected | Pointer moved and Linux attached usbhid at 1.5 Mbit/s |
| SanDisk Ultra directly connected | No detection at startup or after reinsertion |
| Unpowered hub directly connected | Four ports, 480 Mbit/s link |
| SanDisk Ultra (0781:5581) through hub | usb-storage at 480 Mbit/s, both FAT and ext4 partitions readable |
| Mouse and drive together | Two 128 MiB direct reads completed. During the second read we counted 64 mouse motion events and the tester reported smooth pointer movement. |

The link rate is not a storage benchmark. The hub test did not cover writes, USB 3.0, a USB root filesystem through the hub, or other hub models. A working hub also rules out a general inability to negotiate high-speed USB on this setup.

## What changed

The [original boot notes](boot.md) describe the earlier installation. Firmware could load the kernel from USB even when Linux saw only a root hub. Keep the root filesystem on internal storage for this comparison.

1. We kept the working panel settings and enabled `usb@7d008000` in host mode and its `usb-phy@7d008000` node. Both USB 2.0 hosts registered. The first mouse test still failed. Changing pad ownership briefly after startup did not detect the attached drive.
2. We built an experimental kernel from [the rc4 source revision](https://github.com/Open-Surface-RT/grate-linux/tree/21d89a4d51a7a7ff4000502d31417ae323c2c61c). A built-in subsystem init call ran before the Tegra PHY and ChipIdea host drivers. In observation mode the USB2 pad mux stayed at `0x4` throughout startup.
3. With the same build and our custom `s2_usb_pad1=legacy` option, the hook selected legacy USB 2.0 ownership for pad 1 about 45 ms into boot. It checked the model, device-tree nodes and expected initial value first. Readback was `0x0` before reset, before PHY setup, before host registration and at late init. The successful hotplug tests above followed.

This option exists only in the experimental build. The original rc4 kernel ignores it. This page documents findings and includes no kernel patch or boot image. The [NVIDIA driver](https://android.googlesource.com/kernel/tegra/+/2268683075e741190919217a72fcf13eb174dc57/drivers/usb/host/xhci-tegra.c) informed the ordering. These trials do not isolate timing as the only cause.

## Checking a comparable setup

Keep a separate copy of the known-good kernel, device tree, initrd and command line. The tested tablet also had local changes to both touchscreen startup checks to accept the USB test tree. The published touchscreen example targets the baseline panel filename. Changing the filename alone can skip touch initialization.

```sh
sudo dmesg | grep -E 's2-pad1|ci_hdrc|usb-storage|new high-speed|new low-speed'
lsusb -t
lsblk -o NAME,TRAN,SIZE,FSTYPE,MOUNTPOINT
```

Check for child devices below the root hub and verify the intended drive before any storage test. Unmount all partitions before removing a drive. Avoid live controller unbind/rebind on this setup. An earlier attempt hung the tablet. Later tests used a [UEFI shutdown service](power-display.md) to address forced restarts.
