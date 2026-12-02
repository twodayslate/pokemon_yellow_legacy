#!/bin/sh
# Offline. The first argument is a SameBoy v1.0.3 source checkout.
set -eu
if [ "$#" -lt 2 ]; then
    echo "Usage: sh tests/run.sh SAMEBOY_SOURCE RED_CART_ROM [RED_CART_ROM ...]" >&2
    exit 2
fi
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
sameboy=$(CDPATH= cd -- "$1" && pwd)
shift
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
make -C "$sameboy" lib build/bin/BootROMs/cgb_boot.bin build/bin/BootROMs/dmg_boot.bin
cc -O2 -fPIC -shared -I"$sameboy" "$here/board.c" "$sameboy/build/lib/libsameboy.a" -lm -o "$tmp/board.so"
for rom in "$@"; do
    echo "$rom"
    PYTHONDONTWRITEBYTECODE=1 python3 "$here/play.py" "$tmp/board.so" \
        "$sameboy/build/bin/BootROMs/cgb_boot.bin" "$rom"
done
