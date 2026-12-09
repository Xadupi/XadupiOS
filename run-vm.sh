#!/usr/bin/env bash
# Teste l'ISO dans QEMU (UEFI) avec un disque virtuel de 40 Go pour essayer l'installateur.
#   ./run-vm.sh            → démarre sur l'ISO
#   ./run-vm.sh --disk     → démarre sur le disque (après installation)
set -euo pipefail
cd "$(dirname "$0")"

ISO=$(ls -t out/*.iso 2>/dev/null | head -1 || true)
DISK=out/test-disk.qcow2
OVMF_CODE=/usr/share/edk2/x64/OVMF_CODE.4m.fd
OVMF_VARS_SRC=/usr/share/edk2/x64/OVMF_VARS.4m.fd
OVMF_VARS=out/ovmf-vars.fd

[ -f "$OVMF_CODE" ] || { echo "Installe OVMF : sudo apt install ovmf" >&2; exit 1; }
[ -f "$DISK" ] || qemu-img create -f qcow2 "$DISK" 40G
[ -f "$OVMF_VARS" ] || cp "$OVMF_VARS_SRC" "$OVMF_VARS"

# Affichage : 3D (virtio-gl) par défaut ; XADUPI_VM_NOGL=1 si l'écran se fige
if [ "${XADUPI_VM_NOGL:-0}" = 1 ]; then GPU=(-device virtio-vga -display gtk)
else GPU=(-device virtio-vga-gl -display gtk,gl=on); fi

BOOT=(-cdrom "$ISO" -boot d)
if [ "${1:-}" = "--disk" ]; then BOOT=(); else [ -n "$ISO" ] || { echo "Pas d'ISO dans out/ — lance ./build.sh" >&2; exit 1; }; fi

exec qemu-system-x86_64 -enable-kvm -cpu host -smp 4 -m 6G \
    -machine q35 \
    -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
    -drive if=pflash,format=raw,file="$OVMF_VARS" \
    -drive file="$DISK",if=virtio \
    "${GPU[@]}" \
    -audiodev pa,id=snd -device intel-hda -device hda-duplex,audiodev=snd \
    -nic user,model=virtio-net-pci \
    "${BOOT[@]}"
