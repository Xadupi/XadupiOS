#!/usr/bin/env python3
"""Génère le thème Kvantum XadupiTerminal (ambre) : SVG + kvconfig.
Tous les éléments ont le même style : fond sombre, fin liseré ambre, coins biseautés.
Les variantes de couleur sont ensuite produites par make-themes.py (décalage de teinte).
Usage : python3 scripts/make-kvantum.py && python3 scripts/make-themes.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share/Kvantum/XadupiTerminal"

# Palette (les teintes ambre sont recolorées dans les variantes)
BG0, BG1, BG2 = "#0e0e0e", "#141414", "#1a1a1a"
HOV = "#262014"          # survol : noir teinté ambre
SEL = "#3a2a08"          # sélection douce
AMB, AMB2, AMBD = "#ffb000", "#e8901a", "#6e5028"
TXT = "#ece2d0"          # texte principal (blanc chaud, moins d'orange)
TXTD = "#968c78"         # texte désactivé
INK = "#0e0e0e"

parts = []
X = [0]  # position horizontale courante (évite les chevauchements)


def place(w, h):
    x = X[0]; X[0] += w + 4
    return x, 0


def frame(name, fill, border, fw=5, bev=2, bw=1, interior=True):
    """Cadre 9 parties + intérieur. fill/border None = rien. Coins biseautés de `bev` px."""
    S = 20
    x0, _ = place(fw * 2 + S, fw * 2 + S)

    def g(suffix, dx, dy, w, h, body):
        base = f'<rect width="{w}" height="{h}" fill="none"/>'
        parts.append(f'<g id="{name}{suffix}" transform="translate({x0 + dx},{dy})">{base}{body}</g>')

    def rect(w, h, col, x=0, y=0):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>' if col else ""

    fb = f'<rect width="{fw}" height="{fw}" fill="none"/>'
    # bords
    g("-top", fw, 0, S, fw, rect(S, fw, fill) + rect(S, bw, border))
    g("-bottom", fw, fw + S, S, fw, rect(S, fw, fill) + rect(S, bw, border, 0, fw - bw))
    g("-left", 0, fw, fw, S, rect(fw, S, fill) + rect(bw, S, border))
    g("-right", fw + S, fw, fw, S, rect(fw, S, fill) + rect(bw, S, border, fw - bw))
    # coins (biseau de `bev` px)
    b = min(bev, fw)

    def corner(rot):
        # coin haut-gauche dessiné puis tourné
        pts_fill = f"{b},0 {fw},0 {fw},{fw} 0,{fw} 0,{b}"
        body = f'<rect width="{fw}" height="{fw}" fill="none"/>'
        if fill:
            body += f'<polygon points="{pts_fill}" fill="{fill}"/>'
        if border:
            body += (f'<polygon points="{b},0 {fw},0 {fw},{bw} {b + bw * 0.42},{bw} {bw},{b + bw * 0.42} {bw},{fw} 0,{fw} 0,{b}" '
                     f'fill="{border}"/>')
        c = fw / 2
        return f'<g transform="rotate({rot} {c} {c})">{body}</g>'

    g("-topleft", 0, 0, fw, fw, corner(0))
    g("-topright", fw + S, 0, fw, fw, corner(90))
    g("-bottomright", fw + S, fw + S, fw, fw, corner(180))
    g("-bottomleft", 0, fw + S, fw, fw, corner(270))
    if interior:
        g("", fw, fw, S, S, rect(S, S, fill) if fill else f'<rect width="{S}" height="{S}" fill="none"/>')


def states(base, spec, **kw):
    """spec : {état: (fond, bordure)}"""
    for st, (fill, border) in spec.items():
        frame(f"{base}-{st}", fill, border, **kw)


def arrow(direction, st, col):
    x0, _ = place(10, 10)
    pts = {"down": "1,3 9,3 5,8", "up": "1,7 9,7 5,2", "left": "7,1 7,9 2,5", "right": "3,1 3,9 8,5"}[direction]
    parts.append(f'<g id="arrow-{direction}-{st}" transform="translate({x0},20)">'
                 f'<rect width="10" height="10" fill="none"/><polygon points="{pts}" fill="{col}"/></g>')


def indicator(idname, body, size=16):
    x0, _ = place(size, size)
    parts.append(f'<g id="{idname}" transform="translate({x0},40)"><rect width="{size}" height="{size}" fill="none"/>{body}</g>')


def bevel_box(fill, border, s=16, b=3):
    p = f"{b},0.5 {s - .5},0.5 {s - .5},{s - b} {s - b},{s - .5} 0.5,{s - .5} 0.5,{b}"
    return f'<polygon points="{p}" fill="{fill}" stroke="{border}" stroke-width="1"/>'


# ------------------------------------------------------------------ éléments
st_btn = {"normal": (BG2, AMB2), "focused": (HOV, AMB), "pressed": (SEL, AMB),
          "toggled": (SEL, AMB), "disabled": (BG1, AMBD)}
states("button", st_btn)
states("combo", st_btn)
# boutons d'outils (barres d'outils, fil d'Ariane Dolphin) : plats, cadre au survol
states("tbutton", {"focused": (HOV, AMB2), "pressed": (SEL, AMB), "toggled": (SEL, AMB2)})
states("lineedit", {"normal": (BG0, AMBD), "focused": (BG0, AMB), "disabled": (BG1, "#3a3020")})
# menus : cadre ambre collé au bord (pas d'ombre décalée)
states("menu", {"normal": (BG1, AMB2)}, fw=3, bev=3)
states("menuitem", {"focused": (SEL, AMB2), "pressed": (SEL, AMB), "toggled": (SEL, AMB)}, fw=3, bev=2)
states("menubaritem", {"focused": (HOV, AMB2), "pressed": (SEL, AMB), "toggled": (SEL, AMB)}, fw=3, bev=2)
# listes / barre latérale des Paramètres / vues Dolphin
states("itemview", {"focused": (HOV, None), "pressed": (SEL, AMB2), "toggled": (SEL, AMB2)}, fw=3, bev=2)
# onglets
states("tab", {"normal": (BG1, AMBD), "focused": (HOV, AMB2), "toggled": (SEL, AMB), "disabled": (BG1, "#3a3020")}, fw=4, bev=3)
states("tabframe", {"normal": (BG1, AMBD)}, fw=3, bev=3)
# barres de progression
states("progress", {"normal": (BG0, AMBD)}, fw=3, bev=2)
states("progress-pattern", {"normal": (AMB2, AMB)}, fw=2, bev=1)
# curseurs (sliders) : rainure + partie remplie
states("slider", {"normal": (BG0, AMBD), "toggled": (AMB2, AMB), "focused": (BG0, AMB2), "disabled": (BG1, "#3a3020")}, fw=2, bev=1)
# ascenseurs
states("scrollbargroove", {"normal": (BG0, None)}, fw=2, bev=1)
states("scrollbarslider", {"normal": (AMBD, None), "focused": (AMB2, None), "pressed": (AMB, None),
                           "disabled": ("#2a2418", None)}, fw=2, bev=2)
# en-têtes de colonnes, cadres, infobulles, barre d'état
states("header", {"normal": (BG1, None), "focused": (HOV, None), "pressed": (SEL, None), "toggled": (BG1, None)}, fw=2, bev=0)
states("group", {"normal": (None, AMBD)}, fw=3, bev=3)
states("common", {"normal": (None, AMBD), "focused": (None, AMB2)}, fw=2, bev=2)
states("tooltip", {"normal": (BG1, AMB2)}, fw=3, bev=2)
states("toolbar", {"normal": (BG1, None)}, fw=2, bev=0)
states("dock", {"normal": (BG1, AMBD)}, fw=2, bev=2)
states("splitter", {"normal": (None, None), "focused": (AMBD, None)}, fw=1, bev=0)

# flèches
for d in ("up", "down", "left", "right"):
    for st, col in {"normal": AMB2, "focused": AMB, "pressed": AMB, "toggled": AMB, "disabled": AMBD}.items():
        arrow(d, st, col)

# poignée de slider : losange biseauté
for st, (f, b) in {"normal": (BG2, AMB2), "focused": (HOV, AMB), "pressed": (AMB2, AMB), "disabled": (BG1, AMBD)}.items():
    indicator(f"slidercursor-{st}", bevel_box(f, b, 16, 5))

# cases à cocher / boutons radio
CHECK = f'<path d="M4,8.5 L7,11.5 L12.5,5" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="square"/>'
for st, (f, b) in {"normal": (BG0, AMB2), "focused": (HOV, AMB), "pressed": (SEL, AMB), "disabled": (BG1, AMBD)}.items():
    indicator(f"checkbox-{st}", bevel_box(f, b))
    indicator(f"checkbox-checked-{st}", bevel_box(AMB if st != "disabled" else AMBD, b) + CHECK)
    indicator(f"checkbox-tristate-{st}", bevel_box(f, b) + f'<rect x="4" y="7" width="8" height="2.2" fill="{AMB}"/>')
    indicator(f"radio-{st}", f'<circle cx="8" cy="8" r="7" fill="{f}" stroke="{b}"/>')
    indicator(f"radio-checked-{st}", f'<circle cx="8" cy="8" r="7" fill="{f}" stroke="{b}"/><circle cx="8" cy="8" r="3.6" fill="{AMB if st != "disabled" else AMBD}"/>')

# grip / séparateurs
indicator("menu-separator", f'<rect y="7" width="16" height="1" fill="{AMBD}"/>')
indicator("separator", f'<rect y="7" width="16" height="1" fill="{AMBD}"/>')

svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="60">\n%s\n</svg>\n' % (X[0], "\n".join(parts))

KV = f"""[%General]
author=XadupiOS
comment=Style console de labo : fond sombre, liseré ambre, coins biseautés
composite=true
translucent_windows=true
blurring=true
popup_blurring=true
reduce_window_opacity=30
reduce_menu_opacity=20
opaque=kaffeine,kmplayer,subtitlecomposer,kdenlive,vlc,avidemux,avidemux2_qt4,avidemux3_qt4,avidemux3_qt5,kamoso,QtCreator,VirtualBox,VirtualBoxVM,trojita,dragon,digikam,lyx,obs,steam,gimp,krita,mpv,calamares
menu_shadow_depth=0
tooltip_shadow_depth=0
submenu_overlap=0
spread_menuitems=false
spread_header=true
menu_separator_height=7
x11drag=menubar_and_primary_toolbar
respect_DE=true
animate_states=true
no_inactiveness=false
left_tabs=false
joined_inactive_tabs=false
attach_active_tab=true
center_doc_tabs=false
tab_button_extra_margin=4
scroll_width=8
scroll_min_extent=40
scroll_arrows=false
transient_scrollbar=false
slider_width=4
slider_handle_width=16
slider_handle_length=16
progressbar_thickness=8
combo_as_lineedit=true
combo_menu=true
square_combo_button=false
hide_combo_checkboxes=true
tree_branch_line=true
fill_rubberband=false
groupbox_top_label=true
button_contents_shift=false
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=22
layout_spacing=4
layout_margin=6
dialog_button_layout=0
merge_menubar_with_toolbar=false
check_size=16
tooltip_delay=500

[GeneralColors]
window.color=#141414
base.color=#0e0e0e
alt.base.color=#161412
button.color=#1a1a1a
light.color=#2a2a2a
mid.light.color=#222222
dark.color=#0a0a0a
mid.color=#1a1a1a
highlight.color=#6a4708
inactive.highlight.color=#5a3c14
text.color={TXT}
window.text.color={TXT}
button.text.color={TXT}
disabled.text.color={TXTD}
tooltip.text.color={TXT}
highlight.text.color=#ffd060
link.color=#4fc3f7
link.visited.color=#8fd36a
progress.indicator.text.color={TXT}

[Hacks]
transparent_dolphin_view=false
respect_darkness=true
force_size_grip=false
iconless_pushbutton=false
iconless_menu=false
disabled_icon_opacity=60
lxqtmainmenu_iconsize=22
normal_default_pushbutton=true
single_top_toolbar=true
tint_on_mouseover=0
no_selection_tint=false
transparent_arrow_button=true
middle_click_scroll=false
kcapacitybar_as_progressbar=true

[PanelButtonCommand]
frame=true
frame.element=button
interior=true
interior.element=button
frame.top=5
frame.bottom=5
frame.left=5
frame.right=5
indicator.element=arrow
indicator.size=10
text.normal.color={TXT}
text.focus.color={AMB}
text.press.color={AMB}
text.toggle.color={AMB}
text.disabled.color={TXTD}
text.bold=false
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4
min_width=+0.3font
min_height=+0.3font

[PanelButtonTool]
inherits=PanelButtonCommand

[ToolbarButton]
frame=true
frame.element=tbutton
interior=true
interior.element=tbutton
frame.top=5
frame.bottom=5
frame.left=5
frame.right=5
indicator.element=arrow
indicator.size=10
text.normal.color={TXT}
text.focus.color={AMB}
text.press.color={AMB}
text.toggle.color={AMB}
text.margin.top=2
text.margin.bottom=2
text.margin.left=3
text.margin.right=3

[Dock]
inherits=PanelButtonCommand
frame.element=dock
interior.element=dock
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.normal.color={TXT}

[DockTitle]
inherits=PanelButtonCommand
frame=false
interior=false
text.normal.color={AMB}
text.bold=true

[IndicatorSpinBox]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=arrow
indicator.size=8

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=radio
text.normal.color={TXT}
text.focus.color={AMB}

[CheckBox]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=checkbox
text.normal.color={TXT}
text.focus.color={AMB}

[Focus]
frame=false

[GenericFrame]
frame=true
interior=false
frame.element=common
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[TabFrame]
frame=true
frame.element=tabframe
interior=true
interior.element=tabframe
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3

[GroupBox]
frame=true
frame.element=group
interior=false
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.normal.color={AMB}
text.bold=true

[Tab]
inherits=PanelButtonCommand
frame.element=tab
interior.element=tab
frame.top=4
frame.bottom=4
frame.left=4
frame.right=4
text.normal.color={TXTD}
text.focus.color={TXT}
text.toggle.color={AMB}
text.margin.left=8
text.margin.right=8

[TreeExpander]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=arrow
indicator.size=8

[HeaderSection]
inherits=PanelButtonCommand
frame.element=header
interior.element=header
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.normal.color={AMB}
text.focus.color={AMB}
text.bold=false

[SizeGrip]
indicator.element=resize-grip

[Toolbar]
inherits=PanelButtonCommand
frame.element=toolbar
interior.element=toolbar
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.normal.color={TXT}

[Slider]
inherits=PanelButtonCommand
frame.element=slider
interior.element=slider
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
focusFrame=false

[SliderCursor]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=slidercursor

[Progressbar]
inherits=PanelButtonCommand
frame.element=progress
interior.element=progress
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.normal.color={TXT}
text.bold=false

[ProgressbarContents]
inherits=PanelButtonCommand
frame=true
frame.element=progress-pattern
interior.element=progress-pattern
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[ItemView]
inherits=PanelButtonCommand
frame.element=itemview
interior.element=itemview
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.normal.color={TXT}
text.focus.color={TXT}
text.press.color={AMB}
text.toggle.color={AMB}
text.margin.top=2
text.margin.bottom=2
min_height=+0.2font

[Splitter]
interior.element=splitter
frame=false
indicator.size=0

[Scrollbar]
inherits=PanelButtonCommand
indicator.element=arrow
indicator.size=8

[ScrollbarGroove]
inherits=PanelButtonCommand
frame.element=scrollbargroove
interior.element=scrollbargroove
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[ScrollbarSlider]
inherits=PanelButtonCommand
frame.element=scrollbarslider
interior.element=scrollbarslider
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[LineEdit]
frame=true
frame.element=lineedit
interior=true
interior.element=lineedit
frame.top=5
frame.bottom=5
frame.left=5
frame.right=5
text.margin.left=2
text.margin.right=2

[DropDownButton]
inherits=PanelButtonCommand
indicator.element=arrow

[ComboBox]
inherits=PanelButtonCommand
frame.element=combo
interior.element=combo
indicator.element=arrow

[Menu]
frame=true
frame.element=menu
interior=true
interior.element=menu
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.normal.color={TXT}

[MenuItem]
inherits=PanelButtonCommand
frame=true
frame.element=menuitem
interior.element=menuitem
indicator.element=arrow
indicator.size=8
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.normal.color={TXT}
text.focus.color={AMB}
text.press.color={AMB}
text.margin.top=1
text.margin.bottom=1
text.margin.left=4
text.margin.right=4
min_height=+0font

[MenuBar]
inherits=PanelButtonCommand
frame=false
interior=false

[MenuBarItem]
inherits=PanelButtonCommand
frame.element=menubaritem
interior.element=menubaritem
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.normal.color={TXT}
text.focus.color={AMB}
text.margin.top=2
text.margin.bottom=2
text.margin.left=6
text.margin.right=6

[TitleBar]
inherits=PanelButtonCommand
frame=false
interior=false
text.normal.color={AMB}

[StatusBar]
inherits=PanelButtonCommand
frame=false
interior=false
text.normal.color={TXTD}

[ToolTip]
frame=true
frame.element=tooltip
interior=true
interior.element=tooltip
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.normal.color={TXT}
text.margin.top=3
text.margin.bottom=3
text.margin.left=5
text.margin.right=5
"""

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "XadupiTerminal.svg").write_text(svg)
(OUT / "XadupiTerminal.kvconfig").write_text(KV)
print("ok", OUT, len(parts), "éléments")
