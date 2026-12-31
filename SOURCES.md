<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Sources and attribution

- [UniSphere Systems, Linux on Microsoft Surface 2](https://unisphere.systems/en/articles/linux-on-surface-2) supplied [surface-dmic.c](audio/surface-dmic.c), unchanged from modules/dmic in kit 1.0.0. Its source header specifies [GPL-2.0-only](LICENSES/GPL-2.0-only.txt). The startup helper and systemd service are local additions.

- [Open Surface Wiki hardware roadmap](https://open-rt.gitbook.io/open-surface-wiki/introduction/roadmap) gives the community hardware support context. The results here describe a specific tablet.
- [Open Surface RT kernel guide](https://open-rt.gitbook.io/open-surfacert/surface-rt/linux/kernel) introduces the community kernel work. Use the correct board target.
- [Open-Surface-RT/grate-linux at the tested revision](https://github.com/Open-Surface-RT/grate-linux/tree/21d89a4d51a7a7ff4000502d31417ae323c2c61c) is the source reference for the panel, GPIO, Palmas, I²C and HID drivers. The checkout's DTS differs from the actual host-mode tree in this experiment.
- [Linux hid-magicmouse.c](https://github.com/Open-Surface-RT/grate-linux/blob/21d89a4d51a7a7ff4000502d31417ae323c2c61c/drivers/hid/hid-magicmouse.c) credits Michael Poole and Chase Douglas (GPL-2.0-or-later). The [build script](mouse/build) uses this file and hid-ids.h from a local kernel tree.
- [Linux hid-multitouch source for that revision](https://github.com/Open-Surface-RT/grate-linux/blob/21d89a4d51a7a7ff4000502d31417ae323c2c61c/drivers/hid/hid-multitouch.c) supplies the multitouch driver. Obtain it from upstream with its license intact.
- The starting desktop was the Open Surface RT community Raspbian Bookworm ARMhf desktop image dated 2023-10-10. No OS or firmware image is included.

Hardware observations come from local tests and a comparison with the device's ACPI tables. No firmware dumps are included.

## Upstream licence notices

The [project licence](LICENSE) covers original contributions. Retain each upstream notice when building from external sources. The Linux kernel [licensing rules](https://docs.kernel.org/process/license-rules.html#module-license) distinguish the module loader tag from the source licence.

- [Kernel COPYING](https://github.com/Open-Surface-RT/grate-linux/blob/21d89a4d51a7a7ff4000502d31417ae323c2c61c/COPYING) identifies GPL version 2 with the Linux syscall note.
- [hid-multitouch.c](https://github.com/Open-Surface-RT/grate-linux/blob/21d89a4d51a7a7ff4000502d31417ae323c2c61c/drivers/hid/hid-multitouch.c) and [hid-ids.h](https://github.com/Open-Surface-RT/grate-linux/blob/21d89a4d51a7a7ff4000502d31417ae323c2c61c/drivers/hid/hid-ids.h) declare GPL-2.0-or-later.
- The [Samsung panel driver](https://github.com/Open-Surface-RT/grate-linux/blob/21d89a4d51a7a7ff4000502d31417ae323c2c61c/drivers/gpu/drm/panel/panel-samsung-106hl02.c) declares GPL-2.0-only.
- The [Surface 2 DTS](https://github.com/Open-Surface-RT/grate-linux/blob/21d89a4d51a7a7ff4000502d31417ae323c2c61c/arch/arm/boot/dts/tegra114-microsoft-surface-2.dts) uses the historical GPL-2.0 identifier. It differs from the [tested binary tree](docs/prerequisites.md). Its notice alone cannot establish the binary's provenance.
- The full texts in LICENSES come from [SPDX licence list data](https://github.com/spdx/license-list-data/tree/67703f3a37fea2bb626dd88c4ac8adb7f8113209/text). The workflow refers to [actions/checkout](https://github.com/actions/checkout) as an external dependency.

No boot ZIP, vendor firmware or compiled module is included. Review the terms of each component before distributing binaries.
