<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Experimental preview 0.1.0

**Suggested GitHub title** — Surface 2 Linux 0.1.0 experimental preview

A Microsoft Surface 2 running Bookworm ARMhf reached the LXDE desktop and accepted finger input after a cold boot. This preview documents the exact inputs and measurements from that tablet, including a delayed transition on GPIO 108. It includes an offline boot-file verifier, a device-tree comparison tool, a desktop timer and an experimental touchscreen service.

## Read before testing

- The target is the 2013 ARMv7 Surface 2 with Tegra 4. Other Surface models have different hardware.
- The GPIO helper shares a line with the Samsung display driver. It cannot guarantee safe coordination with display power changes. The observed sequence used AC power. The service does not enforce that condition.
- Since this preview, [USB hub tests](usb.md) confirmed simultaneous mouse input and storage reads. Direct SanDisk detection remains unresolved. Later [power and display tests](power-display.md) document two reversible workarounds. A second tablet and an independent clean kernel build have yet to be tested.
- No operating system, firmware, prebuilt drivers, boot images or automated disk operations are included. Keep a recovery path before changing anything.

For help comparing your tablet with the experiment, try the [AI-assisted troubleshooting guide](../SUPPORT.md). The host provides hardware observations and no individual Linux support.

Start with [prerequisites](prerequisites.md), [the touch experiment](touch.md) and [rollback](setup.md#rollback). See [credits](../AUTHORS.md) and [licensing](../LICENSE). Independent test reports are welcome using the [reporting guide](../REVIEW.md#reporting-a-test).
