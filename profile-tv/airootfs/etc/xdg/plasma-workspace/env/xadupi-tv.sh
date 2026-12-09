# XadupiOS //TV : interface TV (Plasma Bigscreen) même si la session « Plasma » classique
# a été ouverte. Plasma lit ce fichier au démarrage de toute session.
# Bureau classique : TV_MODE=0 dans /etc/xadupi/tv.conf (ou ~/.config/xadupi/tv.conf).
TV_MODE=1
[ -f /etc/xadupi/tv.conf ] && . /etc/xadupi/tv.conf
[ -f "$HOME/.config/xadupi/tv.conf" ] && . "$HOME/.config/xadupi/tv.conf"
if [ "$TV_MODE" = 1 ] && [ "$PLASMA_DEFAULT_SHELL" != org.kde.plasma.bigscreen ] \
   && command -v plasma-bigscreen-common-env >/dev/null; then
    . plasma-bigscreen-common-env
fi
