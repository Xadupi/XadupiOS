#!/usr/bin/env python3
"""Complète les couleurs kitty des thèmes clairs (kitty-*Clair.conf) : fond clair, palette lisible
sur fond clair, transparence réduite (un fond clair à 40 % sur un fond d'écran sombre donne du gris
illisible). Lancé à la fin de make-themes.py et make-pixel.py ; idempotent."""
import re
from pathlib import Path
TD = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share/xadupi/terminal"
MARK = "# --- fond clair (kitty-clair.py)"
PAL = {0: "#2b2b2b", 8: "#5c5c5c", 1: "#b3261e", 9: "#d1453b", 2: "#2e7d32", 10: "#43a047",
       3: "#8a6100", 11: "#a87700", 4: "#1f5fbf", 12: "#3b78d8", 5: "#8e3fa8", 13: "#a95cc4",
       6: "#00796b", 14: "#00897b", 7: "#6b6b6b", 15: "#3a3a3a"}
for f in sorted(TD.glob("kitty-*Clair.conf")):
    t = f.read_text()
    if MARK in t:
        t = t[:t.index(MARK)].rstrip() + "\n"
    acc = re.search(r"^(?:cursor|selection_background)\s+(#\w+)", t, re.M)
    bg = re.search(r"^background\s+(#\w+)", t, re.M)
    bgc = bg.group(1) if bg else "#f6f3ee"
    lines = [MARK, f"background  {bgc}", f"tab_bar_background  {bgc}", f"active_tab_background  {bgc}", f"inactive_tab_background  {bgc}"]
    if not re.search(r"^foreground", t, re.M) or "Terminal" in t or True:
        fg = re.search(r"^foreground\s+(#\w+)", t, re.M)
        lines.append(f"foreground  {fg.group(1) if fg else '#2b2b2b'}")
    lines += [f"color{k}  {v}" for k, v in PAL.items()]
    f.write_text(t + "\n".join(lines) + "\n")
    print("ok", f.name)
