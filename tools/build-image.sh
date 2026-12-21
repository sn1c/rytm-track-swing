#!/bin/sh
# Build a test image: tools/build-image.sh VERSION [PREVIOUS_LOCK]
# Copies module/track-swing into Modwerk's module folder (the package builder skips symlinks), links it with the
# plain base onto the stock OS, and writes firmware/builds/VERSION.syx and VERSION.lock.json. Never flashes anything.
set -eu
cd "$(dirname "$0")/.."
version=$1
lock_in=${2:-firmware/builds/TS00.lock.json}
out=firmware/builds/$version.syx
[ -e "$out" ] && { echo "$out exists; pick a new version" >&2; exit 1; }
rsync -a --delete module/track-swing/ external/modwerk/sdk/analog-rytm-mkii/modules/track-swing/
cd external/modwerk
node scripts/link-image.mjs \
  --stock ../../firmware/stock/Analog-Rytm_MKII_OS1.74.syx \
  --version "$version" \
  --out "../../$out" \
  --elemod vendor/elekloader/catalog/modwerk-base-analog-rytm-mkii-1ff3ad57.elemod \
  --module analog-rytm-mkii:track-swing \
  --lock-in "../../$lock_in" \
  --lock-out "../../firmware/builds/$version.lock.json"
cd ../..
shasum -a 256 "$out"
