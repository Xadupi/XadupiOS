#!/usr/bin/env python3
"""Surlignage des éléments de Plasma (menu Kickoff, lanceur, listes des applets) : widgets/viewitem.svg.
  Terminal (XadupiOS, XadupiOS-Fort) : cadre fin couleur d'accent, coins quasi carrés, fond teinté
  Moderne (XadupiModerne)            : pastille arrondie pleine, façon macOS
La couleur suit le thème (classe ColorScheme-Highlight) : ambre, vert, cyan… ou bleu macOS.
Usage : python3 scripts/make-plasma-items.py
"""
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "profile/airootfs/usr/share/plasma/desktoptheme"
CSS = ('<style type="text/css" id="current-color-scheme">.ColorScheme-Text{color:#232629;}'
       '.ColorScheme-Highlight{color:#3daee9;}</style>')


def frame(out, name, x0, r, fill_op, stroke_op, cls="ColorScheme-Highlight", S=20):
    """Cadre 9 parties (noms Plasma : -topleft … -center), rayon r, liseré de 1 px optionnel."""
    def g(suf, x, y, w, h, body):
        out.append(f'<g id="{name}{suf}" transform="translate({x0 + x},{y})">'
                   f'<rect width="{w}" height="{h}" fill="none"/>{body}</g>')
    fill = f'class="{cls}" fill="currentColor" fill-opacity="{fill_op}"'
    line = f'class="{cls}" fill="currentColor" fill-opacity="{stroke_op if not isinstance(stroke_op, str) else 0}"'
    if isinstance(stroke_op, str):   # repère sous la tâche : "dot:op" (fenêtre visible) ou "line:op" (réduite)
        kind, o = stroke_op.split(":")
        mk = f'class="{cls}" fill="currentColor" fill-opacity="{o}"'
        M = 40   # bas étiré (hint-stretch-borders) : le repère reste centré quelle que soit la largeur
        bg = (lambda w, h: f'<rect width="{w}" height="{h}" {fill}/>') if fill_op else (lambda w, h: "")
        for suf, x, y, w, h in (("-top", r, 0, M, r), ("-left", 0, r, r, S), ("-right", r + M, r, r, S),
                                ("-center", r, r, M, S)):
            g(suf, x, y, w, h, bg(w, h))
        for suf, cx, cy, x, y in (("-topleft", r, r, 0, 0), ("-topright", 0, r, r + M, 0),
                                  ("-bottomright", 0, 0, r + M, r + S), ("-bottomleft", r, 0, 0, r + S)):
            sw = 0 if cx == cy else 1
            g(suf, x, y, r, r, f'<path d="M{cx},{cy} L{cx},{r - cy} A{r},{r} 0 0 {sw} {r - cx},{cy} Z" {fill}/>' if fill_op else "")
        if kind == "dot":
            mark = f'<circle cx="{M / 2}" cy="{r - 3}" r="2" {mk}/>'
        else:
            mark = f'<rect x="{M / 2 - 8}" y="{r - 2.5}" width="16" height="2" rx="1" {mk}/>'
        g("-bottom", r, r + S, M, r, bg(M, r) + mark)
        out.append(f'<rect id="{name}-hint-stretch-borders" width="1" height="1" fill="none"/>')
        return
    # bords : fond + liseré de 1 px côté extérieur
    for suf, x, y, w, h, lx, ly, lw, lh in (
            ("-top", r, 0, S, r, 0, 0, S, 1), ("-bottom", r, r + S, S, r, 0, r - 1, S, 1),
            ("-left", 0, r, r, S, 0, 0, 1, S), ("-right", r + S, r, r, S, r - 1, 0, 1, S)):
        body = f'<rect width="{w}" height="{h}" {fill}/>'
        if stroke_op:
            body += f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" {line}/>'
        g(suf, x, y, w, h, body)
    g("-center", r, r, S, S, f'<rect width="{S}" height="{S}" {fill}/>')
    # coins en chemins explicites (pas de rotate : mal rendu par le moteur SVG de Qt)
    for suf, cx, cy, x, y in (("-topleft", r, r, 0, 0), ("-topright", 0, r, r + S, 0),
                              ("-bottomright", 0, 0, r + S, r + S), ("-bottomleft", r, 0, 0, r + S)):
        sw = 0 if cx == cy else 1
        body = f'<path d="M{cx},{cy} L{cx},{r - cy} A{r},{r} 0 0 {sw} {r - cx},{cy} Z" {fill}/>'
        if stroke_op:   # anneau plein de 1 px (un stroke déborderait du coin)
            i = r - 1
            s0y = (r - cy) + (1 if cy == r else -1); e0x = (r - cx) + (1 if cx == r else -1)
            body += (f'<path d="M{cx},{r - cy} A{r},{r} 0 0 {sw} {r - cx},{cy} L{e0x},{cy} '
                     f'A{i},{i} 0 0 {1 - sw} {cx},{s0y} Z" {line}/>')
        g(suf, x, y, r, r, body)


def viewitem(theme, r, states, margin, fichier="viewitem.svg", marge="hint"):
    out = []
    for i, st in enumerate(states):
        name, f, s = st[:3]
        frame(out, name, i * (2 * r + 60), r, f, s, *(st[3:4]))
    for m in ("top", "bottom", "left", "right"):
        out.append(f'<rect id="{marge}-{m}-margin" width="{margin}" height="{margin}" fill="none"/>')
    d = D / theme / "widgets"
    d.mkdir(parents=True, exist_ok=True)
    w = len(states) * (2 * r + 60)
    (d / fichier).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="60">'
                                    + CSS + "".join(out) + "</svg>\n")
    print("ok", theme, fichier)


# Terminal : liseré lumineux, coins de 2 px (comme les fenêtres du thème)
TERMINAL = [("hover", .20, 1), ("selected", .30, 1), ("selected+hover", .36, 1), ("normal", 0, 0)]
# Moderne : pastille pleine arrondie, sans liseré
MODERNE = [("hover", .5, 0), ("selected", .75, 0), ("selected+hover", .85, 0), ("normal", 0, 0)]

for t in ("XadupiOS", "XadupiOS-Fort"):
    viewitem(t, 3, TERMINAL, 6)
viewitem("XadupiModerne", 8, MODERNE, 6)

# Barre des tâches : ouverte = fond léger, active = accent, visible = point dessous,
# réduite = petit trait dessous, demande d'attention = rouge
T = "ColorScheme-Text"; H = "ColorScheme-Highlight"; N = "ColorScheme-NegativeText"
CSS_TASKS = CSS.replace("</style>", ".ColorScheme-NegativeText{color:#da4453;}</style>")
CSS = CSS_TASKS
TASKS_TERM = [("normal", 0, "dot:.9", H), ("hover", .14, .5, H), ("focus", .26, "dot:1", H),
              ("minimized", 0, "line:.6", H), ("attention", .3, 1, N), ("progress", .25, 0, H)]
TASKS_MOD = [("normal", 0, "dot:.8", T), ("hover", .15, 0, T), ("focus", .42, "dot:1", T),
             ("minimized", 0, "line:.5", T), ("attention", .45, 0, N), ("progress", .3, 0, H)]
for t in ("XadupiOS", "XadupiOS-Fort"):
    viewitem(t, 3, TASKS_TERM, 4, "tasks.svg", "normal-hint")
viewitem("XadupiModerne", 8, TASKS_MOD, 4, "tasks.svg", "normal-hint")


# ---- Fonds arrondis du thème Moderne : fenêtres surgissantes (menu…) et barre ----
def rounded_bg(path, r, op, border=.14, S=20, marge=None):
    """Cadre 9 parties Plasma (topleft… center) + masque (mask-*) pour le flou, rayon r."""
    css = ('<style type="text/css" id="current-color-scheme">.ColorScheme-Background{color:#232629;}'
           '.ColorScheme-Text{color:#fcfcfc;}</style>')
    out = []
    for pre, o, b in (("", op, border), ("mask-", 1, 0)):
        bg = f'class="ColorScheme-Background" fill="currentColor" fill-opacity="{o}"'
        ln = f'class="ColorScheme-Text" fill="currentColor" fill-opacity="{b}"'
        y0 = 0 if not pre else 3 * (2 * r + S)
        def g(suf, x, y, w, h, body):
            out.append(f'<g id="{pre}{suf}" transform="translate({x},{y + y0})"><rect width="{w}" height="{h}" fill="none"/>{body}</g>')
        for suf, x, y, w, h, lx, ly, lw, lh in (
                ("top", r, 0, S, r, 0, 0, S, 1), ("bottom", r, r + S, S, r, 0, r - 1, S, 1),
                ("left", 0, r, r, S, 0, 0, 1, S), ("right", r + S, r, r, S, r - 1, 0, 1, S)):
            body = f'<rect width="{w}" height="{h}" {bg}/>' + (f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" {ln}/>' if b else "")
            g(suf, x, y, w, h, body)
        g("center", r, r, S, S, f'<rect width="{S}" height="{S}" {bg}/>')
        for suf, cx, cy, x, y in (("topleft", r, r, 0, 0), ("topright", 0, r, r + S, 0),
                                  ("bottomright", 0, 0, r + S, r + S), ("bottomleft", r, 0, 0, r + S)):
            sw = 0 if cx == cy else 1
            body = f'<path d="M{cx},{cy} L{cx},{r - cy} A{r},{r} 0 0 {sw} {r - cx},{cy} Z" {bg}/>'
            if b:
                i = r - 1
                s0y = (r - cy) + (1 if cy == r else -1); e0x = (r - cx) + (1 if cx == r else -1)
                body += (f'<path d="M{cx},{r - cy} A{r},{r} 0 0 {sw} {r - cx},{cy} L{e0x},{cy} '
                         f'A{i},{i} 0 0 {1 - sw} {cx},{s0y} Z" {ln}/>')
            g(suf, x, y, r, r, body)
    m = r - 4 if marge is None else marge
    for k in ("left", "top", "right", "bottom"):
        out.append(f'<rect id="hint-{k}-margin" x="0" y="0" width="{m}" height="{m}" fill="none"/>')
    W = 2 * r + S
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{6 * W}">{css}' + "".join(out) + "</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg)
    print("ok", path.relative_to(D))


for base, op in (("translucent", .55), ("solid", .97), ("", .9)):
    root = D / "XadupiModerne" / base if base else D / "XadupiModerne"
    rounded_bg(root / "dialogs/background.svg", 14, op)
    rounded_bg(root / "widgets/panel-background.svg", 14, op, marge=7)   # icônes de la barre à leur vraie taille
    rounded_bg(root / "widgets/tooltip.svg", 10, op)
    rounded_bg(root / "widgets/background.svg", 18, op * .8)   # widgets du bureau (horloge, ressources…)
    rounded_bg(root / "widgets/translucentbackground.svg", 18, op * .6)


# ---- Thème Plasma « XadupiPixel » (style Material) : très arrondi, états en couleur d'accent ----
import json as _json, shutil as _sh
_px = D / "XadupiPixel"
_sh.rmtree(_px, ignore_errors=True); _px.mkdir(parents=True)
_sh.copy(D / "XadupiModerne/plasmarc", _px / "plasmarc")
_md = _json.loads((D / "XadupiModerne/metadata.json").read_text())
_md["KPlugin"].update(Id="XadupiPixel", Name="Xadupi Pixel",
                      Description="Thème Pixel : barre et menus très arrondis, sélections en couleur d'accent")
(_px / "metadata.json").write_text(_json.dumps(_md, ensure_ascii=False, indent=4))
PIXEL = [("hover", .18, 0), ("selected", .38, 0), ("selected+hover", .46, 0), ("normal", 0, 0)]
viewitem("XadupiPixel", 14, PIXEL, 6)
TASKS_PIX = [("normal", 0, "dot:.9", H), ("hover", .16, 0, H), ("focus", .34, "line:1", H),
             ("minimized", 0, "line:.45", T), ("attention", .45, 0, N), ("progress", .3, 0, H)]
viewitem("XadupiPixel", 14, TASKS_PIX, 4, "tasks.svg", "normal-hint")
for base, op in (("translucent", .62), ("solid", .97), ("", .92)):
    root = _px / base if base else _px
    rounded_bg(root / "dialogs/background.svg", 16, op, marge=14)   # notifications : la croix reste dans l'arrondi
    rounded_bg(root / "widgets/panel-background.svg", 24, op, marge=8)
    rounded_bg(root / "widgets/tooltip.svg", 14, op)
    rounded_bg(root / "widgets/background.svg", 28, op * .8)
    rounded_bg(root / "widgets/translucentbackground.svg", 28, op * .6)


def pill_bg(path, r, p, op, S=20, marge=8):
    """Fond de barre « pilule » : forme arrondie de rayon r, entourée d'une marge transparente p.
    Plasma colle la barre aux bords quand une fenêtre est agrandie : l'arrondi reste ainsi visible."""
    css = ('<style type="text/css" id="current-color-scheme">.ColorScheme-Background{color:#232629;}'
           '.ColorScheme-Text{color:#fcfcfc;}</style>')
    R = r + p
    out = []
    for pre, o in (("", op), ("mask-", 1)):
        bg = f'class="ColorScheme-Background" fill="currentColor" fill-opacity="{o}"'
        y0 = 0 if not pre else 3 * (2 * R + S)
        def g(suf, x, y, w, h, body):
            out.append(f'<g id="{pre}{suf}" transform="translate({x},{y + y0})"><rect width="{w}" height="{h}" fill="none"/>{body}</g>')
        g("top", R, 0, S, R, f'<rect y="{p}" width="{S}" height="{r}" {bg}/>')
        g("bottom", R, R + S, S, R, f'<rect width="{S}" height="{r}" {bg}/>')
        g("left", 0, R, R, S, f'<rect x="{p}" width="{r}" height="{S}" {bg}/>')
        g("right", R + S, R, R, S, f'<rect width="{r}" height="{S}" {bg}/>')
        g("center", R, R, S, S, f'<rect width="{S}" height="{S}" {bg}/>')
        g("topleft", 0, 0, R, R, f'<path d="M{R},{R} L{p},{R} A{r},{r} 0 0 1 {R},{p} Z" {bg}/>')
        g("topright", R + S, 0, R, R, f'<path d="M0,{R} L0,{p} A{r},{r} 0 0 1 {r},{R} Z" {bg}/>')
        g("bottomright", R + S, R + S, R, R, f'<path d="M0,0 L{r},0 A{r},{r} 0 0 1 0,{r} Z" {bg}/>')
        g("bottomleft", 0, R + S, R, R, f'<path d="M{R},0 L{R},{r} A{r},{r} 0 0 1 {p},0 Z" {bg}/>')
    for k in ("left", "top", "right", "bottom"):
        out.append(f'<rect id="hint-{k}-margin" x="0" y="0" width="{marge + p}" height="{marge + p}" fill="none"/>')
    W = 2 * R + S
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{6 * W}">{css}' + "".join(out) + "</svg>\n")
    print("ok", path.relative_to(D))


for base, op in (("translucent", .62), ("solid", .97), ("", .92)):
    root = _px / base if base else _px
    pill_bg(root / "widgets/panel-background.svg", 24, 6, op)


def tasks_inset(path, r, p, states, marge=4):
    """tasks.svg dont les pastilles laissent une marge transparente p en haut et en bas : la liste des tâches
    remplit toute l'épaisseur de la barre, la pastille reste ainsi dans la barre « pilule » (pill_bg)."""
    R, M, S = r + p, 40, 20
    out = []
    x0 = 0
    for name, fill_op, mark, cls in states:
        fill = f'class="{cls}" fill="currentColor" fill-opacity="{fill_op}"'
        def g(suf, x, y, w, h, body):
            out.append(f'<g id="{name}-{suf}" transform="translate({x0 + x},{y})"><rect width="{w}" height="{h}" fill="none"/>{body}</g>')
        f = (lambda b: b) if fill_op else (lambda b: "")
        g("topleft", 0, 0, r, R, f(f'<path d="M{r},{R} L0,{R} A{r},{r} 0 0 1 {r},{p} Z" {fill}/>'))
        g("top", r, 0, M, R, f(f'<rect y="{p}" width="{M}" height="{r}" {fill}/>'))
        g("topright", r + M, 0, r, R, f(f'<path d="M0,{R} L0,{p} A{r},{r} 0 0 1 {r},{R} Z" {fill}/>'))
        g("left", 0, R, r, S, f(f'<rect width="{r}" height="{S}" {fill}/>'))
        g("center", r, R, M, S, f(f'<rect width="{M}" height="{S}" {fill}/>'))
        g("right", r + M, R, r, S, f(f'<rect width="{r}" height="{S}" {fill}/>'))
        g("bottomleft", 0, R + S, r, R, f(f'<path d="M{r},0 L{r},{r} A{r},{r} 0 0 1 0,0 Z" {fill}/>'))
        g("bottomright", r + M, R + S, r, R, f(f'<path d="M0,0 L{r},0 A{r},{r} 0 0 1 0,{r} Z" {fill}/>'))
        mk = ""
        if mark:
            kind, o = mark.split(":")
            mc = f'class="{cls}" fill="currentColor" fill-opacity="{o}"'
            mk = (f'<circle cx="{M / 2}" cy="{r - 3}" r="2" {mc}/>' if kind == "dot"
                  else f'<rect x="{M / 2 - 8}" y="{r - 3.5}" width="16" height="2.5" rx="1.25" {mc}/>')
        g("bottom", r, R + S, M, R, f(f'<rect width="{M}" height="{r}" {fill}/>') + mk)
        out.append(f'<rect id="{name}-hint-stretch-borders" width="1" height="1" fill="none"/>')
        x0 += 2 * r + M + 20
    for k, v in (("top", p + 1), ("bottom", p + 1), ("left", 1), ("right", 1)):
        out.append(f'<rect id="normal-hint-{k}-margin" width="{v}" height="{v}" fill="none"/>')
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{x0}" height="{2 * R + S}">' + CSS
                    + "".join(out) + "</svg>\n")
    print("ok", path.relative_to(D))


tasks_inset(_px / "widgets/tasks.svg", 14, 6,
            [("normal", 0, "dot:.9", H), ("hover", .16, "", H), ("focus", .34, "line:1", H),
             ("minimized", 0, "line:.45", T), ("attention", .45, "", N), ("progress", .3, "", H)])
