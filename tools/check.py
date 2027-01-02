# SPDX-License-Identifier: GPL-2.0-only
"""Check the Git index without executing device-specific code."""
import hashlib
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


expected = set("""
.gitattributes .gitignore .github/workflows/check.yml README.md SOURCES.md REVIEW.md SUPPORT.md
AUTHORS.md LICENSE LICENSES/GPL-2.0-only.txt LICENSES/CC-BY-4.0.txt desktop/45surface-render docs/boot.md docs/internal-fs2.md docs/display.md
desktop/surface-display-reset power/Makefile power/s2efioff.c docs/power-display.md
systemd/surface-display-reset.service systemd/surface-uefi-poweroff.service
mouse/build mouse/control mouse/early docs/magic-mouse.md systemd/surface-magicmouse.service systemd/surface-mouse-reconnect.service
audio/Makefile audio/control audio/surface-dmic.c docs/microphone.md systemd/surface-dmic.service
apt/90-surface2-rc4.pref docs/setup.md docs/bluetooth.md docs/upgrades.md systemd/boot-firmware.mount docs/touch.md docs/usb.md systemd/surface-desktop.timer systemd/surface-touch.service
tools/check.py tools/cmdline.py tools/inputs.py tools/trees.sh docs/publication.md docs/prerequisites.md touch/Makefile touch/init touch/s2pin.c
""".split())
paths = set(git("ls-files", "-z").decode().split("\0")) - {""}
if paths != expected:
    sys.exit(f"Review added or missing paths: {sorted(paths ^ expected)}")

private = re.compile(
    r"(?i)(?:\b(?:10|127)\.\d+\.\d+\.\d+\b|\b192\.168\.\d+\.\d+\b|"
    r"\b172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+\b|"
    r"\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY|[A-Z]:[\\/]Users[\\/]|"
    r"\b(?:password|psk|ssid|token)\s*=\s*\S+|github_pat_[A-Za-z0-9_]+|"
    r"\bgh[pousr]_[A-Za-z0-9]{30,}|\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b)"
)
licences = {
    "LICENSES/GPL-2.0-only.txt": "aaf135472f81c5b4a0dca9367e5bb5e9750032b5bebe5442b36e4c0a47430df3",
    "LICENSES/CC-BY-4.0.txt": "d557539df68e771cc1eedcc91d13f70fca930e508d11eedcafa4b15db49e3744",
}
for path in sorted(paths):
    blob = git("show", ":" + path)
    if len(blob) > 65536 or b"\0" in blob or b"\r" in blob:
        sys.exit(f"Unexpected content or line endings in {path}")
    text = blob.decode("utf-8")
    if path in licences:
        if hashlib.sha256(blob).hexdigest() != licences[path]:
            sys.exit(f"Unexpected licence text in {path}")
    elif path != "LICENSE":
        tag = "CC-BY-4.0" if path.endswith(".md") else "GPL-2.0-only"
        if not any(f"SPDX-License-Identifier: {tag}" in line for line in text.splitlines()[:2]):
            sys.exit(f"Missing licence identifier in {path}")
    if private.search(text.replace("getty@tty1.service", "")):
        sys.exit(f"Review possible private data in {path}")
    if path.endswith(".md"):
        for url in re.findall(r"\]\(([^)]+)\)", text):
            target = url.split("#")[0]
            if not target or target.startswith("https://"):
                continue
            dest = (ROOT / path).parent.joinpath(target).resolve()
            if dest.relative_to(ROOT).as_posix() not in paths:
                sys.exit(f"Broken link in {path}: {url}")
    mode = git("ls-files", "-s", "--", path).split()[0]
    want = b"100755" if path in {"mouse/control", "audio/control", "tools/trees.sh", "touch/init", "desktop/surface-display-reset"} else b"100644"
    if mode != want:
        sys.exit(f"Unexpected file mode in {path}")
print(f"Checked {len(paths)} indexed files. Manual privacy review still required.")
