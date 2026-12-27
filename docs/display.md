<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Display and Palmas experiments

The baseline was a working Surface 2 host-mode DTB paired with the rc4 kernel. The device tree from a different source checkout can describe different pins. Check the paths and properties before comparing results.

| Test tree | Only change from previous tree | Observation |
| --- | --- | --- |
| s2-host.dtb | Local baseline | Some visible starts and some dark starts |
| s2-pmc-test.dtb | Remove `nvidia,invert-interrupt` at `/pmc@7000e400` | Palmas count stayed at 2 after 90 seconds. The panel was still dark. |
| s2-panel-test.dtb | Replace `regulator-always-on` with `regulator-boot-on` at `/i2c@7000d000/pmic@48/regulators/fet4` | Visible desktop on the test boot and a later cold boot |

The [offline tool](../tools/trees.sh) creates both variants from a matching local baseline. It requires the device-tree compiler tools, refuses to overwrite output files and never installs them. From a clean working directory run `bash tools/trees.sh /path/to/s2-host.dtb` and review both printed diffs. Use a separate launcher copy to test one change at a time.

## Why these changes

After restarting from Windows, the Palmas parent interrupt reached 100,001 and Linux disabled it after 74 seconds. Graphics initialization took about 33 seconds. The PMIC output was configured active high while Tegra inversion was enabled. The other boots used different startup conditions. A repeat Windows restart is needed to establish causality. One earlier dark boot had no interrupt storm.

The Samsung 106HL02 link reported video enabled and no buffer error. The desktop rendered, yet only a faint backlight was visible. During a sleep/wake trace, the backlight and LDO3 cycled while FET4 stayed enabled. The firmware power routine references the register mapped to FET4. Allowing the panel driver to release that supply was a testable difference. A boot-on flag does not guarantee a power cycle. Avoid directly writing regulator registers.

## Compare boots

Wait at least 100 seconds. Record visible output, boot type, whether the charger is attached, and the counts below. Linux IRQ numbers can change. Use device names.

```sh
grep -E 'palmas|GPIO 118|7000c400' /proc/interrupts
sudo journalctl -k -b -o short-monotonic | grep -Ei 'Initialized tegra|nobody cared|Disabling IRQ'
systemctl is-active lightdm
```

Return to the previous tree if the panel, charging or other hardware regresses. A powered backlight and an X11 screenshot cannot confirm a visible image.
