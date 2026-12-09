#!/usr/bin/env python3
"""Carte du logo chat (96x96) pour le panneau STATUS de l'écran de veille.
Chaque pixel plein reçoit une lettre de zone (pour colorer précisément une panne).
Usage : python3 scripts/make-ss-logo.py  -> affiche le bloc LOGO_MAP à coller/mettre à jour."""
import math, sys
from pathlib import Path
from PIL import Image
N = 96
A = Path(__file__).resolve().parent.parent / "assets/logo-blanc.webp"
im = Image.open(A).convert("RGBA"); a = im.split()[3]; a = a.crop(a.getbbox()); w, h = a.size; s = max(w, h)
sq = Image.new("L", (s, s), 0); sq.paste(a, ((s - w) // 2, (s - h) // 2)); sq = sq.resize((N, N), Image.LANCZOS)
m = [[sq.getpixel((x, y)) > 110 for x in range(N)] for y in range(N)]
CX, CY = 48, 49                       # centre de l'anneau
EYES = {"o": (34.5, 46), "O": (61.5, 46)}

def zone(x, y):
    r = math.hypot(x - CX, y - CY)
    for k, (ex, ey) in EYES.items():
        if math.hypot(x - ex, y - ey) <= 11.5 and 38 <= y <= 56:
            return k                                   # contour de l'œil
    if 58 <= y <= 73 and 27 <= x <= 69 and r < 30:
        return "g"                                     # grille (dents)
    if y <= 22 and 34 <= x <= 62:
        return "v"                                     # encoche du front
    if y <= 26 and x < 34:  return "e"                 # oreille gauche
    if y <= 26 and x > 62:  return "E"                 # oreille droite
    if 34.5 <= r <= 41.5: return "r"                   # anneau (prioritaire là où les vibrisses le croisent)
    if r >= 26 and x < 30 and 44 <= y <= 80: return "w" # vibrisses gauches (dedans et dehors)
    if r >= 26 and x > 66 and 44 <= y <= 80: return "W" # vibrisses droites
    if r >= 33: return "r"
    return "x"                                         # visage

rows = ["".join(zone(x, y) if m[y][x] else "." for x in range(N)) for y in range(N)]
if "--png" in sys.argv:
    col = {"x": (120, 90, 20), "r": (255, 176, 0), "e": (255, 60, 60), "E": (255, 120, 60), "o": (60, 200, 255),
           "O": (60, 120, 255), "g": (120, 255, 120), "v": (255, 80, 255), "w": (255, 255, 120), "W": (200, 200, 60)}
    out = Image.new("RGB", (N, N))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".": out.putpixel((x, y), col[c])
    out.resize((N * 6, N * 6), Image.NEAREST).save(sys.argv[sys.argv.index("--png") + 1])
else:
    print("LOGO_MAP = [")
    for r in rows: print(f'    "{r}",')
    print("]")
