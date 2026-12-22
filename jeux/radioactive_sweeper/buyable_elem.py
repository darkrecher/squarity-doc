import squarity
from squarity import Coord, GameObject

from generic_game_functions import compute_gobjs_numeric_value
from radioactivity_definitions import RadColor, NAME_FROM_RAD_COLOR, NB_RAD_COLOR


class BuyableElem():

    # TODO : faudra virer le param building_size, puisque j'ai un param building. Et unlock_id aussi, en fait.
    def __init__(
        self, price_money, price_flasks, building_size=(3, 3), unlock_id=None, buyable_once=True, associated_building=None
    ):
        self.price_money = price_money
        self.price_flasks = price_flasks
        self.building_size = building_size
        self.unlock_id = unlock_id
        self.buyable_once = buyable_once
        self.associated_building = associated_building
        self.y_location = None
        self.shop_gobjs = self._initialize_shop_gobjs()

    def _initialize_shop_gobjs(self):
        raise NotImplementedError()

    def put_in_shop(self, y):
        self.y_location = y

    def compute_gobjs_for_display(self):
        # TODO : on les fabrique tous au début, pour ne pas avoir à les refabriquer à chaque fois.
        # Et à chaque compute, on redéfinit juste leurs coordonnées, car ils peuvent avoir changé de ligne.
        # La main shop s'occupe de les enlever et les remettre, pour qu'ils soient dans la bonne tile du layer.
        if self.y_location is None:
            raise Exception("the y_location coord must be defined")
        y = self.y_location
        gobjs = []
        cur_x = 3

        for gobj in self.shop_gobjs:
            gobj.move_to(Coord(cur_x, y))
            gobjs.append(gobj)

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


class BuyableElemGroundBase(BuyableElem):
    def _initialize_shop_gobjs(self):
        gobj = GameObject(
            Coord(0, 0),
            "dome_ground_base",
            image_modifier=squarity.ComponentImageModifier(
                area_scale_x=0.33, area_scale_y=0.33,
            )
        )
        return [ gobj ]


class BuyableElemDesacDome(BuyableElem):
    def __init__(
        self, price_money, price_flasks, rad_color, associated_building
    ):
        self.rad_color = rad_color
        super().__init__(price_money, price_flasks, associated_building=associated_building)

    def _initialize_shop_gobjs(self):
        color_name = NAME_FROM_RAD_COLOR[self.rad_color]
        sprite_shop = f"dome_color_{color_name}"
        gobj_col = GameObject(Coord(0, 0), sprite_shop)
        gobj_dome = GameObject(
            Coord(0, 0),
            "dome_full",
            image_modifier=squarity.ComponentImageModifier(
                area_offset_x=-0.3, area_offset_y=-0.3,
                area_scale_x=0.54, area_scale_y=0.54,
            )
        )
        return [ gobj_dome, gobj_col ]

