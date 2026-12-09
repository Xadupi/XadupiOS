#!/usr/bin/env python3
"""Icônes XadupiOS style Moderne (carré arrondi en dégradé, façon macOS, création originale),
installées dans hicolor : utilisées quand le pack actif (Breeze avec le thème Moderne)
n'a pas d'icône XadupiOS. Les packs Xadupi / Xadupi-Slot gardent leurs versions néon.
  xadupios          logo chat blanc sur dégradé bleu → violet
  xadupi-settings   engrenage sur gris clair
  xadupi-installer  flèche vers un disque, dégradé vert → bleu
  xadupi-update     flèche circulaire, dégradé bleu
Usage : python3 scripts/make-modern-icons.py
"""
import math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share/icons"
OUT = ROOT / "hicolor/scalable/apps"
OUT.mkdir(parents=True, exist_ok=True)
CAT = re.search(r' d="([^"]+)"', (ROOT / "Xadupi/scalable/apps/xadupios.svg").read_text()).group(1)


def squircle(gid, c1, c2, body):
    """Fond carré arrondi 100x100 avec dégradé, reflet et ombre légère."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 100 100">
<defs>
 <linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
 <linearGradient id="{gid}h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<rect x="6" y="8" width="88" height="88" rx="21" fill="#000" opacity=".18"/>
<rect x="6" y="5" width="88" height="88" rx="21" fill="url(#{gid})"/>
<rect x="6" y="5" width="88" height="88" rx="21" fill="url(#{gid}h)"/>
<rect x="6.5" y="5.5" width="87" height="87" rx="20.5" fill="none" stroke="#000" stroke-opacity=".12"/>
{body}
</svg>
'''


def gear(cx, cy, r_out, r_in, teeth, hole):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        r = r_out if (i % 4) in (1, 2) else r_in
        pts.append(f"{cx + r * math.cos(a):.2f},{cy + r * math.sin(a):.2f}")
    return (f'<path fill-rule="evenodd" d="M{" L".join(pts)} Z M{cx + hole},{cy} '
            f'A{hole},{hole} 0 1 0 {cx - hole},{cy} A{hole},{hole} 0 1 0 {cx + hole},{cy} Z"')


icons = {
    "xadupios": squircle("a", "#6f8dff", "#8a4dff",
        f'<path transform="translate(50 50) scale(1.05) translate(-32 -32)" fill="#fff" fill-rule="evenodd" d="{CAT}"/>'),
    "xadupi-settings": squircle("b", "#f4f4f6", "#c4c4cb",
        gear(50, 49, 33, 26, 12, 11) + ' fill="#5d5d66"/>' +
        gear(50, 49, 19, 15.5, 8, 6) + ' fill="#8e8e98"/>'),
    "xadupi-installer": squircle("c", "#3fd27a", "#0a84ff",
        '<rect x="24" y="62" width="52" height="16" rx="5" fill="#fff" opacity=".95"/>'
        '<circle cx="66" cy="70" r="2.6" fill="#0a84ff"/>'
        '<path d="M50 18 V52 M36 39 L50 53 L64 39" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'),
    "xadupi-update": squircle("d", "#4fa3ff", "#0a5cff",
        '<path d="M70 44 A21 21 0 1 0 66 64" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'
        '<path d="M74 30 L72 48 L56 42 Z" fill="#fff" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>'),
}
for name, svg in icons.items():
    (OUT / f"{name}.svg").write_text(svg)
    print("ok", name)
