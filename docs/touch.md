<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# The GPIO 108 experiment

**Observed on one Surface 2, on AC power, with the panel test tree and custom multitouch module.** GPIO 108 is the Tegra GPIO line PN4 on this build. It is not the touchscreen interrupt pin. Here Linux happened to assign IRQ number 108 to GPIO **118**. Match the label rather than the IRQ number in the first column.

## From detection to input

The device at I²C address 0x4b identified itself as 03EB:843C. X11 listed a touchscreen but taps produced no new interrupts. Touch worked under Windows. Rebinding the I²C driver, loading hid-multitouch alone, an additional second of power-up time and two alternate reset sequences all failed to restore touch. The controller answered descriptor reads and reported a maximum of five contacts. That feature report did not show actual touch input.

The firmware charger routine sets GPIO 108 high with AC present. A separate display-related routine toggles it. In contrast, the running panel driver claimed it as an active-low reset output and left it physically low. We tested a delayed high interval after the desktop and multitouch driver were up.

| Stage | GPIO 118 interrupt count | I²C controller interrupt count | Physical test |
| --- | ---: | ---: | --- |
| Before | 1 | 24 | No response |
| GPIO 108 high | 177 | 904 | Taps and swipes worked |
| Restored low | 344 | 1,739 | Touch still worked |

These are cumulative interrupt counts, not a count of fingers. On a later cold boot the service started the pulse near 35 seconds, restored low near 95 seconds and finished near 100 seconds. After completion the touch interrupt count rose from 225 to 257 and a tap opened the menu.

## Risks and limits

The [experimental helper](../touch/s2pin.c) accesses an existing GPIO descriptor owned by the panel driver. It cannot coordinate with every display power transition. It checks direction, polarity and initial state, but those checks do not establish ownership or verify board wiring. Directly loading the helper bypasses the service's device checks. Do not use this as a general GPIO utility. Do not change display modes, suspend, unplug power or close the cover during the test.

The kernel helper schedules restoration after 60 seconds and also attempts restoration on unload. It does not need to remain loaded. A shorter pulse, battery behavior and the need for the custom HID driver remain untested. The service does not sense AC state. A proper driver fix should coordinate ownership with panel power management. No change to reset polarity at boot was necessary for this result.

## Verify without driving the pin

```sh
systemctl status surface-touch.service --no-pager
sudo journalctl -b -u surface-touch.service -o short-monotonic
grep -E 'GPIO 118|7000c400' /proc/interrupts
```

Tap the glass and repeat the last command. Confirm a visible response as well. If a test fails, record the stage at which it failed and follow the [rollback procedure](setup.md#rollback).
