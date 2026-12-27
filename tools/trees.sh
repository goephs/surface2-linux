#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline only. Do not run against mounted boot media.
set -euo pipefail
[[ $# == 1 && -f $1 ]] || { echo 'Expected one baseline DTB file' >&2; exit 2; }
for tool in dtc fdtget fdtput sha256sum diff; do command -v "$tool" >/dev/null; done
base=259d6eee616f4ef0ef3d1ca9373c49d099e959a7f12cb9cfa49f30bd5dde9aae
actual=$(sha256sum < "$1")
[[ ${actual%% *} == "$base" ]] || { echo 'Unrecognized baseline. No files written.' >&2; exit 1; }
pmc=s2-pmc-test.dtb
panel=s2-panel-test.dtb
for file in "$pmc" "$panel"; do
    [[ ! -e $file && ! -L $file ]] || { echo "Already exists: $file" >&2; exit 1; }
done
tmp=$(mktemp -d)
trap 'rm -f "$tmp"/{base,pmc,panel}.dts "$tmp"/{pmc,panel}.dtb; rmdir "$tmp"' EXIT
cp -- "$1" "$tmp/pmc.dtb"
fdtput -d "$tmp/pmc.dtb" /pmc@7000e400 nvidia,invert-interrupt
cp "$tmp/pmc.dtb" "$tmp/panel.dtb"
rail=/i2c@7000d000/pmic@48/regulators/fet4
fdtput -d "$tmp/panel.dtb" "$rail" regulator-always-on
fdtput "$tmp/panel.dtb" "$rail" regulator-boot-on
dtc -q -I dtb -O dts -o "$tmp/base.dts" "$1"
for name in pmc panel; do
    dtc -q -I dtb -O dts -o "$tmp/$name.dts" "$tmp/$name.dtb"
done
diff -u "$tmp/base.dts" "$tmp/pmc.dts" || test $? = 1
diff -u "$tmp/pmc.dts" "$tmp/panel.dts" || test $? = 1
(
    cd "$tmp"
    sha256sum -c <<'HASHES'
af62edbee3b2bce719dbf7e88e2c1d18fc846ff2a0bfff865537eb7365378f36  pmc.dtb
84be4b0da6e9310577acad1ced792d2c373d43409e5ddeac93de679e9f102a1b  panel.dtb
HASHES
)
# Exclusive creation also handles a file appearing since the initial check.
set -C
cat "$tmp/pmc.dtb" > "$pmc"
cat "$tmp/panel.dtb" > "$panel"
