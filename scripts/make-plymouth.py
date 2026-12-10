#!/usr/bin/env python3
"""Génère deux thèmes Plymouth supplémentaires pour Paramètres > Écran de démarrage :

  xadupi-anim     : style KDE (Breeze) — logo qui apparaît en fondu + anneau qui tourne.
  xadupi-moderne  : style moderne — logo blanc sur noir + fine barre de progression arrondie.

Source : assets/logo-blanc.webp. Sortie : profile/airootfs/usr/share/plymouth/themes/<id>/
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
THEMES = ROOT / "profile/airootfs/usr/share/plymouth/themes"
AMBRE = (255, 176, 0)
SS = 4  # suréchantillonnage pour l'anticrénelage


def logo(size, color):
    src = Image.open(ROOT / "assets/logo-blanc.webp").convert("RGBA")
    src = src.crop(src.getbbox())
    src.thumbnail((size, size), Image.LANCZOS)
    out = Image.new("RGBA", src.size, color + (0,))
    out.putalpha(src.getchannel("A"))
    return out


def arc_ring(d, width, color):
    """Anneau d'attente façon Breeze : arc de 270° plus épais vers la tête."""
    big = d * SS
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    pad = width * SS
    # piste discrète
    dr.ellipse([pad, pad, big - pad, big - pad], outline=color + (40,), width=width * SS)
    # arc
    dr.arc([pad, pad, big - pad, big - pad], -90, 180, fill=color + (255,), width=width * SS)
    return im.resize((d, d), Image.LANCZOS)


def rounded(w, h, color, alpha=255):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=h * SS // 2, fill=color + (alpha,))
    return im.resize((w, h), Image.LANCZOS)


def write(theme, name, desc, script, images):
    d = THEMES / theme
    d.mkdir(parents=True, exist_ok=True)
    for f, im in images.items():
        im.save(d / f)
    (d / f"{theme}.plymouth").write_text(
        f"[Plymouth Theme]\nName={name}\nDescription={desc}\nModuleName=script\n\n"
        f"[script]\nImageDir=/usr/share/plymouth/themes/{theme}\n"
        f"ScriptFile=/usr/share/plymouth/themes/{theme}/{theme}.script\n")
    (d / f"{theme}.script").write_text(script)


def preview(bg, parts, size=(480, 270)):
    """Aperçu affiché dans Paramètres (preview.png)."""
    im = Image.new("RGBA", size, bg + (255,))
    for img, cx, cy in parts:
        im.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
    return im.convert("RGB")


PASSWORD = """
# Mot de passe (disque chiffré)
prompt = Sprite();
fun on_password(text, bullets) {
    s = text + " ";
    for (i = 0; i < bullets; i++) s = s + "•";
    prompt.SetImage(Image.Text(s, %s));
    prompt.SetX(W / 2 - prompt.GetImage().GetWidth() / 2);
    prompt.SetY(H * 0.80);
    prompt.SetOpacity(1);
}
Plymouth.SetDisplayPasswordFunction(on_password);
fun on_normal() { prompt.SetOpacity(0); }
Plymouth.SetDisplayNormalFunction(on_normal);
"""

ANIM = """# XadupiOS — Animation (style KDE)
Window.SetBackgroundTopColor(0.11, 0.11, 0.12);
Window.SetBackgroundBottomColor(0.06, 0.06, 0.07);
W = Window.GetWidth(); H = Window.GetHeight();

logo_img = Image("logo.png");
logo = Sprite(logo_img);
logo.SetX(W / 2 - logo_img.GetWidth() / 2);
logo.SetY(H / 2 - logo_img.GetHeight() / 2 - 40);
logo.SetOpacity(0);

ring_img = Image("ring.png");
ring = Sprite(ring_img);
ring_y = H / 2 + logo_img.GetHeight() / 2 + 30;
ring.SetOpacity(0);

ticks = 0;
fun refresh() {
    ticks++;
    a = ticks / 40;                     # fondu ~0,8 s
    if (a > 1) a = 1;
    logo.SetOpacity(a);
    ring.SetOpacity(a);
    r = ring_img.Rotate(ticks * 0.12);  # ~1 tour/s
    ring.SetImage(r);
    ring.SetX(W / 2 - r.GetWidth() / 2);
    ring.SetY(ring_y + ring_img.GetHeight() / 2 - r.GetHeight() / 2);
}
Plymouth.SetRefreshFunction(refresh);
""" + PASSWORD % "0.93, 0.89, 0.82"

MODERNE = """# XadupiOS — Moderne
Window.SetBackgroundTopColor(0, 0, 0);
Window.SetBackgroundBottomColor(0, 0, 0);
W = Window.GetWidth(); H = Window.GetHeight();

logo_img = Image("logo.png");
logo = Sprite(logo_img);
logo.SetX(W / 2 - logo_img.GetWidth() / 2);
logo.SetY(H / 2 - logo_img.GetHeight() / 2 - 50);

track_img = Image("track.png");
fill_img = Image("fill.png");
BW = track_img.GetWidth(); BH = track_img.GetHeight();
bx = W / 2 - BW / 2; by = H / 2 + logo_img.GetHeight() / 2 + 40;
track = Sprite(track_img); track.SetX(bx); track.SetY(by);
fill = Sprite(); fill.SetX(bx); fill.SetY(by); fill.SetZ(1);

progress = 0; ticks = 0; shown = -1;
fun refresh() {
    ticks++;
    p = progress;
    t = ticks / 1000;                   # avance lente si aucune progression signalée
    if (t > p) p = t;
    if (p > 1) p = 1;
    w = Math.Int(p * BW);
    if (w < BH) w = BH;                 # garder les bouts arrondis visibles
    if (w != shown) {
        fill.SetImage(fill_img.Scale(w, BH));
        shown = w;
    }
}
Plymouth.SetRefreshFunction(refresh);
fun on_progress(duration, p) { progress = p; }
Plymouth.SetBootProgressFunction(on_progress);
""" + PASSWORD % "1, 1, 1"


def main():
    # --- Animation (KDE) ---
    lg = logo(150, AMBRE)
    ring = arc_ring(44, 4, AMBRE)
    write("xadupi-anim", "XadupiOS Animation",
          "Logo en fondu et anneau qui tourne (style KDE)", ANIM,
          {"logo.png": lg, "ring.png": ring,
           "preview.png": preview((22, 22, 24), [(logo(70, AMBRE), 240, 115), (arc_ring(24, 3, AMBRE), 240, 190)])})

    # --- Moderne ---
    lg = logo(130, (255, 255, 255))
    track = rounded(220, 6, (255, 255, 255), 60)
    fill = rounded(220, 6, (255, 255, 255))
    pv_fill = rounded(60, 3, (255, 255, 255))
    write("xadupi-moderne", "XadupiOS Moderne",
          "Logo blanc et fine barre de progression", MODERNE,
          {"logo.png": lg, "track.png": track, "fill.png": fill,
           "preview.png": preview((0, 0, 0), [(logo(64, (255, 255, 255)), 240, 115),
                                              (rounded(110, 3, (255, 255, 255), 60), 240, 180),
                                              (pv_fill, 240 - 25, 180)])})
    # --- Aperçu du thème existant « xadupi » (logo + barre segmentée à moitié allumée) ---
    x = THEMES / "xadupi"
    if x.is_dir():
        pv = Image.new("RGBA", (480, 270), (6, 6, 6, 255))
        lg = Image.open(x / "logo.png").convert("RGBA"); lg.thumbnail((90, 90), Image.LANCZOS)
        pv.alpha_composite(lg, (240 - lg.width // 2, 70))
        for i in range(20):
            seg = Image.open(x / (f"seg{i:02d}.png" if i < 10 else "segoff.png")).convert("RGBA")
            seg = seg.resize((max(1, seg.width // 2), max(1, seg.height // 2)), Image.LANCZOS)
            pv.alpha_composite(seg, (240 - 10 * 9 + i * 9, 180))
        pv.convert("RGB").save(x / "preview.png")
    classic_previews()
    print("Thèmes Plymouth générés dans", THEMES)


def classic_previews():
    """Aperçus des thèmes fournis par le paquet plymouth (ils n'en ont pas), composés avec leurs
    propres images. Rangés dans Paramètres : usr/share/xadupi/settings/art/plymouth/<id>.png"""
    sys_dir = Path("/usr/share/plymouth/themes")
    out = ROOT / "profile/airootfs/usr/share/xadupi/settings/art/plymouth"
    out.mkdir(parents=True, exist_ok=True)
    W, H = 480, 270

    def img(t, f, scale=1.0):
        im = Image.open(sys_dir / t / f).convert("RGBA")
        if scale != 1.0:
            im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
        return im

    def grad(top, bottom):
        im = Image.new("RGBA", (W, H))
        dr = ImageDraw.Draw(im)
        for y in range(H):
            k = y / (H - 1)
            dr.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)) + (255,))
        return im

    def put(bg, im, cx, cy):
        bg.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

    def bar(bg, cx, cy, w, h, frac, back, fore):
        dr = ImageDraw.Draw(bg)
        dr.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=back)
        dr.rectangle([cx - w / 2, cy - h / 2, cx - w / 2 + w * frac, cy + h / 2], fill=fore)

    made = {}
    try:
        bg = grad((0, 0, 0), (0, 0, 0))
        put(bg, img("spinner", "animation-0001.png", 1.5), W / 2, H * 0.62)
        put(bg, img("spinner", "watermark.png", 0.45), W / 2, H * 0.92)
        made["spinner"] = bg
        bg = grad((0, 0, 0), (0, 0, 0))
        ImageDraw.Draw(bg).rounded_rectangle([W / 2 - 60, H * 0.30 - 22, W / 2 + 60, H * 0.30 + 22], 8, outline=(110, 110, 110, 255), width=2)
        ImageDraw.Draw(bg).text((W / 2, H * 0.30), "logo du PC", fill=(150, 150, 150, 255), anchor="mm")
        put(bg, img("spinner", "animation-0001.png", 1.5), W / 2, H * 0.70)
        made["bgrt"] = bg
        bg = grad((0x00, 0x73, 0xb3), (0x00, 0x45, 0x7e))
        put(bg, img("spinfinity", "header-image.png", 0.45), W / 2, H * 0.42)
        put(bg, img("spinfinity", "throbber-00.png", 0.7), W / 2, H * 0.78)
        made["spinfinity"] = bg
        bg = grad((0, 0, 0), (0, 0, 0))
        put(bg, img("solar", "star.png", 0.6), W / 2, H / 2)
        made["solar"] = bg
        bg = grad((10, 10, 30), (0, 0, 0))
        import random
        r = random.Random(4)
        star = img("fade-in", "star.png")
        for _ in range(14):
            st = star.resize((int(24 * r.uniform(0.4, 1.0)),) * 2, Image.LANCZOS)
            st.putalpha(st.getchannel("A").point(lambda a, f=r.uniform(0.3, 1): int(a * f)))
            put(bg, st, r.uniform(30, W - 30), r.uniform(30, H - 30))
        made["fade-in"] = bg
        bg = grad((0, 0, 0), (0, 0, 0))
        put(bg, img("glow", sorted((sys_dir / "glow").glob("progress-*.png"))[-1].name, 0.8), W / 2, H / 2)
        made["glow"] = bg
        bg = grad((0x23, 0x3c, 0x5c), (0x0b, 0x14, 0x22))
        dr = ImageDraw.Draw(bg)
        dr.rectangle([W / 2 - 75, H * 0.6 - 12, W / 2 + 75, H * 0.6 + 12], outline=(255, 255, 255, 255), width=2)
        dr.rectangle([W / 2 - 71, H * 0.6 - 8, W / 2 + 5, H * 0.6 + 8], fill=(255, 255, 255, 255))
        made["script"] = bg
        bg = grad((0, 0, 0), (0, 0, 0))
        for i, c in enumerate([(0, 120, 200), (0, 170, 80), (220, 180, 0)]):
            bar(bg, W / 2, H * 0.48 + i * 14, 300, 8, 0.55, (40, 40, 40, 255), c + (255,))
        made["tribar"] = bg
    except FileNotFoundError as e:
        print("thème système absent, aperçu ignoré :", e)
    for k, im in made.items():
        im.convert("RGB").save(out / f"{k}.png")


if __name__ == "__main__":
    main()
