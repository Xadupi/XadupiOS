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
    new = {"BackgroundNormal": s(sel), "BackgroundAlternate": s(alt), "ForegroundNormal": s(fg), "ForegroundActive": s(fg),
           "ForegroundInactive": s(mix(fg, sel, 0.3))}
    def fix(m):
        body = m.group(0)
        for k, v in new.items():
            body = re.sub(rf"(?m)^{k}=.*$", f"{k}={v}", body)
        return body
    txt = re.sub(r"(?ms)^\[Colors:Selection\]\n.*?(?=^\[|\Z)", fix, txt)
    f.write_text(txt); print("ok", f.name, s(sel))
    # même chose dans le thème Kvantum (c'est lui qui dessine la sélection des listes)
    hx = lambda c: "#%02x%02x%02x" % c
    for k in (D.parent / "Kvantum").glob(f"{f.stem}/*.kvconfig"):
        t = k.read_text()
        t = re.sub(r"(?m)^highlight\.color=.*$", f"highlight.color={hx(sel)}", t)
        t = re.sub(r"(?m)^inactive\.highlight\.color=.*$", f"inactive.highlight.color={hx(mix(bg, acc, 0.25))}", t)
        t = re.sub(r"(?m)^highlight\.text\.color=.*$", f"highlight.text.color={hx(fg)}", t)
        k.write_text(t); print("ok", k.name)
    # éléments de sélection des listes dans le dessin Kvantum (itemview-pressed/toggled) : accent clair → teinte foncée
    for v in (D.parent / "Kvantum").glob(f"{f.stem}/*.svg"):
        t = v.read_text()
        t = re.sub(r'(<[^>]*id="itemview-(?:pressed|toggled)[^"]*"[^>]*>)', lambda m: re.sub(r"#[0-9a-fA-F]{6}", hx(sel), m.group(1)), t)
        t = re.sub(r'(id="itemview-(?:pressed|toggled)[^"]*".{0,300}?)#' + hx(acc)[1:], lambda m: m.group(1) + hx(sel), t, flags=re.S)
        v.write_text(t); print("ok", v.name)
