"""Paquet « home » de la boutique XadupiOS : déplace des fichiers de profile/airootfs/usr/share (retirés de l'ISO)
dans store/<id>.tar.gz (<id>/manifest + <id>/home/…), aperçu store/<id>/preview.png, entrée dans store/themes.json."""
import json, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
U = ROOT / "profile/airootfs/usr/share"
STORE = ROOT / "store"
RAW = "https://raw.githubusercontent.com/Xadupi/XadupiOS/main/store"


def pack(id_, name, description, preview, parts, first=False):
    build = STORE / id_
    shutil.rmtree(build, ignore_errors=True)
    home = build / id_ / "home"
    manifest = []
    for pat, dst in parts:
        for src in sorted(U.glob(pat)):
            out = home / dst / src.name
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), out)
            manifest.append(f"{dst}/{src.name}")
    if not manifest:
        raise SystemExit(f"{id_} : rien à empaqueter (lancer d'abord le générateur)")
    (build / id_ / "manifest").write_text("\n".join(manifest) + "\n")
    shutil.copy(U / f"xadupi/settings/themes/{preview}.png", build / "preview.png")
    subprocess.run(["tar", "-czf", str(STORE / f"{id_}.tar.gz"), "-C", str(build), id_], check=True)
    shutil.rmtree(build / id_)
    cat = STORE / "themes.json"
    items = [t for t in json.loads(cat.read_text() or "[]") if t.get("id") != id_]
    entry = {"id": id_, "name": name, "home": True, "description": description,
             "preview": f"{RAW}/{id_}/preview.png", "url": f"{RAW}/{id_}.tar.gz"}
    items.insert(0, entry) if first else items.append(entry)
    cat.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n")
    print(f"ok {len(manifest)} éléments → store/{id_}.tar.gz ({(STORE / f'{id_}.tar.gz').stat().st_size // 1024} Kio)")
