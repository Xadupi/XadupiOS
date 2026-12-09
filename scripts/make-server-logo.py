#!/usr/bin/env python3
"""Logo XadupiOS Server : la tête de chat XadupiOS posée sur une baie de serveur,
style terminal ambre. Création originale (logo chat du projet, aucune marque tierce).
Usage : python3 scripts/make-server-logo.py
Écrit :
  assets/logo-server.svg                                  (logo complet, avec texte)
  profile-server/airootfs/usr/share/xadupi/logo-server.svg / .png (512 px)
  profile-server/airootfs/usr/share/xadupi/logo-server-icon.svg   (sans texte, carré)
Les PNG sont rendus avec rsvg-convert s'il est présent."""
import importlib.util, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("icons", ROOT / "make-icons.py")
icons = importlib.util.module_from_spec(spec); spec.loader.exec_module(icons)
CAT = icons.trace_logo()            # chemin du chat dans une boîte 64x64

BG, PANEL, LINE = "#0b0a08", "#15120e", "#2a2318"
AMB, AMB_HI, DIM, TXT = "#ffb000", "#ffdc8c", "#6e5028", "#ece2d0"
FONT = 'font-family="JetBrains Mono, DejaVu Sans Mono, monospace"'


def mark(x, y, s):
    """Le symbole : chat (en haut) + baie de 3 unités (en bas), boîte s x s."""
    u = s / 100                              # unité de dessin
    out = []
    # chat, légèrement plus large que la baie, qui « dépasse » au-dessus
    cs = 58 * u
    out.append(f'<path d="{CAT}" fill="{AMB}" fill-rule="evenodd" filter="url(#glow)" '
               f'transform="translate({x + (s - cs) / 2},{y}) scale({cs / 64})"/>')
    # baie : 3 unités de serveur
    bx, bw, uh, gap = x + 14 * u, 72 * u, 11 * u, 3 * u
    top = y + 56 * u
    for i in range(3):
        ry = top + i * (uh + gap)
        out.append(f'<rect x="{bx}" y="{ry}" width="{bw}" height="{uh}" rx="{2 * u}" '
                   f'fill="{PANEL}" stroke="{AMB}" stroke-width="{1.6 * u}"/>')
        # fentes de ventilation
        for k in range(5):
            fx = bx + 6 * u + k * 5 * u
            out.append(f'<rect x="{fx}" y="{ry + 3.5 * u}" width="{2.6 * u}" height="{4 * u}" fill="{DIM}"/>')
        # voyants : activité (clair), état (ambre), dernier unité = un voyant éteint
        for k, col in enumerate([AMB_HI, AMB, AMB if i < 2 else DIM]):
            cx = bx + bw - (6 + k * 6) * u
            out.append(f'<circle cx="{cx}" cy="{ry + uh / 2}" r="{1.9 * u}" fill="{col}"'
                       f'{" filter=\"url(#glow)\"" if col != DIM else ""}/>')
    return "\n".join(out)


def defs(blur):
    return (f'<defs><filter id="glow" x="-30%" y="-30%" width="160%" height="160%">'
            f'<feGaussianBlur stdDeviation="{blur}" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')


def logo_full(fond=True):
    W, H = 1200, 400
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + defs(4) +
            (f'<rect width="{W}" height="{H}" rx="28" fill="{BG}"/>' if fond else "")
            + mark(40, 40, 320) +
            f'<text x="400" y="200" {FONT} font-size="104" font-weight="700" fill="{TXT}" letter-spacing="2">XADUPIOS</text>'
            f'<text x="400" y="300" {FONT} font-size="80" font-weight="700" fill="{AMB}" letter-spacing="10" '
            f'filter="url(#glow)">//SERVER</text>'
            f'<rect x="400" y="326" width="760" height="6" fill="{DIM}"/>'
            f'<rect x="400" y="326" width="250" height="6" fill="{AMB}"/>'
            '</svg>')


def logo_icon():
    S = 256
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">'
            + defs(2.5) +
            f'<rect width="{S}" height="{S}" rx="40" fill="{BG}"/>'
            + mark(24, 20, 208) + '</svg>')


def grub_bg():
    """Fond du menu GRUB (1920x1080) : logo en haut, zone libre au centre pour le menu."""
    W, H = 1920, 1080
    scan = "".join(f'<rect y="{y}" width="{W}" height="2" fill="#000" fill-opacity=".25"/>' for y in range(0, H, 6))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + defs(4) + f'<rect width="{W}" height="{H}" fill="{BG}"/>'
            f'<g transform="translate({(W - 840) / 2},70) scale(0.7)">' + logo_full(False)[logo_full(False).index("<defs>"):].replace("</svg>", "") + '</g>'
            f'<rect x="460" y="400" width="1000" height="460" rx="14" fill="{PANEL}" stroke="{LINE}" stroke-width="3"/>'
            f'<text x="{W / 2}" y="1020" text-anchor="middle" {FONT} font-size="26" fill="{DIM}">'
            '↑ ↓ choisir   ·   Entrée démarrer   ·   e modifier</text>' + scan + '</svg>')


def main():
    srv = ROOT.parent / "profile-server/airootfs/usr/share/xadupi"
    srv.mkdir(parents=True, exist_ok=True)
    full, icon = logo_full(), logo_icon()
    (ROOT.parent / "assets/logo-server.svg").write_text(full)
    (srv / "logo-server.svg").write_text(full)
    (srv / "logo-server-icon.svg").write_text(icon)
    plym = ROOT.parent / "profile-server/airootfs/usr/share/plymouth/themes/xadupi"
    plym.mkdir(parents=True, exist_ok=True)
    (srv / "logo-server-splash.svg").write_text(logo_full(False))
    grub = ROOT.parent / "profile-server/airootfs/usr/share/grub/themes/xadupi-server"
    grub.mkdir(parents=True, exist_ok=True)
    (grub / "background.svg").write_text(grub_bg())
    if shutil.which("rsvg-convert"):
        # Plymouth : logo serveur à la place du chat (même thème que l'édition bureau)
        subprocess.run(["rsvg-convert", "-w", "600", "-o", str(plym / "logo.png"), str(srv / "logo-server-splash.svg")], check=True)
        subprocess.run(["rsvg-convert", "-w", "1920", "-h", "1080", "-o", str(grub / "background.png"), str(grub / "background.svg")], check=True)
        (grub / "background.svg").unlink()
    from PIL import Image
    # Plymouth : segments de la barre de progression en ambre (le thème bureau est bleu→vert).
    # Même forme que les segments du thème bureau : on garde leur alpha, on change la couleur.
    base = ROOT.parent / "profile/airootfs/usr/share/plymouth/themes/xadupi"
    def teinte(src, rgb, dst):
        im = Image.open(src).convert("RGBA")
        a = im.split()[3]
        out = Image.new("RGBA", im.size, rgb + (255,)); out.putalpha(a); out.save(dst)
    for i in range(20):                    # ambre sombre → ambre clair
        t = i / 19
        rgb = tuple(int(c0 + (c1 - c0) * t) for c0, c1 in zip((232, 144, 26), (255, 220, 140)))
        teinte(base / f"seg{i:02d}.png", rgb, plym / f"seg{i:02d}.png")
    teinte(base / "segoff.png", (58, 44, 20), plym / "segoff.png")
    # case ambre de l'entrée sélectionnée du menu GRUB
    for n in ("c", "n", "s", "e", "w", "ne", "nw", "se", "sw"):
        Image.new("RGBA", (8, 8), (255, 176, 0, 255)).save(grub / f"sel_{n}.png")
        subprocess.run(["rsvg-convert", "-w", "1200", "-o", str(srv / "logo-server.png"), str(srv / "logo-server.svg")], check=True)
        subprocess.run(["rsvg-convert", "-w", "512", "-o", str(srv / "logo-server-icon.png"), str(srv / "logo-server-icon.svg")], check=True)
    print("Logo serveur écrit dans", srv)


if __name__ == "__main__":
    main()
