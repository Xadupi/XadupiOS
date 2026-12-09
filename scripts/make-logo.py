#!/usr/bin/env python3
"""Logo XadupiOS (tête de chat) en ambre, réutilisé partout : installateur,
icône de lanceur, fond d'écran, waybar, aperçus."""
import base64, io, os, re
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(ROOT, "profile/airootfs")
AMBER = (255, 176, 0)

def amber_logo(size):
    im = Image.open(os.path.join(ROOT, "assets/logo-blanc.webp")).convert("RGBA")
    im = im.crop(im.split()[3].getbbox()); w, h = im.size; s = max(w, h)
    sq = Image.new("RGBA", (s, s), (0, 0, 0, 0)); sq.paste(im, ((s - w) // 2, (s - h) // 2))
    sq = sq.resize((size, size), Image.LANCZOS)
    a = sq.split()[3]; lum = sq.convert("L")
    # blanc -> ambre, en gardant la transparence et les détails sombres
    alpha = Image.eval(Image.merge("RGB", (a, a, a)).convert("L"), lambda v: v)
    out = Image.new("RGBA", sq.size, AMBER + (0,))
    out.putalpha(Image.composite(lum, Image.new("L", sq.size, 0), a).point(lambda v: v))
    return out

def b64(img):
    buf = io.BytesIO(); img.save(buf, "PNG"); return base64.b64encode(buf.getvalue()).decode()

def mono(size):  # masque blanc pour <mask>
    l = amber_logo(size); m = Image.new("RGBA", l.size, (255, 255, 255, 0)); m.putalpha(l.split()[3]); return m

def main():
    big = amber_logo(512)
    os.makedirs(f"{A}/usr/share/xadupi", exist_ok=True)
    big.save(f"{A}/usr/share/xadupi/logo-ambre.png")
    amber_logo(64).save(f"{A}/usr/share/xadupi/logo-ambre-64.png")
    d = b64(amber_logo(256))
    logo = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
<defs><filter id="g" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter></defs>
<image href="data:image/png;base64,{d}" width="256" height="256" opacity=".55" filter="url(#g)"/>
<image href="data:image/png;base64,{d}" width="256" height="256"/>
</svg>
'''
    for p in ["usr/share/xadupi/logo.svg", "etc/calamares/branding/xadupi/logo.svg"]:
        open(f"{A}/{p}", "w").write(logo)
    # icône de l'installateur : flèche + barre, logo en coin
    small = b64(amber_logo(64))
    inst = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
<rect x="8" y="8" width="112" height="112" rx="18" fill="#0a0a0a" stroke="#ffb000" stroke-width="4"/>
<rect x="22" y="90" width="84" height="16" rx="3" fill="none" stroke="#ffb000" stroke-width="4"/>
<rect x="26" y="94" width="48" height="8" fill="#ffb000"/>
<path d="M50 22v42M34 50l16 16 16-16" fill="none" stroke="#ffb000" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
<image href="data:image/png;base64,{small}" x="72" y="18" width="40" height="40"/>
</svg>
'''
    open(f"{A}/usr/share/xadupi/installer.svg", "w").write(inst)
    # fond d'écran : logo en masque, bandes CRT, halo
    wp = f"{A}/usr/share/wallpapers/XadupiOS/contents/images/3840x2160.svg"
    s = open(wp).read()
    m = b64(mono(1000))
    s = re.sub(r'<mask id="emblem">.*?</mask>',
               f'<mask id="emblem"><rect width="3840" height="2160" fill="#000"/>'
               f'<image href="data:image/png;base64,{m}" x="1420" y="580" width="1000" height="1000"/></mask>',
               s, flags=re.S)
    open(wp, "w").write(s)
    # aperçus de l'installateur : remplacer le texte >X par le logo
    for name, (x, y, sz) in {"preview-kde": (8, 366, 28), "preview-hyprland": (8, 366, 28)}.items():
        p = f"{A}/etc/calamares/branding/xadupi/{name}.svg"; t = open(p).read()
        t = re.sub(r'<rect x="8" y="366"[^>]*/>\s*<text[^>]*>&gt;X</text>', "", t)
        t = re.sub(r'<text x="12" y="385"[^>]*>&gt;X_</text>', "", t)
        t = t.replace("</svg>", f'<image href="data:image/png;base64,{small}" x="{x}" y="{y}" width="{sz}" height="{sz}"/>\n</svg>')
        open(p, "w").write(t)
    print("logo ambre appliqué")

if __name__ == "__main__":
    main()
