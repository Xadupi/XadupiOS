#!/usr/bin/env bash
# Applique au système qui tourne (XadupiOS installé) les changements du profil ISO.
# À lancer en utilisateur normal : ./scripts/apply-to-host.sh  (sudo demandé pour la partie système)
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)/profile/airootfs"
[ "$(id -u)" -ne 0 ] || { echo "Lance-le en utilisateur normal (sudo sera demandé)."; exit 1; }

echo ">> Compilation de Paramètres XadupiOS"
XS_BUILD="${XDG_CACHE_HOME:-$HOME/.cache}/xadupi-settings-build"
cmake -S "$SRC/../../src/xadupi-settings" -B "$XS_BUILD" -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr >/dev/null
cmake --build "$XS_BUILD" -j"$(nproc)" >/dev/null

echo ">> Partie système (sudo)"
sudo bash -s "$SRC" "$XS_BUILD" <<'ROOT'
set -euo pipefail
SRC="$1"
install -Dm755 "$2/xadupi-settings-ui" /usr/lib/xadupi/xadupi-settings-ui
# Paquets : polices + outils de base
pacman -S --needed --noconfirm \
  ttf-dejavu ttf-liberation ttf-roboto inter-font ttf-fira-sans ttf-fira-code \
  ttf-ubuntu-font-family ttf-opensans cantarell-fonts adobe-source-sans-fonts \
  adobe-source-serif-fonts ttf-ibm-plex noto-fonts-cjk \
  tree traceroute bind whois inetutils net-tools wget unzip zip 7zip htop btop lsof \
  usbutils pciutils dmidecode mtr iperf3 rsync man-db man-pages bash-completion \
  fzf ripgrep fd bat jq ncdu kdialog v4l-utils
# Fichiers système
install -Dm644 "$SRC/etc/modprobe.d/rtw89.conf" /etc/modprobe.d/rtw89.conf
install -Dm644 "$SRC/etc/fonts/local.conf"      /etc/fonts/local.conf
install -Dm644 "$SRC/etc/xdg/autostart/xadupi-theme-sync.desktop" /etc/xdg/autostart/xadupi-theme-sync.desktop
rm -rf /usr/share/plasma/systemsettings/externalmodules/xadupi-theme.desktop
install -Dm644 "$SRC/usr/share/libalpm/hooks/xadupi-grub-trim.hook" /usr/share/libalpm/hooks/xadupi-grub-trim.hook
for f in xadupi-theme xadupi-pixel xadupi-screensaver xadupi-screensaver-launch xadupi-install xadupi-cleanup-live xadupi-grub-trim xadupi-face-setup xadupi-auth-pam xadupi-wireguard xadupi-blur xadupi-settings xadupi-plymouth xadupi-ir-run xadupi-users xadupi-lockscreen xadupi-update; do
    install -Dm755 "$SRC/usr/local/bin/$f" "/usr/local/bin/$f"
done
for d in Kvantum color-schemes aurorae/themes konsole xadupi/terminal xadupi/settings plasma/look-and-feel plasma/desktoptheme mime/packages kio/servicemenus plasma/systemsettings/externalmodules systemsettings/categories wallpapers plasma/wallpapers kwin/scripts plymouth/themes sddm/themes plasma/plasmoids; do
    mkdir -p "/usr/share/$d"; cp -r "$SRC/usr/share/$d/." "/usr/share/$d/"
done
# Fichiers retirés de l'ISO (passés dans la boutique, ex. Moderne) : effacés du système.
# Motifs relatifs à /, seulement sous usr/share, jamais « .. ».
install -Dm644 "$SRC/usr/share/xadupi/retires.list" /usr/share/xadupi/retires.list
if [ -f /usr/share/xadupi/retires.list ]; then
    while IFS= read -r m; do
        case "$m" in ""|\#*|*..*) continue;; usr/share/?*) ;; *) continue;; esac
        for f in /$m; do [ -e "$f" ] && rm -rf -- "$f"; done
    done < /usr/share/xadupi/retires.list
fi
rm -rf /usr/share/icons/Xadupi /usr/share/icons/Xadupi-Slot
cp -r "$SRC/usr/share/icons/Xadupi" "$SRC/usr/share/icons/Xadupi-Slot" /usr/share/icons/
cp -r "$SRC/usr/share/icons/Slot-Dark-Icons/." /usr/share/icons/Slot-Dark-Icons/
for t in Xadupi Xadupi-Slot Slot-Dark-Icons; do gtk-update-icon-cache -qf "/usr/share/icons/$t" 2>/dev/null || true; done
update-mime-database /usr/share/mime
install -Dm644 "$SRC/usr/share/polkit-1/actions/org.xadupi.policy" /usr/share/polkit-1/actions/org.xadupi.policy
rm -f /usr/share/applications/xadupi-settings.desktop /usr/share/applications/org.xadupi.settings.qml.desktop
install -Dm644 "$SRC/usr/share/applications/org.xadupi.settings.desktop" /usr/share/applications/org.xadupi.settings.desktop
fc-cache -f >/dev/null
# GRUB : plus d'image « fallback », menu allégé, noyaux de secours en sous-menu
install -Dm644 "$SRC/etc/xadupi/linux-lts.preset" /etc/xadupi/linux-lts.preset
install -Dm644 "$SRC/etc/xadupi/linux-lts.preset" /etc/mkinitcpio.d/linux-lts.preset
sed -i -e 's/^#\?GRUB_DISABLE_SUBMENU=.*/GRUB_DISABLE_SUBMENU=false/' -e 's/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=3/' /etc/default/grub
grep -q '^GRUB_DISABLE_SUBMENU=' /etc/default/grub || echo 'GRUB_DISABLE_SUBMENU=false' >> /etc/default/grub
/usr/local/bin/xadupi-grub-trim --update
echo "   entrées GRUB principales : $(grep -cE '^(menuentry|submenu)' /boot/grub/grub.cfg)"
ROOT

echo ">> Partie utilisateur"
# Une copie locale du fond animé masquerait celle du système
rm -rf "$HOME/.local/share/plasma/wallpapers/org.xadupi.lab"
# kitty : accents du thème + barre d'onglets qui suit le thème
K="$HOME/.config/kitty"; S="$SRC/etc/skel/.config/kitty"
cp "$S/tab_bar.py" "$K/tab_bar.py"
[ -f "$K/xadupi-theme.conf" ] || cp "$S/xadupi-theme.conf" "$K/xadupi-theme.conf"
grep -q '^include xadupi-theme.conf' "$K/kitty.conf" || \
    printf "\n# Couleurs d'accent du thème choisi (xadupi-theme) : doit rester en dernier\ninclude xadupi-theme.conf\n" >> "$K/kitty.conf"
# Copies de test du thème Kvantum : la version système suffit maintenant
rm -rf "$HOME"/.config/Kvantum/XadupiTerminal* "$HOME"/.config/Kvantum/XadupiPixel* "$HOME"/.local/share/color-schemes/XadupiPixel*.colors "$HOME"/.local/share/color-schemes/XadupiTerminal*.colors \
       "$HOME"/.local/share/plasma/systemsettings/externalmodules/xadupi-*.desktop \
       "$HOME"/.local/share/systemsettings/categories/settings-xadupi-*.desktop \
       "$HOME"/.local/share/icons/Xadupi "$HOME"/.local/share/icons/Xadupi-Slot \
       "$HOME"/.local/share/plasma/look-and-feel/org.xadupi.*.desktop \
       "$HOME"/.local/share/plasma/desktoptheme/XadupiOS "$HOME"/.local/share/plasma/desktoptheme/XadupiPixel \
       "$HOME"/.local/share/plasma/plasmoids/org.xadupi.*
# Flou : réapplique le choix (fort/faible) après le nettoyage des copies Kvantum
[ -f "$HOME/.config/xadupi/blur" ] && /usr/local/bin/xadupi-blur "$(cat "$HOME/.config/xadupi/blur")" --quiet || true
# Ré-applique le thème courant (couleurs du texte moins orange, terminal, Kvantum)
# nom du thème lu dans le schéma de couleurs (XadupiTerminalAmbre, XadupiPixelBleuSombre, XadupiModerneClair…)
cur=$(kreadconfig6 --file kdeglobals --group General --key ColorScheme)
case "$cur" in Xadupi*) ;; *) cur=$(kreadconfig6 --file Kvantum/kvantum.kvconfig --group General --key theme) ;; esac
cur=${cur#XadupiTerminal}; cur=${cur#Xadupi}
plasma-apply-colorscheme BreezeDark >/dev/null 2>&1 || true   # force la relecture du schéma modifié
/usr/local/bin/xadupi-theme "${cur:-Ambre}"
systemctl --user reset-failed plasma-plasmashell 2>/dev/null || true
systemctl --user restart plasma-plasmashell 2>/dev/null || true
pgrep -f "xadupi-theme --watch" >/dev/null || (setsid /usr/local/bin/xadupi-theme --watch >/dev/null 2>&1 &)
echo ">> Terminé. Ferme et rouvre les applications pour voir le nouveau style."
echo "   Le Wi-Fi (rtw89) et le menu GRUB prendront effet au prochain redémarrage."
