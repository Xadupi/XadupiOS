#!/usr/bin/env python3
"""Thèmes Pixel sombres : sélection en teinte tonale foncée (accent mêlé au fond) + texte clair, au lieu de l'accent clair plein.
Lancé à la fin de make-pixel.py ; idempotent."""
import configparser, io, re
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share/color-schemes"
def rgb(v): return tuple(int(x) for x in v.split(",")[:3])
def mix(a, b, t): return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
def s(c): return ",".join(map(str, c))
for f in sorted(D.glob("XadupiPixel*Sombre.colors")):
    txt = f.read_text()
    cp = configparser.ConfigParser(interpolation=None); cp.optionxform = str; cp.read_string(txt)
    acc = rgb(cp["Colors:Selection"]["DecorationFocus"]); bg = rgb(cp["Colors:View"]["BackgroundNormal"])
    sel = mix(bg, acc, 0.38); alt = mix(bg, acc, 0.48); fg = mix(acc, (255, 255, 255), 0.75)
    hx = lambda c: "#%02x%02x%02x" % c
    # PAS de changement du schéma : sa couleur de sélection est l'accent de tout Plasma (horloge, anneaux, barre…)
    for k in (D.parent / "Kvantum").glob(f"{f.stem}/*.kvconfig"):
        t = k.read_text()
        sec = re.search(r"(?ms)^\[ItemView\]\n.*?(?=^\[|\Z)", t)
        if sec:   # texte clair sur la sélection foncée des listes
            b = sec.group(0)
            for key in ("text.toggle.color", "text.press.color"):
                b = re.sub(rf"(?m)^{re.escape(key)}=.*$", f"{key}={hx(fg)}", b) if key + "=" in b else b.rstrip("\n") + f"\n{key}={hx(fg)}\n\n"
            t = t[:sec.start()] + b + t[sec.end():]
            k.write_text(t); print("ok", k.name)
    # éléments de sélection des listes dans le dessin Kvantum (itemview-pressed/toggled) : accent clair → teinte foncée
    for v in (D.parent / "Kvantum").glob(f"{f.stem}/*.svg"):
        t = v.read_text()
        t = re.sub(r'(<[^>]*id="itemview-(?:pressed|toggled)[^"]*"[^>]*>)', lambda m: re.sub(r"#[0-9a-fA-F]{6}", hx(sel), m.group(1)), t)
        t = re.sub(r'(id="itemview-(?:pressed|toggled)[^"]*".{0,300}?)#' + hx(acc)[1:], lambda m: m.group(1) + hx(sel), t, flags=re.S)
        v.write_text(t); print("ok", v.name)
