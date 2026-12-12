#!/usr/bin/env python3
"""Génère deux thèmes Plymouth supplémentaires pour Paramètres > Écran de démarrage :

  xadupi-anim     : style KDE (Breeze) — logo qui apparaît en fondu + anneau qui tourne.
  xadupi-moderne  : style moderne — logo blanc sur noir + fine barre de progression arrondie.

Source : assets/logo-blanc.webp. Sortie : profile/airootfs/usr/share/plymouth/themes/<id>/
"""
import math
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


PIXEL = """# XadupiOS — Pixel (style Material)
Window.SetBackgroundTopColor(0.07, 0.075, 0.094);
Window.SetBackgroundBottomColor(0.07, 0.075, 0.094);
W = Window.GetWidth(); H = Window.GetHeight();

logo_img = Image("logo.png");
logo = Sprite(logo_img);
logo.SetX(W / 2 - logo_img.GetWidth() / 2);
logo.SetY(H / 2 - logo_img.GetHeight() / 2 - 40);

# indicateur de chargement Material : une forme qui change en tournant (NF images pré-calculées)
NF = 60;
for (i = 0; i < NF; i++) frame[i] = Image("morph" + i + ".png");
ind = Sprite(); ind.SetZ(1);
FW = frame[0].GetWidth();
ind.SetX(W / 2 - FW / 2);
ind.SetY(H / 2 + logo_img.GetHeight() / 2 + 24);

ticks = 0;
fun refresh() {
    ticks++;
    ind.SetImage(frame[Math.Int(ticks / 2) % NF]);
}
Plymouth.SetRefreshFunction(refresh);
""" + PASSWORD % "0.75, 0.78, 1"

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
    # --- Pixel (style Material) : chat dans une pastille tonale, quatre points qui ondulent ---
    TON, PAST, BG = (192, 200, 255), (52, 58, 92), (18, 19, 24)
    def pastille(d):
        im = Image.new("RGBA", (d * SS, d * SS), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse([0, 0, d * SS - 1, d * SS - 1], fill=PAST + (255,))
        im = im.resize((d, d), Image.LANCZOS)
        lg = logo(int(d * 0.62), TON)
        im.alpha_composite(lg, ((d - lg.width) // 2, (d - lg.height) // 2))
        return im
    import math
    def morph_frames(d, c, n=60):
        """Indicateur de chargement : forme qui passe de l'une à l'autre en tournant (style Material)."""
        formes = [lambda a: 1.0,
                  lambda a: 0.86 + 0.14 * math.cos(8 * a),                       # fleur
                  lambda a: 0.80 + 0.20 * math.cos(4 * a),                       # trèfle à 4 lobes
                  lambda a: 1 / (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** 0.25 * 0.86,   # carré arrondi
                  lambda a: 0.84 + 0.16 * math.cos(5 * a)]                       # pentagone doux
        out = []
        for f in range(n):
            t = f / n * len(formes); k = int(t); u = t - k
            u = u * u * (3 - 2 * u)                                               # transition douce
            fa, fb = formes[k % len(formes)], formes[(k + 1) % len(formes)]
            rot = 2 * math.pi * f / n * 1.5
            S = d * SS; R = S / 2 * 0.95
            pts = [(S / 2 + R * ((1 - u) * fa(a) + u * fb(a)) * math.cos(a + rot),
                    S / 2 + R * ((1 - u) * fa(a) + u * fb(a)) * math.sin(a + rot))
                   for a in (2 * math.pi * i / 180 for i in range(180))]
            im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            ImageDraw.Draw(im).polygon(pts, fill=c + (255,))
            out.append(im.resize((d, d), Image.LANCZOS))
        return out
    def dot(d, c):
        im = Image.new("RGBA", (d * SS, d * SS), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse([0, 0, d * SS - 1, d * SS - 1], fill=c + (255,))
        return im.resize((d, d), Image.LANCZOS)
    frames = morph_frames(44, TON)
    pv = [(pastille(96), 240, 115), (morph_frames(26, TON)[12], 240, 192)]
    write("xadupi-pixel", "XadupiOS Pixel",
          "Style Material : chat dans une pastille tonale, points qui ondulent", PIXEL,
          {"logo.png": pastille(170), "preview.png": preview(BG, pv),
           **{f"morph{i}.png": im for i, im in enumerate(frames)}})
    (THEMES / "xadupi-pixel" / "dot.png").unlink(missing_ok=True)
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


# ===================== Boutique (plymouth-store/) =====================
# Thèmes NON installés par défaut : archives tar.gz servies par raw.githubusercontent.com,
# listées dans plymouth-store.json, installées par « xadupi-plymouth install <id> <url> ».
STORE = ROOT / "plymouth-store"
RAW = "https://raw.githubusercontent.com/Xadupi/XadupiOS/main/plymouth-store"

PULSE = """# XadupiOS — Pulsation
Window.SetBackgroundTopColor(0.03, 0.03, 0.05);
Window.SetBackgroundBottomColor(0.0, 0.0, 0.0);
W = Window.GetWidth(); H = Window.GetHeight();
logo_img = Image("logo.png"); glow_img = Image("glow.png");
glow = Sprite(glow_img); logo = Sprite(logo_img); logo.SetZ(1);
glow.SetX(W / 2 - glow_img.GetWidth() / 2); glow.SetY(H / 2 - glow_img.GetHeight() / 2);
logo.SetX(W / 2 - logo_img.GetWidth() / 2); logo.SetY(H / 2 - logo_img.GetHeight() / 2);
ticks = 0;
fun refresh() {
    ticks++;
    a = (Math.Sin(ticks / 25) + 1) / 2;         # respiration ~3 s
    glow.SetOpacity(0.25 + 0.75 * a);
    logo.SetOpacity(0.75 + 0.25 * a);
}
Plymouth.SetRefreshFunction(refresh);
""" + PASSWORD % "1.0, 0.69, 0.0"

POINTS = """# XadupiOS — Points
Window.SetBackgroundTopColor(0.07, 0.08, 0.10);
Window.SetBackgroundBottomColor(0.07, 0.08, 0.10);
W = Window.GetWidth(); H = Window.GetHeight();
logo_img = Image("logo.png");
logo = Sprite(logo_img);
logo.SetX(W / 2 - logo_img.GetWidth() / 2); logo.SetY(H / 2 - logo_img.GetHeight() / 2 - 40);
dot_img = Image("dot.png"); D = dot_img.GetWidth();
y0 = H / 2 + logo_img.GetHeight() / 2 + 20;
for (i = 0; i < 3; i++) { dot[i] = Sprite(dot_img); dot[i].SetX(W / 2 + (i - 1) * D * 2 - D / 2); dot[i].SetY(y0); }
ticks = 0;
fun refresh() {
    ticks++;
    for (i = 0; i < 3; i++) {
        s = Math.Sin(ticks / 8 - i * 0.9);
        if (s < 0) s = 0;
        dot[i].SetY(y0 - s * D);
        dot[i].SetOpacity(0.4 + 0.6 * s);
    }
}
Plymouth.SetRefreshFunction(refresh);
""" + PASSWORD % "0.36, 0.85, 1.0"

CRT = """# XadupiOS — Terminal CRT
Window.SetBackgroundTopColor(0.02, 0.016, 0.0);
Window.SetBackgroundBottomColor(0.02, 0.016, 0.0);
W = Window.GetWidth(); H = Window.GetHeight();
lines = Sprite(Image("scanlines.png").Scale(W, H)); lines.SetZ(10);
logo_img = Image("logo.png");
logo = Sprite(logo_img);
logo.SetX(W / 2 - logo_img.GetWidth() / 2); logo.SetY(H / 2 - logo_img.GetHeight() / 2 - 40);
txt = Sprite(); txt.SetY(H / 2 + logo_img.GetHeight() / 2 + 10);
cur_img = Image("cursor.png"); cur = Sprite(cur_img);
ticks = 0; shown = -1;
msg = "> DEMARRAGE DE XADUPIOS";
fun refresh() {
    ticks++;
    n = Math.Int(ticks / 4); if (n > 22) n = 22;
    if (n != shown) {
        s = ""; i = 0;
        # Plymouth n'a pas de sous-chaîne : on reconstruit lettre par lettre
        while (i < n) { s = s + msg.CharAt(i); i++; }
        if (s == "") s = " ";
        txt.SetImage(Image.Text(s, 1.0, 0.69, 0.0, 1, "Monospace 16"));
        txt.SetX(W / 2 - 130);
        shown = n;
    }
    cur.SetX(W / 2 - 130 + txt.GetImage().GetWidth() + 4); cur.SetY(txt.GetY() + 2);
    if (Math.Int(ticks / 25) % 2 == 0) cur.SetOpacity(1); else cur.SetOpacity(0);
    logo.SetOpacity(0.92 + 0.08 * Math.Sin(ticks * 1.7));   # léger scintillement
}
Plymouth.SetRefreshFunction(refresh);
""" + PASSWORD % "1.0, 0.69, 0.0"


def dot_img(d, color):
    im = Image.new("RGBA", (d * SS, d * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([0, 0, d * SS - 1, d * SS - 1], fill=color + (255,))
    return im.resize((d, d), Image.LANCZOS)


def ring_img(d, w, color, alpha=255):
    im = Image.new("RGBA", (d * SS, d * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([w * SS, w * SS, d * SS - w * SS, d * SS - w * SS], outline=color + (alpha,), width=w * SS)
    return im.resize((d, d), Image.LANCZOS)


def gradient_img(w, h, stops):
    """Dégradé diagonal entre plusieurs couleurs."""
    im = Image.new("RGB", (w, h))
    px = im.load()
    n = len(stops) - 1
    for y in range(h):
        for x in range(w):
            k = (x / w + y / h) / 2 * n
            i = min(int(k), n - 1); f = k - i
            a, b = stops[i], stops[i + 1]
            px[x, y] = tuple(int(a[j] + (b[j] - a[j]) * f) for j in range(3))
    return im.convert("RGBA")


def preview_on(bg, parts):
    im = bg.copy()
    for img, cx, cy in parts:
        im.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
    return im.convert("RGB")


GEN_RING = """# Anneau
Window.SetBackgroundTopColor(0, 0, 0);
Window.SetBackgroundBottomColor(0, 0, 0);
W = Window.GetWidth(); H = Window.GetHeight();
ring_img = Image("ring.png"); ring = Sprite(ring_img);
ticks = 0;
fun refresh() {
    ticks++;
    r = ring_img.Rotate(ticks * 0.12);
    ring.SetImage(r);
    ring.SetX(W / 2 - r.GetWidth() / 2); ring.SetY(H / 2 - r.GetHeight() / 2);
}
Plymouth.SetRefreshFunction(refresh);
""" + PASSWORD % "1, 1, 1"

GEN_BAR = """# Barre minimale
Window.SetBackgroundTopColor(0.047, 0.047, 0.047);
Window.SetBackgroundBottomColor(0.047, 0.047, 0.047);
W = Window.GetWidth(); H = Window.GetHeight();
track_img = Image("track.png"); fill_img = Image("fill.png");
BW = track_img.GetWidth(); BH = track_img.GetHeight();
track = Sprite(track_img); track.SetX(W / 2 - BW / 2); track.SetY(H / 2);
fill = Sprite(); fill.SetX(W / 2 - BW / 2); fill.SetY(H / 2); fill.SetZ(1);
progress = 0; ticks = 0; shown = -1;
fun refresh() {
    ticks++;
    p = progress; t = ticks / 1000; if (t > p) p = t; if (p > 1) p = 1;
    w = Math.Int(p * BW); if (w < BH) w = BH;
    if (w != shown) { fill.SetImage(fill_img.Scale(w, BH)); shown = w; }
}
Plymouth.SetRefreshFunction(refresh);
fun on_progress(duration, p) { progress = p; }
Plymouth.SetBootProgressFunction(on_progress);
""" + PASSWORD % "0.8, 0.8, 0.8"

GEN_AURORE = """# Aurore
W = Window.GetWidth(); H = Window.GetHeight();
bg = Sprite(Image("bg.png").Scale(W, H)); bg.SetZ(-10);
dot_img = Image("dot.png"); D = dot_img.GetWidth();
for (i = 0; i < 3; i++) { dot[i] = Sprite(dot_img); dot[i].SetX(W / 2 + (i - 1) * D * 2.5 - D / 2); dot[i].SetY(H / 2); }
ticks = 0;
fun refresh() {
    ticks++;
    k = Math.Int(ticks / 20) % 3;
    for (i = 0; i < 3; i++) { if (i == k) dot[i].SetOpacity(1); else dot[i].SetOpacity(0.3); }
}
Plymouth.SetRefreshFunction(refresh);
""" + PASSWORD % "1, 1, 1"

GEN_CIRCLES = """# Cercles
Window.SetBackgroundTopColor(0.03, 0.04, 0.08);
Window.SetBackgroundBottomColor(0.0, 0.0, 0.02);
W = Window.GetWidth(); H = Window.GetHeight();
c_img = Image("circle.png"); N = 3;
for (i = 0; i < N; i++) c[i] = Sprite();
ticks = 0;
fun refresh() {
    ticks++;
    for (i = 0; i < N; i++) {
        f = ((ticks + i * 40) % 120) / 120;      # 0 → 1 en ~2,4 s, décalés
        s = Math.Int(20 + f * c_img.GetWidth());
        c[i].SetImage(c_img.Scale(s, s));
        c[i].SetX(W / 2 - s / 2); c[i].SetY(H / 2 - s / 2);
        c[i].SetOpacity(1 - f);
    }
}
Plymouth.SetRefreshFunction(refresh);
""" + PASSWORD % "0.47, 0.75, 1.0"


ANDROIDE = r"""# XadupiOS Androïde
Window.SetBackgroundTopColor(0.03, 0.06, 0.08);
Window.SetBackgroundBottomColor(0.01, 0.02, 0.03);
W = Window.GetWidth(); H = Window.GetHeight();
ring_img = Image("ring.png"); ring = Sprite(ring_img);
hex = Sprite(Image("hex.png"));
hex.SetX(W / 2 - hex.GetImage().GetWidth() / 2); hex.SetY(H * 0.42 - hex.GetImage().GetHeight() / 2);
track = Sprite(Image("track.png")); fill_img = Image("fill.png"); fill = Sprite();
track.SetX(W / 2 - 120); track.SetY(H * 0.42 + 150); track.SetOpacity(1);
fill.SetX(W / 2 - 120); fill.SetY(H * 0.42 + 150);
label = Sprite(Image.Text("I N I T I A L I S A T I O N", 0.25, 0.71, 0.91));
label.SetX(W / 2 - label.GetImage().GetWidth() / 2); label.SetY(H * 0.42 + 115);
ticks = 0; progress = 0;
fun refresh() {
    ticks++;
    r = ring_img.Rotate(ticks * 0.035);
    ring.SetImage(r);
    ring.SetX(W / 2 - r.GetWidth() / 2); ring.SetY(H * 0.42 - r.GetHeight() / 2);
    hex.SetOpacity(0.55 + 0.45 * Math.Sin(ticks * 0.06));
    label.SetOpacity(0.6 + 0.4 * Math.Sin(ticks * 0.03));
    w = Math.Int(240 * progress); if (w < 2) w = 2;
    fill.SetImage(fill_img.Scale(w, 2));
}
Plymouth.SetRefreshFunction(refresh);
fun on_progress(duration, p) { progress = p; }
Plymouth.SetBootProgressFunction(on_progress);
prompt = Sprite();
fun on_password(text, bullets) {
    s = text + " ";
    for (i = 0; i < bullets; i++) s = s + "•";
    prompt.SetImage(Image.Text(s, 0.85, 0.93, 0.97));
    prompt.SetX(W / 2 - prompt.GetImage().GetWidth() / 2); prompt.SetY(H * 0.78); prompt.SetOpacity(1);
}
Plymouth.SetDisplayPasswordFunction(on_password);
fun on_normal() { prompt.SetOpacity(0); }
Plymouth.SetDisplayNormalFunction(on_normal);
"""


def store():
    import json, tarfile, io
    STORE.mkdir(exist_ok=True)
    CYAN = (92, 217, 255)
    entries = []

    def build(theme, name, desc, script, images):
        d = STORE / theme
        d.mkdir(exist_ok=True)
        for f, im in images.items():
            im.save(d / f)
        (d / f"{theme}.plymouth").write_text(
            f"[Plymouth Theme]\nName={name}\nDescription={desc}\nModuleName=script\n\n"
            f"[script]\nImageDir=/usr/share/plymouth/themes/{theme}\n"
            f"ScriptFile=/usr/share/plymouth/themes/{theme}/{theme}.script\n")
        (d / f"{theme}.script").write_text(script)
        # archive reproductible (dates fixes) : un dossier racine, retiré par --strip-components=1
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz", format=tarfile.GNU_FORMAT) as tf:
            for f in sorted(d.iterdir()):
                ti = tf.gettarinfo(f, f"{theme}/{f.name}")
                ti.mtime = 0; ti.uid = ti.gid = 0; ti.uname = ti.gname = "root"
                with open(f, "rb") as fh:
                    tf.addfile(ti, fh)
        (STORE / f"{theme}.tar.gz").write_bytes(buf.getvalue())
        entries.append({"id": theme, "name": name, "description": desc,
                        "preview": f"{RAW}/{theme}/preview.png", "url": f"{RAW}/{theme}.tar.gz"})

    # Pulsation : logo ambre + halo qui respire
    lg = logo(150, AMBRE)
    g = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([70, 70, 230, 230], fill=AMBRE + (110,))
    from PIL import ImageFilter
    g = g.filter(ImageFilter.GaussianBlur(28))
    pv = preview((5, 5, 8), [(g.resize((160, 160)), 240, 135), (logo(80, AMBRE), 240, 135)])
    build("xadupi-pulsation", "XadupiOS Pulsation", "Logo ambre et halo qui respire", PULSE,
          {"logo.png": lg, "glow.png": g, "preview.png": pv})

    # Points : logo cyan + trois points qui sautent
    dot = Image.new("RGBA", (14 * SS, 14 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(dot).ellipse([0, 0, 14 * SS - 1, 14 * SS - 1], fill=CYAN + (255,))
    dot = dot.resize((14, 14), Image.LANCZOS)
    small = dot.resize((9, 9), Image.LANCZOS)
    pv = preview((18, 20, 26), [(logo(70, CYAN), 240, 110), (small, 222, 180), (small, 240, 174), (small, 258, 180)])
    build("xadupi-points", "XadupiOS Points", "Logo cyan et trois points qui rebondissent", POINTS,
          {"logo.png": logo(140, CYAN), "dot.png": dot, "preview.png": pv})

    # Terminal CRT : texte tapé, curseur clignotant, lignes de balayage
    sl = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    for x in range(4):
        sl.putpixel((x, 0), (0, 0, 0, 110)); sl.putpixel((x, 1), (0, 0, 0, 60))
    cursor = Image.new("RGBA", (10, 18), AMBRE + (255,))
    pv = preview((5, 4, 0), [(logo(80, AMBRE), 240, 105)])
    dr = ImageDraw.Draw(pv)
    dr.text((175, 165), "> DEMARRAGE DE XADUPIOS", fill=AMBRE)
    dr.rectangle([322, 165, 328, 175], fill=AMBRE)
    for y in range(0, 270, 3):
        dr.line([(0, y), (480, y)], fill=(0, 0, 0))
    build("xadupi-crt", "XadupiOS Terminal CRT", "Texte tapé à la machine, curseur et lignes de balayage", CRT,
          {"logo.png": logo(140, AMBRE), "scanlines.png": sl, "cursor.png": cursor, "preview.png": pv})

    # ---- Thèmes généraux (sans logo) ----
    build("anneau", "Anneau", "Simple anneau blanc qui tourne sur fond noir", GEN_RING,
          {"ring.png": arc_ring(48, 4, (255, 255, 255)),
           "preview.png": preview((0, 0, 0), [(arc_ring(36, 3, (255, 255, 255)), 240, 135)])})
    build("barre-minimale", "Barre minimale", "Fine barre grise, rien d'autre", GEN_BAR,
          {"track.png": rounded(260, 4, (255, 255, 255), 50), "fill.png": rounded(260, 4, (200, 200, 200)),
           "preview.png": preview((12, 12, 12), [(rounded(160, 3, (255, 255, 255), 50), 240, 135), (rounded(70, 3, (200, 200, 200)), 240 - 45, 135)])})
    aur = gradient_img(480, 270, [(40, 20, 90), (10, 90, 120), (20, 140, 100)])
    pdots = [(dot_img(8, (255, 255, 255)), 222 + 18 * i, 135) for i in range(3)]
    build("aurore", "Aurore", "Dégradé violet → vert et trois points qui s'allument tour à tour", GEN_AURORE,
          {"bg.png": aur, "dot.png": dot_img(12, (255, 255, 255)),
           "preview.png": preview_on(aur, pdots)})
    build("cercles", "Cercles", "Cercles colorés qui grandissent et s'effacent, sur fond nuit", GEN_CIRCLES,
          {"circle.png": ring_img(200, 3, (120, 190, 255)),
           "preview.png": preview((8, 10, 20), [(ring_img(60, 2, (120, 190, 255)), 240, 135), (ring_img(110, 2, (120, 190, 255), 110), 240, 135), (ring_img(160, 2, (120, 190, 255), 50), 240, 135)])})

    # Androïde : hexagone qui pulse, anneau segmenté qui tourne, barre fine et « INITIALISATION » (création originale)
    GLACE = (63, 182, 232)
    def hexa_img(r, w, color, fill_a=0):
        S2 = 4; n = (2 * r + 2 * w) * S2
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        c = n / 2
        pts = [(c + r * S2 * math.cos(math.radians(60 * i + 30)), c + r * S2 * math.sin(math.radians(60 * i + 30))) for i in range(6)]
        if fill_a: dr.polygon(pts, fill=color + (fill_a,))
        dr.line(pts + [pts[0]], fill=color + (255,), width=w * S2, joint="curve")
        return im.resize((n // S2, n // S2), Image.LANCZOS)
    def seg_ring(r, w, color, n_seg=24, gap=5):
        S2 = 4; n = (2 * r + 2 * w) * S2
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        box = [w * S2, w * S2, n - w * S2, n - w * S2]
        step = 360 / n_seg
        for i in range(n_seg):
            a = int(255 * (0.25 + 0.75 * i / (n_seg - 1)))   # segments de plus en plus lumineux
            dr.arc(box, i * step, (i + 1) * step - gap, fill=color + (a,), width=w * S2)
        return im.resize((n // S2, n // S2), Image.LANCZOS)
    hx, rg = hexa_img(34, 3, GLACE, 40), seg_ring(78, 4, GLACE)
    pv = preview((7, 12, 17), [(seg_ring(52, 3, GLACE), 240, 120), (hexa_img(22, 2, GLACE, 40), 240, 120)])
    dr = ImageDraw.Draw(pv); dr.text((202, 196), "INITIALISATION", fill=GLACE)
    dr.rectangle([180, 214, 300, 215], fill=(30, 60, 76)); dr.rectangle([180, 214, 250, 215], fill=GLACE)
    build("xadupi-androide", "XadupiOS Androïde", "Hexagone qui pulse, anneau segmenté et initialisation (thème Androïde)", ANDROIDE,
          {"hex.png": hx, "ring.png": rg, "track.png": rounded(240, 2, GLACE, 60), "fill.png": rounded(240, 2, GLACE), "preview.png": pv})

    (ROOT / "plymouth-store.json").write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n")
    print("Boutique :", ", ".join(e["id"] for e in entries))


if __name__ == "__main__":
    store()
