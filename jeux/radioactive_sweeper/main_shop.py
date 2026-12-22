import squarity
from squarity import Coord, GameObject

from constants import GAME_RECT
from generic_game_functions import compute_gobjs_numeric_value
from buyable_elem import BuyableElemGroundBase


class MainShop():

    def __init__(self, rect_shop, layer_shop_ihm, loot_manager):
        self.rect_shop = rect_shop
        self.layer_shop_ihm = layer_shop_ihm
        self.loot_manager = loot_manager
        self.locked_buyables = {
            "money_2": [BuyableElemGroundBase(10, [0, 0, 0], unlock_id="money_3")],
            "money_3": [BuyableElemGroundBase(30, [0, 0, 0], unlock_id="money_4")],
            "money_4": [BuyableElemGroundBase(60, [0, 0, 0], unlock_id="money_5")],
            "money_5": [BuyableElemGroundBase(100, [0, 0, 0], unlock_id="money_6")],
            "money_6": [BuyableElemGroundBase(150, [0, 0, 0])],
            "flasks": [
                BuyableElemGroundBase(50, [2, 2, 0]),
                BuyableElemGroundBase(50, [2, 0, 2]),
                BuyableElemGroundBase(50, [0, 2, 2]),
            ]
        }
        self.buyables = [
            # TODO : crap
            # BuyableElemGroundBase(5, [0, 0, 0], unlock_id="money_2"),
            # BuyableElemGroundBase(0, [1, 0, 0], unlock_id="flasks"),
            # BuyableElemGroundBase(0, [0, 1, 0], unlock_id="flasks"),
            # BuyableElemGroundBase(0, [0, 0, 1], unlock_id="flasks"),
        ]
        self.selected_buyable = None
        self.gobjs_resources = []
        self.gobjs_buyables = []
        self.gobjs_dark = []
        self.gobjs_red_crosses = [
            GameObject(Coord(x, 0), "red_cross") for x in range(2, 5)
        ]
        self.render_static_gobjs()
        self.render_buyables()

    # TODO : on n'aura peut-être pas besoin de ça si on définit tous les buyables dès le début d'une partie.
    def add_buyable_elem(self, buyable_elem):
        self.buyables.append(buyable_elem)
        self.render_buyables()

    def render_static_gobjs(self):
        self.layer_shop_ihm.add_game_object(
            GameObject(Coord(1, 1), "shopkeeper")
        )
        coord_cur = Coord(13, 2)
        for sprite_name in ["money", "flask_ylw", "flask_grn", "flask_prp"]:
            gobj = GameObject(
                coord_cur,
                sprite_name,
                image_modifier=squarity.ComponentImageModifier(
                    area_offset_x=0.25, area_scale_x=2, area_scale_y=2
                )
            )
            self.layer_shop_ihm.add_game_object(gobj)
            coord_cur.move_by_vect(x=4)

    def render_buyables(self):
        # TO-DO LIB : une fonction dans la lib pour enlever tous les gobjs d'un layer.
        # Même si ça répondra pas à ce use case.
        for gobj in self.gobjs_buyables:
            self.layer_shop_ihm.remove_game_object(gobj)
        self.gobjs_buyables = []
        current_y = 4
        for buyable in self.buyables:
            buyable.put_in_shop(current_y)
            gobjs_for_display = buyable.compute_gobjs_for_display()
            for gobj in gobjs_for_display:
                self.layer_shop_ihm.add_game_object(gobj)
                self.gobjs_buyables.append(gobj)
            for x in range(1, GAME_RECT.w - 1):
                gobj = GameObject(Coord(x, current_y + 1), "window_lit_sep")
                self.layer_shop_ihm.add_game_object(gobj)
                self.gobjs_buyables.append(gobj)
            current_y += 2
        self._render_too_expensive()

    def render_resources(self):
        for gobj in self.gobjs_resources:
            self.layer_shop_ihm.remove_game_object(gobj)
        self.gobjs_resources = []
        cur_x = 12
        money, flasks = self.loot_manager.get_amount()
        vals = [money] + flasks
        for val in vals:
            gobjs_numeric_val = compute_gobjs_numeric_value(
                Coord(cur_x, 2), val, Coord(cur_x - 1, 2), True
            )
            self.gobjs_resources.extend(gobjs_numeric_val)
            cur_x += 4
            for gobj in gobjs_numeric_val:
                self.layer_shop_ihm.add_game_object(gobj)
        self._render_too_expensive()

    def select_buyable(self, coord):
        self.selected_buyable = None
        if not(2 <= coord.x < GAME_RECT.w - 2):
            return None
        for buyable in self.buyables:
            if buyable.y_location == coord.y:
                self.selected_buyable = buyable
                return self.selected_buyable
        return None

    def acknowledge_buying(self, bought=None):
        if bought is None:
            bought = self.selected_buyable
        self.unselect()
        unlock_id = bought.unlock_id
        if bought.buyable_once:
            self.buyables.remove(bought)
        if unlock_id is not None:
            locked_bs = self.locked_buyables.get(unlock_id)
            if locked_bs is not None:
                insert_at_start = sum(locked_bs[0].price_flasks) == 0
                if insert_at_start:
                    for buyable in locked_bs:
                        self.buyables.insert(0, buyable)
                else:
                    self.buyables.extend(locked_bs)
                del self.locked_buyables[unlock_id]
        self.render_buyables()

    def feedback_too_expensive(self, buyable=None):
        if buyable is None:
            buyable = self.selected_buyable
        y = buyable.y_location
        self.remove_feedback_too_expensive()
        for gobj in self.gobjs_red_crosses:
            # TO-DO LIB : une vraie fonction pour déplacer un objet dans un layer.
            # Parce que là, c'est bourrin.
            gobj._coord.y = y
            self.layer_shop_ihm.add_game_object(gobj)

    def remove_feedback_too_expensive(self):
        for gobj in self.gobjs_red_crosses:
            if gobj.layer_owner is not None:
                self.layer_shop_ihm.remove_game_object(gobj)

    def unselect(self):
        self.selected_buyable = None

    def _render_too_expensive(self):
        # TODO : C'est moche. Il faut assombrir toute la ligne.
        for gobj in self.gobjs_dark:
            self.layer_shop_ihm.remove_game_object(gobj)
        self.gobjs_dark = []
        for buyable in self.buyables:
            if not self.loot_manager.can_buy(buyable):
                y = buyable.y_location
                gobj = GameObject(Coord(3, y), "transparent_dark")
                self.layer_shop_ihm.add_game_object(gobj)
                self.gobjs_dark.append(gobj)
