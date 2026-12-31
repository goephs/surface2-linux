<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Magic Mouse 2 on Surface 2

On one Bookworm ARMhf tablet, a second rechargeable Magic Mouse 2 tracked smoothly with generic HID. With the dedicated Linux driver, pointer movement and one-finger vertical scrolling were smooth. A two-finger swipe changed desktops or windows on this desktop. Gesture mappings depend on the session. The first mouse still tracked poorly with either driver, even with Wi-Fi off.

## Cold boot results

The primary SURFACE2 USB launched Debian 12.14 from internal storage into the graphical desktop with experimental rc4 build 44. Bluetooth powered up automatically, the trusted mouse reconnected and Wi-Fi connected automatically by 15.84 seconds. All 422 launcher files matched the tested USB configuration.

With the mouse switched on, the helper detected a usable input device **13.72 seconds after Linux started**. The earlier boot without the helper took about 86 seconds and included a manual wake attempt. These times exclude firmware and boot menu time.

| Event after Linux startup | Test USB | Primary SURFACE2 USB |
| --- | ---: | ---: |
| Driver service finished | 9.18 s | 8.49 s |
| Reconnection helper started | 9.37 s | 8.70 s |
| BlueZ connection requested | 13.82 s | 12.69 s |
| Driver bound and input event available | 15.02 s | **13.72 s** |

These are individual cold boots on one tablet. The 1.30-second difference between the two helper runs does not establish a speed advantage for either drive. The helper checks the matching mouse, driver and event device. It makes at most one connection request after the adapter powers up and BlueZ reports the mouse paired and trusted. Normal Bluetooth reconnection remains available.

## Requirements

Use the [working Bluetooth setup](bluetooth.md) with hci0, s2bt.service, `s2bt=trial` and `/opt/s2bt/enabled`. Keep a known working boot drive and keyboard available. These units target only `5.17.0-rc4-next-20220217-g21d89a4d51a7` build #44 SMP PREEMPT with no existing Magic Mouse driver. Check `uname -a` and `modinfo hid_magicmouse` before proceeding. The module affects all supported Magic Mouse devices. The early helper targets Bluetooth HID 004C:0269 only.

## Build and enable

From the repository root on the tablet, use a matching fully built kernel tree with the exact configuration, generated headers and Module.symvers. Pass a separate kernel output directory as the second argument if needed. The [build script](../mouse/build) verifies both [upstream source files](../SOURCES.md) and builds outside the checkout. The original trial checked imports separately because its symbol table was missing. This recipe requires the table. Stop on any build or version mismatch.

```bash
bash mouse/build /path/to/kernel/source
out=/path/printed/by/build
modinfo -F vermagic "$out/hid-magicmouse.ko"
```

After checking compatibility, install on a fresh setup. Save any previous copies first.

```bash
d=/usr/local/lib/surface-magicmouse
sudo install -d "$d" /usr/local/lib/surface-mouse-reconnect
sudo install -m 0644 "$out/hid-magicmouse.ko" "$out/SHA256SUMS" "$d/"
sudo install -m 0755 mouse/control "$d/control"
sudo install -m 0644 mouse/early /usr/local/lib/surface-mouse-reconnect/early
sudo install -m 0644 systemd/surface-{magicmouse,mouse-reconnect}.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable surface-magicmouse.service
```

For optional early reconnection, pair the intended mouse through Bluetooth settings and mark it trusted. Find its address with `bluetoothctl devices Paired` and confirm with `bluetoothctl info ADDRESS`. Keep that address local. Replace the placeholder below with the six colon-separated hex pairs.

```bash
echo 'MAGIC_MOUSE_ADDRESS=REPLACE_ME' | sudo tee /etc/default/surface-mouse-reconnect >/dev/null
sudo systemctl enable surface-mouse-reconnect.service
```

Cold boot through the Bluetooth launcher with the mouse on. Check movement and vertical scrolling, then inspect the log.

```bash
sudo journalctl -b -o short-monotonic -u surface-magicmouse -u surface-mouse-reconnect
```

Look for `input ready` or `already ready`. The helper normally becomes inactive after exiting. Exit success alone does not confirm input.

## Roll back

Disable the helper alone to keep scrolling with ordinary Bluetooth reconnection. The second command unloads the dedicated driver and attempts to rebind generic HID. Reboot if necessary. Neither step removes pairing or changes Wi-Fi or the boot drive.

```bash
sudo systemctl disable --now surface-mouse-reconnect.service
sudo systemctl disable --now surface-magicmouse.service
```
