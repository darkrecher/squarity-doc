import random
import squarity
from squarity import Coord, GameObject

from radioactivity_definitions import NB_RAD_COLOR, NAME_FROM_RAD_COLOR


class LootManager():

    LOOT_SLOWNESS = 15
    OFFSET_OUT = -1000

    def __init__(self, layer_loot, rect_shop):
        self.layer_loot = layer_loot
        # TODO : deux coord_dest : shop pour la money, labo pour les flasks.
        self.coord_dest = rect_shop.coord_upleft()
        # TODO : il faut qu'on puisse configurer le niveau,
        # pour dire combien on a de money au départ.
        # Ou alors c'est un objet qui donne la money initiale.
        self.money = 5
        self.flasks = [0 for _ in range(NB_RAD_COLOR)]
        self.gobjs_loot_moving = []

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
        self.gobjs_loot_moving.append(gobj_money)
        self.layer_loot.add_game_object(gobj_money)

    def remove_ended_anim_gobjs(self):
        if not self.gobjs_loot_moving:
            return
        gobjs_to_remove = []
        for gobj in self.gobjs_loot_moving:
            if (
                gobj.image_modifier.area_offset_y == self.OFFSET_OUT
                and gobj.get_nb_undone_transitions() == 0
            ):
                gobjs_to_remove.append(gobj)
        for gobj in gobjs_to_remove:
            self.layer_loot.remove_game_object(gobj)
            self.gobjs_loot_moving.remove(gobj)

    def _add_transitions_to_flask(self, gobj_loot, coord_start):
        index_color = int(gobj_loot.loot_color)
        self.flasks[index_color] += 1
        delay_before_move = 700
        d_x = (coord_start.x - self.coord_dest.x)
        d_y = (coord_start.y - self.coord_dest.y)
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
        # de devoir ajouter 2 transition pour un pauvre offset de coord.
        for field_name in "area_offset_x", "area_offset_y":
            gobj_loot.image_modifier.add_transition(
                squarity.TransitionSteps(
                    field_name,
                    (
                        (delay_before_move, 0.0),
                        (delay_move, 0.5),
                        (0, self.OFFSET_OUT),
                    )
                )
            )

    def add_gobj_flask_from_desac(self, color, coord_desac):
        gobj_flask = GameObject(
            coord_desac,
            "flask_" + NAME_FROM_RAD_COLOR[color],
            image_modifier=squarity.ComponentImageModifier(
                area_scale_x=2.0,
                area_scale_y=2.0,
            )
        )
        gobj_flask.loot_color = color
        self.layer_loot.add_game_object(gobj_flask)
        # TODO : si pas de labo sur la map, on ajoute pas la transition tout de suite.
        # le flask reste dans l'aire de jeu, en attendant de construire le labo.
        self._add_transitions_to_flask(gobj_flask, coord_desac)
        self.gobjs_loot_moving.append(gobj_flask)

