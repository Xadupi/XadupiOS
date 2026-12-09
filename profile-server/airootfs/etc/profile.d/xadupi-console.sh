# XadupiOS Server : console façon écran de veille.
#   TTY : palette ambre ; SSH : tableau de bord à la connexion (une touche pour passer) ;
#   puis session tmux à barre d'état ambre et panneau STATUS.
# Réglages : /etc/xadupi/console.conf et ~/.config/xadupi/console.conf
alias veille='xadupi-screensaver'
case $- in *i*) ;; *) return 0 2>/dev/null || exit 0 ;; esac
SSH_DASHBOARD=1; CONSOLE_TMUX=1; COLOR=amber
[ -f /etc/xadupi/console.conf ] && . /etc/xadupi/console.conf
[ -f "$HOME/.config/xadupi/console.conf" ] && . "$HOME/.config/xadupi/console.conf"
/usr/local/bin/xadupi-vt-palette
# Console Linux : on le retient pour tmux (qui change TERM), et UTF-8 obligatoire
[ "$TERM" = linux ] && export XADUPI_VT=1
[ -n "$LANG" ] || { [ -f /etc/locale.conf ] && . /etc/locale.conf; export LANG; }
if [ -z "$TMUX" ] && [ -z "$XADUPI_SS_DONE" ]; then
    export XADUPI_SS_DONE=1
    [ -n "$SSH_TTY" ] && [ "$SSH_DASHBOARD" = 1 ] && XADUPI_SS_COLOR="$COLOR" /usr/local/bin/xadupi-screensaver
    if [ "$CONSOLE_TMUX" = 1 ] && command -v tmux >/dev/null; then
        # une session par connexion ; « exit » ferme tout
        _c=/etc/xadupi/tmux.conf; [ -n "$XADUPI_VT" ] && _c=/etc/xadupi/tmux-vt.conf
        exec tmux -u -f "$_c" new-session -s "xadupi-$$" "/usr/local/bin/xadupi-motd; exec bash -l"
    fi
fi
[ -n "$TMUX" ] || /usr/local/bin/xadupi-motd
