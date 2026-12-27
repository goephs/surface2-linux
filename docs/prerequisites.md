<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Kernel and device-tree provenance

**The two required files came from different archives.** Both archives were rechecked against the [Open Surface distribution directory](https://files.open-rt.party/Linux/Distro/). The hashes below identify the bytes used in this experiment. They are neither publisher signatures nor permission to redistribute the files.

| Input | Exact ZIP member | Local name |
| --- | --- | --- |
| [Surface 2 Bookworm boot files](https://files.open-rt.party/Linux/Distro/surface-2-rpi-bookworm-bootfiles.zip) | `surface-2-rpi-bookworm-bootfiles/boot.efi` | `boot.efi` |
| [Surface 2 Debian USB boot files](https://files.open-rt.party/Linux/Distro/surface-2-debian-usb-bootfiles.zip) | `tegra114-microsoft-surface-2.dtb` | `s2-host.dtb` |

The Debian ZIP's kernel is rc3. The Bookworm ZIP's similarly named tree has a different hash. Neither complete ZIP reproduces the tested pairing by itself. The tablet also used the [community Bookworm ARMhf root image](https://files.open-rt.party/Linux/Distro/2023-10-10-raspios-bookworm-surface-rt1-2-armhf-full-prebooted.img.xz). Only the two boot ZIPs were independently rechecked during this review.

## Verify offline

From the repository root, use Python 3 with the two downloaded ZIPs. Without the last option the tool only checks hashes. The optional output must be a new directory outside this checkout on a work disk. The tool does not install or execute either file.

```sh
python3 tools/inputs.py ../surface-2-rpi-bookworm-bootfiles.zip ../surface-2-debian-usb-bootfiles.zip --out ../s2-inputs
repo="$PWD"
(cd ../s2-inputs && bash "$repo/tools/trees.sh" s2-host.dtb)
```

The second command requires Bash, GNU coreutils, diff and the device-tree compiler suite. Both generated trees must match the SHA-256 values in [trees.sh](../tools/trees.sh). The [input verifier](../tools/inputs.py) pins whole-archive and extracted-file hashes. If a mirror changes, stop and compare its provenance before updating any hash. Keep both originals and work on copies.

## Module build requirements

The tested kernel was ARMv7 Linux `5.17.0-rc4-next-20220217-g21d89a4d51a7`, build 43, SMP PREEMPT, built with GCC 9.3 and GNU ld 2.34. The running kernel and embedded configuration agreed. The SHA-256 of the **decompressed** configuration was `e4dca2e4169ac7512e6866c0afe72d2059b60172ca7253cbe4f803cd567c2737`.

```sh
uname -r
gzip -dc /proc/config.gz | sha256sum
test -d "/lib/modules/$(uname -r)"
modinfo -F vermagic mwifiex_sdio
```

Important settings included ARM, SMP, PREEMPT, MODULES, MODULE_UNLOAD, HID, I2C_HID_OF and DRM_PANEL_SAMSUNG_106HL02 built in. MWIFIEX_SDIO was a module. HID_MULTITOUCH and MODVERSIONS were unset. The test modules were built with GCC 12 against matching sources and the original stack-protector mode. This single result does not establish compatibility with arbitrary toolchains.

Use [the exact source commit](https://github.com/Open-Surface-RT/grate-linux/commit/21d89a4d51a7a7ff4000502d31417ae323c2c61c) as the source reference. The revision's DTS points panel reset at PK6 active high and comments out the touchscreen supply reference. The actual boot tree uses PN4 active low for the panel and PK6 for touchscreen power. Compiling the checkout's DTS unchanged is not a substitute for the baseline.

**Still open:** The archive pair supplies runtime files, not a complete kernel build directory. The original build workspace, local changes and a matching full Module.symvers have not been recovered from these ZIPs. The [documented build](setup.md) deliberately asks for a complete matching build. Linux documents that [modules_prepare does not generate Module.symvers](https://docs.kernel.org/kbuild/modules.html). Keep the generated headers, configuration, exact release and symbol exports together. Do not substitute Raspberry Pi headers or force a mismatched module. A clean-room rebuild and cold boot from only these public instructions remain unverified.
