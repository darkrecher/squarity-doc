import random
import squarity
from squarity import Coord, GameObject

from radioactivity_definitions import NB_RAD_COLOR, NAME_FROM_RAD_COLOR


class LootManager():

    LOOT_SLOWNESS = 15
    OFFSET_OUT = -1000

    def __init__(self, layer_loot, rect_shop):
        self.layer_loot = layer_loot
        self.coord_dest = rect_shop.coord_upleft()
        # TODO : il faut qu'on puisse configurer le niveau,
        # pour dire combien on a de money au départ.
        # Ou alors c'est un objet qui donne la money initiale.
        self.money = 5
        self.flasks = [0, 0, 0]
        self.gobjs_money_moving = []

    def can_pay(self, money_to_pay, flasks_to_pay):
        to_pay = [money_to_pay] + flasks_to_pay
        owned = [self.money] + self.flasks
        for to_p, ow in zip(to_pay, owned):
            if to_p > ow:
                return False
        return True

    def can_buy(self, buyable_elem):
        b = buyable_elem
        return self.can_pay(b.price_money, b.price_flasks)

    def widthdraw(self, price_money, price_flasks):
        self.money -= price_money
        for index_col in range(NB_RAD_COLOR):
            self.flasks[index_col] -= price_flasks[index_col]

    def buy(self, buyable_elem):
        self.widthdraw(buyable_elem.price_money, buyable_elem.price_flasks)

    def get_amount(self):
        return self.money, self.flasks

    def get_score(self):
        return self.money + sum(self.flasks)

    def earn_money_from_tile(self, coord_money):
        self.money += 1
        # TODO : on met ces objets dans une list de réserve.
        # Comme ça, pas besoin d'en créer/détruire à chaque fois. Ce sera mieux pour la mémoire.
        gobj_money = GameObject(
            coord_money,
            "money",
            image_modifier=squarity.ComponentImageModifier()
        )
        gobj_money.image_modifier.add_transition(
            squarity.TransitionSteps(
                "area_offset_y",
                ((200, -1.1), (0, self.OFFSET_OUT))
            )
        )
        self.gobjs_money_moving.append(gobj_money)
        self.layer_loot.add_game_object(gobj_money)

    def remove_ended_anim_gobjs(self):
        if not self.gobjs_money_moving:
            return
        gobjs_to_remove = []
        for gobj in self.gobjs_money_moving:
            if (
                gobj.image_modifier.area_offset_y == self.OFFSET_OUT
                and gobj.get_nb_undone_transitions() == 0
            ):
                gobjs_to_remove.append(gobj)
        for gobj in gobjs_to_remove:
            self.layer_loot.remove_game_object(gobj)
            self.gobjs_money_moving.remove(gobj)


    def _add_transitions_to_gobj_loot(self, gobj_loot, delay_index, coord_start, area_offset_start):
        delay_before_move = 800 + delay_index * 50
        d_x = (coord_start.x + area_offset_start[0] - self.coord_dest.x)
        d_y = (coord_start.y + area_offset_start[1] - self.coord_dest.y)
        dist = (d_x ** 2 + d_y ** 2) ** 0.5
        delay_move = int(dist * self.LOOT_SLOWNESS)
        gobj_loot.add_transition(
            squarity.TransitionSteps(
                "coord",
                (
                    (delay_before_move, coord_start),
                    (delay_move, self.coord_dest),
                )
            )
        )
        # TO-DO LIB : c'est pas pratique du tout,
        # de devoir ajouter 2 transition pour une pauvre coord.
        field_names = ("area_offset_x", "area_offset_y")
        for ao_one_coord, field_name in zip(area_offset_start, field_names):
            if ao_one_coord != 0.5:
                gobj_loot.image_modifier.add_transition(
                    squarity.TransitionSteps(
                        field_name,
                        (
                            (delay_before_move, ao_one_coord),
                            (delay_move, 0.5),
                        )
                    )
                )

    def add_loot_gobjs_from_desac(self, fixed_desac_dome, color, coord_desac):
        gobjs_loot_added = []
        delay_indexes = list(range(len(
            fixed_desac_dome.money_offset_details
        )))
        random.shuffle(delay_indexes)
        for money_details, delay_index in zip(
            fixed_desac_dome.money_offset_details,
            delay_indexes
        ):
            coord_money = Coord(money_details[0], money_details[1])
            coord_money.move_by_vect(coord_desac)
            if len(money_details) >= 4:
                area_offset_start = money_details[2:4]
            else:
                area_offset_start = [0.0, 0.0]
            gobj_money = GameObject(
                coord_money,
                "money",
                image_modifier=squarity.ComponentImageModifier(
                    area_offset_x=area_offset_start[0],
                    area_offset_y=area_offset_start[1]
                )
            )
            gobj_money.loot_color = None
            self.layer_loot.add_game_object(gobj_money)
            self._add_transitions_to_gobj_loot(
                gobj_money, delay_index, coord_money, area_offset_start
            )
            gobjs_loot_added.append(gobj_money)

        if (0, 0) not in fixed_desac_dome.money_offset_details:
            sprite_name_flask = "flask_" + NAME_FROM_RAD_COLOR[color]
            gobj_flask = GameObject(
                coord_desac,
                sprite_name_flask,
                image_modifier=squarity.ComponentImageModifier(
                    area_scale_x=2.0,
                    area_scale_y=2.0,
                )
            )
            gobj_flask.loot_color = color
            self.layer_loot.add_game_object(gobj_flask)
            delay_index = len(fixed_desac_dome.money_offset_details)
            self._add_transitions_to_gobj_loot(
                gobj_flask, delay_index, coord_desac, (0, 0)
            )
            gobjs_loot_added.append(gobj_flask)

        if gobjs_loot_added:
            last_gobj = gobjs_loot_added[-1]
            last_gobj.set_callback_end_transi(
                lambda: self._remove_loot_gobjs(gobjs_loot_added)
            )

    def _remove_loot_gobjs(self, gobjs_loot):
        print("remove some gobj")
        for gobj in gobjs_loot:
            self.layer_loot.remove_game_object(gobj)
            if gobj.loot_color is None:
                self.money += 1
            else:
                index_color = int(gobj.loot_color)
                self.flasks[index_color] += 1
