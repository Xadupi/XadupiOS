#!/usr/bin/env python3
"""Génère des variantes de couleur du thème XadupiTerminal (ambre) :
schéma de couleurs KDE, décoration Aurorae et thème Kvantum.
Seules les teintes ambre/orange sont décalées ; gris, rouge et vert d'état restent."""
import colorsys, re, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share"
BASE = "XadupiTerminal"
# nom: (teinte en degrés ou None = monochrome, libellé)
VARIANTS = {"Phosphore": (125, "vert phosphore"), "Glace": (190, "cyan glacé"),
            "Neon": (300, "magenta néon"), "Alerte": (2, "rouge alerte"),
            "Cobalt": (220, "bleu cobalt"), "Mono": (None, "gris monochrome")}

def shift(rgb, hue):
    r, g, b = (c / 255 for c in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if s < 0.25 or not (15 / 360 <= h <= 55 / 360):   # pas de l'ambre : on garde
        return rgb
    nh, ns = (h, 0.0) if hue is None else (hue / 360, s)
    if hue is not None and 180 <= hue <= 260:  # bleus : un peu plus clairs pour rester lisibles
        l = min(1, l * 1.08)
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(nh, l, ns))

def recolor(text, hue):
    text = re.sub(r"#([0-9a-fA-F]{6})\b", lambda m: "#%02x%02x%02x" % shift(
        tuple(int(m[1][i:i + 2], 16) for i in (0, 2, 4)), hue), text)
    return re.sub(r"(?<![\d,])(\d{1,3}),(\d{1,3}),(\d{1,3})(?![\d,])",
                  lambda m: "%d,%d,%d" % shift(tuple(int(x) for x in m.groups()), hue), text)

def build(name, hue, label):
    full = f"{BASE}{name}"
    # schéma de couleurs
    src = (R / "color-schemes" / f"{BASE}.colors").read_text()
    out = recolor(src, hue).replace("Name=Xadupi Terminal", f"Name=Xadupi Terminal {name}")
    (R / "color-schemes" / f"{full}.colors").write_text(out)
    # Aurorae et Kvantum
    for sub in ("aurorae/themes", "Kvantum"):
        d = R / sub / full
        shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
        for f in (R / sub / BASE).iterdir():
            dst = d / f.name.replace(BASE, full)
            t = f.read_text()
            if f.suffix in (".svg", ".kvconfig"):
                t = recolor(t, hue)
            t = t.replace(f"X-KDE-PluginInfo-Name={BASE}", f"X-KDE-PluginInfo-Name={full}") \
                 .replace("Name=Xadupi Terminal", f"Name=Xadupi Terminal {name}") \
                 .replace("style console de labo", f"style console de labo ({label})")
            dst.write_text(t)
    print("ok", full)

for n, (h, l) in VARIANTS.items():
    build(n, h, l)

# ---- Terminal : accents kitty + schéma Konsole pour chaque variante
SKEL = R.parent.parent / "etc/skel"
kit = (SKEL / ".config/kitty/xadupi-theme.conf").read_text()
kon = (SKEL / ".local/share/konsole/XadupiAmber.colorscheme").read_text()
TD = R / "xadupi/terminal"; TD.mkdir(parents=True, exist_ok=True)
KD = R / "konsole"; KD.mkdir(parents=True, exist_ok=True)
(TD / "kitty-Ambre.conf").write_text(kit)
for n, (h, l) in VARIANTS.items():
    (TD / f"kitty-{n}.conf").write_text(recolor(kit, h))
    (KD / f"XadupiAmber{n}.colorscheme").write_text(
        recolor(kon, h).replace("Description=Xadupi Amber", f"Description=Xadupi {n}"))
print("ok terminal")

# ---- Thèmes globaux Plasma (Paramètres > Thème global) : un par variante
import json
from PIL import Image, ImageDraw, ImageFont
LNF = R / "plasma/look-and-feel"
LABELS = {"Ambre": "ambre (origine)", **{k: v[1] for k, v in VARIANTS.items()}}
try:
    FONT = ImageFont.truetype("/usr/share/fonts/TTF/JetBrainsMono-Bold.ttf", 34)
    FONT2 = ImageFont.truetype("/usr/share/fonts/TTF/JetBrainsMono-Regular.ttf", 20)
except OSError:
    FONT = FONT2 = ImageFont.load_default()
for n in ["Ambre", *VARIANTS]:
    h = None if n == "Ambre" else VARIANTS[n][0]
    s = BASE if n == "Ambre" else f"{BASE}{n}"
    c = lambda rgb: rgb if n == "Ambre" else shift(rgb, h)
    acc, acc2, dim = c((255, 176, 0)), c((232, 144, 26)), c((110, 80, 40))
    d = LNF / f"org.xadupi.{n.lower()}.desktop"
    shutil.rmtree(d, ignore_errors=True); (d / "contents/previews").mkdir(parents=True)
    (d / "metadata.json").write_text(json.dumps({
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {"Id": d.name, "Name": f"XadupiOS {n}",
                    "Description": f"Thème complet XadupiOS, couleur {LABELS[n]}",
                    "Authors": [{"Name": "XadupiOS"}], "License": "GPL-3.0",
                    "Version": "1.0", "Website": ""},
        "X-Plasma-APIVersion": "2"}, ensure_ascii=False, indent=2))
    (d / "contents/defaults").write_text(f"""[kdeglobals][KDE]
widgetStyle=kvantum

[kdeglobals][General]
ColorScheme={s}

[plasmarc][Theme]
name=XadupiOS

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{s}

[ksplashrc][KSplash]
Theme=org.xadupi.splash
""")
    # aperçu : fenêtre de console stylisée
    for name, (W, H) in {"preview.png": (600, 360), "fullscreenpreview.jpg": (1280, 720)}.items():
        im = Image.new("RGB", (W, H), (14, 14, 12)); g = ImageDraw.Draw(im); k = W / 600
        g.polygon([(40*k, 60*k), (550*k, 60*k), (560*k, 70*k), (560*k, 320*k), (50*k, 320*k), (40*k, 310*k)],
                  fill=(20, 20, 20), outline=acc2, width=max(2, int(2*k)))
        g.rectangle([42*k, 62*k, 558*k, 95*k], fill=(26, 26, 26))
        g.text((60*k, 66*k), "XadupiOS", fill=acc, font=FONT2.font_variant(size=int(22*k)))
        g.text((60*k, 120*k), n, fill=acc, font=FONT.font_variant(size=int(40*k)))
        g.text((60*k, 180*k), "$ " + LABELS[n], fill=(236, 226, 208), font=FONT2.font_variant(size=int(20*k)))
        g.rectangle([60*k, 240*k, 400*k, 252*k], outline=dim, width=1)
        g.rectangle([62*k, 242*k, 280*k, 250*k], fill=acc2)
        g.rectangle([420*k, 230*k, 530*k, 265*k], fill=c((58, 42, 8)), outline=acc)
        im.save(d / "contents/previews" / name, quality=90)
print("ok thèmes globaux")

# ---- Fonds d'écran par couleur (proposés dans le choix des fonds, jamais imposés)
WP = R / "wallpapers"
src_svg = (WP / "XadupiOS/contents/images/3840x2160.svg").read_text()
for n, (h, l) in VARIANTS.items():
    d = WP / f"XadupiOS-{n}"
    shutil.rmtree(d, ignore_errors=True); (d / "contents/images").mkdir(parents=True)
    (d / "contents/images/3840x2160.svg").write_text(recolor(src_svg, h))
    (d / "metadata.json").write_text(json.dumps({"KPlugin": {
        "Id": f"XadupiOS-{n}", "Name": f"XadupiOS Terminal {n}", "License": "CC-BY-SA-4.0",
        "Authors": [{"Name": "XadupiOS"}]}}, ensure_ascii=False, indent=2))
print("ok fonds d'écran")

# ---- Variantes CLAIRES de chaque couleur (<Couleur>Clair) : même dessin, luminosité inversée.
# Gris et textes : clair <-> sombre ; accents : assombris pour rester lisibles sur fond clair.
def light(rgb):
    r, g, b = (c / 255 for c in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if l < 0.3 or l > 0.72 or s < 0.2:
        l = 0.97 - l * 0.92 if l < 0.5 else max(0.08, 1.02 - l)
        s = min(s, 0.35)
    else:
        l = max(0.2, min(0.34, l * 0.55))
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, l, s))

def lightmap(text):
    text = re.sub(r"#([0-9a-fA-F]{6})\b", lambda m: "#%02x%02x%02x" % light(
        tuple(int(m[1][i:i + 2], 16) for i in (0, 2, 4))), text)
    return re.sub(r"(?<![\d,])(\d{1,3}),(\d{1,3}),(\d{1,3})(?![\d,])",
                  lambda m: "%d,%d,%d" % light(tuple(int(x) for x in m.groups())), text)

for n in ["Ambre", *VARIANTS]:
    src = BASE if n == "Ambre" else f"{BASE}{n}"
    full = f"{BASE}{n}Clair"
    t = (R / "color-schemes" / f"{src}.colors").read_text()
    t = re.sub(r"^Name=.*$", f"Name=Xadupi Terminal {n} clair", lightmap(t), flags=re.M)
    (R / "color-schemes" / f"{full}.colors").write_text(t)
    for sub in ("aurorae/themes", "Kvantum"):
        d = R / sub / full
        shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
        for f in (R / sub / src).iterdir():
            t = f.read_text()
            if f.suffix in (".svg", ".kvconfig"):
                t = lightmap(t)
            t = t.replace(f"X-KDE-PluginInfo-Name={src}", f"X-KDE-PluginInfo-Name={full}")
            t = re.sub(r"^Name=Xadupi Terminal.*$", f"Name=Xadupi Terminal {n} clair", t, flags=re.M)
            (d / f.name.replace(src, full)).write_text(t)
    kt = (TD / f"kitty-{n}.conf").read_text()
    (TD / f"kitty-{n}Clair.conf").write_text(lightmap(kt))
    ko = (SKEL / ".local/share/konsole/XadupiAmber.colorscheme").read_text() if n == "Ambre" \
        else (KD / f"XadupiAmber{n}.colorscheme").read_text()
    (KD / f"XadupiAmber{n}Clair.colorscheme").write_text(
        re.sub(r"^Description=.*$", f"Description=Xadupi {n} clair", lightmap(ko), flags=re.M))
    # fond d'écran assorti
    wsrc = "XadupiOS" if n == "Ambre" else f"XadupiOS-{n}"
    d = WP / f"XadupiOS-{n}Clair"
    shutil.rmtree(d, ignore_errors=True); (d / "contents/images").mkdir(parents=True)
    # bandes CRT : noires à 38 % sur fond sombre, beaucoup trop marquées sur fond clair
    (d / "contents/images/3840x2160.svg").write_text(lightmap((WP / wsrc / "contents/images/3840x2160.svg").read_text())
        .replace('fill="#000" fill-opacity=".38"', 'fill="#000" fill-opacity=".06"'))
    (d / "metadata.json").write_text(json.dumps({"KPlugin": {
        "Id": d.name, "Name": f"XadupiOS Terminal {n} clair", "License": "CC-BY-SA-4.0",
        "Authors": [{"Name": "XadupiOS"}]}}, ensure_ascii=False, indent=2))
    # thème global
    ld = LNF / f"org.xadupi.{n.lower()}clair.desktop"
    shutil.rmtree(ld, ignore_errors=True); shutil.copytree(LNF / f"org.xadupi.{n.lower()}.desktop", ld)
    md = json.loads((ld / "metadata.json").read_text())
    md["KPlugin"].update(Id=ld.name, Name=f"XadupiOS {n} clair", Description=f"Thème complet XadupiOS clair, couleur {LABELS[n]}")
    (ld / "metadata.json").write_text(json.dumps(md, ensure_ascii=False, indent=2))
    (ld / "contents/defaults").write_text((ld / "contents/defaults").read_text().replace(src + "\n", full + "\n")
        )
    for p in (ld / "contents/previews").iterdir():
        im = Image.open(p).convert("RGB"); px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                px[x, y] = light(px[x, y])
        im.save(p, quality=90)
print("ok variantes claires")
import runpy, pathlib; runpy.run_path(str(pathlib.Path(__file__).resolve().parent / "kitty-clair.py"))
