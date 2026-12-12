#!/usr/bin/env python3
"""Fonds d'écran « Pixel » doux (création originale, dans l'esprit des fonds abstraits des téléphones
Pixel : grands aplats colorés, formes floues, dégradés) : XadupiPixel-<Bulles|Vagues|Aurore>-<Couleur>,
jour (images/) et nuit (images_dark/), JPEG 2560x1440. Couleurs = teintes de make-pixel.py."""
import colorsys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

R = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share/wallpapers"
W, H = 2560, 1440
TEINTES = {"Bleu": 232, "Vert": 150, "Rose": 335, "Sable": 32, "Violet": 275}


def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l, s)
    return np.array([r, g, b]) * 255


def blur(a, r):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32)


def canvas(base):
    return np.ones((H, W, 3), np.float32) * base


def blob(img, cx, cy, rx, ry, col, flou, ang=0.0, op=1.0):
    """Ellipse pleine adoucie (masque flouté) mélangée au fond."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    ca, sa = math.cos(ang), math.sin(ang)
    u = ((x - cx) * ca + (y - cy) * sa) / rx
    v = (-(x - cx) * sa + (y - cy) * ca) / ry
    m = (u * u + v * v <= 1).astype(np.float32) * 255
    m = blur(m[..., None].repeat(3, 2), flou)[..., :1] / 255 * op
    return img * (1 - m) + col * m


def grain(img, k=3.0, seed=1):
    rng = np.random.default_rng(seed)
    return img + rng.normal(0, k, (H, W, 1))


def bulles(h, nuit):
    base = hsl(h, .35, .1) if nuit else hsl(h, .55, .93)
    img = canvas(base)
    L = (lambda l: l * .45) if nuit else (lambda l: l)
    for cx, cy, r, dh, s, l in ((.18, .25, .38, 0, .6, .72), (.78, .72, .46, 15, .55, .62),
                                (.62, .18, .22, -15, .65, .8), (.3, .85, .3, 25, .5, .7), (.92, .2, .16, 35, .6, .75)):
        img = blob(img, cx * W, cy * H, r * H, r * H, hsl(h + dh, s, L(l)), 6, op=.95)
    return grain(blur(img, 2))


def vagues(h, nuit):
    base = hsl(h, .3, .09) if nuit else hsl(h, .5, .95)
    img = canvas(base)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    for i, (dh, s, l, off) in enumerate(((0, .55, .78, .2), (20, .6, .68, .38), (-25, .55, .6, .56), (40, .5, .52, .74))):
        ll = l * .5 if nuit else l
        f = H * off + np.sin(x / W * math.pi * (1.4 + i * .3) + i) * H * .12 + (x / W) * H * .1
        m = (y > f).astype(np.float32)[..., None]
        m = blur(np.repeat(m * 255, 3, 2), 3)[..., :1] / 255
        img = img * (1 - m) + hsl(h + dh, s, ll) * m
    return grain(img)


def aurore(h, nuit):
    base = hsl(h, .4, .07) if nuit else hsl(h, .45, .96)
    img = canvas(base)
    for cx, cy, rx, ry, dh, s, l, a in ((.25, .35, .6, .35, 0, .75, .65, .3), (.75, .65, .55, .4, 40, .7, .6, -.4),
                                        (.55, .1, .5, .2, -40, .7, .7, .1), (.15, .9, .45, .25, 80, .6, .65, .2)):
        img = blob(img, cx * W, cy * H, rx * W, ry * H, hsl(h + dh, s, l * (.55 if nuit else 1)), 160, ang=a, op=.85)
    return grain(img, 2.5)


DECORS = {"Bulles": bulles, "Vagues": vagues, "Aurore": aurore}

for nom, f in DECORS.items():
    for coul, h in TEINTES.items():
        d = R / f"XadupiPixel-{nom}-{coul}"
        for sous, nuit in (("images", False), ("images_dark", True)):
            (d / "contents" / sous).mkdir(parents=True, exist_ok=True)
            Image.fromarray(np.clip(f(h, nuit), 0, 255).astype(np.uint8)).save(
                d / "contents" / sous / f"{W}x{H}.jpg", quality=88, optimize=True)
        (d / "metadata.json").write_text(json.dumps({"KPlugin": {
            "Id": d.name, "Name": f"XadupiOS Pixel {nom.lower()} {coul.lower()} (jour / nuit)",
            "License": "CC-BY-SA-4.0", "Authors": [{"Name": "XadupiOS"}]}}, ensure_ascii=False, indent=2))
        print("ok", d.name)
