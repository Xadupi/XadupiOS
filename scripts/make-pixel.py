#!/usr/bin/env python3
"""Thème « Pixel » de XadupiOS : inspiré du style Material You des téléphones Android récents
(création originale, aucun fichier ni logo Google) : couleurs tonales douces, grands arrondis,
boutons de fenêtre en pastilles tonales, police Roboto, fonds à formes arrondies (jour/nuit).
Réutilise les générateurs du thème Moderne (make-modern.py) avec d'autres noms et palettes.
Génère PixelClair/PixelSombre : Kvantum, schéma KDE, Aurorae, thème global, kitty, Konsole,
fonds XadupiPixel-Formes/-Courbes/-Galets (images/ = clair, images_dark/ = sombre).
Usage : python3 scripts/make-pixel.py
"""
import json, math, re, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = (HERE / "make-modern.py").read_text()
src = src[:src.index("\nplasma_theme()\n")]          # fonctions seulement, pas la génération Moderne
src = (src.replace('f"XadupiModerne{n}"', 'f"XadupiPixel{n}"')
          .replace("Xadupi Moderne {n}", "Xadupi Pixel {n}")
          .replace('kitty-Moderne{n}', 'kitty-Pixel{n}')
          .replace('XadupiModerne{n}.colorscheme', 'XadupiPixel{n}.colorscheme')
          .replace("XadupiOS Moderne {n", "XadupiOS Pixel {n")
          .replace('f"org.xadupi.moderne{n.lower()}.desktop"', 'f"org.xadupi.pixel{n.lower()}.desktop"')
          .replace("Style moderne façon macOS", "Style Pixel (Material You)")
          .replace("RAD, H = 10, 34", "RAD, H = 16, 38"))
G = {"__file__": str(HERE / "make-modern.py")}
exec(compile(src, "make-modern.py", "exec"), G)
R = G["R"]

# Palettes tonales (graine bleu lavande), dans l'esprit Material 3
PAL = {
    "Clair": dict(
        WIN="#f3f1fa", BASE="#fdfbff", ALT="#ebe9f4", BTN="#e4e1f0", HOV="#d9d6ea", PRS="#cbc7e2",
        BRD="#c9c5d6", BRDD="#dedbe8", TXT="#1b1b21", TXTD="#77757f", ACC="#4f5ba8", ACCH="#5f6bbb",
        ACCS="#dde1ff", ONC="#1b2160", SELTXT="#ffffff", MENU="#efedf8", TRACK="#dcd9e8", SCR="#a9a6b8", SEG="#ffffff",
        TITLE="#f3f1fa", TITLEI="#f3f1fa", TTXT="#1b1b21", TTXTI="#8d8a98", DOTI="#d6d3e3", dark=False),
    "Sombre": dict(
        WIN="#1b1b22", BASE="#13131a", ALT="#24242d", BTN="#2f2f3a", HOV="#3a3a47", PRS="#474756",
        BRD="#3f3f4c", BRDD="#2c2c36", TXT="#e5e2ee", TXTD="#8f8c9b", ACC="#b8c3ff", ACCH="#ccd4ff",
        ACCS="#353f7d", ONC="#dde1ff", SELTXT="#141a4a", MENU="#22222b", TRACK="#363642", SCR="#5d5b6b", SEG="#4a4a58",
        TITLE="#1b1b22", TITLEI="#1b1b22", TTXT="#e5e2ee", TTXTI="#7d7a8a", DOTI="#34343f", dark=True),
}


import colorsys
COULEURS = {"Bleu": 232, "Vert": 150, "Rose": 335, "Sable": 32, "Violet": 275}


def hue(h, deg, sat=0.05):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    if s < sat:
        return h
    r, g, b = colorsys.hls_to_rgb(((hh * 360 + deg) % 360) / 360, l, s)
    return "#%02x%02x%02x" % tuple(round(c * 255) for c in (r, g, b))


def palette(base, deg):
    return {k: (hue(v, deg) if isinstance(v, str) else v) for k, v in base.items()}


def buttons(n, p):
    """Pastilles tonales avec le symbole toujours visible (au lieu des feux rouge/jaune/vert)."""
    d = R / "aurorae/themes" / f"XadupiPixel{n}"
    cont, on = (p["ACCS"], p["ONC"]) if not p["dark"] else (p["ACCS"], p["ONC"])
    glyph = {"close": '<path d="M8.5,8.5 L13.5,13.5 M13.5,8.5 L8.5,13.5" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>',
             "minimize": '<path d="M8,11 L14,11" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>',
             "maximize": '<rect x="8" y="8" width="6" height="6" rx="1.5" fill="none" stroke="{c}" stroke-width="1.4"/>',
             "restore": '<rect x="7.5" y="9.5" width="5" height="5" rx="1.2" fill="none" stroke="{c}" stroke-width="1.3"/>'
                        '<path d="M9.5,7.5 L13.2,7.5 Q14.5,7.5 14.5,8.8 L14.5,12.5" fill="none" stroke="{c}" stroke-width="1.3"/>'}
    for b, gl in glyph.items():
        def dot(fill, c):
            return f'<circle cx="11" cy="11" r="9" fill="{fill}"/>' + gl.format(c=c)
        hot = "#ba1a1a" if b == "close" else p["ACC"]
        hot_on = "#ffffff" if b == "close" or not p["dark"] else p["SELTXT"]
        st = {"active": dot(cont, on), "hover": dot(hot, hot_on), "pressed": dot(hot, hot_on),
              "inactive": dot(p["DOTI"], p["TXTD"]), "deactivated": dot(p["DOTI"], p["TXTD"]),
              "hover-inactive": dot(hot, hot_on), "pressed-inactive": dot(hot, hot_on)}
        (d / f"{b}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22">' + "".join(
            f'<g id="{k}-center"><rect width="22" height="22" fill="none"/>{v}</g>' for k, v in st.items()) + "</svg>")
    rc = d / f"XadupiPixel{n}rc"
    rc.write_text(rc.read_text().replace("TitleAlignment=Center", "TitleAlignment=Left")
                  .replace("ButtonSpacing=0", "ButtonSpacing=6"))


def lnf_fix(n, p):
    d = R / "plasma/look-and-feel" / f"org.xadupi.pixel{n.lower()}.desktop"
    t = (d / "contents/defaults").read_text()
    t = re.sub(r"\[ksplashrc\]\[KSplash\]\nTheme=.*", "[ksplashrc][KSplash]\nTheme=org.xadupi.splash-moderne", t)
    t = t.replace("[plasmarc][Theme]\nname=XadupiModerne", "[plasmarc][Theme]\nname=XadupiPixel")
    t = t.replace("library=org.kde.breeze\ntheme=Breeze", f"library=org.kde.kwin.aurorae\ntheme=__aurorae__svg__XadupiPixel{n}")
    (d / "contents/defaults").write_text(t)


# ------------------------------------------------------------------ fonds d'écran
W, H = 3840, 2160
TONES = {  # (fond, formes…) clair / sombre
    False: ("#eef0ff", ["#c9d0ff", "#f6c6d8", "#bfe7da", "#ffd9b8", "#d9cfff"]),
    True: ("#14151f", ["#343d78", "#5a3150", "#23493f", "#5b4026", "#40357a"]),
}


def scallop(cx, cy, r, k=9, depth=0.09):
    """Forme « fleur » arrondie (cercle festonné)."""
    pts = []
    for i in range(360):
        a = math.radians(i)
        rr = r * (1 + depth * math.cos(k * a))
        pts.append(f"{cx + rr * math.cos(a):.0f},{cy + rr * math.sin(a):.0f}")
    return "M" + " L".join(pts) + " Z"


def decor(name, dark, deg=0):
    bg, c = TONES[dark]
    # fond teinté de la couleur choisie, formes : la couleur + ses voisines
    bg = hue(bg, deg, 0.01); c = [hue(x, deg * 0.7) if i % 2 == 0 else hue(x, deg * 0.35) for i, x in enumerate(c)]
    if name == "Formes":
        sh = [f'<path d="{scallop(W * .27, H * .62, 620)}" fill="{c[0]}"/>',
              f'<circle cx="{W * .74:.0f}" cy="{H * .30:.0f}" r="420" fill="{c[1]}"/>',
              f'<rect x="{W * .52:.0f}" y="{H * .58:.0f}" width="1300" height="520" rx="260" fill="{c[2]}" transform="rotate(-18 {W * .52 + 650:.0f} {H * .58 + 260:.0f})"/>',
              f'<path d="{scallop(W * .86, H * .86, 300, 6, .13)}" fill="{c[3]}"/>',
              f'<circle cx="{W * .10:.0f}" cy="{H * .14:.0f}" r="200" fill="{c[4]}"/>']
    elif name == "Courbes":
        sh = []
        for i, col in enumerate(c):
            r = 2600 - i * 420
            sh.append(f'<circle cx="{W * 1.02:.0f}" cy="{H * 1.08:.0f}" r="{r}" fill="{col}"/>')
    else:  # Galets
        sh = []
        spots = [(.18, .30, 520, 380, -12), (.55, .22, 380, 300, 20), (.82, .55, 600, 430, 8),
                 (.35, .75, 640, 420, 15), (.70, .88, 420, 300, -25)]
        for (x, y, rx, ry, rot), col in zip(spots, c):
            sh.append(f'<ellipse cx="{W * x:.0f}" cy="{H * y:.0f}" rx="{rx}" ry="{ry}" fill="{col}" '
                      f'transform="rotate({rot} {W * x:.0f} {H * y:.0f})"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>{"".join(sh)}</svg>')


def wallpapers(coul, deg):
    for name in ("Formes", "Courbes", "Galets"):
        d = R / "wallpapers" / f"XadupiPixel-{name}-{coul}"
        shutil.rmtree(d, ignore_errors=True)
        for sub, dark in (("images", False), ("images_dark", True)):
            (d / "contents" / sub).mkdir(parents=True)
            (d / "contents" / sub / "3840x2160.svg").write_text(decor(name, dark, deg))
        (d / "metadata.json").write_text(json.dumps({"KPlugin": {
            "Id": d.name, "Name": f"XadupiOS Pixel {name.lower()} {coul.lower()} (jour / nuit)", "License": "CC-BY-SA-4.0",
            "Authors": [{"Name": "XadupiOS"}]}}, ensure_ascii=False, indent=2))


for old in [o for o in list(R.glob("wallpapers/XadupiPixel-*")) + list(R.glob("**/XadupiPixel*")) + list(R.glob("plasma/look-and-feel/org.xadupi.pixel*"))
            if "desktoptheme" not in o.parts]:   # le thème Plasma XadupiPixel vient de make-plasma-items.py
    shutil.rmtree(old, ignore_errors=True) if old.is_dir() else old.unlink(missing_ok=True)
for coul, h in COULEURS.items():
    for mode, base in PAL.items():
        n, p = coul + mode, palette(base, h - 232)
        G["kvantum"](n, p); G["colors"](n, p); G["aurorae"](n, p); buttons(n, p); G["lookandfeel"](n, p); lnf_fix(n, p)
        print("ok XadupiPixel" + n)
    wallpapers(coul, h - 232)
print("ok fonds Pixel")
import runpy as _r; _r.run_path(str(HERE / "kitty-clair.py"))
_r.run_path(str(HERE / "pixel-selection.py"))   # sélection tonale foncée (Pixel sombres)
