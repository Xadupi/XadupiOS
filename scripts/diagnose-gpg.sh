#!/usr/bin/env bash
# Diagnostic : installe en root un paquet signé par la clé qui pose problème,
# avec le journal complet de GPGME. Résultat dans diag/.
set -u
D=/xadupi/diag; rm -rf "$D"; mkdir -p "$D"
exec > >(tee "$D/diag.log") 2>&1
pacman -Sy --noconfirm >/dev/null
echo "== id / caps"; id; grep Cap /proc/self/status
try() {
    local name=$1; shift
    rm -rf /tmp/pf; mkdir -p /tmp/pf/var/lib/pacman
    echo; echo "######## $name"
    GPGME_DEBUG="9:$D/gpgme-$name.log" "$@" 2>&1 | grep -E "GPGME|signature|installing|ERROR|error" | sort | uniq -c | head -6
}
try pacman-r      pacman -r /tmp/pf -Sy --noconfirm --nodeps --nodeps filesystem aha
try pacstrap      pacstrap -c -G -M /tmp/pf filesystem aha
echo; echo "== gpg brut (lignes autour des erreurs)"
for f in "$D"/gpgme-*.log; do echo "--- $f"; grep -n -i -B3 -A3 "ioctl\|ERR \|error:\|failed" "$f" | grep -v "End of file" | head -60; done
echo "== gpg verify direct"
f=$(ls /var/cache/pacman/pkg/aha-*.zst | head -1)
gpg --homedir /etc/pacman.d/gnupg --status-fd 1 --verify "$f.sig" "$f" 2>&1 | head -20
chmod -R a+rwX "$D"
