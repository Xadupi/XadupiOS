#!/usr/bin/env python3
"""Illustrations de Paramètres XadupiOS (usr/share/xadupi/settings/art/) :
aperçus du flou faible / fort (fenêtre translucide floutée sur le fond Montagnes).
Usage : python3 scripts/make-settings-art.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

R = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share"
OUT = R / "xadupi/settings/art"; OUT.mkdir(parents=True, exist_ok=True)
W, H = 480, 270
bg = Image.open(next((R / "wallpapers/XadupiMontagnes/contents/images").iterdir())).convert("RGB").resize((W, H))
for name, opacity, blur in (("flou-faible", 0.70, 10), ("flou-fort", 0.45, 14)):
    im = bg.copy()
    box = (70, 40, 410, 235)
    region = im.crop(box).filter(ImageFilter.GaussianBlur(blur))
    tint = Image.new("RGB", region.size, (20, 22, 26))
    region = Image.blend(region, tint, opacity)
    mask = Image.new("L", region.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, region.size[0] - 1, region.size[1] - 1], radius=12, fill=255)
    im.paste(region, box[:2], mask)
    g = ImageDraw.Draw(im)
    g.rounded_rectangle(box, radius=12, outline=(255, 255, 255, 60), width=1)
    g.line([(box[0], box[1] + 30), (box[2], box[1] + 30)], fill=(255, 255, 255), width=1)
    for i in range(4):
        g.rounded_rectangle([box[0] + 20, box[1] + 50 + i * 34, box[0] + 20 + (220 - i * 30), box[1] + 64 + i * 34],
                            radius=6, fill=(235, 235, 240))
    im.save(OUT / f"{name}.png", optimize=True)
    print("ok", name)
