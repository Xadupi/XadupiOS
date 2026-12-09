#!/usr/bin/env python3
"""Icônes manquantes du thème Xadupi-Slot pour XadupiOS //TV (émulateurs, streaming).
Style Slot : carré arrondi en dégradé, symbole blanc, légère ombre. Créations originales
(monogrammes + nom de la console), aucun logo de marque.

Usage : python3 scripts/make-tv-slot-icons.py
Écrit dans profile-tv/airootfs/usr/share/icons/Xadupi-Slot/scalable/apps/ ."""
import html
import shutil
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
OUT = PROJ / "profile-tv/airootfs/usr/share/icons/Xadupi-Slot/scalable/apps"
SLOT = PROJ / "profile/airootfs/usr/share/icons/Slot-Dark-Icons/apps/48"

# nom(s) d'icône -> (couleur haut, couleur bas, monogramme, sous-titre)
EMUS = {
    ("dolphin-emu", "org.DolphinEmu.dolphin-emu"): ("#4fb3ff", "#1561c4", "Dol", "GC · Wii"),
    ("org.desmume.DeSmuME", "desmume"): ("#9aa4b5", "#4b5566", "DS", "DeSmuME"),
    ("mupen64plus",): ("#43c463", "#1c7a36", "64", "Mupen"),
    ("snes9x",): ("#b9a6ff", "#5d47c9", "S9x", "SNES"),
    ("hatari",): ("#6d7c8c", "#2f3a46", "ST", "Hatari"),
    ("vice-x64", "vice-x128", "vice-vsid", "vice-xvic", "vice-xpet", "vice-xplus4",
     "vice-xcbm2", "vice-x64dtv", "vice-xscpu64"): ("#8e7b5a", "#4a3d26", "C64", "VICE"),
    ("mame",): ("#ff6b6b", "#b3261e", "MAME", "Arcade"),
    ("net.pcsx2.PCSX2",): ("#5b8cff", "#2443a8", "PS2", "PCSX2"),
    ("net.shadps4.shadPS4", "shadps4"): ("#3a4a8f", "#141c42", "PS4", "shadPS4"),
    ("org.duckstation.DuckStation", "duckstation"): ("#c0c6d0", "#6b7482", "PS1", "Duck"),
    ("info.cemu.Cemu", "cemu"): ("#5ad1e6", "#1b8aa6", "Wii U", "Cemu"),
    ("io.github.ryubing.Ryujinx", "ryujinx"): ("#ff5a5f", "#2aa1ff", "Ryu", "Switch"),
    ("dev.eden_emu.eden", "eden"): ("#7ee08a", "#1f8a5a", "Eden", "Switch"),
    ("net.kuribo64.melonDS", "melonds"): ("#ffb27a", "#e0533a", "DS", "melonDS"),
    ("app.xemu.xemu", "xemu"): ("#7cd85a", "#227a2d", "X", "xemu"),
    ("org.flycast.Flycast", "flycast"): ("#ff9b4a", "#d1491b", "DC", "Flycast"),
    ("io.github.gopher64.gopher64",): ("#5fd0a0", "#1d7f63", "N64", "Gopher"),
    ("com.blitterstudio.amiberry", "amiberry"): ("#ff7aa8", "#b02a5e", "AMI", "Amiga"),
    ("org.openmsx.openMSX",): ("#c3cbd6", "#5e6876", "MSX", "openMSX"),
    ("io.github.dosbox-staging", "dosbox-staging"): ("#3b3b3b", "#111111", "C:\\>", "DOSBox"),
    ("xadupi-tv-flatpak-emus",): ("#ffcf5a", "#e08a00", "+", "Émulateurs"),
    ("xadupi-tv-games",): ("#ffb000", "#c2410c", "▶", "Jeux"),
}
# Icônes Slot existantes réutilisées sous un autre nom
ALIAS = {
    "com.libretro.RetroArch": "retroarch",
    "org.scummvm.scummvm": "scummvm",
    "org.azahar_emu.Azahar": "citra",
    "azahar": "citra",
}


def tile(c1, c2, mono, sub):
    fs = {1: 120, 2: 100, 3: 78, 4: 62}.get(len(mono), 52)
    sub_html = (f'<text x="128" y="214" text-anchor="middle" font-family="Inter, DejaVu Sans, sans-serif" '
                f'font-weight="600" font-size="22" fill="#ffffff" fill-opacity=".85">{html.escape(sub)}</text>'
                if sub else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient>'
            f'<linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".28"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="12" y="16" width="232" height="232" rx="52" fill="#000" fill-opacity=".25"/>'
            f'<rect x="12" y="10" width="232" height="232" rx="52" fill="url(#g)"/>'
            f'<rect x="12" y="10" width="232" height="232" rx="52" fill="url(#h)"/>'
            f'<text x="128" y="{(150 if sub else 128) + fs * 0.0}" text-anchor="middle" dominant-baseline="middle" '
            f'font-family="Inter, DejaVu Sans, sans-serif" font-weight="800" font-size="{fs}" fill="#fff">'
            f'{html.escape(mono)}</text>{sub_html}</svg>').replace(f'y="{150 if sub else 128}.0"', f'y="{118 if sub else 128}"')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for names, (c1, c2, mono, sub) in EMUS.items():
        svg = tile(c1, c2, mono, sub)
        for name in names:
            (OUT / f"{name}.svg").write_text(svg); n += 1
    for name, src in ALIAS.items():
        shutil.copy(SLOT / f"{src}.svg", OUT / f"{name}.svg"); n += 1
    # Streaming : mêmes tuiles Slot, couleur du service (liste tv-apps.list)
    for line in open(PROJ / "profile-tv/airootfs/usr/share/xadupi/tv-apps.list"):
        if not line.strip() or line.startswith("#"):
            continue
        i, nom, _m, _u, c = line.strip().split("|")
        label = nom.split(" (")[0]
        r, g, b = (int(c[k:k + 2], 16) for k in (1, 3, 5))
        dark = "#%02x%02x%02x" % (r * 45 // 100, g * 45 // 100, b * 45 // 100)
        (OUT / f"xadupi-tv-{i}.svg").write_text(tile(c, dark, label if len(label) <= 5 else label[:1], label if len(label) > 5 else ""))
        n += 1
    print(n, "icônes Slot écrites dans", OUT)


if __name__ == "__main__":
    main()
