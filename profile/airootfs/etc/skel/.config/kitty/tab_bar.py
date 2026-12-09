# Barre d'onglets XadupiOS : ●  nom   ~/dossier            date, heure
import os
from datetime import datetime
from kitty.boss import get_boss
from kitty.fast_data_types import Screen, add_timer
from kitty.rgb import to_color
from kitty.utils import color_as_int
from kitty.tab_bar import DrawData, ExtraData, TabBarData, as_rgb, draw_title

AMBRE = as_rgb(int(to_color("#ffb000")))
VERT = as_rgb(int(to_color("#8cdc5a")))
GRIS = as_rgb(int(to_color("#8a7a5a")))
TERNE = as_rgb(int(to_color("#6e5028")))
HOME = os.path.expanduser("~")

def _cwd(tab: TabBarData) -> str:
    try:
        t = get_boss().tab_for_id(tab.tab_id)
        p = t.active_wd or ""
    except Exception:
        p = ""
    if p.startswith(HOME):
        p = "~" + p[len(HOME):]
    parts = p.split("/")
    if len(parts) > 4:                      # ~/.../avant-dernier/dernier
        p = "/".join([parts[0], "…"] + parts[-2:])
    return p

_timer = None
def _redraw(_id):                            # l'heure se met à jour seule
    tm = get_boss().active_tab_manager
    if tm is not None:
        tm.mark_tab_bar_dirty()

def draw_tab(draw_data: DrawData, screen: Screen, tab: TabBarData,
             before: int, max_title_length: int, index: int, is_last: bool,
             extra_data: ExtraData) -> int:
    global _timer
    if _timer is None:
        _timer = add_timer(_redraw, 20.0, True)
    actif = tab.is_active
    # couleurs du thème courant (active_tab_foreground / inactive_tab_foreground)
    try:
        ambre = as_rgb(color_as_int(draw_data.active_fg))
        terne = as_rgb(color_as_int(draw_data.inactive_fg))
    except Exception:
        ambre, terne = AMBRE, TERNE
    screen.cursor.fg = VERT if actif else terne
    screen.draw("  ● ")
    screen.cursor.fg = ambre if actif else terne
    screen.cursor.bold = actif
    title = tab.title if len(tab.title) <= 18 else tab.title[:17] + "…"
    screen.draw(title)
    screen.cursor.bold = False
    cwd = _cwd(tab) if actif else ""
    if cwd and cwd != tab.title:
        screen.cursor.fg = GRIS
        screen.draw("   " + cwd)
    screen.draw("  ")
    return screen.cursor.x
