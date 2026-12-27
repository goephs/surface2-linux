<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Reproducing the startup sequence

Use this as a lab record. The commands assume the same hardware, the same kernel build, a prepared Linux root, working SSH recovery and LightDM with LXDE already configured. They do not set passwords or turn on automatic login. The test machine used an existing local autologin session. Consider physical access before enabling autologin on another tablet.

## 1. Verify the baseline

- Microsoft Surface 2, Tegra 114, 32-bit ARMv7, Bookworm ARMhf.
- Kernel `5.17.0-rc4-next-20220217-g21d89a4d51a7` with its matching module tree. The earlier rc3 kernel could boot but could not load the installed rc4 Wi-Fi module.
- [Panel test tree](display.md) on the launcher, text-mode kernel command line, X11 on tty7, charger connected and a visible desktop before testing any pin change.
- Confirm that you can log in over SSH and safely restore your USB files. Preserve existing configuration files before installing examples.

Check the [exact kernel and baseline DTB](prerequisites.md) before building. Use the [reference sources](../SOURCES.md). A checkout alone cannot recreate the original kernel build artifacts. Never force-load modules from another release.

## 2. Desktop

For software rendering, the tablet used an existing `/usr/share/X11/xorg.conf.d/20-noglamor.conf` from its distribution. After saving a copy, we changed AccelMethod from msdri3 to none in the modesetting section and kept UseGammaLUT off. Review your own configuration first. Avoid duplicate Device sections. The [X session snippet](../desktop/45surface-render) goes in `/etc/X11/Xsession.d/45surface-render`. Package updates may replace files under /usr/share.

Verify LightDM manually on an unused console first. Starting it changes the active display. The timer assumes the [multi-user boot argument](boot.md). It waits 15 seconds after timer activation, not after power-on.

```sh
sudo systemctl start lightdm.service
# Once the display is confirmed, run from the checkout root
sudo install -m 0644 systemd/surface-desktop.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable surface-desktop.timer
```

The test installation used a US pc104 keyboard. Configure your own layout with the distribution's keyboard tools.

## 3. Build the modules

Read [the GPIO risks](touch.md#risks-and-limits) first. This example uses a native ARM build with the **prepared build directory from the running kernel**. You need make, the matching compiler and binutils, and the kernel sources and generated headers. A full kernel build produces Module.symvers. The original test used a partial source tree and had to check symbols separately. Prefer a complete matching build and stop if symbols or ABI checks fail.

The original source revision was `21d89a4d51a7a7ff4000502d31417ae323c2c61c`. Its local version suffix and configuration must match. The tested kernel had CONFIG_MODVERSIONS off, CONFIG_HID built in and CONFIG_HID_MULTITOUCH unset. The separate external build below explicitly selects the upstream source as an external module. It does not rebuild or install a kernel. Run in a clean checkout, with KERNEL_SRC set to the exact upstream source directory and KDIR to the corresponding prepared build directory.

```bash
set -eu
test "$(uname -r)" = 5.17.0-rc4-next-20220217-g21d89a4d51a7
test "$(git -C "$KERNEL_SRC" rev-parse HEAD)" = 21d89a4d51a7a7ff4000502d31417ae323c2c61c
test -s "$KDIR/Module.symvers"
test "$(cat "$KDIR/include/config/kernel.release")" = "$(uname -r)"
mkdir -p build/hid build/pin
cp "$KERNEL_SRC"/drivers/hid/{hid-multitouch.c,hid-ids.h} build/hid/
echo 'obj-m := hid-multitouch.o' > build/hid/Makefile
cp touch/Makefile touch/s2pin.c build/pin/
make -C "$KDIR" M="$PWD/build/hid" modules
make -C "$KDIR" M="$PWD/build/pin" modules
for mod in build/hid/hid-multitouch.ko build/pin/s2pin.ko; do
  test "$(modinfo -F vermagic "$mod")" = "$(modinfo -F vermagic mwifiex_sdio)"
done
```

Matching version strings alone cannot guarantee compatibility. Review the source and build output, especially compiler and stack-protector configuration. No signing bypass or automatic module installation is provided.

## 4. Test once, then enable

The service starts only with the panel-test command-line token. It also checks the model, kernel, reset GPIO mapping, driver, display and tty. It does not check the full DTB hash. Inspect the actual tree separately. Do not overwrite a working installation without saving it first. Do not manually start a second GPIO helper.

```bash
set -eu
dst=/usr/local/lib/surface-touch
sudo install -d -m 0755 "$dst"
sudo install -m 0644 build/hid/hid-multitouch.ko build/pin/s2pin.ko "$dst/"
sudo install -m 0755 touch/init "$dst/init"
sudo sh -c 'cd /usr/local/lib/surface-touch && sha256sum hid-multitouch.ko s2pin.ko > checksums'
sudo install -m 0644 systemd/surface-touch.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemd-analyze verify surface-touch.service surface-desktop.timer
systemctl is-active lightdm.service
sudo systemctl start surface-touch.service
```

This drives a panel-owned GPIO for about one minute. The one-shot service waits for cleanup. Verify physical input, the log and the interrupt counts as described in [the touch test](touch.md). Only after success, run `sudo systemctl enable surface-touch.service`. This makes it a LightDM dependency. Allow two minutes after the next boot, then verify again.

## Rollback

Run from SSH or an accessible local terminal. Stopping the service can interrupt touch. Keep the keyboard available.

```sh
sudo systemctl disable --now surface-touch.service
sudo systemctl disable --now surface-desktop.timer
```

The stop hook attempts to unload only the modules the service loaded. Disabling the timer leaves an existing desktop running. With the multi-user boot argument, the next boot should stay in text mode. Restore the saved X11 settings if needed. For the previous panel behavior, restore the earlier USB command line while powered off. Do not alter Windows partitions.
