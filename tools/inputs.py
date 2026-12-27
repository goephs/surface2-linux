# SPDX-License-Identifier: GPL-2.0-only
"""Check two user-supplied archives. Extract only the pinned inputs on request."""
import argparse
import hashlib
import io
from pathlib import Path
import zipfile

INPUTS = [
    ("surface-2-rpi-bookworm-bootfiles.zip",
     "f20477b7f6d4391bdcbea0ba18092ba5560626c4e642ba47066ff5536f92e14c",
     "surface-2-rpi-bookworm-bootfiles/boot.efi",
     "35858b2469078ba837d42acdb2e848d2db638620c50cb7ecdef0648e986db409",
     "boot.efi"),
    ("surface-2-debian-usb-bootfiles.zip",
     "3efe091bfcb85ebc61ea2d49c002913a9c8ef4ab80aa1de044583fe67b77acd8",
     "tegra114-microsoft-surface-2.dtb",
     "259d6eee616f4ef0ef3d1ca9373c49d099e959a7f12cb9cfa49f30bd5dde9aae",
     "s2-host.dtb"),
]


def verify(path, archive_hash, member, member_hash):
    if path.stat().st_size > 64 * 1024 * 1024:
        raise SystemExit("Unexpected archive size")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != archive_hash:
        raise SystemExit(f"Archive mismatch for {path.name}")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        payload = z.read(member)
    if hashlib.sha256(payload).hexdigest() != member_hash:
        raise SystemExit(f"Member mismatch for {member}")
    print(f"Verified {member}  {member_hash}")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bookworm", type=Path, help=INPUTS[0][0])
    parser.add_argument("debian", type=Path, help=INPUTS[1][0])
    parser.add_argument("--out", type=Path, help="new offline directory, never boot media")
    args = parser.parse_args()
    files = {}
    for path, (_, arc, member, digest, name) in zip((args.bookworm, args.debian), INPUTS):
        files[name] = verify(path, arc, member, digest)
    if args.out:
        if args.out.exists() or args.out.is_symlink():
            parser.error("Output must be a new directory")
        args.out.mkdir(mode=0o700)
        for name, payload in files.items():
            with (args.out / name).open("xb") as dest:
                dest.write(payload)


if __name__ == "__main__":
    main()
