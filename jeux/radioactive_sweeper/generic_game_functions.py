import squarity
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

def generate_gobj_details_for_rect(sprite_prefix, rect):
    x_right = rect.x + rect.w - 1
    y_down = rect.y + rect.h - 1
    gobj_details = [
        (Coord(rect.x, rect.y), sprite_prefix + "7"),
        (Coord(x_right, rect.y), sprite_prefix + "1"),
        (Coord(x_right, y_down), sprite_prefix + "3"),
        (Coord(rect.x, y_down), sprite_prefix + "5"),
    ]
    for x in range(rect.x + 1, x_right):
        gobj_details.append((Coord(x, rect.y), sprite_prefix + "0"))
        gobj_details.append((Coord(x, y_down), sprite_prefix + "4"))
    for y in range(rect.y + 1, y_down):
        gobj_details.append((Coord(rect.x, y), sprite_prefix + "6"))
        gobj_details.append((Coord(x_right, y), sprite_prefix + "2"))
    return gobj_details

def display_ihm_rect(layer_dest, rect, color):
    sprite_prefix = f"ihm_rect_{color}_"
    gobj_details = generate_gobj_details_for_rect(sprite_prefix, rect)
    gobjs = []
    for coord, sprite_name in gobj_details:
        gobj = GameObject(coord, sprite_name)
        layer_dest.add_game_object(gobj)
        gobjs.append(gobj)
    return gobjs

def iter_around(coord, rect_limit=None, diagonals=True, instanciate_coord=False):
    # TO-DO-LIB : fonction à mettre dans la lib de squarity.
    center_x = coord.x
    center_y = coord.y
    if not instanciate_coord:
        coord_cur = Coord(center_x, center_y)

    dirs = squarity.dirs.as_list
    if not diagonals:
        dirs = dirs[::2]

    for cur_dir in dirs:
        if instanciate_coord:
            coord_cur = Coord(
                center_x + cur_dir.vector[0],
                center_y + cur_dir.vector[1],
            )
        else:
            coord_cur.x = center_x + cur_dir.vector[0]
            coord_cur.y = center_y + cur_dir.vector[1]

        if rect_limit is None or rect_limit.in_bounds(coord_cur):
            yield coord_cur



