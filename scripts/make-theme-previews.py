#!/usr/bin/env python3
"""Vignettes des thèmes pour la page Thème de Paramètres XadupiOS.
Une fausse fenêtre dessinée avec les vraies couleurs de chaque schéma KDE
(barre de titre, barre latérale, sélection, champ, bouton, curseur, accent).
Sortie : usr/share/xadupi/settings/themes/<Nom>.png (480x300).
Usage : python3 scripts/make-theme-previews.py
"""
import configparser
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share"
OUT = R / "xadupi/settings/themes"
THEMES = {"Ambre": "XadupiTerminal", "Phosphore": "XadupiTerminalPhosphore", "Glace": "XadupiTerminalGlace",
          "Cobalt": "XadupiTerminalCobalt", "Neon": "XadupiTerminalNeon", "Alerte": "XadupiTerminalAlerte",
          "Mono": "XadupiTerminalMono", "ModerneClair": "XadupiModerneClair", "ModerneSombre": "XadupiModerneSombre"}
for _c in ["Ambre", "Phosphore", "Glace", "Cobalt", "Neon", "Alerte", "Mono"]:
    THEMES[_c + "Clair"] = f"XadupiTerminal{_c}Clair"
for _c in ["Bleu", "Vert", "Rose", "Sable", "Violet"]:
    for _m in ["Clair", "Sombre"]:
        THEMES[f"Pixel{_c}{_m}"] = f"XadupiPixel{_c}{_m}"
THEMES["AndroideSombre"] = "XadupiAndroideSombre"; THEMES["AndroideClair"] = "XadupiAndroideClair"
for _c in ["Vert", "Violet", "Rose", "Rouge", "Ambre"]:
    for _m in ["Clair", "Sombre"]:
        THEMES[f"Androide{_c}{_m}"] = f"XadupiAndroide{_c}{_m}"
for _c in ["Violet", "Rose", "Rouge", "Orange", "Vert", "Graphite"]:
    for _m in ["Clair", "Sombre"]:
        THEMES[f"Moderne{_c}{_m}"] = f"XadupiModerne{_c}{_m}"
W, H = 480, 300


def font(name, size):
    if name.startswith("Inter"):   # police variable d'Inter (axe de graisse)
        try:
            f = ImageFont.truetype("/usr/share/fonts/inter/InterVariable.ttf", size)
            f.set_variation_by_axes([600 if "Semi" in name else 400])
            return f
        except (OSError, ValueError):
            pass
    for f in (f"/usr/share/fonts/TTF/{name}", f"/usr/share/fonts/inter/{name}", f"/usr/share/fonts/{name}"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def col(cp, sect, key):
    return tuple(int(x) for x in cp[sect][key].split(","))


for name, scheme in THEMES.items():
    if not (R / "color-schemes" / f"{scheme}.colors").exists():   # Moderne sorti dans la boutique : vignette déjà faite
        continue
    cp = configparser.ConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    cp.read(R / "color-schemes" / f"{scheme}.colors")
    modern = name.startswith(("Moderne", "Pixel", "Androide"))
    win, view = col(cp, "Colors:Window", "BackgroundNormal"), col(cp, "Colors:View", "BackgroundNormal")
    txt, dim = col(cp, "Colors:Window", "ForegroundNormal"), col(cp, "Colors:Window", "ForegroundInactive")
    sel, seltxt = col(cp, "Colors:Selection", "BackgroundNormal"), col(cp, "Colors:Selection", "ForegroundNormal")
    acc = col(cp, "Colors:View", "DecorationFocus")
    btn = col(cp, "Colors:Button", "BackgroundNormal")
    head = col(cp, "Colors:Header", "BackgroundNormal")
    title = tuple(int(x) for x in cp["WM"]["activeForeground"].split(","))
    UI = font("Inter-Regular.ttf" if modern else "JetBrainsMono-Regular.ttf", 13)
    UIB = font("Inter-SemiBold.ttf" if modern else "JetBrainsMono-Bold.ttf", 13)

    # fond de bureau
    if modern:
        wp = R / "wallpapers/XadupiMontagnes/contents" / ("images_dark" if "Sombre" in name else "images")
        if name.startswith(("Pixel", "Androide")):   # fond SVG rendu par rsvg-convert
            import subprocess, io
            coul = name[5:].replace("Clair", "").replace("Sombre", "")
            svg = R / f"wallpapers/XadupiPixel-Formes-{coul}/contents" / ("images_dark" if "Sombre" in name else "images") / "3840x2160.svg"
            if name.startswith("Androide"):
                svg = R / f"wallpapers/XadupiAndroide-{'Sombre' if 'Sombre' in name else 'Clair'}/contents/images/3840x2160.svg"
            png = subprocess.run(["rsvg-convert", "-w", str(W), str(svg)], capture_output=True).stdout
            bg = Image.open(io.BytesIO(png)).convert("RGB").resize((W, H))
        else:
            bg = Image.open(next(wp.iterdir())).convert("RGB").resize((W, H))
    else:
        bg = Image.new("RGB", (W, H), (10, 10, 9))
        g = ImageDraw.Draw(bg)
        for y in range(0, H, 4):
            g.line([(0, y), (W, y)], fill=(16, 16, 14))
    im = bg.copy()
    x0, y0, x1, y1 = 34, 30, W - 34, H - 26
    r = 12 if modern else 0
    # ombre
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 4, y0 + 8, x1 + 4, y1 + 8], radius=r, fill=120)
    im.paste((0, 0, 0), mask=sh.filter(ImageFilter.GaussianBlur(10)))
    g = ImageDraw.Draw(im)
    TB = 30
    if modern:
        g.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=win, outline=tuple(max(0, c - 30) for c in win))
        g.rounded_rectangle([x0, y0, x1, y0 + TB], radius=r, fill=head)
        g.rectangle([x0, y0 + TB - r, x1, y0 + TB], fill=head)
        pix = name.startswith("Pixel")
        dots = [col(cp, "Colors:Selection", "BackgroundNormal")] * 3 if pix else ((254, 188, 46), (40, 200, 64), (255, 95, 87))
        if pix:   # pastilles tonales (comme la décoration Aurorae Pixel)
            a_ = col(cp, "Colors:Selection", "BackgroundNormal"); w_ = win
            dots = [tuple(round(x + (y - x) * .6) for x, y in zip(a_, w_))] * 3
        for i, c in enumerate(dots):
            cx = x1 - 58 + i * 20
            rr = 8 if pix else 6
            g.ellipse([cx - rr, y0 + TB / 2 - rr, cx + rr, y0 + TB / 2 + rr], fill=c)
        tw = g.textlength("Documents", font=UIB)
        g.text((x0 + 14 if pix else (x0 + x1 - tw) / 2, y0 + 8), "Documents", fill=title, font=UIB)
    else:
        b = 6
        pts = [(x0 + b, y0), (x1, y0), (x1, y1 - b), (x1 - b, y1), (x0, y1), (x0, y0 + b)]
        g.polygon(pts, fill=win, outline=acc)
        g.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + TB], fill=head)
        g.line([(x0 + 2, y0 + TB), (x1 - 2, y0 + TB)], fill=acc)
        g.text((x0 + 12, y0 + 8), "Documents", fill=title, font=UIB)
        for i, s in enumerate(("—", "□", "×")):
            g.text((x1 - 70 + i * 22, y0 + 7), s, fill=acc, font=UIB)
    # barre latérale
    sx1 = x0 + 128
    g.rectangle([x0 + 1, y0 + TB + 1, sx1, y1 - (r or 1)], fill=tuple(max(0, c - 8) for c in win) if not modern else head)
    items = ["Accueil", "Bureau", "Images", "Musique", "Vidéos"]
    for i, t in enumerate(items):
        yy = y0 + TB + 14 + i * 26
        if i == 1:
            g.rounded_rectangle([x0 + 8, yy - 4, sx1 - 8, yy + 18], radius=6 if modern else 0, fill=sel,
                                outline=None if modern else acc)
            g.text((x0 + 18, yy), t, fill=seltxt, font=UI)
        else:
            g.text((x0 + 18, yy), t, fill=txt, font=UI)
    # contenu
    cx0 = sx1 + 16
    g.rounded_rectangle([cx0, y0 + TB + 14, x1 - 16, y0 + TB + 40], radius=7 if modern else 0, fill=view,
                        outline=acc if not modern else tuple(max(0, c - 40) for c in view))
    g.text((cx0 + 10, y0 + TB + 19), "Rechercher…", fill=dim, font=UI)
    for i in range(3):
        yy = y0 + TB + 54 + i * 22
        g.rounded_rectangle([cx0, yy, cx0 + 18, yy + 16], radius=4 if modern else 0, fill=acc if i == 0 else btn,
                            outline=acc)
        g.text((cx0 + 28, yy), ("Option activée", "Option", "Autre option")[i], fill=txt, font=UI)
    # curseur
    yy = y0 + TB + 132
    g.rounded_rectangle([cx0, yy, x1 - 16, yy + 5], radius=3 if modern else 0, fill=btn)
    g.rounded_rectangle([cx0, yy, cx0 + 120, yy + 5], radius=3 if modern else 0, fill=acc)
    g.ellipse([cx0 + 112, yy - 6, cx0 + 128, yy + 10], fill=(255, 255, 255) if modern else acc)
    # boutons
    by = y1 - 40
    g.rounded_rectangle([x1 - 196, by, x1 - 110, by + 26], radius=7 if modern else 0, fill=btn,
                        outline=tuple(max(0, c - 40) for c in btn) if modern else acc)
    g.text((x1 - 180, by + 5), "Annuler", fill=txt, font=UI)
    g.rounded_rectangle([x1 - 100, by, x1 - 16, by + 26], radius=7 if modern else 0,
                        fill=acc if modern else sel, outline=None if modern else acc)
    g.text((x1 - 72, by + 5), "OK", fill=(seltxt if name.startswith("Pixel") else (255, 255, 255)) if modern else acc, font=UIB)
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / f"{name}.png", optimize=True)
    print("ok", name)
