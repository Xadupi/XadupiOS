#!/usr/bin/env bash
# Construit l'ISO XadupiOS SERVER (ISO à part, sans bureau) depuis n'importe quelle distro (Debian incluse)
# grâce à un conteneur Arch Linux. Résultat : ./out/xadupios-server-AAAA.MM.JJ-x86_64.iso
set -euo pipefail
cd "$(dirname "$0")"

if command -v podman >/dev/null; then ENGINE=podman
elif command -v docker >/dev/null; then ENGINE=docker
else
    echo "Installe d'abord Podman :  sudo apt install podman" >&2
    exit 1
fi

# mkarchiso a besoin des droits root réels (montages, loop) → conteneur privilégié
mkdir -p cache
# --ulimit : pacman garde un fichier ouvert par paquet (~1300) ; la limite
# par défaut en root (1024) fait échouer la vérification GPG des derniers.
sudo "$ENGINE" run --rm --privileged --network host --ulimit nofile=524288:524288 \
    -v "$PWD":/xadupi \
    -v "$PWD/cache":/var/cache/pacman/pkg \
    -e XADUPI_EDITION=server \
    docker.io/archlinux/archlinux:latest \
    bash /xadupi/scripts/container-build.sh

sudo chown -R "$(id -u):$(id -g)" out
