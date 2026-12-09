#!/usr/bin/env python3
"""Applis de streaming de XadupiOS //TV : lit profile-tv/airootfs/usr/share/xadupi/tv-apps.list
(id|Nom|mode|URL|couleur) et écrit un .desktop + une icône tuile (texte, sans logo de marque)
par service. Usage : python3 scripts/make-tv-apps.py"""
import html
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "profile-tv/airootfs"
for line in open(R / "usr/share/xadupi/tv-apps.list"):
    if not line.strip() or line.startswith("#"):
        continue
    i, n, m, u, c = line.strip().split("|")
    label = n.split(" (")[0]; fs = min(46, int(330 / max(len(label), 1)))
    (R / f"usr/share/icons/hicolor/scalable/apps/xadupi-tv-{i}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
        f'<rect width="256" height="256" rx="40" fill="#0b0a08"/>'
        f'<rect x="10" y="10" width="236" height="236" rx="32" fill="none" stroke="{c}" stroke-width="6"/>'
        f'<rect x="10" y="196" width="236" height="10" fill="{c}" opacity=".8"/>'
        f'<text x="128" y="{128 + fs / 3}" text-anchor="middle" font-family="Inter, DejaVu Sans, sans-serif" '
        f'font-weight="800" font-size="{fs}" fill="#ece2d0">{html.escape(label)}</text></svg>')
    (R / f"usr/share/applications/xadupi-tv-{i}.desktop").write_text(
        f'[Desktop Entry]\nType=Application\nName={n}\nComment=Streaming — {n}\n'
        f'Exec=/usr/local/bin/xadupi-tv-web {m} {u} "{n}"\nIcon=xadupi-tv-{i}\n'
        f'Categories=AudioVideo;Video;TV;\nStartupNotify=true\n')
print("Applis TV écrites")
