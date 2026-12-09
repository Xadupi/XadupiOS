# XadupiOS Server
[[ $- != *i* ]] && return
alias ls='ls --color=auto' ll='ls -lh --color=auto' la='ls -lah --color=auto' grep='grep --color=auto'
alias ip='ip -color=auto' diff='diff --color=auto' veille='xadupi-screensaver'
# Invite façon écran de veille :  ┌─[ hôte ]─[ ~/dossier ]
#                                 └─▶
if [ "$TERM" = linux ] || [ -n "$XADUPI_VT" ]; then _a='\[\e[0;32m\]' _d='\[\e[0;34m\]' _h='\[\e[0;33m\]' _ar='>'
else _a='\[\e[38;2;255;176;0m\]' _d='\[\e[38;2;150;100;0m\]' _h='\[\e[38;2;255;220;140m\]' _ar='▶'; fi
_x='\[\e[0m\]'
_st() { local s=$?; [ $s -ne 0 ] && printf '─[ERR %s]' "$s"; }
PS1="${_d}┌─[${_h} \u@\h ${_d}]─[${_a} \w ${_d}]\$(_st)\n${_d}└─${_a}${_ar}${_x} "
[ "$EUID" -eq 0 ] && PS1="${PS1//\\u@/\\[\\e[0;31m\\]root\\[\\e[0m\\]@}"
true   # ne pas laisser un code d’erreur à la première invite
