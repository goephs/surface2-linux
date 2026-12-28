<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Normal power-on after shutdown and recovery from a dark display

These are two independent experiments on one 2013 Surface 2. The first addresses a tablet that needed a forced restart after Linux power-off. The second addresses a running X11 desktop with a faint backlight and no visible picture.

## What we observed

| Test | Result |
| --- | --- |
| Palmas POWERHOLD override alone | A short power press still failed after shutdown. |
| UEFI handler armed manually | Two normal starts after Linux shutdown. Windows started when the firmware selected the internal boot path. |
| Persistent UEFI service | One more normal start. On the next Linux boot the service verified its module and armed the handler at about 8 seconds. |
| Display reset | A four-second output cycle restored a black screen over SSH. On a subsequent boot the display returned at about 42 seconds, then touch initialization finished at about 111 seconds. |

These observations support the workaround. We cannot see the final firmware call after the journal stops, prove what caused the earlier failures, or guarantee recovery from every dark boot. The POWERHOLD trial tree remained installed for the UEFI tests.

## Before adapting the examples

Keep a known-good boot set and working SSH recovery. The tests used [the experimental USB build](usb.md), 32-bit ARM, a matching kernel build tree, LightDM and an existing X11 session. The stock preview does not include the early USB patch. Both units require the tested USB command line. The published baseline touchscreen example has its own filename checks. See the USB notes before combining them.

The source files below are templates. Replace `REPLACE_BUILD_SIGNATURE` with the verified build identity from your own /proc/version and match the release and build number in both guards. Keep the model and compatibility checks. The example account `surface-user` must be replaced in both User and XAUTHORITY. Inspect the exact unit and script before installation. The tests used build 44 of [this kernel revision](https://github.com/Open-Surface-RT/grate-linux/tree/21d89a4d51a7a7ff4000502d31417ae323c2c61c). A matching release string alone does not establish module compatibility.

## UEFI power-off

The tested 32-bit kernel uses the weak false default in [EFI reboot handling](https://github.com/Open-Surface-RT/grate-linux/blob/21d89a4d51a7a7ff4000502d31417ae323c2c61c/drivers/firmware/efi/reboot.c). Our [module](../power/s2efioff.c) uses that revision's system-off API. It checks EFI runtime support and registers a power-off callback at priority 225. If the firmware returns, the existing handlers can run. A hung firmware call cannot fall through. No firmware settings are written by the module.

Build against the exact configured kernel with its generated files and exports. For the test build we used vmlinux.symvers from the completed kernel build. Do not force-load a mismatched module. An out-of-tree module sets the kernel taint flag. This API differs on other Linux versions.

From the repository root, set KDIR to the matching build directory. Run the disarmed registration test before enabling anything.

```sh
make -C "$KDIR" M="$PWD/power" KBUILD_EXTRA_SYMBOLS="$KDIR/vmlinux.symvers" modules
sudo insmod power/s2efioff.ko armed=0
sudo cat /sys/module/s2efioff/parameters/armed
sudo rmmod s2efioff
sudo dmesg | grep s2efioff
```

Expect N and successful registration and removal. Stop on any error. After reviewing the [service](../systemd/surface-uefi-poweroff.service), install the module and a checksum of your own build.

```sh
sudo install -d /usr/local/lib/surface-uefi-poweroff
sudo install -m 0644 power/s2efioff.ko /usr/local/lib/surface-uefi-poweroff/
(cd power && sha256sum s2efioff.ko) | sudo tee /usr/local/lib/surface-uefi-poweroff/SHA256SUMS
sudo install -m 0644 systemd/surface-uefi-poweroff.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now surface-uefi-poweroff.service
sudo cat /sys/module/s2efioff/parameters/armed
```

Confirm Y and check the service journal after a fresh boot. Test only after saving work and unmounting removable storage. Shut down normally, wait 15 seconds after the screen goes dark and briefly press Power. Use Volume Down for a USB boot.

**Rollback.** To skip the service on one boot append `s2_no_uefi_off` to the launcher command line. To revert immediately while Linux runs, disable the service and unload the module. Stopping the unit alone deliberately keeps the callback available through systemd shutdown.

```sh
sudo systemctl disable --now surface-uefi-poweroff.service
sudo rmmod s2efioff
```

## Automatic display reset

The [reset script](../desktop/surface-display-reset) waits for DSI-1 at 1920 × 1080 on tty7, checks that the GPIO helper is absent, cycles the output for four seconds and wakes X11. It can briefly blank a working screen and may rearrange windows. The [unit](../systemd/surface-display-reset.service) runs after LightDM and before the touchscreen service. It requires xrandr, xset, timeout and access to the correct X session. It does not restart LightDM.

```sh
sudo install -m 0755 desktop/surface-display-reset /usr/local/lib/
sudo install -m 0644 systemd/surface-display-reset.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable surface-display-reset.service
```

After the next boot inspect `journalctl -b -u surface-display-reset -u surface-touch`. Look for the output restoration message before the touchscreen starts. A skipped reset can exit successfully. Verify the picture and finger input on the tablet.

**Rollback.** Run `sudo systemctl disable surface-display-reset.service` for subsequent starts. Both services live on internal Linux storage, so restoring the same USB boot files alone does not disable them.
