#!/usr/bin/env python3
"""Sort le thème Moderne (style macOS) de l'ISO et en fait un paquet de la boutique (store/themes.json).
À lancer APRÈS make-modern.py, make-theme-previews.py et kitty-clair.py.

Restent dans l'ISO (utilisés par Pixel ou par le système) : thème Plasma XadupiModerne, GTK XadupiModerne*,
icônes Xadupi-Moderne*, splash org.xadupi.splash-moderne, Plymouth/SDDM xadupi-moderne, fond XadupiMontagnes.
Partent dans le paquet (installé sans root dans le dossier personnel) : schémas, Kvantum, Aurorae, thèmes globaux,
fonds Vagues, couleurs kitty et Konsole des 14 variantes.

Paquet « home » : store/moderne.tar.gz contient moderne/manifest (liste des chemins relatifs à $HOME) et
moderne/home/<arborescence à copier dans $HOME>.
"""
import json, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
U = ROOT / "profile/airootfs/usr/share"
STORE = ROOT / "store"
RAW = "https://raw.githubusercontent.com/Xadupi/XadupiOS/main/store"
ID = "moderne"

# (motif dans /usr/share, dossier de destination relatif à $HOME)
PARTS = [("Kvantum/XadupiModerne*", ".config/Kvantum"),
         ("color-schemes/XadupiModerne*.colors", ".local/share/color-schemes"),
         ("aurorae/themes/XadupiModerne*", ".local/share/aurorae/themes"),
         ("plasma/look-and-feel/org.xadupi.moderne*", ".local/share/plasma/look-and-feel"),
         ("wallpapers/XadupiModerne*", ".local/share/wallpapers"),
         ("xadupi/terminal/kitty-Moderne*.conf", ".local/share/xadupi/terminal"),
         ("konsole/XadupiModerne*.colorscheme", ".local/share/konsole")]

build = STORE / ID
shutil.rmtree(build, ignore_errors=True)
home = build / ID / "home"
manifest, n = [], 0
for pat, dst in PARTS:
    for src in sorted(U.glob(pat)):
        out = home / dst / src.name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), out)            # retiré de l'ISO
        manifest.append(f"{dst}/{src.name}"); n += 1
if not n:
    raise SystemExit("Rien à empaqueter : lancer d'abord scripts/make-modern.py")
(build / ID / "manifest").write_text("\n".join(manifest) + "\n")
shutil.copy(U / "xadupi/settings/themes/ModerneClair.png", build / "preview.png")
subprocess.run(["tar", "-czf", str(STORE / f"{ID}.tar.gz"), "-C", str(build), ID], check=True)
shutil.rmtree(build / ID)                     # dans le dépôt : seulement l'archive et l'aperçu

cat = STORE / "themes.json"
items = [t for t in json.loads(cat.read_text() or "[]") if t.get("id") != ID]
items.insert(0, {"id": ID, "name": "Moderne (style macOS)", "home": True,
                 "description": "Coins arrondis, boutons ronds, police Inter, fonds Vagues. 7 couleurs, en clair et en sombre.",
                 "preview": f"{RAW}/{ID}/preview.png", "url": f"{RAW}/{ID}.tar.gz"})
cat.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")
print(f"ok {n} éléments → store/{ID}.tar.gz ({(STORE / f'{ID}.tar.gz').stat().st_size // 1024} Kio)")
