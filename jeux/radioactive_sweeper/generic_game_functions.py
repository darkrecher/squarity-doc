from squarity import Coord, GameObject

def compute_gobjs_numeric_value(coord, value, coord_hundred=None, show_zero=False):
    gobjs = []
    value_tens_unit = value % 100
    if value_tens_unit >= 10 or value >= 100:
        gobj_unit = GameObject(coord, f"digi_unit_{value_tens_unit % 10}")
        gobjs.append(gobj_unit)
        gobj_tens = GameObject(coord, f"digi_ten_{value_tens_unit // 10}")
        gobjs.append(gobj_tens)
    elif value_tens_unit:
        gobj_unit = GameObject(coord, f"digi_sing_{value_tens_unit}")
        gobjs.append(gobj_unit)
    elif value == 0 and show_zero:
        gobj_unit = GameObject(coord, f"digi_unit_0")
        gobjs.append(gobj_unit)

    if value >= 100 and coord_hundred:
        gobjs.extend(
            compute_gobjs_numeric_value(coord_hundred, value // 100)
        )
    return gobjs

def display_numeric_value(layer_dest, coord, value, coord_hundred=None, show_zero=False):
    gobjs = compute_gobjs_numeric_value(coord, value, coord_hundred, show_zero)
    for gobj in gobjs:
        layer_dest.add_game_object(gobj)
    return gobjs

def display_ihm_rect(layer_dest, rect, color):
    sprite_prefix = f"ihm_rect_{color}_"
    x_right = rect.x + rect.w - 1
    y_down = rect.y + rect.h - 1
    gobjs = [
        GameObject(Coord(rect.x, rect.y), sprite_prefix + "7"),
        GameObject(Coord(x_right, rect.y), sprite_prefix + "1"),
        GameObject(Coord(x_right, y_down), sprite_prefix + "3"),
        GameObject(Coord(rect.x, y_down), sprite_prefix + "5"),
    ]
    for x in range(rect.x + 1, x_right):
        gobjs.append(GameObject(Coord(x, rect.y), sprite_prefix + "0"))
        gobjs.append(GameObject(Coord(x, y_down), sprite_prefix + "4"))
    for y in range(rect.y + 1, y_down):
        gobjs.append(GameObject(Coord(rect.x, y), sprite_prefix + "6"))
        gobjs.append(GameObject(Coord(x_right, y), sprite_prefix + "2"))
    for gobj in gobjs:
        layer_dest.add_game_object(gobj)
    return gobjs
