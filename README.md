# XadupiOS

Distribution basée sur **Arch Linux** : stable, universelle (bureautique, jeu,
développement) et habillée en **terminal ambre**, avec un écran de veille de
type « terminal de labo ».

## Ce qu'il y a dedans

| Domaine | Choix |
|---|---|
| Stabilité | noyau **linux-lts**, **btrfs** + **snapper** + **snap-pac** (snapshot avant/après chaque mise à jour) + **grub-btrfs** (on redémarre sur un snapshot depuis GRUB si une mise à jour casse quelque chose) |
| Bureau | au choix dans l'installateur : **KDE Plasma 6** (Wayland) ou **Hyprland** (mosaïque, waybar, wofi, mako, hyprlock) ; SDDM, Discover + Flatpak |
| Bureautique | LibreOffice (branche *still*), Firefox, Thunderbird, Okular, GIMP, VLC |
| Jeu | Steam, Gamemode, MangoHud, Mesa/Vulkan (AMD + Intel), multilib activé |
| Développement | git, base-devel, Python, Node.js, VS Code (OSS), Neovim |
| Installateur | **Calamares** (graphique), btrfs par défaut, chiffrement possible |
| Look | palette KDE *Xadupi Terminal* (ambre sur noir), police JetBrains Mono partout, Konsole ambre, logo chat ambre XadupiOS, fond d'écran à bandes CRT (bureau, SDDM, Hyprland), couleurs dans pacman / ip / diff / man |
| Écran de veille | `xadupi-screensaver` : panneau **OS_log** (vrais logs du journal systemd en direct) et moniteur de **ressources** (CPU, RAM, disque, réseau…). Se lance au bout de quelques minutes d'inactivité, s'arrête au moindre mouvement |

## Construire l'ISO (depuis Debian)

```bash
sudo apt install podman qemu-system-x86 ovmf
```

```bash
./build.sh
```

Le build tourne dans un conteneur Arch Linux et prend 20 à 40 min. L'ISO
(environ 4–5 Go) arrive dans `out/`.

## Tester dans une machine virtuelle

```bash
./run-vm.sh
```

Le live démarre directement dans Plasma. Double-clique sur **Installer XadupiOS**
sur le bureau pour l'installer sur le disque virtuel, puis :

```bash
./run-vm.sh --disk
```

## Personnaliser

- **Paquets** : `profile/packages.extra` (une ligne par paquet).
- **Écran de veille** : chaque utilisateur peut éditer `~/.config/xadupi/screensaver.conf`
  (activer ou non, délai, couleur `amber` ou `green`). Pour l'essayer tout de suite : `xadupi-screensaver`.
- **Couleurs** : `profile/airootfs/usr/share/color-schemes/XadupiTerminal.colors`
  et `profile/airootfs/etc/skel/.local/share/konsole/XadupiAmber.colorscheme`.
- **Installateur** : `profile/airootfs/etc/calamares/`.

## Comment c'est construit

`scripts/container-build.sh` part du profil officiel `releng` d'archiso et y
ajoute les éléments de XadupiOS :

1. compile `calamares` et `ckbcomp` depuis l'AUR dans un dépôt local ;
2. remplace `linux` par `linux-lts` dans tous les fichiers de démarrage ;
3. remplace systemd-networkd/iwd par NetworkManager ;
4. copie `profile/airootfs/` par-dessus et lance `mkarchiso`.

Pendant l'installation, `xadupi-cleanup-live` retire tout ce qui ne sert qu'au
live (connexion automatique, hooks archiso…). Au premier démarrage,
`xadupi-snapper-setup` active les snapshots.

## Limites connues (v0.1)

- **Pas encore testé de bout en bout** : le build ISO et l'installateur n'ont
  pas encore tourné. Les premiers essais révéleront sûrement des ajustements à faire.
- **NVIDIA** : pilotes propriétaires non inclus. À ajouter : `nvidia-open-dkms`, `nvidia-utils`, `lib32-nvidia-utils`.
- **Écran de veille** : Wayland uniquement (session Plasma par défaut), un seul écran.
- **Clavier du live** en AZERTY français ; l'installateur permet d'en choisir un autre.
- **Mises à jour Arch** : Arch reste une distribution *rolling*. Les snapshots
  btrfs servent de filet de sécurité, mais il faut toujours lire les
  [actualités Arch](https://archlinux.org/news/) avant une grosse mise à jour.

## Régénérer les visuels

```bash
python3 scripts/make-logo.py
```

```bash
python3 scripts/make-icons.py
```

Le logo source est dans `assets/logo-blanc.webp` ; `make-logo.py` le teinte en ambre et l'applique à l'installateur, aux icônes, au fond d'écran et à waybar. Le PNG du fond (`usr/share/xadupi/wallpaper.png`) se rend depuis le SVG avec Chromium en mode headless.
