#!/usr/bin/env python3
"""Thème « Androïde » de XadupiOS : interface d'unité synthétique (création originale, aucun élément
d'un jeu ou d'une marque) : ardoise et bleu glacé, filets fins, boutons hexagonaux, fond d'analyse
(grille d'hexagones, cercles gradués, étiquettes techniques inventées).
Réutilise les générateurs de make-modern.py (comme make-pixel.py) puis empaquette le tout pour la
boutique (store/androide.tar.gz) : il n'est pas dans l'ISO.
Usage : python3 scripts/make-androide.py
"""
import json, math, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = (HERE / "make-modern.py").read_text()
src = src[:src.index("\nplasma_theme()\n")]          # fonctions seulement
src = (src.replace('f"XadupiModerne{n}"', 'f"XadupiAndroide{n}"')
          .replace("Xadupi Moderne {n}", "Xadupi Androïde {n}")
          .replace('kitty-Moderne{n}', 'kitty-Androide{n}')
          .replace('XadupiModerne{n}.colorscheme', 'XadupiAndroide{n}.colorscheme')
          .replace("XadupiOS Moderne {n", "XadupiOS Androïde {n")
          .replace('f"org.xadupi.moderne{n.lower()}.desktop"', 'f"org.xadupi.androide{n.lower()}.desktop"')
          .replace("Style moderne façon macOS", "Interface d'unité synthétique")
          .replace("RAD, H = 10, 34", "RAD, H = 3, 32"))      # angles presque vifs
G = {"__file__": str(HERE / "make-modern.py")}
exec(compile(src, "make-modern.py", "exec"), G)
R = G["R"]

PAL = {
    "Sombre": dict(
        WIN="#0e141b", BASE="#0a1016", ALT="#121b24", BTN="#16212c", HOV="#1d2b38", PRS="#24364a",
        BRD="#2a3e52", BRDD="#1a2733", TXT="#d8ecf6", TXTD="#6f8898", ACC="#3fb6e8", ACCH="#6cccf2",
        ACCS="#12364a", SELTXT="#04121a", MENU="#0f1820", TRACK="#1b2a36", SCR="#33506a", SEG="#1d2b38",
        TITLE="#0b1117", TITLEI="#0b1117", TTXT="#bfe3f3", TTXTI="#5d7484", DOTI="#1f2f3c", dark=True),
    "Clair": dict(
        WIN="#eef3f6", BASE="#ffffff", ALT="#e4ecf1", BTN="#ffffff", HOV="#dbe7ee", PRS="#c8dbe6",
        BRD="#b7cad6", BRDD="#d4e1e9", TXT="#0f2230", TXTD="#6f8594", ACC="#1d8fc4", ACCH="#3aa3d4",
        ACCS="#cfe9f6", SELTXT="#ffffff", MENU="#f4f8fa", TRACK="#d3e1e9", SCR="#a2b8c6", SEG="#ffffff",
        TITLE="#e9f0f4", TITLEI="#f1f5f8", TTXT="#1a3446", TTXTI="#93a7b4", DOTI="#c9d8e1", dark=False),
}


def hexa(cx, cy, r):
    return " ".join(f"{cx + r * math.cos(math.radians(60 * i + 30)):.2f},{cy + r * math.sin(math.radians(60 * i + 30)):.2f}"
                    for i in range(6))


def buttons(n, p):
    """Boutons hexagonaux à filet fin ; survol = hexagone plein (rouge pour fermer)."""
    d = R / "aurorae/themes" / f"XadupiAndroide{n}"
    glyph = {"close": '<path d="M8.6,8.6 L13.4,13.4 M13.4,8.6 L8.6,13.4" stroke="{c}" stroke-width="1.3"/>',
             "minimize": '<path d="M8,11 L14,11" stroke="{c}" stroke-width="1.3"/>',
             "maximize": '<rect x="8.2" y="8.2" width="5.6" height="5.6" fill="none" stroke="{c}" stroke-width="1.2"/>',
             "restore": '<rect x="7.6" y="9.4" width="5" height="5" fill="none" stroke="{c}" stroke-width="1.1"/>'
                        '<path d="M9.4,7.6 L14.4,7.6 L14.4,12.6" fill="none" stroke="{c}" stroke-width="1.1"/>'}
    red = "#e5484d"
    for b, gl in glyph.items():
        def hx(fill, line, c):
            return f'<polygon points="{hexa(11, 11, 9.4)}" fill="{fill}" stroke="{line}" stroke-width="1.1"/>' + gl.format(c=c)
        hot = red if b == "close" else p["ACC"]
        st = {"active": hx("none", p["ACC"], p["ACC"]), "hover": hx(hot, hot, p["SELTXT"] if b != "close" else "#ffffff"),
              "pressed": hx(hot, hot, "#ffffff"), "inactive": hx("none", p["DOTI"], p["TXTD"]),
              "deactivated": hx("none", p["DOTI"], p["TXTD"]), "hover-inactive": hx(hot, hot, "#ffffff"),
              "pressed-inactive": hx(hot, hot, "#ffffff")}
        (d / f"{b}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22">' + "".join(
            f'<g id="{k}-center"><rect width="22" height="22" fill="none"/>{v}</g>' for k, v in st.items()) + "</svg>")
    rc = d / f"XadupiAndroide{n}rc"
    rc.write_text(rc.read_text().replace("TitleAlignment=Center", "TitleAlignment=Left")
                  .replace("ButtonSpacing=0", "ButtonSpacing=4"))


def lnf_fix(n, p):
    d = R / "plasma/look-and-feel" / f"org.xadupi.androide{n.lower()}.desktop"
    t = (d / "contents/defaults").read_text()
    t = re.sub(r"\[ksplashrc\]\[KSplash\]\nTheme=.*", "[ksplashrc][KSplash]\nTheme=org.xadupi.splash-androide", t)
    t = t.replace("library=org.kde.breeze\ntheme=Breeze", f"library=org.kde.kwin.aurorae\ntheme=__aurorae__svg__XadupiAndroide{n}")
    t = t.replace("ButtonsOnRight=IAX", "ButtonsOnRight=IAX")
    mode = "Sombre" if p["dark"] else "Clair"
    t += f"\n[plasma-org.kde.plasma.desktop-appletsrc][Wallpaper]\nImage=XadupiAndroide-{mode}\n"
    (d / "contents/defaults").write_text(t)


# ------------------------------------------------------------------ fond d'écran « analyse »
W, H = 3840, 2160
LABELS = [("XADUPI-07", "UNITÉ"), ("98,6 %", "STABILITÉ"), ("4 812 h", "SERVICE"), ("NOMINAL", "ÉTAT")]


def fond(dark):
    p = PAL["Sombre" if dark else "Clair"]
    acc = p["ACC"]
    bg0, bg1 = ("#0d1720", "#05090d") if dark else ("#ffffff", "#e3ecf2")
    txt, dim = (p["TXT"], p["TXTD"])
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<defs><radialGradient id="g" cx="0.68" cy="0.45" r="0.8">'
         f'<stop offset="0" stop-color="{bg0}"/><stop offset="1" stop-color="{bg1}"/></radialGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#g)"/>']
    # grille d'hexagones très discrète
    r = 46; dx = r * math.sqrt(3); dy = r * 1.5
    hx = []
    for j in range(int(H / dy) + 2):
        for i in range(int(W / dx) + 2):
            cx = i * dx + (dx / 2 if j % 2 else 0); cy = j * dy
            hx.append(f'<polygon points="{hexa(cx, cy, r - 3)}"/>')
    o.append(f'<g fill="none" stroke="{acc}" stroke-opacity="{0.07 if dark else 0.10}" stroke-width="1.5">{"".join(hx)}</g>')
    # quelques hexagones « actifs »
    for cx, cy, a in [(2500, 520, .5), (2580, 655, .3), (900, 1700, .35), (980, 1835, .2), (3300, 1500, .25)]:
        o.append(f'<polygon points="{hexa(cx, cy, r - 3)}" fill="{acc}" fill-opacity="{a * (0.35 if dark else 0.25)}" '
                 f'stroke="{acc}" stroke-opacity="{a}" stroke-width="2"/>')
    # cercles gradués (centre d'analyse)
    cx, cy = 2620, 1080
    for rr, w, op in [(620, 2, .35), (560, 1, .25), (470, 6, .18), (300, 1.5, .4), (120, 2, .5)]:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{acc}" stroke-opacity="{op}" stroke-width="{w}"/>')
    ticks = []
    for k in range(120):
        a = math.radians(k * 3); l = 26 if k % 10 == 0 else 12
        x0, y0 = cx + 620 * math.cos(a), cy + 620 * math.sin(a)
        x1, y1 = cx + (620 - l) * math.cos(a), cy + (620 - l) * math.sin(a)
        ticks.append(f'M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}')
    o.append(f'<path d="{" ".join(ticks)}" stroke="{acc}" stroke-opacity=".45" stroke-width="2"/>')
    # arc de progression
    a0, a1 = math.radians(-90), math.radians(-90 + 0.986 * 360 - 2)
    x0, y0 = cx + 470 * math.cos(a0), cy + 470 * math.sin(a0); x1, y1 = cx + 470 * math.cos(a1), cy + 470 * math.sin(a1)
    o.append(f'<path d="M{x0:.1f},{y0:.1f} A470,470 0 1 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{acc}" stroke-opacity=".75" stroke-width="6"/>')
    # viseur
    o.append(f'<path d="M{cx - 900},{cy} L{cx - 660},{cy} M{cx + 660},{cy} L{cx + 900},{cy} M{cx},{cy - 900} L{cx},{cy - 660} '
             f'M{cx},{cy + 660} L{cx},{cy + 900}" stroke="{acc}" stroke-opacity=".35" stroke-width="2"/>')
    o.append(f'<polygon points="{hexa(cx, cy, 40)}" fill="none" stroke="{acc}" stroke-opacity=".8" stroke-width="3"/>')
    # fiche technique à gauche (texte inventé)
    x, y = 340, 640
    o.append(f'<path d="M{x},{y - 70} L{x + 860},{y - 70} M{x},{y - 70} L{x},{y + 900}" stroke="{acc}" stroke-opacity=".5" stroke-width="2"/>')
    o.append(f'<text x="{x + 30}" y="{y - 100}" font-family="JetBrains Mono" font-size="34" letter-spacing="8" fill="{acc}" '
             f'fill-opacity=".9">ANALYSE EN COURS</text>')
    for i, (val, lab) in enumerate(LABELS):
        yy = y + i * 200
        o.append(f'<text x="{x + 40}" y="{yy}" font-family="JetBrains Mono" font-size="26" letter-spacing="6" fill="{dim}">{lab}</text>')
        o.append(f'<text x="{x + 40}" y="{yy + 70}" font-family="Inter" font-size="64" font-weight="300" fill="{txt}" '
                 f'fill-opacity=".92">{val}</text>')
        o.append(f'<rect x="{x + 40}" y="{yy + 100}" width="600" height="4" fill="{acc}" fill-opacity=".15"/>'
                 f'<rect x="{x + 40}" y="{yy + 100}" width="{[540, 592, 380, 600][i]}" height="4" fill="{acc}" fill-opacity=".7"/>')
    # lignes de données en bas
    o.append(f'<text x="{340}" y="{H - 160}" font-family="JetBrains Mono" font-size="24" letter-spacing="5" fill="{dim}">'
             'SYS 0x2F · CALIBRATION OK · SYNCHRONISATION 12/12 · XADUPIOS</text>')
    o.append('</svg>')
    return "".join(o)


def wallpapers():
    for n, p in PAL.items():
        d = R / "wallpapers" / f"XadupiAndroide-{n}"
        shutil.rmtree(d, ignore_errors=True); (d / "contents/images").mkdir(parents=True)
        (d / "contents/images/3840x2160.svg").write_text(fond(p["dark"]))
        (d / "metadata.json").write_text(json.dumps({"KPlugin": {
            "Id": d.name, "Name": f"XadupiOS Androïde {n.lower()}", "License": "CC-BY-SA-4.0",
            "Authors": [{"Name": "XadupiOS"}]}}, ensure_ascii=False, indent=2))


# Couleurs : rotation de teinte de la palette (Glace = AndroideSombre/AndroideClair d'origine)
import colorsys
COULEURS = {"Glace": 0, "Vert": -55, "Violet": 75, "Rose": 135, "Rouge": 162, "Ambre": -160}


def hue(h, deg, sat=0.08):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hh, l, s_ = colorsys.rgb_to_hls(r, g, b)
    if s_ < sat or h.lower() in ("#e5484d",):
        return h
    r, g, b = colorsys.hls_to_rgb(((hh * 360 + deg) % 360) / 360, l, s_)
    return "#%02x%02x%02x" % tuple(round(c * 255) for c in (r, g, b))


for old in list(R.glob("**/*XadupiAndroide*")) + list(R.glob("**/*kitty-Androide*")) + list(R.glob("plasma/look-and-feel/org.xadupi.androide*")):
    shutil.rmtree(old, ignore_errors=True) if old.is_dir() else old.unlink(missing_ok=True)
for coul, deg in COULEURS.items():
    for mode, base in PAL.items():
        n = mode if coul == "Glace" else coul + mode
        p = {k: (hue(v, deg) if isinstance(v, str) else v) for k, v in base.items()}
        G["kvantum"](n, p); G["colors"](n, p); G["aurorae"](n, p); buttons(n, p); G["lookandfeel"](n, p); lnf_fix(n, p)
        print("ok XadupiAndroide" + n)
wallpapers()

# Fond animé (plugin Plasma) et écran de veille : même affichage (Hud.qml)
A = HERE / "androide"
wp = R / "plasma/wallpapers/org.xadupi.androide"
shutil.rmtree(wp, ignore_errors=True)
(wp / "contents/ui").mkdir(parents=True); (wp / "contents/config").mkdir(parents=True)
shutil.copy(A / "Hud.qml", wp / "contents/ui/Hud.qml")
shutil.copy(A / "wallpaper-main.qml", wp / "contents/ui/main.qml")
shutil.copy(A / "wallpaper-config.qml", wp / "contents/ui/config.qml")
shutil.copy(A / "wallpaper-main.xml", wp / "contents/config/main.xml")
(wp / "metadata.json").write_text(json.dumps({
    "KPackageStructure": "Plasma/Wallpaper",
    "KPlugin": {"Id": "org.xadupi.androide", "Name": "XadupiOS Androïde (animé)",
                "Description": "Affichage d'analyse animé avec les données du système", "Icon": "preferences-desktop-wallpaper",
                "Authors": [{"Name": "XadupiOS"}], "License": "CC-BY-SA-4.0", "Version": "1.0"},
    "X-Plasma-API-Minimum-Version": "6.0"}, ensure_ascii=False, indent=2))
sp = R / "plasma/look-and-feel/org.xadupi.splash-androide"
shutil.rmtree(sp, ignore_errors=True); (sp / "contents/splash").mkdir(parents=True)
shutil.copy(A / "Splash.qml", sp / "contents/splash/Splash.qml")
(sp / "metadata.json").write_text(json.dumps({"KPackageStructure": "Plasma/LookAndFeel",
    "KPlugin": {"Id": "org.xadupi.splash-androide", "Name": "XadupiOS Androïde (chargement)",
                "Description": "Anneau segmenté, hexagone et initialisation", "Authors": [{"Name": "XadupiOS"}],
                "License": "GPL-3.0", "Version": "1.0"}, "X-Plasma-APIVersion": "2"}, ensure_ascii=False, indent=2))
ss = R / "xadupi/screensaver-androide"
shutil.rmtree(ss, ignore_errors=True); ss.mkdir(parents=True)
shutil.copy(A / "Hud.qml", ss / "Hud.qml"); shutil.copy(A / "screensaver-main.qml", ss / "main.qml")
print("ok fonds Androïde")
subprocess.run([sys.executable, str(HERE / "kitty-clair.py")], check=True, capture_output=True)
subprocess.run([sys.executable, str(HERE / "make-theme-previews.py")], check=True, capture_output=True)

# ------------------------------------------------------------------ paquet de la boutique
sys.path.insert(0, str(HERE))
from store_pack import pack
pack("androide", "Androïde",
     "Interface d'unité synthétique : filets fins, boutons hexagonaux, fond animé d'analyse et écran de veille. 6 couleurs, clair et sombre.",
     "AndroideSombre",
     [("Kvantum/XadupiAndroide*", ".config/Kvantum"),
      ("color-schemes/XadupiAndroide*.colors", ".local/share/color-schemes"),
      ("aurorae/themes/XadupiAndroide*", ".local/share/aurorae/themes"),
      ("plasma/look-and-feel/org.xadupi.androide*", ".local/share/plasma/look-and-feel"),
      ("plasma/look-and-feel/org.xadupi.splash-androide", ".local/share/plasma/look-and-feel"),
      ("wallpapers/XadupiAndroide*", ".local/share/wallpapers"),
      ("xadupi/terminal/kitty-Androide*.conf", ".local/share/xadupi/terminal"),
      ("konsole/XadupiAndroide*.colorscheme", ".local/share/konsole"),
      ("plasma/wallpapers/org.xadupi.androide", ".local/share/plasma/wallpapers"),
      ("xadupi/screensaver-androide", ".local/share/xadupi")])
