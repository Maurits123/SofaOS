#!/usr/bin/env bash
# Run the ISO in a diskless VM without exposing host folders or drives.
set -euo pipefail
cd "$(dirname "$0")/.."
iso=sofaos-live-x86_64.iso
if [[ ! -r "$iso" ]]; then
    echo "Missing $iso in $PWD" >&2
    exit 1
fi
if [[ ! -r /dev/kvm || ! -w /dev/kvm ]]; then
    echo 'KVM access is required. Check nested virtualization and your Linux kvm group.' >&2
    exit 1
fi
exec qemu-system-x86_64 -name SofaOS -accel kvm -cpu host -smp 2 -m 2304 \
    -boot d -cdrom "$iso" -vga virtio -device qemu-xhci -device usb-tablet \
    -nic user,model=virtio-net-pci -display gtk,zoom-to-fit=on -no-reboot
