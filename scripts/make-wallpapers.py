#!/usr/bin/env python3
"""Fonds d'écran « laboratoire » XadupiOS (style salle de test / signalétique de labo).
Création originale : logo chat XadupiOS, aucune marque tierce.
Usage : python3 scripts/make-wallpapers.py
Écrit usr/share/wallpapers/XadupiOS-<Nom>/ (paquets de fonds KDE, SVG 3840x2160)."""
import importlib.util, json, random, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "profile/airootfs/usr/share/wallpapers"
spec = importlib.util.spec_from_file_location("icons", ROOT / "make-icons.py")
icons = importlib.util.module_from_spec(spec); spec.loader.exec_module(icons)
CAT = icons.trace_logo()          # chemin du chat dans une boîte 64x64 (2..62)

W, H = 3840, 2160
BG, PANEL, LINE = "#0b0a08", "#15120e", "#2a2318"
AMB, AMB2, DIM, TXT = "#ffb000", "#e8901a", "#6e5028", "#ece2d0"
FONT = 'font-family="JetBrains Mono, monospace"'


def cat(x, y, size, fill=AMB, extra=""):
    s = size / 64
    return f'<path d="{CAT}" fill="{fill}" fill-rule="evenodd" transform="translate({x},{y}) scale({s})" {extra}/>'


def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            f'<pattern id="scan" width="8" height="12" patternUnits="userSpaceOnUse"><rect y="8" width="8" height="4" fill="#000" fill-opacity=".28"/></pattern>'
            f'{defs}</defs><rect width="{W}" height="{H}" fill="{BG}"/>{body}'
            f'<rect width="{W}" height="{H}" fill="url(#scan)"/></svg>\n')


# ------------------------------------------------------------ 1. salle de test
def chamber():
    rnd = random.Random(7)
    T, G = 216, 8
    b = []
    for r in range(H // T + 1):
        for c in range(W // T + 1):
            l = rnd.randint(17, 27)
            b.append(f'<rect x="{c*T+G/2}" y="{r*T+G/2}" width="{T-G}" height="{T-G}" fill="rgb({l+2},{l},{l-4})"/>')
    # dalles éclairées en diagonale
    for i, (c, r) in enumerate([(3, 7), (4, 6), (5, 5), (6, 4), (7, 3), (8, 2)]):
        op = 0.10 + i * 0.05
        b.append(f'<rect x="{c*T+G/2}" y="{r*T+G/2}" width="{T-G}" height="{T-G}" fill="{AMB}" fill-opacity="{op:.2f}"/>')
    # bande lumineuse verticale
    b.append(f'<rect x="{11*T-6}" y="0" width="12" height="{H}" fill="{AMB}" filter="url(#glow)" opacity=".85"/>')
    # panneau de signalétique
    px, py, pw, ph = 2420, 300, 1100, 1560
    b.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#e9e4da"/>')
    b.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="none" stroke="{AMB2}" stroke-width="6"/>')
    b.append(f'<text x="{px+70}" y="{py+430}" {FONT} font-size="420" font-weight="bold" fill="#17140f">07</text>')
    b.append(f'<text x="{px+pw-70}" y="{py+230}" {FONT} font-size="54" fill="#17140f" text-anchor="end">/ 19</text>')
    b.append(f'<rect x="{px+70}" y="{py+500}" width="{pw-140}" height="6" fill="#17140f"/>')
    for i in range(19):   # progression 7/19
        f = "#17140f" if i < 7 else "none"
        b.append(f'<rect x="{px+70+i*50}" y="{py+550}" width="36" height="36" fill="{f}" stroke="#17140f" stroke-width="4"/>')
    # pictogrammes (cases noires, motif clair)
    ic = [
        '<path d="M30,50 L70,30 L110,50 L110,100 L70,120 L30,100Z M30,50 L70,70 L110,50 M70,70 V120" fill="none" stroke="#e9e4da" stroke-width="8" stroke-linejoin="round"/>',
        '<path d="M70,22 V96 M40,70 L70,100 L100,70" fill="none" stroke="#e9e4da" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><rect x="30" y="112" width="80" height="8" fill="#e9e4da"/>',
        cat(22, 22, 96, "#e9e4da"),
        '<path d="M22,80 Q40,62 58,80 T94,80 T130,80 V122 H22Z" fill="#e9e4da"/>',
        '<circle cx="70" cy="70" r="40" fill="none" stroke="#e9e4da" stroke-width="10"/><path d="M70,40 V72 L92,86" fill="none" stroke="#e9e4da" stroke-width="10" stroke-linecap="round"/>',
    ]
    for i, g in enumerate(ic):
        x = px + 70 + (i % 3) * 330; y = py + 680 + (i // 3) * 330
        on = i in (0, 2, 4)
        b.append(f'<rect x="{x}" y="{y}" width="290" height="290" fill="{"#17140f" if on else "#cfc9bd"}"/>'
                 f'<g transform="translate({x+5},{y+5}) scale(2)" opacity="{1 if on else .35}">{g}</g>')
    b.append(f'<text x="{px+70}" y="{py+ph-70}" {FONT} font-size="44" fill="#17140f" letter-spacing="6">XADUPI LABS · TEST CHAMBER</text>')
    b.append(f'<text x="420" y="{H-160}" {FONT} font-size="64" fill="{AMB}" fill-opacity=".6" letter-spacing="14">XadupiOS</text>')
    return svg("".join(b))


# ------------------------------------------------------------ 2. plan technique
def blueprint():
    b = []
    for x in range(0, W, 40):
        b.append(f'<path d="M{x},0V{H}" stroke="{AMB}" stroke-opacity="{.10 if x % 200 == 0 else .035}" stroke-width="2"/>')
    for y in range(0, H, 40):
        b.append(f'<path d="M0,{y}H{W}" stroke="{AMB}" stroke-opacity="{.10 if y % 200 == 0 else .035}" stroke-width="2"/>')
    cx, cy, S = 1920, 1060, 1100
    x0, y0 = cx - S / 2, cy - S / 2
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{S*0.62}" fill="none" stroke="{AMB}" stroke-opacity=".25" stroke-width="3" stroke-dasharray="20 14"/>')
    b.append(f'<path d="M{cx-S*.75},{cy}H{cx+S*.75} M{cx},{cy-S*.75}V{cy+S*.75}" stroke="{AMB}" stroke-opacity=".3" stroke-width="2" stroke-dasharray="40 12 6 12"/>')
    b.append(cat(x0, y0, S, "none", f'stroke="{AMB}" stroke-width="{2.2*64/S:.3f}" filter="url(#glow)"'))
    # cotes
    def dim(x1, y1, x2, y2, label, dx=0, dy=-24):
        return (f'<path d="M{x1},{y1}L{x2},{y2}" stroke="{TXT}" stroke-opacity=".7" stroke-width="3" marker-start="url(#ar)" marker-end="url(#ar)"/>'
                f'<text x="{(x1+x2)/2+dx}" y="{(y1+y2)/2+dy}" {FONT} font-size="40" fill="{TXT}" fill-opacity=".8" text-anchor="middle">{label}</text>')
    b.append(dim(x0, y0 - 120, x0 + S, y0 - 120, "1000.00"))
    b.append(dim(x0 - 230, y0, x0 - 230, y0 + S, "1000.00", dx=-150, dy=12))
    for tx, ty, t, ax, ay in [(cx + 560, cy - 420, "A · EAR ASSEMBLY", 2180, 700),
                              (cx + 620, cy + 60, "B · WHISKER ARRAY ×6", 2300, 1190),
                              (cx - 1200, cy + 260, "C · GRILLE UNIT", 1880, 1290),
                              (cx - 1250, cy - 300, "D · OPTICAL SENSORS", 1790, 1050)]:
        lx = tx if tx > cx else tx + 560
        b.append(f'<path d="M{lx},{ty+14}L{ax},{ay}" stroke="{AMB}" stroke-opacity=".6" stroke-width="3"/><circle cx="{ax}" cy="{ay}" r="9" fill="{AMB}"/>')
        b.append(f'<text x="{tx}" y="{ty}" {FONT} font-size="40" fill="{AMB}">{t}</text>')
    # ---- détails supplémentaires
    R0 = S * 0.62
    # cadre de dessin + repères de zones
    b.append(f'<rect x="60" y="60" width="{W-120}" height="{H-120}" fill="none" stroke="{AMB}" stroke-opacity=".5" stroke-width="4"/>'
             f'<rect x="100" y="100" width="{W-200}" height="{H-200}" fill="none" stroke="{AMB}" stroke-opacity=".3" stroke-width="2"/>')
    for i, L in enumerate("ABCDEF"):
        x = 100 + (W - 200) * (i + .5) / 6
        for y in (85, H - 75):
            b.append(f'<text x="{x}" y="{y}" {FONT} font-size="26" fill="{AMB}" fill-opacity=".55" text-anchor="middle">{L}</text>')
        if i:
            xx = 100 + (W - 200) * i / 6
            b.append(f'<path d="M{xx},60V100 M{xx},{H-100}V{H-60}" stroke="{AMB}" stroke-opacity=".5" stroke-width="2"/>')
    for i in range(4):
        y = 100 + (H - 200) * (i + .5) / 4
        for x in (80, W - 80):
            b.append(f'<text x="{x}" y="{y+9}" {FONT} font-size="26" fill="{AMB}" fill-opacity=".55" text-anchor="middle">{i+1}</text>')
    # graduation d'angles sur l'anneau
    import math
    for a in range(0, 360, 5):
        r1 = R0 + (34 if a % 30 == 0 else 16)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        b.append(f'<path d="M{cx+R0*ca:.1f},{cy+R0*sa:.1f}L{cx+r1*ca:.1f},{cy+r1*sa:.1f}" stroke="{AMB}" stroke-opacity="{.6 if a % 30 == 0 else .3}" stroke-width="2"/>')
        if a % 30 == 0:
            b.append(f'<text x="{cx+(R0+70)*ca:.1f}" y="{cy+(R0+70)*sa+10:.1f}" {FONT} font-size="26" fill="{AMB}" fill-opacity=".6" text-anchor="middle">{(a + 90) % 360}°</text>')
    # cote de rayon
    ra = math.radians(-35)
    ex, ey = cx + R0 * math.cos(ra), cy + R0 * math.sin(ra)
    b.append(f'<path d="M{cx},{cy}L{ex:.1f},{ey:.1f}" stroke="{TXT}" stroke-opacity=".6" stroke-width="2.5" marker-end="url(#ar)"/>'
             f'<text x="{cx+330}" y="{cy-250}" {FONT} font-size="34" fill="{TXT}" fill-opacity=".75" transform="rotate(-35 {cx+330} {cy-250})">R 682.00</text>')
    # diamètre de l'œil droit
    b.append(f'<path d="M1975,960H2125" stroke="{TXT}" stroke-opacity=".7" stroke-width="2.5" marker-start="url(#ar)" marker-end="url(#ar)"/>'
             f'<path d="M1975,940V985 M2125,940V985" stroke="{TXT}" stroke-opacity=".5" stroke-width="2"/>'
             f'<text x="2050" y="935" {FONT} font-size="30" fill="{TXT}" fill-opacity=".8" text-anchor="middle">Ø 150</text>')
    # annotations supplémentaires
    for tx2, ty2, t2, ax2, ay2 in [(cx + 700, cy - 640, "E · CRANIAL VENT", 1930, 640),
                                   (cx + 330, cy + 880, "F · CONTAINMENT RING", cx + R0 * .62, cy + R0 * .78)]:
        b.append(f'<path d="M{tx2},{ty2+14}L{ax2:.0f},{ay2:.0f}" stroke="{AMB}" stroke-opacity=".6" stroke-width="3"/><circle cx="{ax2:.0f}" cy="{ay2:.0f}" r="9" fill="{AMB}"/>'
                 f'<text x="{tx2}" y="{ty2}" {FONT} font-size="40" fill="{AMB}">{t2}</text>')
    # vue de détail : oreille gauche agrandie 2:1
    ex0, ey0 = 1600, 690          # centre de la zone détaillée sur le dessin
    b.append(f'<circle cx="{ex0}" cy="{ey0}" r="130" fill="none" stroke="{TXT}" stroke-opacity=".6" stroke-width="3" stroke-dasharray="14 10"/>'
             f'<text x="{ex0-150}" y="{ey0-140}" {FONT} font-size="40" font-weight="bold" fill="{TXT}" fill-opacity=".8">A</text>')
    dx, dy, dr = 520, 1660, 260
    # Vue de détail sans clip-path (non géré par le moteur SVG de Qt/KDE) :
    # le zoom x2 est dessiné en premier, puis un cache plein écran percé d'un rond.
    k = 2 * S / 64
    zoom = (f'<path d="M{cx-S*.75},{cy}H{cx+S*.75} M{cx},{cy-S*.75}V{cy+S*.75}" stroke="{AMB}" stroke-opacity=".3" stroke-width="1" '
            f'stroke-dasharray="20 6 3 6" transform="translate({dx - 2*ex0},{dy - 2*ey0}) scale(2)"/>'
            f'<circle cx="{dx + 2*(cx-ex0)}" cy="{dy + 2*(cy-ey0)}" r="{2*S*0.62}" fill="none" stroke="{AMB}" stroke-opacity=".3" stroke-width="5" stroke-dasharray="40 28"/>'
            f'<path d="{CAT}" fill="none" stroke="{AMB}" stroke-width="{3/k:.3f}" '
            f'transform="translate({dx + 2*(x0-ex0)},{dy + 2*(y0-ey0)}) scale({k})"/>'
            + "".join(f'<path d="M{dx-dr},{dy+j}H{dx+dr} M{dx+j},{dy-dr}V{dy+dr}" stroke="{AMB}" stroke-opacity=".10" stroke-width="2"/>'
                      for j in range(-dr, dr + 1, 80)))
    mask = (f'<path fill="{BG}" fill-rule="evenodd" d="M0,0H{W}V{H}H0Z M{dx-dr},{dy} a{dr},{dr} 0 1,0 {2*dr},0 a{dr},{dr} 0 1,0 {-2*dr},0Z"/>')
    b[:0] = [zoom, mask]           # tout le reste du plan se dessine par-dessus
    b.append(f'<circle cx="{dx}" cy="{dy}" r="{dr}" fill="none" stroke="{AMB}" stroke-width="4"/>'
             f'<text x="{dx}" y="{dy+dr+70}" {FONT} font-size="38" fill="{AMB}" text-anchor="middle">DETAIL A — SCALE 2:1</text>')
    # cartouche
    tx, ty = W - 1060, H - 420
    b.append(f'<rect x="{tx}" y="{ty}" width="940" height="300" fill="{BG}" stroke="{AMB}" stroke-width="4"/>'
             f'<path d="M{tx},{ty+100}H{tx+940} M{tx},{ty+200}H{tx+940} M{tx+600},{ty+100}V{ty+300}" stroke="{AMB}" stroke-width="3"/>'
             f'<text x="{tx+30}" y="{ty+70}" {FONT} font-size="54" font-weight="bold" fill="{AMB}">XADUPI LABS — FIG. 01</text>'
             f'<text x="{tx+30}" y="{ty+165}" {FONT} font-size="38" fill="{TXT}">UNIT: XADUPI CAT HEAD</text>'
             f'<text x="{tx+30}" y="{ty+265}" {FONT} font-size="38" fill="{TXT}">MATERIAL: PHOSPHOR</text>'
             f'<text x="{tx+630}" y="{ty+165}" {FONT} font-size="38" fill="{TXT}">SCALE 1:1</text>'
             f'<text x="{tx+630}" y="{ty+265}" {FONT} font-size="38" fill="{TXT}">REV. C</text>')
    defs = f'<marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0L10,5L0,10Z" fill="{TXT}"/></marker>'
    return svg("".join(b), defs)


# ------------------------------------------------------------ 3. zone de danger
def hazard():
    b = []
    defs = (f'<pattern id="hz" width="160" height="160" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="80" height="160" fill="{AMB}"/><rect x="80" width="80" height="160" fill="#14110c"/></pattern>'
            f'<radialGradient id="vig" cx="50%" cy="50%" r="70%"><stop offset="0" stop-color="#2a1a04"/><stop offset="1" stop-color="{BG}"/></radialGradient>')
    b.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    b.append(f'<rect width="{W}" height="150" fill="url(#hz)"/><rect y="{H-150}" width="{W}" height="150" fill="url(#hz)"/>')
    b.append(f'<rect y="150" width="{W}" height="10" fill="#000" fill-opacity=".6"/><rect y="{H-160}" width="{W}" height="10" fill="#000" fill-opacity=".6"/>')
    cx, cy = 1920, 980
    b.append(f'<path d="M{cx},{cy-620} L{cx+700},{cy+560} H{cx-700}Z" fill="none" stroke="{AMB}" stroke-width="44" stroke-linejoin="round" filter="url(#glow)"/>')
    b.append(cat(cx - 300, cy - 180, 600, AMB, 'filter="url(#glow)"'))
    b.append(f'<text x="{cx}" y="{cy+800}" {FONT} font-size="120" font-weight="bold" fill="{AMB}" text-anchor="middle" letter-spacing="30">EXPERIMENTAL ZONE</text>')
    b.append(f'<text x="{cx}" y="{cy+890}" {FONT} font-size="44" fill="{TXT}" fill-opacity=".7" text-anchor="middle" letter-spacing="10">'
             f'AUTHORIZED XADUPI PERSONNEL ONLY · SUBJECTS MUST REMAIN CALM</text>')
    for i, t in enumerate(["SECTOR 07", "LEVEL B2", "RAD. 0.02 mSv"]):
        b.append(f'<text x="200" y="{360+i*70}" {FONT} font-size="44" fill="{AMB}" fill-opacity=".7">{t}</text>')
    b.append(f'<text x="{W-200}" y="360" {FONT} font-size="44" fill="{AMB}" fill-opacity=".7" text-anchor="end">XADUPI LABS</text>')
    return svg("".join(b), defs)


# ------------------------------------------------------------ 4. console de labo
def console(static=True):
    rnd = random.Random(42)
    b = []
    words = ["INIT", "SYNC", "CALIBRATE", "SUBJECT", "CHAMBER", "FIELD-GRID", "COOLANT", "PHOSPHOR", "SENSOR", "RELAY",
             "OK", "READY", "LOCK", "VECTOR", "FIELD", "MATRIX", "PURGE", "STANDBY"]
    for r in range(58 if static else 0):
        y = 60 + r * 36
        line = f"[{rnd.randint(0,99999):05d}.{rnd.randint(0,999):03d}] " + " ".join(rnd.choice(words) for _ in range(rnd.randint(3, 9)))
        line += " " + "".join(rnd.choice("0123456789ABCDEF") for _ in range(rnd.randint(8, 40)))
        op = .05 + .10 * rnd.random()
        b.append(f'<text x="80" y="{y}" {FONT} font-size="26" fill="{AMB}" fill-opacity="{op:.2f}">{line}</text>')
    bx, by, bw, bh = 1120, 560, 1600, 1040
    b.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{BG}" fill-opacity=".92"/>')
    b.append(f'<path d="M{bx+40},{by} H{bx+bw} V{by+bh-40} L{bx+bw-40},{by+bh} H{bx} V{by+40}Z" fill="none" stroke="{AMB}" stroke-width="5"/>')
    b.append(f'<rect x="{bx+60}" y="{by-26}" width="380" height="52" fill="{BG}"/><text x="{bx+80}" y="{by+16}" {FONT} font-size="40" font-weight="bold" fill="{AMB}">XADUPI_CORE</text>')
    b.append(cat(bx + 520, by + 110, 560, AMB, 'filter="url(#glow)"'))
    b.append(f'<text x="{bx+bw/2}" y="{by+790}" {FONT} font-size="64" font-weight="bold" fill="{AMB}" text-anchor="middle" letter-spacing="10">SYSTEM ONLINE</text>')
    b.append(f'<rect x="{bx+200}" y="{by+850}" width="{bw-400}" height="44" fill="none" stroke="{DIM}" stroke-width="4"/>')
    for i in range(24 if static else 0):
        if i < 19:
            b.append(f'<rect x="{bx+212+i*49}" y="{by+860}" width="38" height="24" fill="{AMB}"/>')
    b.append(f'<text x="{bx+bw/2}" y="{by+960}" {FONT} font-size="34" fill="{TXT}" fill-opacity=".7" text-anchor="middle">all tests nominal · cake protocol pending</text>')
    return svg("".join(b))


WALLS = {"Labo": ("XadupiOS Lab — Test Chamber", chamber),
         "Plan": ("XadupiOS Lab — Blueprint", blueprint),
         "Danger": ("XadupiOS Lab — Experimental Zone", hazard),
         "Console": ("XadupiOS Lab — Core Console", console)}

# Couleurs : mêmes variantes que make-themes.py (décalage de teinte des tons ambre)
import colorsys, re
VARIANTS = {"Ambre": None, "Phosphore": 125, "Glace": 190, "Neon": 300, "Alerte": 2, "Cobalt": 220, "Mono": -1}

def shift(rgb, hue):
    if hue is None:
        return rgb
    r, g, b = (c / 255 for c in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if s < 0.25 or not (15 / 360 <= h <= 55 / 360):
        return rgb
    nh, ns = (h, 0.0) if hue < 0 else (hue / 360, s)
    if 180 <= hue <= 260:
        l = min(1, l * 1.08)
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(nh, l, ns))

def recolor(text, hue):
    if hue is None:
        return text
    text = re.sub(r"#([0-9a-fA-F]{6})\b", lambda m: "#%02x%02x%02x" % shift(
        tuple(int(m[1][i:i + 2], 16) for i in (0, 2, 4)), hue), text)
    return re.sub(r"(?<![\d,])(\d{1,3}),(\d{1,3}),(\d{1,3})(?![\d,])",
                  lambda m: "%d,%d,%d" % shift(tuple(int(x) for x in m.groups()), hue), text)

hexa = lambda rgb: "#%02x%02x%02x" % rgb

# 1) fonds fixes (type « Image » de KDE) : une version par décor et par couleur
for key, (name, fn) in WALLS.items():
    base = fn()
    for col, hue in VARIANTS.items():
        sfx = "" if col == "Ambre" else f"-{col}"
        d = OUT / f"XadupiOS-{key}{sfx}"
        shutil.rmtree(d, ignore_errors=True); (d / "contents/images").mkdir(parents=True)
        (d / "contents/images/3840x2160.svg").write_text(recolor(base, hue))
        (d / "metadata.json").write_text(json.dumps({"KPlugin": {"Id": d.name,
            "Name": name + ("" if col == "Ambre" else f" ({col})"),
            "License": "CC-BY-SA-4.0", "Authors": [{"Name": "XadupiOS"}]}}, ensure_ascii=False, indent=2))
    print("ok", key, "x", len(VARIANTS))

# 2) fonds animés : images de base (sans les parties animées) pour le plugin QML
PLUG = ROOT.parent / "profile/airootfs/usr/share/plasma/wallpapers/org.xadupi.lab/contents"
img = PLUG / "images"; shutil.rmtree(img, ignore_errors=True); img.mkdir(parents=True)
for key, (name, fn) in WALLS.items():
    base = fn(static=False) if key == "Console" else fn()
    for col, hue in VARIANTS.items():
        (img / f"{key}-{col}.svg").write_text(recolor(base, hue))
# fond d'origine (chat CRT) : même SVG que wallpapers/XadupiOS, recoloré
orig = (OUT / "XadupiOS/contents/images/3840x2160.svg").read_text()
for col, hue in VARIANTS.items():
    (img / f"Terminal-{col}.svg").write_text(recolor(orig, hue))
pal = {col: {"accent": hexa(shift((255, 176, 0), hue)), "accent2": hexa(shift((232, 144, 26), hue)),
             "dim": hexa(shift((110, 80, 40), hue)), "hue": -1 if hue is None else hue}
       for col, hue in VARIANTS.items()}
(PLUG / "ui").mkdir(parents=True, exist_ok=True)
(PLUG / "ui/palette.js").write_text(".pragma library\nvar colors = " + json.dumps(pal, indent=1) + ";\n")
print("ok images du fond animé")
