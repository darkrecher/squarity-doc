import squarity
from squarity import Coord, GameObject

from generic_game_functions import compute_gobjs_numeric_value
from radioactivity_definitions import RadColor, NAME_FROM_RAD_COLOR, NB_RAD_COLOR


class BuyableElem():

    def __init__(
        self, price_money, price_flasks, shop_sprite_name, building_size=(3, 3), unlock_id=None, buyable_once=True
    ):
        self.price_money = price_money
        self.price_flasks = price_flasks
        self.shop_sprite_name = shop_sprite_name
        self.building_size = building_size
        self.unlock_id = unlock_id
        self.buyable_once = buyable_once
        self.y_location = None

    def put_in_shop(self, y):
        self.y_location = y

    def compute_gobjs_for_display(self):
        if self.y_location is None:
            raise Exception("the y_location coord must be defined")
        y = self.y_location
        gobjs = []
        cur_x = 3
        gobj_elem = GameObject(
            Coord(cur_x, y),
            self.shop_sprite_name,
            # TODO : c'est spécifique au ground dome.
            # Faudra gérer ça mieux quand y'aura plusieurs objets à vendre.
            image_modifier=squarity.ComponentImageModifier(
                area_scale_x=0.33, area_scale_y=0.33,
            )
        )
        gobjs.append(gobj_elem)
        cur_x += 2

        gobjs.append(GameObject(Coord(cur_x, y), "semicolon"))
        cur_x += 2
        rendered_price_elem = False

        if self.price_money:
            gobjs.extend(
                compute_gobjs_numeric_value(
                    Coord(cur_x, y),
                    self.price_money,
                    Coord(cur_x - 1, y),
                )
            )
            gobjs.append(GameObject(Coord(cur_x + 1, y), "money"))
            cur_x += 3
            rendered_price_elem = True

        for index_col in range(NB_RAD_COLOR):
            price_flask = self.price_flasks[index_col]
            if price_flask:
                color_name = NAME_FROM_RAD_COLOR[RadColor(index_col)]
                sprite_flask = f"flask_{color_name}"
                if rendered_price_elem:
                    gobjs.append(GameObject(Coord(cur_x, y), "plus_sign"))
                    cur_x += 2
                gobjs.append(GameObject(Coord(cur_x, y), sprite_flask))
                cur_x += 1
                # C'est pas géré si on a des prix avec plus de 2 flasks.
                # Mais ce cas est pas censé arriver.
                if price_flask > 1:
                    gobjs.append(GameObject(Coord(cur_x, y), sprite_flask))
                    cur_x += 1
                cur_x += 1
                rendered_price_elem = True
        return gobjs

