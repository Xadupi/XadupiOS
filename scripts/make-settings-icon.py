#!/usr/bin/env python3
"""Icône de « Paramètres XadupiOS » (xadupi-settings) : hexagone lumineux couleur d'accent
(ColorScheme-Highlight), engrenage sombre, tête de chat au centre. Xadupi : hexagone ; Xadupi-Slot : style Slot. Lancé par make-icons.py, après la création des deux thèmes."""
import math, os, re
ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "profile/airootfs/usr/share/icons")
cat = re.search(r' d="([^"]+)"', open(os.path.join(ICONS, "Xadupi/scalable/apps/xadupios.svg")).read()).group(1)
hexa = ("M32,5.5 Q34,5.5 35.8,6.5 L54.2,17.2 Q56,18.3 56,20.5 V43.5 Q56,45.7 54.2,46.8 L35.8,57.5 "
        "Q34,58.5 32,58.5 Q30,58.5 28.2,57.5 L9.8,46.8 Q8,45.7 8,43.5 V20.5 Q8,18.3 9.8,17.2 L28.2,6.5 Q30,5.5 32,5.5Z")
pts = []
for i in range(32):                       # 8 dents
    a = 2 * math.pi * i / 32 - math.pi / 2
    r = 18.5 if i % 4 in (1, 2) else 14.2
    pts.append(f"{32 + r * math.cos(a):.2f},{32 + r * math.sin(a):.2f}")
gear = "M" + " L".join(pts) + "Z M32,21.5 A10.5,10.5 0 1,0 32,42.5 A10.5,10.5 0 1,0 32,21.5Z"
s = 0.27; t = 32 - 32 * s
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
<style id="current-color-scheme" type="text/css">.ColorScheme-Highlight {{ color:#ffb000; }}</style>
<defs><filter id="g" x="-25%" y="-25%" width="150%" height="150%"><feGaussianBlur stdDeviation="2.2"/></filter></defs>
<g class="ColorScheme-Highlight" style="fill:currentColor" opacity="0.7" filter="url(#g)"><path d="{hexa}"/></g>
<path class="ColorScheme-Highlight" style="fill:currentColor" d="{hexa}"/>
<path fill="#1a1006" fill-rule="evenodd" d="{gear}"/>
<path fill="#1a1006" transform="translate({t:.2f},{t + 0.6:.2f}) scale({s})" fill-rule="evenodd" d="{cat}"/>
</svg>
'''
open(os.path.join(ICONS, "Xadupi", "scalable/apps/xadupi-settings.svg"), "w").write(svg)

# Variante Slot (Xadupi-Slot) : carré arrondi ardoise en dégradé comme les icônes d'applis Slot-Dark,
# engrenage blanc, tête de chat ambre au centre.
pts2 = []
for i in range(32):
    a = 2 * math.pi * i / 32 - math.pi / 2
    r = 19 if i % 4 in (1, 2) else 14.6
    pts2.append(f"{32 + r * math.cos(a):.2f},{32.5 + r * math.sin(a):.2f}")
gear2 = "M" + " L".join(pts2) + "Z M32,21.5 A11,11 0 1,0 32,43.5 A11,11 0 1,0 32,21.5Z"
s2 = 0.29; t2 = 32 - 32 * s2
slot = f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
<defs>
 <linearGradient id="bg" x1="0" y1="5" x2="0" y2="59" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#5c758a"/><stop offset="0.55" stop-color="#4b5e70"/><stop offset="1" stop-color="#3d4f5c"/>
 </linearGradient>
 <linearGradient id="hl" x1="0" y1="5" x2="0" y2="32" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#ffffff" stop-opacity=".18"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
 </linearGradient>
</defs>
<rect x="5" y="6" width="54" height="54" rx="12" fill="#1e262c" opacity=".45"/>
<rect x="5" y="5" width="54" height="54" rx="12" fill="url(#bg)"/>
<rect x="5" y="5" width="54" height="27" rx="12" fill="url(#hl)"/>
<rect x="5" y="31" width="54" height="1" fill="#1e262c" opacity=".25"/>
<rect x="5" y="44" width="54" height="1" fill="#1e262c" opacity=".18"/>
<path fill="#1e262c" opacity=".35" fill-rule="evenodd" transform="translate(0 1.2)" d="{gear2}"/>
<path fill="#fafafa" fill-rule="evenodd" d="{gear2}"/>
<path fill="#ffb000" transform="translate({t2:.2f},{t2 + 1:.2f}) scale({s2})" fill-rule="evenodd" d="{cat}"/>
</svg>
'''
open(os.path.join(ICONS, "Xadupi-Slot", "scalable/apps/xadupi-settings.svg"), "w").write(slot)
print("icône xadupi-settings écrite")
