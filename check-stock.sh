#!/usr/bin/env bash
# Compare against the distribution module, never the active DKMS override.
set -euo pipefail
release=$1
rebuild=$2
root=${3:-/}
shopt -s nullglob
for dir in "$root/usr/lib/modules/$release/kernel/drivers/input/joystick" \
           "$root/var/lib/dkms/xpad-beitong/original_module/$release/x86_64"; do
    for module in "$dir"/xpad.ko{,.zst,.xz,.gz}; do
        [[ -f $module ]] || continue
        expected=$(modinfo -F srcversion "$module")
        actual=$(modinfo -F srcversion "$rebuild")
        if [[ -n $expected && $expected == "$actual" ]]; then
            exit 0
        fi
        echo "Stock xpad changed on $release; review the new driver before patching" >&2
        exit 1
    done
done
echo "Missing stock xpad for $release; cannot check compatibility" >&2
exit 1
