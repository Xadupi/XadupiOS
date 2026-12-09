#!/usr/bin/env python3
"""Slot-Dark-Icons : certaines icônes (Wi-Fi, réseau filaire, batterie, lecture...)
utilisent fill="currentColor" sans classe ColorScheme-* : Plasma les dessine alors
en NOIR sur le panneau sombre. On ajoute class="ColorScheme-Text" (+ la feuille de
style) pour qu'elles suivent la couleur du texte du thème.
Usage : python3 scripts/fix-slot-icons.py [dossier]   (défaut : celui du profil)"""
import re, sys
from pathlib import Path
root = Path(sys.argv[1] if len(sys.argv) > 1 else
            Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share/icons/Slot-Dark-Icons")
STYLE = '<style type="text/css" id="current-color-scheme">.ColorScheme-Text { color: #fcfcfc; } </style>'
n = 0
for f in root.rglob("*.svg"):
    if f.is_symlink():
        continue
    t = f.read_text(errors="replace")
    if "currentColor" not in t:
        continue
    def tag(m):
        s = m.group(0)
        if "currentColor" in s and "class=" not in s:
            return s.replace("<" + m.group(1), "<" + m.group(1) + ' class="ColorScheme-Text"', 1)
        return s
    new = re.sub(r"<(path|rect|circle|ellipse|polygon|g|use)\b[^>]*>", tag, t)
    if ".ColorScheme-Text" not in new:
        new = re.sub(r"(<svg\b[^>]*>)", r"\1" + STYLE, new, count=1)
    if new != t:
        f.write_text(new); n += 1
print(n, "icônes corrigées dans", root)
