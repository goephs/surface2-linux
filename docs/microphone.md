<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Surface 2 internal stereo microphone

On our Tegra 4 Surface 2, the desktop showed an unmuted recording input, yet both channels returned zero samples. The [UniSphere WM8962 module](../audio/surface-dmic.c) configures the digital microphone clock, data pins and audio route. The [helper](../audio/control) selects Digital input and sets the gain. The [service](../systemd/surface-dmic.service) loads it on startup and restores prior mixer values on stop.

## Cold-boot result

After a full shutdown and USB launch into Bookworm, systemd finished microphone initialization 8.89 seconds into startup. Both channels retained digital capture volume 116 (+15 dB). Counting, a pause and a louder sentence produced corresponding changes in a 48 kHz stereo capture. Normal speech peaked near -19 dBFS and the louder sentence near -15 dBFS. Neither speech segment clipped.

The recording started with a brief transient that clipped within the first 26 ms. Allow a moment before speaking. We checked levels and frequency content only. We did not retain a recording or assess intelligibility by ear. A higher gain of +19.5 dB left only about 2 dB of headroom in an earlier test.

## Compatibility and build

Tested on experimental build 44 only. See [kernel prerequisites](prerequisites.md). The release check cannot distinguish two builds sharing a release string. Confirm the exact configuration, working recovery USB, WM8962 at 2-001a and ALSA card N2 before proceeding. Keep the original kernel and boot files. This module changes codec registers while loaded.

Run on the target from the repository root with ALSA utilities, kmod, a compiler and a matching prepared kernel build tree. Set KDIR to that tree if the standard link is absent. Raspberry Pi kernel headers do not match this custom kernel.

```sh
uname -a
arecord -l
amixer -c N2 cget name='Input Mode'
amixer -c N2 cget name='Digital Capture Volume'
KDIR=${KDIR:-/lib/modules/$(uname -r)/build}
make -C "$KDIR" M="$PWD/audio" modules
modinfo -F vermagic audio/surface-dmic.ko
```

Stop on a build error, unresolved symbols or a mismatch. Never force-load a module. Our original build lacked Module.symvers, so we checked imports against the matching build export list before the live test. For reproduction use the complete matching build output.

## Install and test

These steps assume a fresh installation. Close recording apps first. Save existing files separately if upgrading. The checksum is for the locally built module. Keep mixer snapshots private.

```sh
d=/usr/local/lib/surface-dmic
sudo install -d -m 0755 "$d"
sudo alsactl -f "$d/before.state" store N2
sudo chmod 600 "$d/before.state"
sudo install -m 0644 audio/surface-dmic.ko "$d/"
sudo install -m 0755 audio/control "$d/control"
echo 116 | sudo tee "$d/gain"
(cd "$d" && sha256sum surface-dmic.ko) | sudo tee "$d/SHA256SUMS"
sudo install -m 0644 systemd/surface-dmic.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start surface-dmic.service
systemctl is-active surface-dmic.service
```

If active, check the input meter. This optional ten-second ALSA test discards the audio. Speak during the test and watch both meters.

```sh
arecord -D default -t raw -f S16_LE -r 48000 -c 2 -d 10 -V stereo > /dev/null
```

Once satisfied, run `sudo systemctl enable surface-dmic.service`. After a cold start, check the current boot and repeat the meter test.

```sh
journalctl -b -u surface-dmic.service -o short-monotonic
amixer -c N2 cget name='Input Mode'
amixer -c N2 cget name='Digital Capture Volume'
```

Expect Digital (1) and 116,116. To adjust for a different environment, edit the gain file and restart the service with recording applications closed. The helper accepts integers from 96 (0 dB) through 127 in 0.75 dB steps.

## Rollback

Close recording apps and run `sudo systemctl disable --now surface-dmic.service`. Check that the module has unloaded and the original input mode and gain have returned. On the test device these were Analog and 96,96. To re-enable, run `sudo systemctl enable --now surface-dmic.service`.

## Speaker volume and microphone mute after shutdown

With the Bluetooth launcher active, the taskbar speaker slider initially stayed at zero. With playback stopped, running `wpctl set-volume @DEFAULT_AUDIO_SINK@ 25%` in the desktop session restored slider control on this tablet. Check the selected output first with `wpctl status`.

After adjusting the slider and shutting down fully, both speaker channels returned at 51% and unmuted. The microphone remained muted and the digital microphone service was active. These were the previous settings, not required defaults. No extra startup volume script was needed. Check each independently with `wpctl get-volume @DEFAULT_AUDIO_SINK@` and `wpctl get-volume @DEFAULT_AUDIO_SOURCE@`. The mute check did not record audio.
