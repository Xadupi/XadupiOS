#!/usr/bin/env python3
"""Logo XadupiOS //TV : la tête de chat XadupiOS dans un écran de télévision
(antennes, pied) avec une croix directionnelle et des boutons de manette.
Style terminal ambre, création originale (logo chat du projet, aucune marque tierce).

Usage : python3 scripts/make-tv-logo.py
Écrit (profile-tv/airootfs/...) :
  assets/logo-tv.svg                                  logo complet avec texte
  usr/share/xadupi/logo-tv{,-icon,-splash}.svg/.png   logo, icône carrée, logo sans fond
  usr/share/icons/hicolor/scalable/apps/xadupios-tv.svg (LOGO= de os-release)
  usr/share/plymouth/themes/xadupi/logo.png + seg*.png  (démarrage)
  usr/share/grub/themes/xadupi-tv/                    thème GRUB
  etc/calamares/branding/xadupi/{logo,welcome}.svg    installateur
  usr/share/xadupi/wallpaper.png                      fond SDDM
  usr/share/wallpapers/XadupiOS-TV/                   fond Plasma Bigscreen
  usr/share/xadupi/logo.txt                           logo fastfetch
"""
import importlib.util, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJ = ROOT.parent
TV = PROJ / "profile-tv/airootfs"
spec = importlib.util.spec_from_file_location("icons", ROOT / "make-icons.py")
icons = importlib.util.module_from_spec(spec); spec.loader.exec_module(icons)
CAT = icons.trace_logo()            # chemin du chat dans une boîte 64x64

BG, PANEL, LINE = "#0b0a08", "#15120e", "#2a2318"
AMB, AMB_HI, DIM, TXT = "#ffb000", "#ffdc8c", "#6e5028", "#ece2d0"
FONT = 'font-family="JetBrains Mono, DejaVu Sans Mono, monospace"'


def mark(x, y, s):
    """Le symbole dans une boîte s x s : antennes, écran avec le chat, pied, manette."""
    u = s / 100
    o = []
    glow = 'filter="url(#glow)"'
    # antennes
    o.append(f'<path d="M{x+50*u},{y+16*u} L{x+32*u},{y+2*u} M{x+50*u},{y+16*u} L{x+68*u},{y+2*u}" '
             f'stroke="{AMB}" stroke-width="{2.4*u}" stroke-linecap="round" fill="none"/>')
    for cx in (32, 68):
        o.append(f'<circle cx="{x+cx*u}" cy="{y+2*u}" r="{2.6*u}" fill="{AMB_HI}" {glow}/>')
    # boîtier + écran
    o.append(f'<rect x="{x+4*u}" y="{y+16*u}" width="{92*u}" height="{64*u}" rx="{9*u}" '
             f'fill="{PANEL}" stroke="{AMB}" stroke-width="{2.4*u}"/>')
    sx, sy, sw, sh = x + 10*u, y + 22*u, 70*u, 52*u
    o.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="{6*u}" fill="{BG}" stroke="{DIM}" stroke-width="{1*u}"/>')
    for k in range(1, 13):                     # lignes CRT
        o.append(f'<rect x="{sx+2*u}" y="{sy+k*4*u}" width="{sw-4*u}" height="{0.6*u}" fill="{AMB}" fill-opacity=".07"/>')
    cs = 44 * u                                 # chat dans l'écran
    o.append(f'<path d="{CAT}" fill="{AMB}" fill-rule="evenodd" {glow} '
             f'transform="translate({sx+(sw-cs)/2},{sy+(sh-cs)/2+1*u}) scale({cs/64})"/>')
    # colonne de droite : boutons de manette (A/B) et grille de haut-parleur
    o.append(f'<circle cx="{x+88*u}" cy="{y+30*u}" r="{3.2*u}" fill="{AMB}" {glow}/>')
    o.append(f'<circle cx="{x+88*u}" cy="{y+40*u}" r="{3.2*u}" fill="{AMB_HI}" {glow}/>')
    for k in range(4):
        o.append(f'<rect x="{x+84.5*u}" y="{y+52*u+k*5*u}" width="{7*u}" height="{1.6*u}" rx="{0.8*u}" fill="{DIM}"/>')
    # pied
    o.append(f'<path d="M{x+36*u},{y+80*u} L{x+30*u},{y+90*u} M{x+64*u},{y+80*u} L{x+70*u},{y+90*u}" '
             f'stroke="{AMB}" stroke-width="{2.4*u}" stroke-linecap="round"/>')
    o.append(f'<rect x="{x+22*u}" y="{y+89*u}" width="{56*u}" height="{3*u}" rx="{1.5*u}" fill="{AMB}"/>')
    # croix directionnelle (en bas à gauche du boîtier, sur le pied)
    dx, dy, a, b = x + 50*u, y + 96.5*u, 7*u, 2.4*u
    o.append(f'<rect x="{dx-a/2}" y="{dy-b/2}" width="{a}" height="{b}" rx="{0.6*u}" fill="{AMB_HI}"/>'
             f'<rect x="{dx-b/2}" y="{dy-a/2}" width="{b}" height="{a}" rx="{0.6*u}" fill="{AMB_HI}"/>')
    return "\n".join(o)


def defs(blur):
    return (f'<defs><filter id="glow" x="-30%" y="-30%" width="160%" height="160%">'
            f'<feGaussianBlur stdDeviation="{blur}" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')


def logo_body():
    return (mark(40, 40, 320) +
            f'<text x="400" y="200" {FONT} font-size="104" font-weight="700" fill="{TXT}" letter-spacing="2">XADUPIOS</text>'
            f'<text x="400" y="300" {FONT} font-size="80" font-weight="700" fill="{AMB}" letter-spacing="10" '
            f'filter="url(#glow)">//TV</text>'
            f'<rect x="400" y="326" width="760" height="6" fill="{DIM}"/>'
            f'<rect x="400" y="326" width="250" height="6" fill="{AMB}"/>')


def logo_full(fond=True):
    W, H = 1200, 400
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + defs(4) + (f'<rect width="{W}" height="{H}" rx="28" fill="{BG}"/>' if fond else "")
            + logo_body() + '</svg>')


def logo_icon(fond=True):
    S = 256
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">'
            + defs(2.5) + (f'<rect width="{S}" height="{S}" rx="40" fill="{BG}"/>' if fond else "")
            + mark(24, 20, 208) + '</svg>')


def scanlines(W, H, step=6):
    return "".join(f'<rect y="{y}" width="{W}" height="2" fill="#000" fill-opacity=".25"/>' for y in range(0, H, step))


def grub_bg():
    W, H = 1920, 1080
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + defs(4) + f'<rect width="{W}" height="{H}" fill="{BG}"/>'
            f'<g transform="translate({(W - 840) / 2},70) scale(0.7)">{logo_body()}</g>'
            f'<rect x="460" y="400" width="1000" height="460" rx="14" fill="{PANEL}" stroke="{LINE}" stroke-width="3"/>'
            f'<text x="{W / 2}" y="1020" text-anchor="middle" {FONT} font-size="26" fill="{DIM}">'
            '↑ ↓ choisir   ·   Entrée démarrer   ·   e modifier</text>' + scanlines(W, H) + '</svg>')


def wallpaper():
    """Fond 3840x2160 moderne de l'interface TV : dégradé profond, halos flous ambre /
    corail / violet (style « aurore »), fine grille en perspective, logo discret en bas à droite."""
    W, H = 3840, 2160
    blobs = [  # cx, cy, r, couleur, opacité
        (2900, 600, 900, "#ffb000", .32), (3500, 1500, 750, "#ff5a3c", .26),
        (900, 1800, 950, "#7a3cff", .24), (400, 400, 650, "#1e6bff", .16),
        (2100, 1250, 550, "#ff8a00", .14)]
    g = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity="{o}"/>' for x, y, r, c, o in blobs)
    # grille en perspective (sol) : lignes qui fuient vers l'horizon
    hz, grid = 1500, []
    for k in range(-14, 15):
        grid.append(f'<line x1="{W/2 + k*90}" y1="{hz}" x2="{W/2 + k*900}" y2="{H}"/>')
    for k in range(1, 9):
        y = hz + (H - hz) * (k / 8) ** 1.8
        grid.append(f'<line x1="0" y1="{y:.0f}" x2="{W}" y2="{y:.0f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + defs(6).replace("</defs>", "") +
            f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07070d"/>'
            f'<stop offset="1" stop-color="#120a06"/></linearGradient>'
            f'<filter id="flou" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="320"/></filter>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>'
            f'<mask id="m"><rect y="{hz}" width="{W}" height="{H-hz}" fill="url(#fade)"/></mask></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
            f'<g filter="url(#flou)">{g}</g>'
            f'<g stroke="{AMB}" stroke-opacity=".22" stroke-width="2" mask="url(#m)">{"".join(grid)}</g>'
            f'<rect y="{hz-1}" width="{W}" height="2" fill="{AMB_HI}" fill-opacity=".35"/>'
            f'<g transform="translate(2980,1880) scale(0.62)" opacity=".9">{logo_body()}</g>'
            '</svg>')


def fastfetch_logo():
    return "\n".join("$1" + l for l in [
        "   ╲         ╱",
        "    ╲       ╱",
        "  ┌──────────────────┐",
        "  │ ┌────────────┐ ● │",
        "  │ │  /\\    /\\  │ ● │",
        "  │ │ ( ◉    ◉ ) │   │",
        "  │ │  >  ▾▾  <  │ ═ │",
        "  │ └────────────┘ ═ │",
        "  └──────────────────┘",
        "       ╱   ✚   ╲",
        "",
        "      XADUPIOS//TV",
    ]) + "\n"


def svg2png(src, dst, w, h=None):
    cmd = ["rsvg-convert", "-w", str(w)] + (["-h", str(h)] if h else []) + ["-o", str(dst), str(src)]
    subprocess.run(cmd, check=True)


def main():
    if not shutil.which("rsvg-convert"):
        raise SystemExit("rsvg-convert est nécessaire (paquet librsvg)")
    from PIL import Image
    share = TV / "usr/share/xadupi"; share.mkdir(parents=True, exist_ok=True)
    (PROJ / "assets/logo-tv.svg").write_text(logo_full())
    (share / "logo-tv.svg").write_text(logo_full())
    (share / "logo-tv-icon.svg").write_text(logo_icon())
    (share / "logo-tv-splash.svg").write_text(logo_full(False))
    svg2png(share / "logo-tv.svg", share / "logo-tv.png", 1200)
    svg2png(share / "logo-tv-icon.svg", share / "logo-tv-icon.png", 512)
    (share / "logo.txt").write_text(fastfetch_logo())
    hic = TV / "usr/share/icons/hicolor/scalable/apps"; hic.mkdir(parents=True, exist_ok=True)
    (hic / "xadupios-tv.svg").write_text(logo_icon(False))

    # Plymouth : logo TV à la place du chat + segments ambre (même forme que le thème bureau)
    plym = TV / "usr/share/plymouth/themes/xadupi"; plym.mkdir(parents=True, exist_ok=True)
    svg2png(share / "logo-tv-splash.svg", plym / "logo.png", 600)
    base = PROJ / "profile/airootfs/usr/share/plymouth/themes/xadupi"
    def teinte(src, rgb, dst):
        im = Image.open(src).convert("RGBA")
        out = Image.new("RGBA", im.size, rgb + (255,)); out.putalpha(im.split()[3]); out.save(dst)
    for i in range(20):
        t = i / 19
        rgb = tuple(int(c0 + (c1 - c0) * t) for c0, c1 in zip((232, 144, 26), (255, 220, 140)))
        teinte(base / f"seg{i:02d}.png", rgb, plym / f"seg{i:02d}.png")
    teinte(base / "segoff.png", (58, 44, 20), plym / "segoff.png")

    # GRUB (même mise en page que le thème serveur)
    grub = TV / "usr/share/grub/themes/xadupi-tv"; grub.mkdir(parents=True, exist_ok=True)
    tmp = grub / "background.svg"; tmp.write_text(grub_bg())
    svg2png(tmp, grub / "background.png", 1920, 1080); tmp.unlink()
    for n in ("c", "n", "s", "e", "w", "ne", "nw", "se", "sw"):
        Image.new("RGBA", (8, 8), (255, 176, 0, 255)).save(grub / f"sel_{n}.png")
    srv_theme = PROJ / "profile-server/airootfs/usr/share/grub/themes/xadupi-server/theme.txt"
    (grub / "theme.txt").write_text(srv_theme.read_text().replace("XadupiOS Server", "XadupiOS //TV"))

    # Calamares
    cal = TV / "etc/calamares/branding/xadupi"; cal.mkdir(parents=True, exist_ok=True)
    (cal / "logo.svg").write_text(logo_icon())
    (cal / "welcome.svg").write_text(logo_full(False))
    (share / "installer.svg").write_text(logo_icon())     # icône « Installer XadupiOS »

    # Fonds d'écran (SDDM + Plasma Bigscreen)
    wp = TV / "usr/share/wallpapers/XadupiOS-TV/contents/images"; wp.mkdir(parents=True, exist_ok=True)
    tmp = wp / "tmp.svg"; tmp.write_text(wallpaper())
    svg2png(tmp, wp / "3840x2160.png", 3840, 2160)
    svg2png(tmp, share / "wallpaper.png", 1920, 1080); tmp.unlink()
    (wp.parent.parent / "metadata.json").write_text(
        '{ "KPlugin": { "Id": "XadupiOS-TV", "Name": "XadupiOS //TV", "License": "CC-BY-SA-4.0",\n'
        '  "Authors": [ { "Name": "XadupiOS" } ] } }\n')
    # Menu de démarrage BIOS de l'ISO (syslinux, 640x480)
    sp = f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480">{defs(2)}<rect width="640" height="480" fill="{BG}"/>' \
         f'<g transform="translate(110,20) scale(0.35)">{logo_body()}</g></svg>'
    tmp = PROJ / "profile-tv/syslinux-splash.svg"; tmp.write_text(sp)
    svg2png(tmp, PROJ / "profile-tv/syslinux-splash.png", 640, 480); tmp.unlink()
    print("Logo TV écrit dans", TV)


if __name__ == "__main__":
    main()
