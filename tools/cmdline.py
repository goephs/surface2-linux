# SPDX-License-Identifier: GPL-2.0-only
"""Print a Surface 2 launcher command line without writing to any device."""
import argparse
import uuid

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("partuuid", help="GPT PARTUUID of the internal ext4 Linux root")
parser.add_argument("--profile", choices=("panel", "usb44"), required=True)
args = parser.parse_args()
try:
    ident = uuid.UUID(args.partuuid)
except ValueError:
    parser.error("expected a GPT partition identifier")
if not ident.int or str(ident) != args.partuuid.lower():
    parser.error("use a nonzero hyphenated GPT partition identifier")
usb = args.profile == "usb44"
tree = "s2-usb-pad1.dtb" if usb else "s2-panel-test.dtb"
print(f"dtb={tree} root=PARTUUID={ident} rootfstype=ext4 rootwait rw "
      "console=tty1 cpuidle.off=1 usbcore.autosuspend=-1 panic=0 "
      "systemd.unit=multi-user.target consoleblank=0 loglevel=8 "
      "ignore_loglevel systemd.show_status=1"
      + (" s2_usb_pad1=legacy" if usb else ""))
