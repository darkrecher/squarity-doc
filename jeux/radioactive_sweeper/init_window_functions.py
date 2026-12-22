from constants import GAME_RECT
import squarity

from squarity import Coord, GameObject


def init_window_background(layer_window_bg):
    for coord in squarity.Sequencer.iter_on_rect(GAME_RECT):
        if GAME_RECT.on_border(coord):
            sprite_name = "transparent_dark"
        else:
            sprite_name = "window_bg_inner"
        gobj = GameObject(coord, sprite_name)
        layer_window_bg.add_game_object(gobj)

def init_window_frame(layer_window):
    w = GAME_RECT.w
    h = GAME_RECT.h
    corners = (
        ("window_border_ul", Coord(0, 0)),
        ("window_border_ur", Coord(w - 1, 0)),
        ("window_border_dl", Coord(0, h - 1)),
        ("window_border_dr", Coord(w - 1, h - 1)),
        ("window_border_l", Coord(w - 3, 1)),
        ("window_button_close", Coord(w - 2, 1)),
        ("window_border_dl", Coord(w - 3, 2)),
        ("window_border_d", Coord(w - 2, 2)),
    )
    for sprite_name, coord in corners:
        gobj = GameObject(coord, sprite_name)
        layer_window.add_game_object(gobj)
    for x in range(1, w - 1):
        gobj = GameObject(Coord(x, 0), "window_border_u")
        layer_window.add_game_object(gobj)
        gobj = GameObject(Coord(x, h - 1), "window_border_d")
        layer_window.add_game_object(gobj)
    for y in range(1, h - 1):
        gobj = GameObject(Coord(0, y), "window_border_l")
        layer_window.add_game_object(gobj)
        gobj = GameObject(Coord(w - 1, y), "window_border_r")
        layer_window.add_game_object(gobj)
    # TO-DO LIB : une fonction layer.new_gobj, qui renvoie le gobj.
    for x in range(1, w - 1):
        gobj = GameObject(Coord(x, 3), "window_big_sep_i")
        layer_window.add_game_object(gobj)
    gobj_sep = layer_window.get_game_objects(Coord(0, 3))[0]
    gobj_sep.sprite_name = "window_big_sep_l"
    gobj_sep = layer_window.get_game_objects(Coord(w - 1, 3))[0]
    gobj_sep.sprite_name = "window_big_sep_r"
