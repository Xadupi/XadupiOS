#!/usr/bin/env python3
"""Thèmes GTK 3/4 de XadupiOS : Breeze (ou Breeze-Dark) + formes du style XadupiOS.
Les couleurs viennent du schéma KDE actif (colors.css écrit par KDE, noms *_breeze),
donc un seul thème GTK par style suffit pour toutes les couleurs d'accent.
  XadupiTerminal      : bords nets, liserés d'accent (tous les thèmes Terminal)
  XadupiModerneClair  : arrondi, bouton principal plein en accent (base Breeze)
  XadupiModerneSombre : idem, base Breeze-Dark
Appliqués par xadupi-theme (module gtkconfig de KDE).
Usage : python3 scripts/make-gtk-themes.py
"""
from pathlib import Path

R = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share/themes"
ACC = "@theme_button_decoration_focus_breeze"
FG = "@theme_button_foreground_normal_breeze"
BTN = "@theme_button_background_normal_breeze"
SEL = "@theme_selected_bg_color_breeze"
SELFG = "@theme_selected_fg_color_breeze"
BASE = "@theme_base_color_breeze"
BRD = "@borders_breeze"

TERMINAL = f"""
/* ---- XadupiOS Terminal : bords nets, liserés d'accent ---- */
button, entry, spinbutton, combobox button, dropdown > button, popover > contents, popover.background > contents,
menu, .menu, .context-menu, tooltip, tooltip.background, notebook > header > tabs > tab, scale trough, progressbar trough,
progressbar progress, list, listview, treeview.view, frame > border, scrolledwindow > undershoot, switch, switch slider {{
  border-radius: 0;
}}
button {{
  border: 1px solid alpha({ACC}, 0.75); background-image: none; background-color: {BTN};
  box-shadow: none; color: {FG};
}}
button:hover {{ border-color: {ACC}; background-color: alpha({ACC}, 0.14); color: {ACC}; }}
button:active, button:checked {{ border-color: {ACC}; background-color: alpha({ACC}, 0.28); color: {ACC}; }}
button:disabled {{ border-color: alpha({ACC}, 0.3); }}
button.suggested-action, button.default, dialog .dialog-action-area button.default {{
  border-color: {ACC}; background-color: alpha({ACC}, 0.30); color: {ACC}; font-weight: bold;
}}
button.destructive-action {{ border-color: @error_color_breeze; color: @error_color_breeze; background-color: alpha(@error_color_breeze, 0.15); }}
button.flat:not(:hover):not(:checked):not(:active), headerbar button:not(:hover):not(:checked):not(:active),
.titlebar button:not(:hover):not(:checked):not(:active), toolbar button:not(:hover):not(:checked):not(:active),
placessidebar button:not(:hover), .path-bar button:not(:hover):not(:checked) {{
  border-color: transparent; background-color: transparent;
}}
entry, spinbutton:not(.vertical), textview border {{
  border: 1px solid alpha({ACC}, 0.45); background-color: {BASE}; box-shadow: none;
}}
entry:focus, entry:focus-within, spinbutton:focus, spinbutton:focus-within {{ border-color: {ACC}; box-shadow: none; outline: none; }}
check, radio {{ border: 1px solid {ACC}; background-image: none; background-color: {BASE}; box-shadow: none; }}
check {{ border-radius: 0; }}
check:checked, radio:checked {{ background-color: {ACC}; color: {BASE}; }}
scale trough, progressbar trough {{ background-color: alpha({ACC}, 0.18); }}
scale highlight, progressbar progress {{ background-color: {ACC}; border-radius: 0; }}
scale slider {{ border-radius: 0; border: 1px solid {ACC}; background-color: {BTN}; }}
switch {{ border: 1px solid alpha({ACC}, 0.7); }}
switch:checked {{ background-color: alpha({ACC}, 0.45); }}
switch slider {{ background-color: {ACC}; border: none; }}
row:selected, treeview.view:selected, list row:selected, listview > row:selected, iconview:selected, placessidebar row:selected,
.view:selected, .view text selection, entry selection, textview text selection {{
  background-color: {SEL}; color: {SELFG}; box-shadow: inset 0 0 0 1px alpha({ACC}, 0.7);
}}
notebook > header > tabs > tab:checked {{ box-shadow: inset 0 -2px {ACC}; color: {ACC}; }}
popover > contents, popover.background > contents, menu, .menu, .context-menu, tooltip.background {{
  border: 1px solid alpha({ACC}, 0.7); box-shadow: none;
}}
menuitem:hover, popover modelbutton:hover, popover row:hover {{ background-color: {SEL}; color: {SELFG}; }}
"""

MODERNE = f"""
/* ---- XadupiOS Moderne : arrondi, accent plein ---- */
button, combobox button, dropdown > button, spinbutton, entry {{ border-radius: 7px; }}
button {{ background-image: none; box-shadow: 0 1px 1px alpha(black, 0.06); border: 1px solid {BRD}; background-color: {BTN}; color: {FG}; }}
button:hover {{ background-color: shade({BTN}, 0.96); }}
button:active, button:checked {{ background-color: shade({BTN}, 0.90); }}
button.suggested-action, button.default, dialog .dialog-action-area button.default {{
  background-color: {ACC}; border-color: {ACC}; color: white;
}}
button.suggested-action:hover, button.default:hover {{ background-color: shade({ACC}, 1.08); }}
button.flat:not(:hover):not(:checked):not(:active), headerbar button:not(:hover):not(:checked):not(:active),
toolbar button:not(:hover):not(:checked):not(:active), .path-bar button:not(:hover):not(:checked) {{
  border-color: transparent; background-color: transparent; box-shadow: none;
}}
entry, spinbutton:not(.vertical) {{ background-color: {BASE}; border: 1px solid {BRD}; box-shadow: none; }}
entry:focus, entry:focus-within {{ border-color: {ACC}; box-shadow: 0 0 0 3px alpha({ACC}, 0.30); outline: none; }}
check {{ border-radius: 4px; }}
check:checked, radio:checked {{ background-color: {ACC}; border-color: {ACC}; color: white; }}
scale highlight, progressbar progress {{ background-color: {ACC}; }}
scale slider {{ background-color: white; border: 1px solid {BRD}; box-shadow: 0 1px 2px alpha(black, 0.25); }}
switch:checked {{ background-color: {ACC}; }}
row:selected, treeview.view:selected, list row:selected, listview > row:selected, placessidebar row:selected, .view:selected {{
  background-color: {ACC}; color: white; border-radius: 6px;
}}
popover > contents, popover.background > contents, menu, .menu, .context-menu {{ border-radius: 10px; }}
menuitem:hover, popover modelbutton:hover {{ background-color: {ACC}; color: white; border-radius: 5px; }}
"""

THEMES = {"XadupiTerminal": ("Breeze-Dark", TERMINAL, True),
          "XadupiModerneClair": ("Breeze", MODERNE, False),
          "XadupiModerneSombre": ("Breeze-Dark", MODERNE, True)}

for name, (base, css, dark) in THEMES.items():
    d = R / name
    for v in ("gtk-3.0", "gtk-4.0"):
        (d / v).mkdir(parents=True, exist_ok=True)
        (d / v / "gtk.css").write_text(f'@import url("/usr/share/themes/{base}/{v}/gtk.css");\n' + css)
    # GTK 2 (vieilles applis) : celui de Breeze
    (d / "index.theme").write_text(f"""[Desktop Entry]
Type=X-GNOME-Metatheme
Name={name}
Comment=Thème GTK XadupiOS ({'sombre' if dark else 'clair'}), basé sur {base}
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme={name}
""")
    print("ok", name)
