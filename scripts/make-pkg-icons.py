#!/usr/bin/env python3
"""Icônes des paquets d'installation pour Xadupi-Slot.

On garde celles de Slot-Dark pour .deb, .rpm et .apk (Android), et on dessine les
autres formats dans le même style : carré arrondi coloré, fermeture éclair à droite,
pictogramme blanc en bas à gauche. Le gabarit est lu dans l'icône .deb de Slot-Dark
(on retire seulement le logo Debian).

Sortie : profile/airootfs/usr/share/icons/Xadupi-Slot/scalable/mimetypes
         + profile/airootfs/usr/share/mime/packages/xadupi-packages.xml (.pkg.tar.*)
Lancé aussi par make-icons.py (qui recrée Xadupi-Slot).
"""
import os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
AIR = os.path.join(ROOT, "profile", "airootfs")
SLOT = next(p for p in (os.path.join(AIR, "usr/share/icons/Slot-Dark-Icons"), "/usr/share/icons/Slot-Dark-Icons")
            if os.path.isdir(p))
OUT = os.path.join(AIR, "usr/share/icons/Xadupi-Slot/scalable/mimetypes")

tpl = open(os.path.join(SLOT, "mimetypes/64/application-x-deb.svg")).read()
tpl = re.sub(r"<sodipodi:namedview.*?</sodipodi:namedview>", "", tpl, flags=re.S)
tpl = re.sub(r"<metadata.*?</metadata>", "", tpl, flags=re.S)
tpl = re.sub(r"<path\s[^>]*id=\"path4181\"[^>]*/>", "@GLYPH@", tpl, flags=re.S)   # logo Debian
assert "@GLYPH@" in tpl and "fill:#e6506e" in tpl, "gabarit .deb inattendu"

W = 'fill="#ffffff" opacity=".8"'          # même blanc translucide que les logos Slot
S = 'fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round" opacity=".8"'

GLYPHS = {
    # Arch Linux (pacman)
    "arch": f'<path {W} d="M22 33 C20.6 36.6 19.6 38.9 17.9 42.3 C19.5 43.6 20.6 44.3 22.4 44.9 C20.2 44.4 18.9 43.9 17.4 43.1 C15.6 46.8 13.6 50.6 10.5 57 C13.7 55.2 16.1 54.1 18.3 53.6 C18.1 52.9 18 52.1 18.1 51.3 C18.3 48.4 20 46.3 22 46.4 C24 46.5 25.6 49 25.5 51.9 C25.5 52.5 25.4 53.1 25.3 53.6 C27.5 54.1 30 55.2 33.5 57 C32.6 55.4 31.8 54 31.1 52.6 C29.9 51.7 28.6 50.6 26.2 49.5 C27.8 49.9 29 50.4 30 51 C27.6 46.3 25.5 41.7 22 33 Z"/>',
    # Flatpak : cube éclaté
    "flatpak": f'<g {S}><path d="M22 35 L32 40.5 L32 51.5 L22 57 L12 51.5 L12 40.5 Z"/><path d="M12 40.5 L22 46 L32 40.5 M22 46 L22 57"/></g>',
    # AppImage : hexagone + disque
    "appimage": f'<g {S}><path d="M22 34.5 L32.5 40.5 L32.5 52.5 L22 58.5 L11.5 52.5 L11.5 40.5 Z"/><circle cx="22" cy="46.5" r="4.2"/></g><circle cx="22" cy="46.5" r="1.4" fill="#ffffff" opacity=".8"/>',
    # Snap : oiseau en deux facettes
    "snap": f'<path {W} d="M11 37 L30 45 L21.5 49.5 Z"/><path fill="#ffffff" opacity=".55" d="M21.5 49.5 L30 45 L33 57 Z"/><path {W} d="M30 37 L33 37 L33 43.5 L30 42.2 Z"/>',
    # Windows : quatre carreaux (MSI, MSIX, APPX…)
    "windows": f'<path {W} d="M11.5 37.5 L20.8 36.3 V45.4 H11.5 Z M22.4 36.1 L33 34.7 V45.4 H22.4 Z M11.5 47 H20.8 V56.1 L11.5 54.9 Z M22.4 47 H33 V57.7 L22.4 56.3 Z"/>',
    # .exe : fenêtre d'installeur avec flèche
    "exe": f'<g {S}><rect x="11" y="36" width="22" height="19" rx="2"/><path d="M11 40.5 H33"/><path d="M22 43.5 V51.5 M18.5 48.5 L22 52 L25.5 48.5"/></g>',
    # macOS : disque image (pomme stylisée)
    "dmg": f'<path {W} d="M25.6 37.6 C26.6 36.4 27.2 34.8 27 33.2 C25.6 33.3 23.9 34.2 22.9 35.4 C22 36.4 21.3 38 21.5 39.6 C23.1 39.7 24.6 38.8 25.6 37.6 Z M30.1 50.5 C29.4 52.1 29 52.8 28.1 54.2 C26.9 56.1 25.2 58.5 23.1 58.5 C21.2 58.5 20.7 57.3 18.2 57.3 C15.6 57.3 15 58.5 13.1 58.5 C11 58.5 9.4 56.3 8.2 54.4 C4.9 49.2 4.5 43.1 6.7 39.9 C8.2 37.6 10.6 36.3 12.9 36.3 C15.2 36.3 16.7 37.6 18.6 37.6 C20.5 37.6 21.6 36.3 24.3 36.3 C26.4 36.3 28.5 37.4 30 39.3 C25 42 25.8 49.2 30.1 50.5 Z" transform="translate(3 0)"/>',
    # Alpine (apk de Linux, pas Android) : montagnes
    "alpine": f'<path {W} d="M10 56 L18.5 42 L23 49 L26.5 44.5 L34 56 Z"/><path fill="#ffffff" opacity=".35" d="M18.5 42 L21 46 L18.5 45 L16.2 46 Z M26.5 44.5 L28.3 47.3 L26.5 46.8 L24.8 47.4 Z"/>',
    # archive de paquet générique
    "generic": f'<g {S}><path d="M11 41 L22 36 L33 41 V53 L22 58 L11 53 Z"/><path d="M11 41 L22 46 L33 41 M22 46 V58 M16.5 38.5 L27.5 43.5"/></g>',
}

ICONS = {  # nom d'icône (type MIME avec « - ») → (pictogramme, couleur)
    "application-x-alpm-package": ("arch", "#1793d1"),
    "application-x-xz-pkg": ("arch", "#1793d1"),
    "application-vnd.flatpak": ("flatpak", "#4a86cf"),
    "application-vnd.flatpak.ref": ("flatpak", "#4a86cf"),
    "application-vnd.flatpak.repo": ("flatpak", "#3c6eb4"),
    "application-vnd.appimage": ("appimage", "#f39c12"),
    "application-x-iso9660-appimage": ("appimage", "#f39c12"),
    "application-vnd.snap": ("snap", "#7aa874"),
    "application-x-msi": ("windows", "#0078d4"),
    "application-msix": ("windows", "#0a64ad"),
    "application-msixbundle": ("windows", "#0a64ad"),
    "application-appx": ("windows", "#0a64ad"),
    "application-appxbundle": ("windows", "#0a64ad"),
    "application-appinstaller": ("windows", "#0a64ad"),
    "application-x-ms-dos-executable": ("exe", "#5d6d7e"),
    "application-x-msdownload": ("exe", "#5d6d7e"),
    "application-vnd.microsoft.portable-executable": ("exe", "#5d6d7e"),
    "application-x-dosexec": ("exe", "#5d6d7e"),
    "application-x-apple-diskimage": ("dmg", "#8e8e93"),
    "application-x-alpine-package-keeper-package": ("alpine", "#0d597f"),
    "package-x-generic": ("generic", "#8d6e63"),
}

# Variantes Android de l'apk : on reprend l'icône Slot telle quelle
ALIASES = {"application-vnd.android.app-bundle": "application-vnd.android.package-archive"}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (g, col) in ICONS.items():
        svg = tpl.replace("fill:#e6506e", "fill:" + col).replace("@GLYPH@", GLYPHS[g])
        svg = svg.replace('sodipodi:docname="deb.svg"', f'sodipodi:docname="{name}.svg"')
        open(os.path.join(OUT, name + ".svg"), "w").write(svg)
    for name, src in ALIASES.items():
        with open(os.path.join(SLOT, "mimetypes/64", src + ".svg")) as f:
            open(os.path.join(OUT, name + ".svg"), "w").write(f.read())
    # Les paquets Arch (.pkg.tar.zst/.xz) n'ont pas de type MIME à eux
    mime = os.path.join(AIR, "usr/share/mime/packages/xadupi-packages.xml")
    os.makedirs(os.path.dirname(mime), exist_ok=True)
    open(mime, "w").write("""<?xml version="1.0" encoding="UTF-8"?>
<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
  <mime-type type="application/x-alpm-package">
    <comment>Arch Linux package</comment>
    <comment xml:lang="fr">paquet Arch Linux</comment>
    <sub-class-of type="application/x-tar"/>
    <generic-icon name="package-x-generic"/>
    <glob pattern="*.pkg.tar.zst" weight="60"/>
    <glob pattern="*.pkg.tar.xz" weight="60"/>
    <glob pattern="*.pkg.tar.gz" weight="60"/>
    <glob pattern="*.pkg.tar" weight="60"/>
  </mime-type>
</mime-info>
""")
    # Ajoute le dossier au thème
    idx = os.path.join(os.path.dirname(os.path.dirname(OUT)), "index.theme")
    t = open(idx).read()
    if "scalable/mimetypes" not in t:
        t = re.sub(r"^Directories=(.*)$", r"Directories=\1,scalable/mimetypes", t, count=1, flags=re.M)
        t += "\n[scalable/mimetypes]\nSize=64\nMinSize=16\nMaxSize=512\nContext=MimeTypes\nType=Scalable\n"
        open(idx, "w").write(t)
    print(len(ICONS) + len(ALIASES), "icônes de paquets écrites dans", OUT)


if __name__ == "__main__":
    main()
