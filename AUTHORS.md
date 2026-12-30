<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Project roles and credits

**Technical investigation and maintenance workflow — AI-led.** OpenAI Codex worked through the Linux diagnosis, wrote the experimental code, ran remote checks and prepared these notes in conversation with the hardware tester. Future maintenance follows the same model. A person starts an AI session, reviews proposed changes and verifies the result on real hardware. No AI agent continuously watches this repository, answers issues or accepts patches.

**Project host and hands-on tester — [@goephs](https://github.com/goephs).** The host supplied the Surface 2, described the goals, handled the physical boots, tested the glass and speakers, and reported the results. The host shares this record for others to investigate and does not provide individual Linux support.

**Upstream contributors.** Thanks to the Open Surface RT community, Linux kernel contributors and Raspberry Pi OS project. Jonas Schwöbel authored the [pinned kernel commit](https://github.com/Open-Surface-RT/grate-linux/commit/21d89a4d51a7a7ff4000502d31417ae323c2c61c). See [upstream notices](SOURCES.md). No upstream endorsement is implied.

**Microphone driver.** UniSphere Systems supplied the WM8962 driver. This project added startup integration, gain calibration and hardware testing. See [source attribution](SOURCES.md).

## Reusing the documentation

Suggested attribution, with a link to the version used:

> *surface2-linux*, experimental preview 0.1.0. Hosted and hardware-tested by [@goephs](https://github.com/goephs), with technical investigation and documentation by OpenAI Codex under human direction. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Include a link to the source when available, keep applicable notices and indicate any changes. The project name and handle identify the work for attribution. Original code examples use [GPL-2.0-only](LICENSES/GPL-2.0-only.txt). See the [licence scope](LICENSE).
