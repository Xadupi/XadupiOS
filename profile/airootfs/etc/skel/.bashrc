# XadupiOS
[[ $- != *i* ]] && return
alias ls='ls --color=auto' grep='grep --color=auto' ll='ls -lah'
# Invite en capsule (starship) et résumé système à l'ouverture d'un terminal
command -v starship >/dev/null && eval "$(starship init bash)"
[ -n "$KITTY_WINDOW_ID" ] && [ "$SHLVL" -le 2 ] && command -v fastfetch >/dev/null && fastfetch
# Couleurs dans les outils en ligne de commande
alias ip='ip -color=auto' diff='diff --color=auto' dmesg='dmesg --color=auto'
export LESS_TERMCAP_md=$'\e[1;33m' LESS_TERMCAP_me=$'\e[0m' LESS_TERMCAP_us=$'\e[4;36m' LESS_TERMCAP_ue=$'\e[0m' GROFF_NO_SGR=1
