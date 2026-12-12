#!/usr/bin/env python3
"""Thème « Moderne » de XadupiOS, style macOS (création originale, aucun fichier Apple) :
coins arrondis, accent bleu, boutons de fenêtre ronds jaune/vert/rouge à droite,
police Inter. Deux versions : ModerneClair et ModerneSombre.
Indépendant du style « terminal » des autres thèmes (seul le flou est commun) :
icônes Breeze, écran de démarrage Breeze, fond « Montagnes » (fonds à vagues aussi générés).
Génère : Kvantum, schéma de couleurs KDE, décoration Aurorae, thème global Plasma,
accents kitty et schéma Konsole. Appliqué par « xadupi-theme ModerneClair|ModerneSombre ».
Usage : python3 scripts/make-modern.py
"""
import json, math, re, shutil
from pathlib import Path

R = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share"
TERM_KV = R / "Kvantum/XadupiTerminal/XadupiTerminal.kvconfig"   # gabarit des sections

PAL = {
    "Clair": dict(
        WIN="#ececec", BASE="#ffffff", ALT="#f5f5f7", BTN="#ffffff", HOV="#e4e4e8", PRS="#d4d4d8",
        BRD="#c6c6c8", BRDD="#dcdcdc", TXT="#1d1d1f", TXTD="#9a9a9f", ACC="#007aff", ACCH="#2b8cff",
        ACCS="#cfe3ff", SELTXT="#ffffff", MENU="#f6f6f6", TRACK="#d9d9dc", SCR="#b4b4b8", SEG="#ffffff",
        TITLE="#e6e6e6", TITLEI="#f2f2f2", TTXT="#3a3a3c", TTXTI="#a0a0a4", DOTI="#c9c9cc", dark=False),
    "Sombre": dict(
        WIN="#1f1f21", BASE="#262628", ALT="#2c2c2e", BTN="#3a3a3c", HOV="#46464a", PRS="#55555a",
        BRD="#4a4a4e", BRDD="#333336", TXT="#f5f5f7", TXTD="#7c7c82", ACC="#0a84ff", ACCH="#409cff",
        ACCS="#1d3a5e", SELTXT="#ffffff", MENU="#2a2a2c", TRACK="#3c3c40", SCR="#6a6a70", SEG="#636366",
        TITLE="#2b2b2d", TITLEI="#232325", TTXT="#e5e5ea", TTXTI="#76767c", DOTI="#4d4d52", dark=True),
}
RED, YEL, GRN = "#ff5f57", "#febc2e", "#28c840"


def rgb(h):
    return ",".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))


# ----------------------------------------------------------------- Kvantum
class Svg:
    def __init__(self):
        self.parts, self.x = [], 0

    def place(self, w):
        x = self.x; self.x += w + 4
        return x

    def frame(self, name, fill, border, fw=6, bw=1, interior=True):
        """Cadre 9 parties à coins arrondis (rayon = fw)."""
        S = 20
        x0 = self.place(fw * 2 + S)

        def g(suffix, dx, dy, w, h, body):
            self.parts.append(f'<g id="{name}{suffix}" transform="translate({x0 + dx},{dy})">'
                              f'<rect width="{w}" height="{h}" fill="none"/>{body}</g>')

        def rect(w, h, col, x=0, y=0):
            return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>' if col else ""

        g("-top", fw, 0, S, fw, rect(S, fw, fill) + rect(S, bw, border))
        g("-bottom", fw, fw + S, S, fw, rect(S, fw, fill) + rect(S, bw, border, 0, fw - bw))
        g("-left", 0, fw, fw, S, rect(fw, S, fill) + rect(bw, S, border))
        g("-right", fw + S, fw, fw, S, rect(fw, S, fill) + rect(bw, S, border, fw - bw))

        def corner(cx, cy):
            """Quart de disque dont le centre du cercle est (cx, cy) ∈ {0, fw} : chemins explicites,
            sans rotate() (Kvantum dessinait mal les coins tournés : angles carrés visibles)."""
            # de (cx, fw-cy) à (fw-cx, cy) en tournant autour de (cx, cy)
            sweep = 0 if cx == cy else 1
            body = ""
            if fill:
                body += (f'<path d="M{cx},{cy} L{cx},{fw - cy} A{fw},{fw} 0 0 {sweep} {fw - cx},{cy} Z" fill="{fill}"/>')
            if border:
                # anneau PLEIN (pas de stroke : QtSvg compte le trait dans la taille → coin rétréci, jour visible)
                i = fw - bw
                s0y = (fw - cy) + (bw if cy == fw else -bw); e0x = (fw - cx) + (bw if cx == fw else -bw)
                body += (f'<path d="M{cx},{fw - cy} A{fw},{fw} 0 0 {sweep} {fw - cx},{cy} L{e0x},{cy} '
                         f'A{i},{i} 0 0 {1 - sweep} {cx},{s0y} Z" fill="{border}"/>')
            return body

        g("-topleft", 0, 0, fw, fw, corner(fw, fw))
        g("-topright", fw + S, 0, fw, fw, corner(0, fw))
        g("-bottomright", fw + S, fw + S, fw, fw, corner(0, 0))
        g("-bottomleft", 0, fw + S, fw, fw, corner(fw, 0))
        if interior:
            g("", fw, fw, S, S, rect(S, S, fill) if fill else f'<rect width="{S}" height="{S}" fill="none"/>')

    def states(self, base, spec, **kw):
        for st, (f, b) in spec.items():
            self.frame(f"{base}-{st}", f, b, **kw)

    def item(self, idname, body, size=16):
        x0 = self.place(size)
        self.parts.append(f'<g id="{idname}" transform="translate({x0},60)"><rect width="{size}" height="{size}" fill="none"/>{body}</g>')

    def text(self):
        return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="80">\n%s\n</svg>\n' % (self.x, "\n".join(self.parts))


def kvantum(n, p):
    s = Svg()
    st_btn = {"normal": (p["BTN"], p["BRD"]), "focused": (p["HOV"], p["BRD"]), "pressed": (p["PRS"], p["BRD"]),
              "toggled": (p["ACCS"], p["ACC"]), "disabled": (p["WIN"], p["BRDD"])}
    s.states("button", st_btn)
    s.item("button-default-indicator", "")   # vide : sinon Kvantum dessine un triangle
    s.states("combo", st_btn)
    s.states("tbutton", {"focused": (p["HOV"], None), "pressed": (p["PRS"], None), "toggled": (p["PRS"], None)})
    s.states("lineedit", {"normal": (p["BASE"], p["BRD"]), "focused": (p["BASE"], p["ACC"]), "disabled": (p["WIN"], p["BRDD"])})
    s.states("menu", {"normal": (p["MENU"], p["BRDD"])}, fw=10)
    s.states("menuitem", {"focused": (p["ACC"], None), "pressed": (p["ACC"], None), "toggled": (p["ACC"], None)}, fw=7)
    s.states("menubaritem", {"focused": (p["HOV"], None), "pressed": (p["PRS"], None), "toggled": (p["PRS"], None)}, fw=5)
    s.states("itemview", {"focused": (p["HOV"], None), "pressed": (p["ACC"], None), "toggled": (p["ACC"], None)}, fw=9)
    s.states("tab", {"normal": (p["BTN"], p["BRD"]), "focused": (p["HOV"], p["BRD"]),
                     "toggled": (p["SEG"], p["ACC"]), "disabled": (p["WIN"], p["BRDD"])}, fw=6)
    s.states("tabframe", {"normal": (p["ALT"], p["BRD"])}, fw=8)
    s.states("progress", {"normal": (p["TRACK"], None)}, fw=4)
    s.states("progress-pattern", {"normal": (p["ACC"], None)}, fw=4)
    s.states("slider", {"normal": (p["TRACK"], None), "toggled": (p["ACC"], None), "focused": (p["TRACK"], None),
                        "disabled": (p["BRDD"], None)}, fw=2)
    s.states("scrollbargroove", {"normal": (None, None)}, fw=4)
    s.states("scrollbarslider", {"normal": (p["SCR"], None), "focused": (p["TXTD"], None), "pressed": (p["TXTD"], None),
                                 "disabled": (p["BRDD"], None)}, fw=4)
    s.states("header", {"normal": (p["BASE"], None), "focused": (p["HOV"], None), "pressed": (p["PRS"], None),
                        "toggled": (p["BASE"], None)}, fw=2)
    s.states("group", {"normal": (p["ALT"], p["BRDD"])}, fw=8)
    s.states("common", {"normal": (None, p["BRD"]), "focused": (None, p["ACC"])}, fw=6)
    s.states("tooltip", {"normal": (p["MENU"], p["BRDD"])}, fw=8)
    s.states("toolbar", {"normal": (p["WIN"], None)}, fw=2)
    s.states("dock", {"normal": (p["WIN"], p["BRDD"])}, fw=4)
    s.states("splitter", {"normal": (None, None), "focused": (p["BRD"], None)}, fw=1)

    chev = {"down": "M4,6 L8,10 L12,6", "up": "M4,10 L8,6 L12,10", "left": "M10,4 L6,8 L10,12", "right": "M6,4 L10,8 L6,12"}
    for d, path in chev.items():
        for st, col in {"normal": p["TXTD"], "focused": p["TXT"], "pressed": p["TXT"], "toggled": p["TXT"],
                        "disabled": p["BRD"]}.items():
            s.item(f"arrow-{d}-{st}", f'<path d="{path}" fill="none" stroke="{col}" stroke-width="1.6" '
                                      f'stroke-linecap="round" stroke-linejoin="round"/>')
    knob = "#ffffff" if not p["dark"] else "#d8d8dc"
    for st, b in {"normal": p["BRD"], "focused": p["ACC"], "pressed": p["ACC"], "disabled": p["BRDD"]}.items():
        s.item(f"slidercursor-{st}", f'<circle cx="8" cy="8" r="7.2" fill="{knob}" stroke="{b}" stroke-width="0.8"/>')
    CHECK = f'<path d="M4.5,8.3 L7,10.8 L11.8,5.4" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    box = lambda f, b: f'<rect x="0.5" y="0.5" width="15" height="15" rx="4" fill="{f}" stroke="{b}"/>'
    for st, (f, b) in {"normal": (p["BASE"], p["BRD"]), "focused": (p["BASE"], p["ACC"]), "pressed": (p["HOV"], p["ACC"]),
                       "disabled": (p["WIN"], p["BRDD"])}.items():
        on = p["ACC"] if st != "disabled" else p["BRD"]
        s.item(f"checkbox-{st}", box(f, b))
        s.item(f"checkbox-checked-{st}", box(on, on) + CHECK)
        s.item(f"checkbox-tristate-{st}", box(on, on) + '<rect x="4" y="7.1" width="8" height="1.8" rx="0.9" fill="#ffffff"/>')
        s.item(f"radio-{st}", f'<circle cx="8" cy="8" r="7.3" fill="{f}" stroke="{b}"/>')
        s.item(f"radio-checked-{st}", f'<circle cx="8" cy="8" r="7.3" fill="{on}" stroke="{on}"/><circle cx="8" cy="8" r="3" fill="#ffffff"/>')
    s.item("menu-separator", f'<rect y="7.5" width="16" height="1" fill="{p["BRDD"]}"/>')
    s.item("separator", f'<rect y="7.5" width="16" height="1" fill="{p["BRDD"]}"/>')

    # kvconfig : mêmes sections que XadupiTerminal, couleurs et réglages adaptés
    kv = TERM_KV.read_text()
    head, _, rest = kv.partition("[GeneralColors]")
    _, _, rest = rest.partition("[Hacks]")
    head = (head.replace("comment=Style console de labo : fond sombre, liseré ambre, coins biseautés",
                         "comment=Style moderne façon macOS : coins arrondis, accent bleu")
                # pas de zone d'ombre (aucun dessin d'ombre fourni : Kvantum floutait un cadre carré
                # autour des menus arrondis) ; menus opaques et nets
                .replace("popup_blurring=true", "popup_blurring=false")
                .replace("scroll_width=8", "scroll_width=10")
                .replace("transient_scrollbar=false", "transient_scrollbar=true")
                .replace("progressbar_thickness=8", "progressbar_thickness=6")
                .replace("layout_spacing=4", "layout_spacing=6")
                .replace("layout_margin=6", "layout_margin=9"))
    gc = f"""[GeneralColors]
window.color={p['WIN']}
base.color={p['BASE']}
alt.base.color={p['ALT']}
button.color={p['BTN']}
light.color={p['BASE']}
mid.light.color={p['HOV']}
dark.color={p['BRD']}
mid.color={p['PRS']}
highlight.color={p['ACC']}
inactive.highlight.color={p['ACCS']}
text.color={p['TXT']}
window.text.color={p['TXT']}
button.text.color={p['TXT']}
disabled.text.color={p['TXTD']}
tooltip.text.color={p['TXT']}
highlight.text.color={p['SELTXT']}
link.color={p['ACC']}
link.visited.color={'#8e5bd6' if not p['dark'] else '#bf8cff'}
progress.indicator.text.color={p['TXT']}

[Hacks]"""
    rest = rest.replace("respect_darkness=true", f"respect_darkness={'true' if p['dark'] else 'false'}")
    # couleurs de texte : ambre → texte normal, sauf éléments sélectionnés (accent → blanc)
    T = {"#ece2d0": p["TXT"], "#968c78": p["TXTD"], "#ffb000": p["TXT"]}
    out, sect = [], ""
    for line in (head + gc + rest).splitlines():
        if line.startswith("["):
            sect = line
        k, eq, v = line.partition("=")
        if eq and v in T and k.startswith("text."):
            v = T[v]
            if sect in ("[ItemView]", "[MenuItem]") and k in ("text.press.color", "text.toggle.color", "text.focus.color"):
                v = p["SELTXT"] if k != "text.focus.color" or sect == "[MenuItem]" else p["TXT"]
            if sect == "[Tab]" and k == "text.normal.color":
                v = p["TXT"]
            line = f"{k}={v}"
        if sect == "[GroupBox]" and line == "text.bold=true":
            line = "text.bold=false"
        out.append(line)
        # lignes sélectionnées arrondies (sans ça, Kvantum garde un cadre de 3 px : coins carrés)
        if line in ("[ItemView]", "[MenuItem]", "[MenuBarItem]"):
            out.append("frame.expansion=18")
        # même chose pour les boutons, listes déroulantes, champs, onglets, groupes : coins arrondis nets
        if line in ("[PanelButtonCommand]", "[PanelButtonTool]", "[ToolbarButton]", "[ComboBox]",
                    "[LineEdit]", "[TabFrame]", "[GroupBox]", "[Tab]", "[SpinBox]", "[ToolTip]", "[Menu]"):
            out.append("frame.expansion=12")
    name = f"XadupiModerne{n}"
    d = R / "Kvantum" / name
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    (d / f"{name}.svg").write_text(s.text())
    import re as _re
    txt = "\n".join(out) + "\n"
    # même transparence floutée que le menu démarrer ; pas de zone d'ombre (cadre carré sinon)
    for k, v in (("menu_shadow_depth", "0"), ("tooltip_shadow_depth", "0"), ("reduce_menu_opacity", "40"),
                 ("reduce_window_opacity", "45"), ("popup_blurring", "true"), ("blurring", "true")):
        txt = _re.sub(rf"(?m)^{k}=.*$", f"{k}={v}", txt)
    (d / f"{name}.kvconfig").write_text(txt)


# ----------------------------------------------------------- schéma de couleurs KDE
def colors(n, p):
    common = dict(ForegroundLink=p["ACC"], ForegroundVisited="#8e5bd6" if not p["dark"] else "#bf8cff",
                  ForegroundNegative="#e0362b" if not p["dark"] else "#ff6159",
                  ForegroundNeutral="#c77c02" if not p["dark"] else "#ffbd2e",
                  ForegroundPositive="#1f9c3b" if not p["dark"] else "#32d74b",
                  DecorationFocus=p["ACC"], DecorationHover=p["ACCH"],
                  ForegroundActive=p["ACC"], ForegroundInactive=p["TXTD"], ForegroundNormal=p["TXT"])

    def sect(bg, alt, **over):
        d = {**common, "BackgroundNormal": bg, "BackgroundAlternate": alt, **over}
        return "\n".join(f"{k}={rgb(v)}" for k, v in sorted(d.items()))

    name = f"XadupiModerne{n}"
    txt = f"""[General]
ColorScheme={name}
Name=Xadupi Moderne {n}
shadeSortColumn=false

[KDE]
contrast=4

[ColorEffects:Disabled]
Color=56,56,56
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=112,111,110
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0

[Colors:Button]
{sect(p['BTN'], p['ALT'])}

[Colors:Complementary]
{sect('#1f1f21', '#2c2c2e', ForegroundNormal='#f5f5f7', ForegroundInactive='#8e8e93')}

[Colors:Header]
{sect(p['TITLE'], p['WIN'])}

[Colors:Header][Inactive]
{sect(p['TITLEI'], p['WIN'], ForegroundNormal=p['TTXTI'])}

[Colors:Selection]
{sect(p['ACC'], p['ACCH'], ForegroundNormal=p['SELTXT'], ForegroundActive=p['SELTXT'], ForegroundInactive='#dce9ff', ForegroundLink='#ffffff')}

[Colors:Tooltip]
{sect(p['MENU'], p['ALT'])}

[Colors:View]
{sect(p['BASE'], p['ALT'])}

[Colors:Window]
{sect(p['WIN'], p['ALT'])}

[WM]
activeBackground={rgb(p['TITLE'])}
activeBlend={rgb(p['TITLE'])}
activeForeground={rgb(p['TTXT'])}
inactiveBackground={rgb(p['TITLEI'])}
inactiveBlend={rgb(p['TITLEI'])}
inactiveForeground={rgb(p['TTXTI'])}
"""
    (R / "color-schemes" / f"{name}.colors").write_text(txt)


# ------------------------------------------------------------ décoration Aurorae
def aurorae(n, p):
    name = f"XadupiModerne{n}"
    d = R / "aurorae/themes" / name
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    RAD, H = 10, 34      # rayon des coins du haut, hauteur de barre de titre (dans le SVG)
    edge = "#00000022" if not p["dark"] else "#ffffff1a"

    def deco(prefix, title):
        body = p["WIN"]
        g = []
        def grp(i, x, y, w, h, inner):
            g.append(f'<g id="{prefix}{i}" transform="translate({x},{y})"><rect width="{w}" height="{h}" fill="none"/>{inner}</g>')
        grp("topleft", 0, 0, RAD, H, f'<path d="M0,{RAD} A{RAD},{RAD} 0 0 1 {RAD},0 L{RAD},{H} L0,{H} Z" fill="{title}"/>'
                                      f'<path d="M0.5,{H} L0.5,{RAD} A{RAD - .5},{RAD - .5} 0 0 1 {RAD},0.5" fill="none" stroke="{edge}"/>')
        grp("top", 20, 0, 60, H, f'<rect width="60" height="{H}" fill="{title}"/><rect width="60" height="1" fill="{edge}"/>')
        grp("topright", 90, 0, RAD, H, f'<path d="M0,0 A{RAD},{RAD} 0 0 1 {RAD},{RAD} L{RAD},{H} L0,{H} Z" fill="{title}"/>'
                                        f'<path d="M0,0.5 A{RAD - .5},{RAD - .5} 0 0 1 {RAD - .5},{RAD} L{RAD - .5},{H}" fill="none" stroke="{edge}"/>')
        grp("left", 0, 44, 1, 60, f'<rect width="1" height="60" fill="{edge}"/>')
        grp("center", 20, 44, 60, 60, f'<rect width="60" height="60" fill="{body}"/>')
        grp("right", 90, 44, 1, 60, f'<rect width="1" height="60" fill="{edge}"/>')
        grp("bottomleft", 0, 114, 1, 1, f'<rect width="1" height="1" fill="{edge}"/>')
        grp("bottom", 20, 114, 60, 1, f'<rect width="60" height="1" fill="{edge}"/>')
        grp("bottomright", 90, 114, 1, 1, f'<rect width="1" height="1" fill="{edge}"/>')
        return "".join(g)

    (d / "decoration.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="110" height="120">'
                                      + deco("decoration-", p["TITLE"]) + deco("decoration-inactive-", p["TITLEI"]) + "</svg>")
    glyphs = {"close": '<path d="M8.6,8.6 L13.4,13.4 M13.4,8.6 L8.6,13.4" stroke="#4d0000" stroke-width="1.3" stroke-linecap="round"/>',
              "minimize": '<path d="M8,11 L14,11" stroke="#5a3c00" stroke-width="1.4" stroke-linecap="round"/>',
              "maximize": '<path d="M8.3,13.7 L8.3,9.6 L12.4,13.7 Z M13.7,8.3 L13.7,12.4 L9.6,8.3 Z" fill="#00460b"/>',
              "restore": '<path d="M10.6,10.6 L10.6,7.6 L7.6,10.6 Z M11.4,11.4 L11.4,14.4 L14.4,11.4 Z" fill="#00460b"/>'}
    col = {"close": RED, "minimize": YEL, "maximize": GRN, "restore": GRN}
    neutral = {"alldesktops": '<circle cx="11" cy="11" r="2" fill="{c}"/>',
               "keepabove": '<path d="M7.5,12.5 L11,9 L14.5,12.5" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>',
               "keepbelow": '<path d="M7.5,9.5 L11,13 L14.5,9.5" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>',
               "shade": '<path d="M7,9 L15,9" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>',
               "help": '<text x="11" y="15" font-size="11" text-anchor="middle" font-family="sans-serif" fill="{c}">?</text>'}
    for b, c in col.items():
        dot = lambda f, glyph="": f'<circle cx="11" cy="11" r="6.2" fill="{f}" stroke="#00000026" stroke-width="0.6"/>{glyph}'
        dark = "#00000033"
        states = {"active": dot(c), "hover": dot(c, glyphs[b]),
                  "pressed": dot(c, glyphs[b]) + f'<circle cx="11" cy="11" r="6.2" fill="{dark}"/>',
                  "inactive": dot(p["DOTI"]), "deactivated": dot(p["DOTI"]),
                  "hover-inactive": dot(c, glyphs[b]), "pressed-inactive": dot(c, glyphs[b])}
        (d / f"{b}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22">' + "".join(
            f'<g id="{k}-center"><rect width="22" height="22" fill="none"/>{v}</g>' for k, v in states.items()) + "</svg>")
    for b, body in neutral.items():
        st = {"active": p["TXTD"], "hover": p["TXT"], "pressed": p["ACC"], "inactive": p["DOTI"],
              "deactivated": p["DOTI"], "hover-inactive": p["TXT"], "pressed-inactive": p["ACC"]}
        (d / f"{b}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22">' + "".join(
            f'<g id="{k}-center"><rect width="22" height="22" fill="none"/>{body.format(c=v)}</g>' for k, v in st.items()) + "</svg>")
    (d / f"{name}rc").write_text(f"""[General]
ActiveTextColor={rgb(p['TTXT'])}
InactiveTextColor={rgb(p['TTXTI'])}
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=150
UseTextShadow=false
Shadow=true
DecorationPosition=0

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=6
TitleEdgeBottom=6
TitleEdgeLeft=10
TitleEdgeRight=10
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight=22
ButtonWidth=22
ButtonHeight=22
ButtonSpacing=0
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop=0
PaddingBottom=0
PaddingLeft=0
PaddingRight=0
""")
    (d / "metadata.desktop").write_text(f"""[Desktop Entry]
Name=Xadupi Moderne {n}
Comment=Décoration de fenêtres XadupiOS, style moderne (boutons ronds)
X-KDE-PluginInfo-Name={name}
X-KDE-PluginInfo-Author=XadupiOS
X-KDE-PluginInfo-Version=1.0
X-KDE-PluginInfo-License=GPL
X-Plasma-API=javascript
X-KDE-ServiceTypes=KWin/Decoration
""")


def plasma_theme():
    """Thème Plasma « XadupiModerne » : Breeze (repli default) + tâches arrondies façon dock."""
    d = R / "plasma/desktoptheme/XadupiModerne"
    shutil.rmtree(d, ignore_errors=True); (d / "widgets").mkdir(parents=True)
    (d / "metadata.json").write_text('''{
    "KPlugin": {
        "Authors": [ { "Name": "XadupiOS" } ],
        "Description": "Thème Moderne : Breeze avec tâches et surlignages arrondis",
        "EnabledByDefault": true,
        "Id": "XadupiModerne",
        "License": "LGPL",
        "Name": "Xadupi Moderne",
        "Version": "1.0"
    },
    "X-Plasma-API": "5.0"
}
''')
    (d / "plasmarc").write_text("[Settings]\nFallbackTheme=default\n\n[AdaptiveTransparency]\nenabled=true\n\n"
                                "[BlurBehindEffect]\nenabled=true\n\n[ContrastEffect]\nenabled=true\n")
    r, S = 8, 20
    css = ('<style type="text/css" id="current-color-scheme">.ColorScheme-Text{color:#232629;}'
           '.ColorScheme-Highlight{color:#3daee9;}.ColorScheme-NegativeText{color:#da4453;}</style>')
    out = []
    def frame(name, cls, op, y):
        W = 2 * r + S
        def g(suf, x, yy, w, h, body):
            out.append(f'<g id="{name}{suf}" transform="translate({x},{yy})"><rect width="{w}" height="{h}" fill="none"/>{body}</g>')
        fill = f'class="{cls}" fill="currentColor" fill-opacity="{op}"' if cls else 'fill="none"'
        whole = f'<rect width="{W}" height="{W}" rx="{r}" {fill}/>'
        # chaque morceau = la même forme arrondie, découpée par un décalage (clip-path ignoré par Qt)
        for suf, x, yy, w, h in (("-topleft", 0, 0, r, r), ("-top", r, 0, S, r), ("-topright", r + S, 0, r, r),
                                 ("-left", 0, r, r, S), ("-center", r, r, S, S), ("-right", r + S, r, r, S),
                                 ("-bottomleft", 0, r + S, r, r), ("-bottom", r, r + S, S, r), ("-bottomright", r + S, r + S, r, r)):
            if suf in ("-topleft", "-topright", "-bottomleft", "-bottomright"):
                rot = {"-topleft": 0, "-topright": 90, "-bottomright": 180, "-bottomleft": 270}[suf]
                body = (f'<path transform="rotate({rot} {r / 2} {r / 2})" d="M0,{r} A{r},{r} 0 0 1 {r},0 L{r},{r} Z" {fill}/>'
                        if cls else "")
            else:
                body = f'<rect width="{w}" height="{h}" {fill}/>' if cls else ""
            g(suf, 2000 + y * 40 + x, yy, w, h, body)
    for i, (n, cls, op) in enumerate((("normal", "ColorScheme-Text", .07), ("hover", "ColorScheme-Text", .14),
                                      ("focus", "ColorScheme-Highlight", .42), ("minimized", None, 0),
                                      ("attention", "ColorScheme-NegativeText", .45), ("progress", "ColorScheme-Highlight", .3))):
        frame(n, cls, op, i)
    for m in ("top", "bottom", "left", "right"):
        out.append(f'<rect id="normal-hint-{m}-margin" x="0" y="0" width="4" height="4" fill="none"/>')
    (d / "widgets/tasks.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="2400" height="40">' + css + "".join(out) + "</svg>")


# ------------------------------------------------------- thème global + terminaux
def lookandfeel(n, p):
    from PIL import Image, ImageDraw
    name = f"XadupiModerne{n}"
    d = R / "plasma/look-and-feel" / f"org.xadupi.moderne{n.lower()}.desktop"
    shutil.rmtree(d, ignore_errors=True); (d / "contents/previews").mkdir(parents=True)
    (d / "metadata.json").write_text(json.dumps({
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {"Id": d.name, "Name": f"XadupiOS Moderne {n.lower()}",
                    "Description": f"Style moderne façon macOS, version {n.lower()}",
                    "Authors": [{"Name": "XadupiOS"}], "License": "GPL-3.0", "Version": "1.0", "Website": ""},
        "X-Plasma-APIVersion": "2"}, ensure_ascii=False, indent=2))
    (d / "contents/defaults").write_text(f"""[kdeglobals][KDE]
widgetStyle=kvantum

[kdeglobals][General]
ColorScheme={name}

[plasmarc][Theme]
name=XadupiModerne

[kwinrc][org.kde.kdecoration2]
library=org.kde.breeze
theme=Breeze
ButtonsOnLeft=
ButtonsOnRight=IAX

[kdeglobals][Icons]
Theme={'Xadupi-Moderne-Sombre' if p['dark'] else 'Xadupi-Moderne'}

[ksplashrc][KSplash]
Theme={'org.kde.breezedark.desktop' if p['dark'] else 'org.kde.breeze.desktop'}
""")
    H = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    for fname, (W, Hh) in {"preview.png": (600, 360), "fullscreenpreview.jpg": (1280, 720)}.items():
        k = W / 600
        im = Image.new("RGB", (W, Hh), (110, 140, 190) if not p["dark"] else (28, 34, 52)); g = ImageDraw.Draw(im)
        g.rounded_rectangle([60*k, 50*k, 540*k, 320*k], radius=int(12*k), fill=H(p["WIN"]), outline=H(p["BRD"]))
        g.rounded_rectangle([60*k, 50*k, 540*k, 90*k], radius=int(12*k), fill=H(p["TITLE"]))
        g.rectangle([60*k, 75*k, 540*k, 90*k], fill=H(p["TITLE"]))
        for i, c in enumerate((YEL, GRN, RED)):
            x = (474 + i * 22) * k
            g.ellipse([x - 7*k, 63*k, x + 7*k, 77*k], fill=H(c))
        g.rounded_rectangle([60*k, 90*k, 200*k, 320*k], radius=int(4*k), fill=H(p["ALT"]))
        g.rounded_rectangle([70*k, 104*k, 190*k, 124*k], radius=int(6*k), fill=H(p["ACC"]))
        for i in range(4):
            g.rounded_rectangle([70*k, (134 + i*26)*k, 170*k, (146 + i*26)*k], radius=int(4*k), fill=H(p["BRDD"]))
        g.rounded_rectangle([230*k, 120*k, 510*k, 146*k], radius=int(6*k), fill=H(p["BASE"]), outline=H(p["BRD"]))
        g.rounded_rectangle([230*k, 170*k, 470*k, 176*k], radius=int(3*k), fill=H(p["TRACK"]))
        g.rounded_rectangle([230*k, 170*k, 380*k, 176*k], radius=int(3*k), fill=H(p["ACC"]))
        g.ellipse([372*k, 165*k, 388*k, 181*k], fill=(255, 255, 255), outline=H(p["BRD"]))
        g.rounded_rectangle([410*k, 270*k, 510*k, 300*k], radius=int(7*k), fill=H(p["ACC"]))
        g.rounded_rectangle([300*k, 270*k, 400*k, 300*k], radius=int(7*k), fill=H(p["BTN"]), outline=H(p["BRD"]))
        im.save(d / "contents/previews" / fname, quality=90)
    # kitty (accents) + Konsole
    term = R / "xadupi/terminal"; term.mkdir(parents=True, exist_ok=True)
    (term / f"kitty-Moderne{n}.conf").write_text(f"""# Couleurs du thème XadupiOS Moderne {n.lower()} (réécrit par xadupi-theme)
background  {p['BASE'] if not p['dark'] else '#1e1e1e'}
foreground  {p['TXT']}
selection_foreground {p['SELTXT']}
selection_background {p['ACC']}
cursor      {p['ACC']}
url_color   {p['ACC']}
active_tab_foreground   {p['TXT']}
inactive_tab_foreground {p['TXTD']}
""" + ("""color0  #1d1d1f
color8  #6e6e73
color7  #8e8e93
color15 #3a3a3c
""" if not p["dark"] else ""))
    bg = p["BASE"] if not p["dark"] else "#1e1e1e"
    ansi = (["#1d1d1f", "#c41a16", "#1f8a3b", "#9a6a00", "#0451a5", "#a626a4", "#0e7c86", "#8e8e93"],
            ["#6e6e73", "#e0362b", "#28a745", "#c77c02", "#007aff", "#bf5af2", "#13a3b0", "#3a3a3c"]) if not p["dark"] else \
           (["#3a3a3c", "#ff6159", "#32d74b", "#ffd60a", "#0a84ff", "#bf5af2", "#64d2ff", "#d1d1d6"],
            ["#636366", "#ff8a80", "#5ee07a", "#ffe066", "#5aa9ff", "#d98cff", "#8fe0ff", "#ffffff"])
    lines = [f"[General]\nDescription=Xadupi Moderne {n}\nOpacity=1\n",
             f"[Background]\nColor={rgb(bg)}\n", f"[BackgroundIntense]\nColor={rgb(bg)}\n",
             f"[Foreground]\nColor={rgb(p['TXT'])}\n", f"[ForegroundIntense]\nColor={rgb(p['TXT'])}\n"]
    for i in range(8):
        lines.append(f"[Color{i}]\nColor={rgb(ansi[0][i])}\n")
        lines.append(f"[Color{i}Intense]\nColor={rgb(ansi[1][i])}\n")
    kd = R / "konsole"; kd.mkdir(parents=True, exist_ok=True)
    (kd / f"XadupiModerne{n}.colorscheme").write_text("\n".join(lines))


def wallpaper(n, p):
    """Dégradé doux + vagues superposées (création originale)."""
    W, H = 3840, 2160
    if p["dark"]:
        bg = ("#0b1026", "#1b1f4a", "#3a1f5c"); waves = ["#2a3a8c", "#4b3aa0", "#7a3f9e", "#c0508a"]
    else:
        bg = ("#dfe9ff", "#f4e8ff", "#ffe9e0"); waves = ["#9cc3ff", "#b9a8ff", "#f4a6c8", "#ffc59a"]
    paths = []
    for i, c in enumerate(waves):
        y0 = H * (0.42 + i * 0.13); a = H * (0.10 - i * 0.012); ph = i * 1.3
        pts = " ".join(f"L{x:.0f},{y0 + a * math.sin(x / W * 2 * math.pi * (1.1 + i * 0.25) + ph):.0f}"
                       for x in range(0, W + 1, 40))
        paths.append(f'<path d="M0,{H} {pts} L{W},{H} Z" fill="{c}" opacity="{0.55 + i * 0.1:.2f}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
           f'<stop offset="0" stop-color="{bg[0]}"/><stop offset="0.55" stop-color="{bg[1]}"/>'
           f'<stop offset="1" stop-color="{bg[2]}"/></linearGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#g)"/>{"".join(paths)}</svg>')
    d = R / "wallpapers" / f"XadupiModerne{n}"
    shutil.rmtree(d, ignore_errors=True); (d / "contents/images").mkdir(parents=True)
    (d / "contents/images/3840x2160.svg").write_text(svg)
    (d / "metadata.json").write_text(json.dumps({"KPlugin": {
        "Id": f"XadupiModerne{n}", "Name": f"XadupiOS Moderne {n.lower()}", "License": "CC-BY-SA-4.0",
        "Authors": [{"Name": "XadupiOS"}]}}, ensure_ascii=False, indent=2))


# Accents (clair, sombre), dans l'esprit des couleurs système de macOS. Bleu = ModerneClair/ModerneSombre d'origine.
ACCENTS = {"Violet": ("#a550a7", "#bf5af2"), "Rose": ("#e3366c", "#ff4f7b"), "Rouge": ("#e0403a", "#ff5a50"),
           "Orange": ("#e8820c", "#ff9f0a"), "Vert": ("#2fa84f", "#32d158"), "Graphite": ("#7c7c82", "#98989d")}


def mixh(a, b, t):
    a, b = [[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def accent(p, acc):
    q = dict(p)
    q["ACC"] = acc
    q["ACCH"] = mixh(acc, "#ffffff", 0.16)
    q["ACCS"] = mixh(acc, p["WIN"], 0.62 if p["dark"] else 0.78)
    return q


plasma_theme()
for old in R.glob("**/*XadupiModerne*"):          # anciennes variantes de couleur (régénérées ci-dessous)
    if re.search(r"XadupiModerne(" + "|".join(ACCENTS) + ")", old.name):
        shutil.rmtree(old, ignore_errors=True) if old.is_dir() else old.unlink(missing_ok=True)
VARIANTES = dict(PAL)
for c, (ac, ad) in ACCENTS.items():
    VARIANTES[c + "Clair"] = accent(PAL["Clair"], ac)
    VARIANTES[c + "Sombre"] = accent(PAL["Sombre"], ad)
for n, p in VARIANTES.items():
    kvantum(n, p); colors(n, p); aurorae(n, p); lookandfeel(n, p); wallpaper(n, p)
    print("ok XadupiModerne" + n)
# chargement de session Moderne (logo blanc + barre fine) pour toutes les variantes
for d in R.glob("plasma/look-and-feel/org.xadupi.moderne*/contents/defaults"):
    d.write_text(re.sub(r"(\[ksplashrc\]\[KSplash\]\nTheme=).*", r"\1org.xadupi.splash-moderne", d.read_text()))

# surlignages du menu et des listes de Plasma (Terminal + Moderne) : le thème Moderne vient d'être recréé
import runpy
runpy.run_path(str(Path(__file__).resolve().parent / "make-plasma-items.py"))
