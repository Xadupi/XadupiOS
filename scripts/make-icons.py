#!/usr/bin/env python3
"""Génère le thème d'icônes « Xadupi » : triangle orange arrondi et lumineux,
pictogramme sombre au centre. Hérite de breeze-dark pour le reste.
Usage : python3 scripts/make-icons.py   (écrit dans profile/airootfs/usr/share/icons/Xadupi)
"""
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "profile/airootfs/usr/share/icons/Xadupi")
import base64, io
INK = "#1a1006"      # pictogramme
FILL = "#ff8a0d"     # (couleur utilisée pour les détails "creusés" des pictogrammes)
GLOW = "#ffb000"
ASSETS = os.path.join(os.path.dirname(__file__), "..", "assets")

# Familles : (forme, couleur). Même style partout : plaque néon + halo + pictogramme sombre.
FAM = {
    "system":  ("hexagon", "#ff8a0d"),   # orange : système, réglages
    "web":     ("circle",  "#29d3ff"),   # cyan : internet, communication
    "office":  ("square",  "#ffc21a"),   # jaune : bureautique, documents
    "media":   ("square",  "#ff4fa0"),   # rose : multimédia, graphisme
    "dev":     ("square",  "#57e389"),   # vert : terminal, développement
    "game":    ("circle",  "#ff4545"),   # rouge : jeux
    "place":   ("folder",  "#ffb000"),   # ambre : dossiers
    "warning": ("triangle","#ff8a0d"),   # le triangle d'alerte
}

# Pictogrammes dessinés dans une boîte 24x24 (centrée sur le triangle ensuite).
S = f'fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
F = f'fill="{INK}"'
CAT = (f'<path {F} d="M5,4 L9,8.5 Q12,7.6 15,8.5 L19,4 Q20.5,9 19.5,12.5 Q20,20 12,20.5 Q4,20 4.5,12.5 Q3.5,9 5,4Z"/>'
       f'<circle cx="9" cy="13" r="1.9" fill="{FILL}"/><circle cx="15" cy="13" r="1.9" fill="{FILL}"/>'
       f'<path fill="{FILL}" d="M8.5,16.3 H15.5 V18.2 H8.5Z"/>'
       f'<path stroke="{INK}" stroke-width="1" d="M10.3,16.3V18.2M12,16.3V18.2M13.7,16.3V18.2"/>'
       f'<path stroke="{INK}" stroke-width="0.9" stroke-linecap="round" d="M4.6,14 L0.8,13 M4.6,15.4 L0.8,15.8 M19.4,14 L23.2,13 M19.4,15.4 L23.2,15.8"/>')
G = {
       "terminal": f'<path {S} d="M4,7 L9,12 L4,17 M11,18 H20"/>',
    "folder": f'<path {F} d="M2,6 Q2,4.5 3.5,4.5 H9 L11,7 H20.5 Q22,7 22,8.5 V18.5 Q22,20 20.5,20 H3.5 Q2,20 2,18.5Z"/>',
    "home": f'<path {F} d="M12,3 L22,12 H19 V21 H14.5 V15 H9.5 V21 H5 V12 H2Z"/>',
    "desktop": f'<rect {S} x="3" y="4" width="18" height="12" rx="1"/><path {S} d="M9,20 H15 M12,16 V20"/>',
    "doc": f'<path {S} d="M6,3 H14 L19,8 V21 H6Z M14,3 V8 H19 M9,12 H16 M9,15.5 H16 M9,19 H13"/>',
    "download": f'<path {S} d="M12,3 V15 M7,10 L12,15 L17,10 M4,20 H20"/>',
    "music": f'<path {S} d="M9,18 V5 L20,3 V16"/><circle {F} cx="6.5" cy="18" r="3"/><circle {F} cx="17.5" cy="16" r="3"/>',
    "picture": f'<rect {S} x="2.5" y="4.5" width="19" height="15" rx="1.5"/><path {F} d="M4,18 L10,11 L14,15 L16.5,12.5 L20,18Z"/><circle {F} cx="16.5" cy="8.5" r="1.8"/>',
    "video": f'<rect {S} x="2.5" y="5" width="19" height="14" rx="1.5"/><path {F} d="M10,9 L15.5,12 L10,15Z"/>',
    "trash": f'<path {S} d="M4,6 H20 M9,6 V3.5 H15 V6 M6,6 L7,21 H17 L18,6 M10,10 V17 M14,10 V17"/>',
    "trashfull": f'<path {S} d="M4,6 H20 M9,6 V3.5 H15 V6 M6,6 L7,21 H17 L18,6"/><path {F} d="M8,10 H16 L15.5,19 H8.5Z"/>',
    "globe": f'<circle {S} cx="12" cy="12" r="9"/><path {S} d="M3,12 H21 M12,3 Q7,12 12,21 Q17,12 12,3"/>',
    "bag": f'<path {F} d="M4,8 H20 L19,21 H5Z"/><path {S} d="M8.5,10 V6.5 Q12,1.5 15.5,6.5 V10"/>',
    "gear": f'<circle {S} cx="12" cy="12" r="3.2"/><path {S} d="M12,2.5 V5.5 M12,18.5 V21.5 M2.5,12 H5.5 M18.5,12 H21.5 M5.3,5.3 L7.4,7.4 M16.6,16.6 L18.7,18.7 M5.3,18.7 L7.4,16.6 M16.6,7.4 L18.7,5.3"/><circle {S} cx="12" cy="12" r="6.5"/>',
    "edit": f'<path {S} d="M4,20 L5,15.5 L16,4.5 L19.5,8 L8.5,19Z M13.5,7 L17,10.5"/>',
    "sheet": f'<rect {S} x="3" y="3" width="18" height="18" rx="1"/><path {S} d="M3,9 H21 M3,15 H21 M9,3 V21 M15,3 V21"/>',
    "slides": f'<rect {S} x="2.5" y="4" width="19" height="13" rx="1"/><path {S} d="M12,17 V21 M8,21 H16"/><path {F} d="M6,14 V11 H8 V14Z M10,14 V8 H12 V14Z M14,14 V10 H16 V14Z"/>',
    "mail": f'<rect {S} x="2.5" y="5" width="19" height="14" rx="1.5"/><path {S} d="M3,6 L12,13 L21,6"/>',
    "cone": f'<path {F} d="M10,3 H14 L19,19 H5Z"/><path stroke="{FILL}" stroke-width="2" d="M8.3,9 H15.7 M6.8,14 H17.2"/><path {S} d="M3,20.5 H21"/>',
    "brush": f'<path {S} d="M20,3 L11,13"/><path {F} d="M9.5,12 Q13,13 12,16.5 Q10,21 4,20.5 Q6.5,18.5 6,16 Q6,12 9.5,12Z"/>',
    "game": f'<path {F} d="M7,7 H17 Q22,7 22.5,14 Q23,19 19.5,19 Q17.5,19 16,16 H8 Q6.5,19 4.5,19 Q1,19 1.5,14 Q2,7 7,7Z"/><path stroke="{FILL}" stroke-width="1.8" stroke-linecap="round" d="M7,10.5 V14.5 M5,12.5 H9"/><circle fill="{FILL}" cx="16" cy="11" r="1.2"/><circle fill="{FILL}" cx="18.3" cy="13.3" r="1.2"/>',
    "code": f'<path {S} d="M8,6 L2.5,12 L8,18 M16,6 L21.5,12 L16,18 M14,4 L10,20"/>',
    "camera": f'<path {F} d="M3,7 H7.5 L9.5,4.5 H14.5 L16.5,7 H21 V19.5 H3Z"/><circle fill="{FILL}" cx="12" cy="13" r="4"/><circle {F} cx="12" cy="13" r="2.2"/>',
    "book": f'<path {S} d="M12,6 Q8,3.5 3,4.5 V19 Q8,18 12,20.5 Q16,18 21,19 V4.5 Q16,3.5 12,6Z M12,6 V20.5"/>',
    "box": f'<path {S} d="M12,2.5 L21,7 V17 L12,21.5 L3,17 V7Z M3,7 L12,11.5 L21,7 M12,11.5 V21.5"/>',
    "calc": f'<rect {S} x="4.5" y="2.5" width="15" height="19" rx="1.5"/><rect {F} x="7.5" y="5.5" width="9" height="4"/><path {F} d="M7.5,12 h2.5v2.5h-2.5z M10.8,12 h2.5v2.5h-2.5z M14,12 h2.5v2.5h-2.5z M7.5,16 h2.5v2.5h-2.5z M10.8,16 h2.5v2.5h-2.5z M14,16 h2.5v2.5h-2.5z"/>',
    "install": f'<path {S} d="M12,3 V13 M7.5,8.5 L12,13 L16.5,8.5"/><rect {S} x="3" y="15" width="18" height="6" rx="1"/><circle {F} cx="17.5" cy="18" r="1.2"/>',
    "search": f'<circle {S} cx="10" cy="10" r="6"/><path {S} d="M14.5,14.5 L21,21"/>',
    "chart": f'<path {S} d="M3,3 V21 H21"/><path {F} d="M6,18 V12 H9 V18Z M11,18 V7 H14 V18Z M16,18 V10 H19 V18Z"/>',
    "kitty": CAT,
    "vim": f'<path {F} d="M4,4 H10 V5.5 H9 V13 L15,5.5 H14 V4 H20 V5.5 H19 L10,20 H8.5 L7,18 V5.5 H4Z"/>',
    "neovim": f'<path {F} d="M4,5 L8,3 L17,15 V5 L20,4 V19 L16,21 L7,9 V19 L4,20Z"/>',
    "pen": f'<path {S} d="M5,19 L6,15 L15,6 L18,9 L9,18Z"/><path {S} d="M3,21.5 H21"/>',
    "writer": f'<path {S} d="M6,3 H14 L19,8 V21 H6Z M14,3 V8 H19"/><path {S} d="M8.5,11 L10,18 L12,13 L14,18 L15.5,11"/>',
    "draw": f'<path {S} d="M6,3 H14 L19,8 V21 H6Z M14,3 V8 H19"/><circle {F} cx="10" cy="14" r="2.6"/><path {F} d="M12.5,18.5 L15.5,12.5 L18,18.5Z"/>',
    "math": f'<path {S} d="M6,3 H14 L19,8 V21 H6Z M14,3 V8 H19"/><path {S} d="M8.5,12 H15.5 M12,9.5 V14.5 M8.5,18 H15.5"/>',
    "base": f'<ellipse {S} cx="12" cy="5.5" rx="8" ry="3"/><path {S} d="M4,5.5 V18.5 Q12,23 20,18.5 V5.5 M4,12 Q12,16.5 20,12"/>',
    "lo": f'<path {S} d="M6,3 H14 L19,8 V21 H6Z M14,3 V8 H19"/><path {F} d="M9,11 H11 V16 H15 V18 H9Z"/>',
    "pie": f'<circle {S} cx="12" cy="12" r="8.5"/><path {F} d="M12,12 V3.5 A8.5,8.5 0 0 1 20.5,12Z"/><path {S} d="M12,12 L6,18"/>',
    "pulse": f'<rect {S} x="2.5" y="4" width="19" height="16" rx="1.5"/><path {S} d="M4.5,13 H8 L10,8 L13,17 L15,12 H19.5"/>',
    "palette": f'<path {F} d="M12,3 Q21.5,3 21.5,11 Q21.5,15.5 17,15.5 H15 Q13,15.5 13.6,17.5 Q14.5,20.5 12,21 Q2.5,21 2.5,12 Q2.5,3 12,3Z"/><circle fill="{FILL}" cx="7.5" cy="11" r="1.6"/><circle fill="{FILL}" cx="10.5" cy="7" r="1.6"/><circle fill="{FILL}" cx="15.5" cy="7.5" r="1.6"/>',
    "printer": f'<path {S} d="M7,8 V3 H17 V8"/><rect {F} x="3" y="8" width="18" height="9" rx="1.5"/><rect fill="{FILL}" x="7" y="13" width="10" height="2"/><path {S} d="M7,15 V21 H17 V15"/>',
    "info": f'<circle {S} cx="12" cy="12" r="9"/><path {S} d="M12,11 V17"/><circle {F} cx="12" cy="7.5" r="1.5"/>',
    "list": f'<path {S} d="M9,6 H21 M9,12 H21 M9,18 H21"/><circle {F} cx="4.5" cy="6" r="1.7"/><circle {F} cx="4.5" cy="12" r="1.7"/><circle {F} cx="4.5" cy="18" r="1.7"/>',
    "disk": f'<rect {S} x="2.5" y="6" width="19" height="12" rx="2"/><path {F} d="M5,9 H11 V15 H5Z"/><path {S} d="M14,9 V15"/><circle {F} cx="18" cy="15" r="1.2"/>',
    "bug": f'<ellipse {F} cx="12" cy="13.5" rx="5" ry="6.5"/><path {S} d="M9,5 L10.5,7.5 M15,5 L13.5,7.5 M7,11 H3 M7,15 H3 M17,11 H21 M17,15 H21 M7.5,19 L4.5,21 M16.5,19 L19.5,21"/><path stroke="{FILL}" stroke-width="1.5" d="M12,8 V20"/>',
    "smile": f'<circle {S} cx="12" cy="12" r="9"/><circle {F} cx="9" cy="10" r="1.5"/><circle {F} cx="15" cy="10" r="1.5"/><path {S} d="M8,14.5 Q12,18.5 16,14.5"/>',
    "face": f'<path {S} d="M3,8 V4 H7 M17,4 H21 V8 M21,16 V20 H17 M7,20 H3 V16"/><circle {F} cx="9.5" cy="10" r="1.4"/><circle {F} cx="14.5" cy="10" r="1.4"/><path {S} d="M9,15 Q12,17.5 15,15"/>',
    "help": f'<circle {S} cx="12" cy="12" r="9"/><path {S} d="M9,9.5 Q9,6.5 12,6.5 Q15,6.5 15,9.2 Q15,11 12.5,12 Q12,12.3 12,14"/><circle {F} cx="12" cy="17.3" r="1.4"/>',
    "window": f'<rect {S} x="3" y="4" width="18" height="16" rx="1.5"/><path {S} d="M3,9 H21"/><path {F} d="M7,12 H12 V17 H7Z"/><path {S} d="M14.5,13 H18 M14.5,16 H18"/>',
    "globe2": f'<path {S} d="M4,4 H20 M4,4 V20 H20 V4"/><path {S} d="M8,9 L12,13 L16,9 M8,15 H16"/>',
    "dbus": f'<circle {F} cx="5" cy="12" r="2.5"/><circle {F} cx="19" cy="5" r="2.5"/><circle {F} cx="19" cy="19" r="2.5"/><path {S} d="M5,12 H12 M12,5 V19 M12,5 H19 M12,19 H19"/>',
    "webcam": f'<circle {S} cx="12" cy="10" r="7"/><circle {F} cx="12" cy="10" r="3"/><path {S} d="M8,21 H16 M12,17 V21"/>',
    "film": f'<rect {S} x="3" y="4" width="18" height="16" rx="1"/><path {S} d="M7,4 V20 M17,4 V20 M3,9 H7 M3,15 H7 M17,9 H21 M17,15 H21"/>',
    "chip": f'<rect {S} x="6" y="6" width="12" height="12" rx="1"/><rect {F} x="9" y="9" width="6" height="6"/><path {S} d="M9,2.5 V6 M15,2.5 V6 M9,18 V21.5 M15,18 V21.5 M2.5,9 H6 M2.5,15 H6 M18,9 H21.5 M18,15 H21.5"/>',
    "transfer": f'<path {S} d="M4,8 H18 M14,4 L18,8 L14,12 M20,16 H6 M10,12 L6,16 L10,20"/>',
    "key": f'<circle {S} cx="8" cy="12" r="4.5"/><path {S} d="M12.5,12 H21 M17,12 V15.5 M20,12 V14.5"/>',
    "translate": f'<path {S} d="M3,5 H13 M8,3 V5 M5,5 Q7,12 12,14 M11,5 Q9,12 3.5,15"/><path {S} d="M12,21 L16.5,10 L21,21 M13.5,17.5 H19.5"/>',
    "firefox": f'<path fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round" d="M18.4,7.2 A8.3,8.3 0 1 1 5.2,7.7"/><path {F} d="M3.6,9.6 L3.9,2.4 L9.4,5.6 Q6,6.4 3.6,9.6Z"/><path {F} d="M15.6,4.1 Q19.6,4.4 21.4,8.6 Q19.2,6.9 16.9,7.4Z"/><circle {F} cx="12.3" cy="12.6" r="4.4"/><path fill="{FILL}" d="M10.4,10.9 Q12,9.8 13.4,11 Q12.6,12.6 11,12.4Z M13,14.2 Q14.6,13.6 15,15 Q13.8,15.9 13,14.2Z"/>',
    "discord": f'<path {F} d="M6.5,5.5 Q8.7,4.5 10,4.4 L10.6,5.6 Q12,5.3 13.4,5.6 L14,4.4 Q15.3,4.5 17.5,5.5 Q21,10.5 20.6,17 Q18.5,18.8 16,19.6 L15,17.8 Q16.3,17.3 17.3,16.6 Q12,19.2 6.7,16.6 Q7.7,17.3 9,17.8 L8,19.6 Q5.5,18.8 3.4,17 Q3,10.5 6.5,5.5Z"/><ellipse fill="{FILL}" cx="9.2" cy="12.6" rx="1.7" ry="1.95"/><ellipse fill="{FILL}" cx="14.8" cy="12.6" rx="1.7" ry="1.95"/>',
    "dolphin": f'<g transform="translate(-2.2,-2) scale(1.18)"><path {F} d="M2.5,15.5 Q5.5,6.5 13.5,5.6 L15.8,2.8 L16.6,6 Q20.2,7.4 21.6,11.2 L18.8,11.6 Q15,9.2 11,11.2 Q8.2,13 7.8,16.8 L10,20.2 L5.6,19.2 L2.8,21.2 L4.2,17.4Z"/><circle fill="{FILL}" cx="17.6" cy="8.4" r="1"/></g>',
    "steam": f'<circle {F} cx="12" cy="12" r="9.5"/><path stroke="{FILL}" stroke-width="2.6" stroke-linecap="round" d="M15,9 L8.6,15.4"/><circle fill="{FILL}" cx="15" cy="9" r="3.4"/><circle {F} cx="15" cy="9" r="1.8"/><circle fill="{FILL}" cx="8.6" cy="15.4" r="2.7"/><circle {F} cx="8.6" cy="15.4" r="1.3"/>',
    "thunderbird": f'<rect {S} x="3.5" y="8" width="17" height="12" rx="1.5"/><path {S} d="M4,9 L12,14.5 L20,9"/><path {F} d="M1.5,10 Q4,2.5 13,2.6 Q17,2.8 19.5,5 Q14,4.2 10.5,5.8 Q7,7.4 6,11Z"/>',
    "vscode": f'<path {F} d="M17,2.5 L21.5,4.7 V19.3 L17,21.5 L7.5,13 L4,15.8 L2.5,15 V9 L4,8.2 L7.5,11Z"/><path fill="{FILL}" d="M17,7.5 L11,12 L17,16.5Z"/>',
    "spotify": f'<circle {F} cx="12" cy="12" r="9.5"/><path stroke="{FILL}" stroke-width="2" stroke-linecap="round" fill="none" d="M6.5,9 Q12,7 17.5,9.6 M7.2,12.4 Q12,10.9 16.6,13 M7.9,15.6 Q11.8,14.6 15.4,16.2"/>',
    "telegram": f'<path {F} d="M2.5,11.2 L21,3.6 L17.8,20 L12,15.8 L9,19.4 V14.6 L17,7.2 L7.4,13.2Z"/>',
    "obs": f'<circle {F} cx="12" cy="12" r="9.5"/><circle fill="{FILL}" cx="12" cy="7.2" r="2.9"/><circle fill="{FILL}" cx="16.2" cy="14.4" r="2.9"/><circle fill="{FILL}" cx="7.8" cy="14.4" r="2.9"/><circle {F} cx="12" cy="12" r="2"/>',
    "lutris": f'<path {F} d="M5,3 H10 V15 H19 V20 H5Z"/><circle {F} cx="17" cy="7.5" r="3"/>',
    "heroic": f'<path {F} d="M12,2.5 L20.5,5.5 V11.5 Q20.5,18 12,21.5 Q3.5,18 3.5,11.5 V5.5Z"/><path fill="{FILL}" d="M8.5,7 H10.6 V10.9 H13.4 V7 H15.5 V16.5 H13.4 V12.8 H10.6 V16.5 H8.5Z"/>',
    "bottle": f'<path {F} d="M10,2.5 H14 V7.5 Q18,9.5 18,13.5 V20 Q18,21.5 16.5,21.5 H7.5 Q6,21.5 6,20 V13.5 Q6,9.5 10,7.5Z"/><path fill="{FILL}" d="M8,14 H16 V18.5 H8Z"/>',
    "chromium": f'<circle {F} cx="12" cy="12" r="9.5"/><circle fill="{FILL}" cx="12" cy="12" r="5"/><circle {F} cx="12" cy="12" r="3.3"/><path stroke="{FILL}" stroke-width="1.6" d="M12,7 H20.8 M7.7,14.5 L3.3,6.9 M16.3,14.5 L11.9,22"/>',
    "brave": f'<path {F} d="M7,3 H17 L19,5 L20.5,7.5 L18,17 L12,21.5 L6,17 L3.5,7.5 L5,5Z"/><path fill="{FILL}" d="M9,9.5 L11,11 H13 L15,9.5 L14,13.5 L12,15.5 L10,13.5Z"/>',
    "blender": f'<circle {F} cx="13.5" cy="13" r="7"/><circle fill="{FILL}" cx="14" cy="12.6" r="3.8"/><circle {F} cx="14.2" cy="12.4" r="2"/><path {S} d="M2.5,8.5 H9.5 M4.5,13 L8.5,10.5 M12,3.5 L9,8"/>',
    "inkscape": f'<path {F} d="M12,2.5 L21,15 Q21,16.5 19.5,16.5 H17 V20 Q17,21.5 15.5,21.5 Q14,21.5 14,20 V16.5 H11 V18.5 Q11,20 9.5,20 Q8,20 8,18.5 V16.5 H4.5 Q3,16.5 3,15Z"/><path fill="{FILL}" d="M12,5.5 L14.8,9.5 L13,9 L12,10.5 L11,9 L9.2,9.5Z"/>',
    "wave": f'<path {S} d="M3,12 H4 M6,8 V16 M9,5 V19 M12,9 V15 M15,3.5 V20.5 M18,7.5 V16.5 M21,11 V13"/>',
    "grass": f'<path {F} d="M12,2.5 L21,7 V17 L12,21.5 L3,17 V7Z"/><path fill="{FILL}" d="M3.8,7.5 L12,11.6 L20.2,7.5 V9.6 L12,13.7 L3.8,9.6Z"/><path stroke="{FILL}" stroke-width="1.4" d="M12,13.7 V21"/>',
    "bubble": f'<path {F} d="M12,3 Q21,3 21,11 Q21,19 12,19 Q10,19 8,18.3 L3.5,20.5 L4.8,16 Q3,14 3,11 Q3,3 12,3Z"/><path fill="none" stroke="{FILL}" stroke-width="1.6" stroke-dasharray="2.2 1.6" d="M12,5.6 Q18.4,5.6 18.4,11 Q18.4,16.4 12,16.4 Q5.6,16.4 5.6,11 Q5.6,5.6 12,5.6Z"/>',
    "hash": f'<path fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round" d="M9,3.5 L7.5,20.5 M16.5,3.5 L15,20.5 M4,9 H20.5 M3.5,15 H20"/>',
    "gem": f'<path {F} d="M12,2 L19,7 L17.5,17.5 L12,22 L6.5,17.5 L5,7Z"/><path fill="{FILL}" d="M12,4.5 L16.5,8 L12,12.5 Z"/><path stroke="{FILL}" stroke-width="1" d="M12,12.5 L9,18.5"/>',
    "vbox": f'<path {F} d="M12,2.5 L20.5,7 V17 L12,21.5 L3.5,17 V7Z"/><path fill="none" stroke="{FILL}" stroke-width="1.5" stroke-linejoin="round" d="M3.8,7.2 L12,11.6 L20.2,7.2 M12,11.6 V21"/><path fill="{FILL}" d="M6,12.6 L9.6,14.5 V16.4 L6,14.5Z"/>',
    "power": f'<path {S} d="M12,3 V11 M7,6 A8,8 0 1 0 17,6"/>',
}

# (famille, pictogramme) -> noms d'icônes
ICONS = {
    "apps": [
        ("dev", "terminal", ["utilities-terminal", "org.kde.konsole", "konsole", "terminal"]),
        ("dev", "kitty", ["kitty"]),
        ("square:#2f80ed", "vscode", ["code", "com.visualstudio.code", "com.visualstudio.code.oss", "visual-studio-code", "code-oss"]),
        ("dev", "code", ["applications-development"]),
        ("dev", "neovim", ["nvim"]),
        ("dev", "vim", ["gvim", "vim"]),
        ("dev", "help", ["assistant"]),
        ("dev", "window", ["designer"]),
        ("dev", "translate", ["linguist"]),
        ("dev", "dbus", ["qdbusviewer"]),
        ("dev", "chip", ["hwloc"]),
        ("hexagon:#3daee9", "dolphin", ["system-file-manager", "org.kde.dolphin", "dolphin"]),
        ("system", "gear", ["preferences-system", "systemsettings", "org.kde.systemsettings", "configure"]),
        ("system", "install", ["xadupi-install", "calamares", "system-software-install"]),
        ("system", "box", ["org.kde.ark", "ark", "utilities-file-archiver"]),
        ("system", "calc", ["org.kde.kcalc", "accessories-calculator", "kcalc"]),
        ("system", "pie", ["org.kde.filelight", "filelight"]),
        ("system", "pulse", ["utilities-system-monitor", "org.kde.plasma-systemmonitor"]),
        ("system", "search", ["system-search", "krunner"]),
        ("system", "power", ["system-shutdown", "system-log-out"]),
        ("system", "palette", ["kvantum", "preferences-desktop-color", "preferences-desktop-theme"]),
        ("system", "printer", ["cups", "printer"]),
        ("system", "info", ["hwinfo", "help-about"]),
        ("system", "list", ["kmenuedit"]),
        ("system", "disk", ["partitionmanager", "drive-harddisk"]),
        ("system", "bug", ["tools-report-bug", "drkonqi"]),
        ("system", "smile", ["preferences-desktop-emoticons"]),
        ("system", "face", ["preferences-desktop-user-password"]),
        ("system", "key", ["stoken-gui"]),
        ("system", "desktop", ["user-desktop", "desktop"]),
        ("circle:#ff7139", "firefox", ["firefox", "org.mozilla.firefox"]),
        ("web", "globe", ["internet-web-browser", "web-browser"]),
        ("circle:#3b8ff0", "thunderbird", ["thunderbird", "org.mozilla.Thunderbird"]),
        ("web", "mail", ["internet-mail", "mail-client"]),
        ("square:#5865f2", "discord", ["discord", "com.discordapp.Discord", "vesktop", "dev.vencord.Vesktop"]),
        ("circle:#1ed760", "spotify", ["spotify", "spotify-client", "com.spotify.Client"]),
        ("circle:#2aabee", "telegram", ["telegram", "telegram-desktop", "org.telegram.desktop"]),
        ("web", "bag", ["org.kde.discover", "plasmadiscover", "system-software-center", "flatpak-discover"]),
        ("web", "transfer", ["lftp-icon"]),
        ("office", "edit", ["org.kde.kate", "kate", "accessories-text-editor"]),
        ("office", "pen", ["kwrite", "org.kde.kwrite"]),
        ("office", "writer", ["libreoffice-writer"]),
        ("office", "lo", ["libreoffice-main", "libreoffice-startcenter"]),
        ("office", "sheet", ["libreoffice-calc"]),
        ("office", "slides", ["libreoffice-impress"]),
        ("office", "draw", ["libreoffice-draw"]),
        ("office", "math", ["libreoffice-math"]),
        ("office", "base", ["libreoffice-base"]),
        ("office", "book", ["org.kde.okular", "okular", "acroread"]),
        ("media", "cone", ["vlc", "org.videolan.VLC"]),
        ("media", "brush", ["gimp", "org.gimp.GIMP"]),
        ("media", "camera", ["org.kde.spectacle", "spectacle", "applets-screenshooter"]),
        ("media", "picture", ["org.kde.gwenview", "gwenview", "multimedia-photo-viewer"]),
        ("media", "webcam", ["qv4l2"]),
        ("media", "film", ["qvidcap"]),
        ("circle:#1b6fb8", "steam", ["steam", "com.valvesoftware.Steam"]),
        ("circle:#dcdce4", "obs", ["obs", "com.obsproject.Studio"]),
        ("circle:#ff9900", "lutris", ["lutris", "net.lutris.Lutris"]),
        ("hexagon:#1f87d6", "heroic", ["heroic", "com.heroicgameslauncher.hgl"]),
        ("square:#7b68ee", "bottle", ["bottles", "com.usebottles.bottles"]),
        ("circle:#4c8bf5", "chromium", ["chromium", "org.chromium.Chromium", "google-chrome", "com.google.Chrome"]),
        ("circle:#fb542b", "brave", ["brave-browser", "brave", "com.brave.Browser"]),
        ("square:#e94e8a", "brush", ["krita", "org.kde.krita"]),
        ("circle:#f5792a", "blender", ["blender", "org.blender.Blender"]),
        ("square:#e8e8e8", "inkscape", ["inkscape", "org.inkscape.Inkscape"]),
        ("square:#4d9fd6", "film", ["kdenlive", "org.kde.kdenlive"]),
        ("square:#3b6eea", "wave", ["audacity", "org.audacityteam.Audacity"]),
        ("square:#62b47a", "grass", ["prismlauncher", "org.prismlauncher.PrismLauncher", "minecraft-launcher"]),
        ("circle:#3a76f0", "bubble", ["signal-desktop", "org.signal.Signal"]),
        ("square:#e01e5a", "hash", ["slack", "com.slack.Slack"]),
        ("hexagon:#8b5cf6", "gem", ["obsidian", "md.obsidian.Obsidian"]),
        ("square:#2f6fd0", "vbox", ["virtualbox", "VirtualBox", "virtualboxvm", "VirtualBoxVM",
                                     "org.virtualbox.VirtualBox", "virtualbox-vm", "virtualbox-ose"]),
        ("game", "game", ["applications-games", "input-gaming"]),
    ],
    "places": [
        ("place", "", ["folder", "inode-directory", "folder-open"]),
        ("place", "home", ["user-home", "folder-home"]),
        ("place", "desktop", ["folder-desktop"]),
        ("place", "doc", ["folder-documents", "folder-text"]),
        ("place", "download", ["folder-download", "folder-downloads"]),
        ("place", "music", ["folder-music", "folder-sound"]),
        ("place", "picture", ["folder-pictures", "folder-images"]),
        ("place", "video", ["folder-videos", "folder-video"]),
        ("place", "code", ["folder-development", "folder-code"]),
        ("system", "trash", ["user-trash"]),
        ("system", "trashfull", ["user-trash-full"]),
    ],
    "status": [
        ("warning", "@cat", ["dialog-warning", "data-warning", "emblem-warning", "dialog-warning-symbolic",
                             "security-medium", "state-warning", "task-attention"]),
        ("octagon:#ff4545", "@cat", ["dialog-error", "error", "data-error", "emblem-error", "state-error",
                                     "security-low", "task-reject"]),
        ("circle:#29d3ff", "@cat", ["dialog-information", "data-information", "emblem-information",
                                    "state-information", "help-about"]),
        ("circle:#b48cff", "@cat", ["dialog-question", "emblem-question", "help-contextual"]),
    ],
}

SHAPES = {
    "square":   '<rect x="7" y="7" width="50" height="50" rx="11"/>',
    "circle":   '<circle cx="32" cy="32" r="26"/>',
    "hexagon":  '<path d="M32,5.5 Q34,5.5 35.8,6.5 L54.2,17.2 Q56,18.3 56,20.5 V43.5 Q56,45.7 54.2,46.8 L35.8,57.5 Q34,58.5 32,58.5 Q30,58.5 28.2,57.5 L9.8,46.8 Q8,45.7 8,43.5 V20.5 Q8,18.3 9.8,17.2 L28.2,6.5 Q30,5.5 32,5.5Z"/>',
    "folder":   '<path d="M5,15 Q5,11 9,11 H24 L29,16 H55 Q59,16 59,20 V50 Q59,54 55,54 H9 Q5,54 5,50Z"/>',
    "octagon":  '<path d="M22,6 H42 L58,22 V42 L42,58 H22 L6,42 V22Z"/>',
    "triangle": '<path d="M32,6 Q35,6 36.7,9 L59,49 Q60.5,53.5 56,54.5 H8 Q3.5,53.5 5,49 L27.3,9 Q29,6 32,6Z"/>',
}
# zone du pictogramme (x, y, échelle) selon la forme
SLOT = {"square": (20, 20, 1.0), "circle": (20, 20, 1.0), "hexagon": (20, 20, 1.0),
        "folder": (20, 23, 1.0), "octagon": (20, 21, 1.0), "triangle": (19, 25, 1.08)}


def cat_png(color, size):
    """Silhouette du chat (logo fourni) recolorée, en PNG base64."""
    from PIL import Image
    src = Image.open(os.path.join(ASSETS, "logo-noir.webp")).convert("RGBA")
    a = src.split()[3]; bb = a.getbbox()
    a = a.crop(bb); w, h = a.size; side = max(w, h)
    sq = Image.new("L", (side, side), 0); sq.paste(a, ((side - w) // 2, (side - h) // 2))
    sq = sq.resize((size, size), Image.LANCZOS)
    im = Image.new("RGBA", (size, size), color); im.putalpha(sq)
    buf = io.BytesIO(); im.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()


def icon(fam, glyph):
    shape, col = fam.split(':') if ':' in fam else FAM[fam]
    sh = SHAPES[shape]
    x, y, sc = SLOT[shape]
    if glyph == "@cat":
        g = f'<image x="{x-4}" y="{y-5}" width="34" height="34" href="data:image/png;base64,{cat_png((26,16,6,255), 128)}"/>'
    elif glyph:
        g = f'<g transform="translate({x},{y}) scale({sc})">{G[glyph]}</g>'
    else:
        g = ""
    glyph_svg = g.replace(f'"{FILL}"', f'"{col}"')   # détails creusés = couleur de la plaque
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
<defs><filter id="g" x="-25%" y="-25%" width="150%" height="150%"><feGaussianBlur stdDeviation="2.2"/></filter></defs>
<g fill="{col}" opacity="0.7" filter="url(#g)">{sh}</g>
<g fill="{col}">{sh}</g>
{glyph_svg}
</svg>
"""


def logo_svg(name):
    """Icône du menu : le logo fourni, tel quel (blanc pour thème sombre)."""
    from PIL import Image
    im = Image.open(os.path.join(ASSETS, name)).convert("RGBA")
    im = im.crop(im.split()[3].getbbox()); w, h = im.size; side = max(w, h)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0)); sq.paste(im, ((side - w) // 2, (side - h) // 2))
    sq = sq.resize((256, 256), Image.LANCZOS)
    if name == "logo-blanc.webp":  # teinte ambre XadupiOS
        lum = sq.convert("L"); a = sq.split()[3]
        sq = Image.new("RGBA", sq.size, (255, 176, 0, 0))
        sq.putalpha(Image.composite(lum, Image.new("L", lum.size, 0), a))
    buf = io.BytesIO(); sq.save(buf, "PNG")
    b = base64.b64encode(buf.getvalue()).decode()
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><image x="2" y="2" width="60" height="60" href="data:image/png;base64,{b}"/></svg>\n'


def trace_logo(name="logo-blanc.webp", res=512, eps=0.9):
    """Vectorise la silhouette du logo (contours de l'alpha) -> chemin SVG 64x64.
    Marching squares + simplification Douglas-Peucker + lissage par courbes."""
    import numpy as np
    from PIL import Image
    im = Image.open(os.path.join(ASSETS, name)).convert("RGBA")
    a = im.split()[3]; a = a.crop(a.getbbox()); w, h = a.size; side = max(w, h)
    sq = Image.new("L", (side, side), 0); sq.paste(a, ((side - w) // 2, (side - h) // 2))
    m = np.array(sq.resize((res, res), Image.LANCZOS)) > 127
    m = np.pad(m, 1)
    H, W = m.shape
    # segments de bord entre pixels (orientés : intérieur à gauche)
    nxt = {}
    for y in range(H - 1):
        row, row2 = m[y], m[y + 1]
        for x in np.nonzero(row != row2)[0]:
            if row[x]: nxt[(x + 1, y + 1)] = (x, y + 1)
            else: nxt[(x, y + 1)] = (x + 1, y + 1)
    for x in range(W - 1):
        col, col2 = m[:, x], m[:, x + 1]
        for y in np.nonzero(col != col2)[0]:
            if col[y]: nxt[(x + 1, y)] = (x + 1, y + 1)
            else: nxt[(x + 1, y + 1)] = (x + 1, y)
    def dp(pts):
        if len(pts) < 3: return pts
        P = np.array(pts, float); A, B = P[0], P[-1]; d = B - A; n = np.hypot(*d) or 1
        dist = np.abs(d[0] * (P[:, 1] - A[1]) - d[1] * (P[:, 0] - A[0])) / n
        i = int(dist.argmax())
        if dist[i] > eps: return dp(pts[:i + 1])[:-1] + dp(pts[i:])
        return [pts[0], pts[-1]]
    paths = []
    while nxt:
        start = next(iter(nxt)); loop = [start]; p = nxt.pop(start)
        while p != start and p in nxt:
            loop.append(p); p = nxt.pop(p)
        if len(loop) < 8: continue
        half = len(loop) // 2
        s = dp(loop[:half + 1])[:-1] + dp(loop[half:] + [loop[0]])[:-1]
        k = 60.0 / res; o = 2 - k   # zone 2..62
        q = [((x - 1) * k + 2, (y - 1) * k + 2) for x, y in s]
        mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        d = "M%.2f,%.2f" % mid(q[-1], q[0])
        for i in range(len(q)):
            mp = mid(q[i], q[(i + 1) % len(q)])
            d += "Q%.2f,%.2f %.2f,%.2f" % (*q[i], *mp)
        paths.append(d + "Z")
    return "".join(paths)


def logo_vector(cls="ColorScheme-HighlightedText", color="#ffb000"):
    """Logo du menu démarrer en vecteur, couleur = accent du thème KDE."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<style id="current-color-scheme" type="text/css">.{cls} {{ color:{color}; }}</style>'
            f'<path class="{cls}" style="fill:currentColor" fill-rule="evenodd" d="{trace_logo()}"/></svg>\n')


def main():
    import shutil
    shutil.rmtree(OUT, ignore_errors=True)
    n = 0
    dirs = []
    for ctx, entries in ICONS.items():
        d = os.path.join(OUT, "scalable", ctx); os.makedirs(d, exist_ok=True); dirs.append(ctx)
        for fam, glyph, names in entries:
            svg = icon(fam, glyph)
            for name in names:
                open(os.path.join(d, name + ".svg"), "w").write(svg); n += 1
    # menu démarrer : logo blanc (panneau sombre) ; version noire pour fonds clairs
    d = os.path.join(OUT, "scalable", "apps")
    white = logo_vector()                               # suit l'accent du thème
    black = logo_vector("ColorScheme-Text", "#232629")  # pour fonds clairs
    for name in ["start-here", "start-here-kde", "start-here-kde-plasma", "distributor-logo", "xadupios"]:
        open(os.path.join(d, name + ".svg"), "w").write(white); n += 1
    for name in ["start-here-light", "xadupios-dark", "distributor-logo-light"]:
        open(os.path.join(d, name + ".svg"), "w").write(black); n += 1
    sec = "".join(f"""
[scalable/{c}]
Size=64
MinSize=16
MaxSize=512
Context={ {'apps':'Applications','places':'Places','status':'Status'}[c] }
Type=Scalable
""" for c in dirs)
    open(os.path.join(OUT, "index.theme"), "w").write(f"""[Icon Theme]
Name=Xadupi
Comment=Icônes XadupiOS : plaques néon, pictogrammes sombres
Inherits=breeze-dark,hicolor
Directories={",".join("scalable/" + c for c in dirs)}
FollowsColorScheme=true
{sec}""")
    print(n, "icônes écrites dans", os.path.normpath(OUT))
    # Variante « Xadupi-Slot » : icônes Slot-Dark partout, sauf menu démarrer et alertes (les nôtres)
    out2 = os.path.join(os.path.dirname(OUT), "Xadupi-Slot")
    shutil.rmtree(out2, ignore_errors=True)
    shutil.copytree(os.path.join(OUT, "scalable", "status"), os.path.join(out2, "scalable", "status"))
    os.makedirs(os.path.join(out2, "scalable", "apps"))
    for name in ["start-here", "start-here-kde", "start-here-kde-plasma", "start-here-kde-symbolic",
                 "start-here-symbolic", "start-here-kde-plasma-symbolic", "distributor-logo",
                 "xadupios", "start-here-light", "xadupios-dark", "distributor-logo-light",
                 "xadupi-install", "calamares", "virtualbox", "VirtualBox", "virtualboxvm",
                 "VirtualBoxVM", "org.virtualbox.VirtualBox", "virtualbox-vm", "virtualbox-ose"]:
        src = os.path.join(OUT, "scalable", "apps", name.replace("-symbolic", "") + ".svg")
        shutil.copy(src, os.path.join(out2, "scalable", "apps", name + ".svg"))
    open(os.path.join(out2, "index.theme"), "w").write(f"""[Icon Theme]
Name=Xadupi-Slot
Comment=Slot-Dark (L4ki, GPL-3) + logo et alertes XadupiOS
Inherits=Slot-Dark-Icons,breeze-dark,hicolor
Directories=scalable/apps,scalable/status
FollowsColorScheme=true
{sec}""".replace("[scalable/places]", "[unused-places]"))
    print("variante Xadupi-Slot écrite")
    import subprocess, sys as _s
    subprocess.run([_s.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-pkg-icons.py")], check=True)
    subprocess.run([_s.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make-settings-icon.py")], check=True)


if __name__ == "__main__":
    main()
