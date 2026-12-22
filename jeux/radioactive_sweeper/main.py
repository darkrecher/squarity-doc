# https://squarity.fr/game/#fetchez_githubgist_darkrecher/6ac1768472ecd954d4818ef1dbd59d6c/raw/radioactivesweeper.txt
# https://tinyurl.com/radswp123

# taille de l'aire de jeu : 30, 20 ??

# pif paf

# TODO : redessiner les barils, vu de haut.
# TODO : dessin de dôme cassé.
# TODO : quand on vient de poser un dôme, on le sélectionne automatiquement. En général si on vient de s'acheter un truc, c'est pour s'en servir.
# TODO : le baril désactivé ne doit pas montrer son ancienne couleur. On s'en fout.
# TODO : le crackled wall doit être plus craquelé que ça, et un peu foncé.

from constants import INDEX_LEVEL, GAME_RECT

import random
import squarity
from squarity import Coord, GameObject

from generic_game_functions import iter_around
from radioactivity_definitions import RadColor
from radioactivity_layer import RadioactivityLayer
from interaction_base import InteracResType
from desactivation_result import DesacRes
from interaction_reveal_tile import InteractionRevealTile
from desac_dome import DesacDome
from interaction_use_desac_dome import InteractionUseDesacDome
from loot_manager import LootManager
from main_shop import MainShop
from interaction_main_shop import InteractionMainShop
from interaction_define_dome import InteractionDefineDome
from interaction_place_building import InteractionPlaceBuilding
from buyable_elem import BuyableElemDesacDome
from buildings import BuildingDesacDome
from desac_dome_config import DesacDomeShape


# Ça changera selon les niveaux.
SHOP_POSITION = Coord(1, 3)

class GameModel(squarity.GameModelBase):

    def on_start(self):
        if GAME_RECT.w != self.w or GAME_RECT.h != self.h:
            raise Exception("Fix your code or your config, dumbass!!")
        # Contient les objets :
        # carrés noirs, buildings (shop, dome_ground_base, ...)
        self.layer_background = self.layer_main
        # TO-DO LIB : les params width et height devraient être des params facultatifs.
        self.layer_radact = RadioactivityLayer(self, self.w, self.h, False)
        self.layer_radact.init_with_rad_tiles()
        self.layers.append(self.layer_radact)
        self.layer_block = squarity.Layer(self, self.w, self.h, False)
        self.layers.append(self.layer_block)
        # Contient les objets :
        #  - dome_full, dome_border_x, dome_corner_x, dome_tshape_x, cancel_shop,
        #  - le loot qui se déplace d'un baril désactivé vers la shop.
        #  - le ground_base qui se déplace quand on ouvre la fenêtre de define dome.
        self.layer_movable_objs_1 = squarity.Layer(self, self.w, self.h, True)
        self.layers.append(self.layer_movable_objs_1)
        # Contient les croix rouge indiquant qu'on a mal posé un dôme.
        # TODO : Faudrait plus, sinon ça mérite pas de créer un layer pour ça.
        self.layer_ihm = squarity.Layer(self, self.w, self.h, False)
        self.layers.append(self.layer_ihm)
        # Contient les objets : dome_color_xxxx
        self.layer_movable_objs_2 = squarity.Layer(self, self.w, self.h, True)
        self.layers.append(self.layer_movable_objs_2)
        self.layer_window_bg = squarity.Layer(self, self.w, self.h, False)
        self.layer_window_frame = squarity.Layer(self, self.w, self.h, False)
        self.layer_shop_ihm = squarity.Layer(self, self.w, self.h, False)
        self.layer_define_dome_ihm = squarity.Layer(self, self.w, self.h, False)
        self.gobjs_red_crosses = []
        self.ended_game = False
        self.end_game_phrase = ""
        # Layer dans lequel on mettra juste des booleans, pour dire où se trouve les buildings.
        self.layer_has_building = squarity.Layer(self, self.w, self.h)
        for c in squarity.Sequencer.iter_on_rect(GAME_RECT):
            tile = self.layer_has_building.get_tile(c)
            tile.has_b = False
        self.rect_shop = squarity.Rect(SHOP_POSITION.x, SHOP_POSITION.y, 2, 2)
        self.loot_manager = LootManager(self.layer_movable_objs_1, self.rect_shop)
        self.main_shop = MainShop(self.rect_shop, self.layer_shop_ihm, self.loot_manager)

        price_and_color = (
            (5, RadColor.YELLOW),
            (5, RadColor.GREEN),
            (10, RadColor.PURPLE),
        )
        for price, rad_color in price_and_color:
            building_desac_dome = BuildingDesacDome(
                self.place_desac_dome, rad_color
            )
            buyable_desac_dome = BuyableElemDesacDome(
                price, [0, 0, 0], rad_color, building_desac_dome
            )
            self.main_shop.add_buyable_elem(buyable_desac_dome)

        # TODO : faut pas passer les name en param. C'est en dur dans la classe héritée.
        self.interact_mode_reveal = InteractionRevealTile(
            "reveal_tile",
            self.layer_radact,
            self.layer_block,
            self.loot_manager,
            self.end_game_with_fail
        )
        self.interact_mode_use_desac_dome = InteractionUseDesacDome(
            "use_desac_dome",
            self.layer_ihm,
            self.end_game_with_fail,
            self.process_desactivation,
        )
        self.cur_interac_mode = self.interact_mode_reveal
        self.stacked_interact_mode = []
        for c in squarity.Sequencer.iter_on_rect(self.rect_shop):
            tile = self.layer_has_building.get_tile(c)
            tile.has_b = True
        self.init_window_background(self.layer_window_bg)
        self.init_window_frame(self.layer_window_frame)

        self.interact_mode_main_shop = InteractionMainShop(
            self.layers,
            self.main_shop,
            self.loot_manager,
            self.layer_window_bg,
            self.layer_window_frame,
            self.layer_shop_ihm,
        )
        self.interact_mode_define_dome = InteractionDefineDome(
            self.layers,
            self.layer_window_bg,
            self.layer_window_frame,
            self.layer_define_dome_ihm,
            self.layer_movable_objs_1,
            self.define_dome,
        )
        for rad_color in RadColor:
            self.interact_mode_define_dome.make_rad_color_available(rad_color)
        self.interact_mode_place_building = InteractionPlaceBuilding(
            self.layer_ihm,
            self.layer_movable_objs_1,
            self.main_shop,
            self.is_tile_buildable,
            self.place_building,
        )

        # TODO : faut gérer les interaction_id mieux que ça. Et y'a un nom de variable pourri "name" à changer.
        self.interaction_modes = {
            "reveal_tile": self.interact_mode_reveal,
            "use_desac_dome": self.interact_mode_use_desac_dome,
            "main_shop": self.interact_mode_main_shop,
            "place_building": self.interact_mode_place_building,
            "define_dome": self.interact_mode_define_dome,
        }

        rect_dome_zone = squarity.Rect(0, 0, 9, 12)
        for c in squarity.RectIterator(GAME_RECT):
            gobj = GameObject(c, "block")
            if not rect_dome_zone.in_bounds(c):
                self.layer_block.add_game_object(gobj)
            if not self.rect_shop.in_bounds(c):
                gobj = GameObject(c, "background")
                self.layer_background.add_game_object(gobj)

        self.gobj_shop = GameObject(
            self.rect_shop.coord_upleft(),
            "building_shop"
        )
        self.layer_background.add_game_object(self.gobj_shop)
        #desac_dome = DesacDome(self, DesacDomeShape.FULL, Coord(0, 0), RadColor.PURPLE)
        #self.interact_mode_use_desac_dome.add_desac_dome(desac_dome)
        # TODO : si on ajoute un dôme dans le jeu, faut notifier la shop,
        # pour faire comme si on l'avait acheté, pour réactualiser les prix.
        #self.interact_mode_define_dome.make_dome_unavailable(RadColor.PURPLE, DesacDomeShape.FULL)
        # TODO : Et faut gérer mieux que ça le "has_building"
        #for c in squarity.Sequencer.iter_on_rect(squarity.Rect(0, 0, 3, 3)):
        #    tile = self.layer_has_building.get_tile(c)
        #    tile.has_b = True

        if INDEX_LEVEL == 1:
            self.put_barrels_level_1()
        else:
            self.put_barrels_level_2()

        self.layer_radact.compute_rad_indicators()
        self.nb_crackled_blocks = 0

    # TODO : init_window_base et init_window_background à mettre dans une classe statique.
    def init_window_background(self, layer_window_bg):
        for coord in squarity.Sequencer.iter_on_rect(GAME_RECT):
            if GAME_RECT.on_border(coord):
                sprite_name = "transparent_dark"
            else:
                sprite_name = "window_bg_inner"
            gobj = GameObject(coord, sprite_name)
            layer_window_bg.add_game_object(gobj)

    def init_window_frame(self, layer_window):
        w = GAME_RECT.w
        h = GAME_RECT.h
        corners = (
            ("window_border_ul", Coord(0, 0)),
            ("window_border_ur", Coord(w - 1, 0)),
            ("window_border_dl", Coord(0, h - 1)),
            ("window_border_dr", Coord(w - 1, h - 1)),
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
        layer_window.add_game_object(
            GameObject(Coord(w - 3, 1), "window_border_l")
        )
        layer_window.add_game_object(
            GameObject(Coord(w - 2, 1), "window_button_close")
        )
        layer_window.add_game_object(
            GameObject(Coord(w - 3, 2), "window_border_dl")
        )
        layer_window.add_game_object(
            GameObject(Coord(w - 2, 2), "window_border_d")
        )

        for x in range(1, self.w - 1):
            gobj = GameObject(Coord(x, 3), "window_big_sep_i")
            layer_window.add_game_object(gobj)
        gobj_sep = layer_window.get_game_objects(Coord(0, 3))[0]
        gobj_sep.sprite_name = "window_big_sep_l"
        gobj_sep = layer_window.get_game_objects(Coord(self.w - 1, 3))[0]
        gobj_sep.sprite_name = "window_big_sep_r"

    def put_barrels_level_1(self):
        forbidden_rect_1 = squarity.Rect(0, 0, 9, 13)
        #forbidden_rect_2 = squarity.Rect(0, 0, 6, 3) TODO WIP booo !!
        for _ in range(12):
            coord_barrel = Coord(
                random.randrange(0, self.w),
                random.randrange(0, self.h)
            )
            barrel_color = random.choice((RadColor.YELLOW, RadColor.GREEN, RadColor.PURPLE))
            # booo !!
            if _ == 0:
                coord_barrel = Coord(9, 3)
                barrel_color = RadColor.PURPLE
            if not forbidden_rect_1.in_bounds(coord_barrel): # and not forbidden_rect_2.in_bounds(coord_barrel):
                tile_radact = self.layer_radact.get_tile(coord_barrel)
                no_barrel_around = all(
                    (tile_adj is None) or not tile_adj.barrel_strength
                    for tile_adj in tile_radact.adjacencies
                )
                if no_barrel_around:
                    self.layer_radact.add_barrel(coord_barrel, barrel_color)

    def put_barrels_level_2(self):

        forbidden_rect_1 = squarity.Rect(0, 0, 9, 12)
        xs = []
        increase_delay = 3
        cur_delay = increase_delay
        cur_mul = 1
        for x in range(self.w):
            xs.extend([x] * cur_mul)
            cur_delay -= 1
            if cur_delay == 0:
                cur_delay = increase_delay
                cur_mul += 1
        ys = []
        cur_delay = increase_delay
        cur_mul = 1
        for y in range(self.h):
            ys.extend([y] * cur_mul)
            cur_delay -= 1
            if cur_delay == 0:
                cur_delay = increase_delay
                cur_mul += 1

        candidate_coords = []
        for x in xs:
            for y in ys:
                c = Coord(x, y)
                if not forbidden_rect_1.in_bounds(c):
                    candidate_coords.append(c)
        random.shuffle(candidate_coords)
        barrel_coords = set()
        while len(barrel_coords) < 45:
            barrel_coords.add(candidate_coords.pop(0))

        #for _ in range(25):
        for coord_barrel in barrel_coords:
            #coord_barrel = Coord(
            #    random.randrange(0, self.w),
            #    random.randrange(0, self.h)
            #)
            barrel_color = random.choice((RadColor.YELLOW, RadColor.GREEN, RadColor.PURPLE))
            #if not forbidden_rect_1.in_bounds(coord_barrel):
            self.layer_radact.add_barrel(coord_barrel, barrel_color)

    def is_revealed(self, coord):
        return not bool(self.layer_block.get_game_objects(coord))

    def is_tile_buildable(self, coord):
        """
        Indique si la case aux coordonnées spécifiée peut avoir un building.
        """
        if not self.is_revealed(coord):
            return False
        tile_radact = self.layer_radact.get_tile(coord)
        if tile_radact.barrel_strength:
            return False
        if sum(tile_radact.rad_strengths):
            return False
        if self.layer_has_building.get_tile(coord).has_b:
            return False
        return True

    def deradioactivize(self, coord):
        tile_to_deradact = self.layer_radact.get_tile(coord)
        tile_to_deradact.deradioactivize()
        self.layer_block.remove_at_coord(coord)
        self.layer_radact.compute_rad_indicators()
        if self.layer_radact.no_more_barrels():
            self.ended_game = True
            final_score = 100 + self.loot_manager.get_score()
            if INDEX_LEVEL == 1:
                self.end_game_phrase = "Bravo !!! Augmentez de 1 la valeur de INDEX_LEVEL au début du code source, puis, relancez une partie"
            else:
                if final_score > 119:
                    self.end_game_phrase = "Bravo !!! Vous avez gagné ! Bientôt, de nouvelles versions de ce jeu seront créées."
                else:
                    self.end_game_phrase = "Bravo !!! Vous avez gagné ! Essayez de faire un score d'au moins 120."
            print(self.end_game_phrase)
            print(f"score: {final_score}")

    def crackle_block(self, coord):
        gobj_block = next(iter(self.layer_block.get_game_objects(coord)), None)
        if gobj_block and gobj_block.sprite_name != "crackled_block":
            gobj_block.sprite_name = "crackled_block"
            self.nb_crackled_blocks += 1

    def process_desactivation(self, desac_result):
        # Cette fonction s'occupe de gérer les animations dans le jeu, et aussi la game logic :
        # deradioactivize, génération du loot, vérification des correspondances de couleurs ...
        # FUTURE LIB : c'est relou cette gestion avec des callbacks.
        # Si je pouvais arriver à faire du async/await dans squarity, ce serait trop cool.
        delay_ms = None

        # Rotation du dôme, si nécessaire.
        if desac_result.anim_step == 0:
            rot_step = desac_result.rot_steps.pop(0)
            desac_result.desac_dome.rotate(rot_step)
            delay_ms = 200
            if not desac_result.rot_steps:
                desac_result.anim_step += 1

        # Déplacement du dôme vers la case à désactiver
        elif desac_result.anim_step == 1:
            fixed_desac_dome = desac_result.desac_dome.get_fixed_dome_cur()
            dome_move_delay = desac_result.dome_travel_delay
            fixed_desac_dome.gobj_dome.add_transition(
                squarity.TransitionSteps(
                    "coord",
                    ((dome_move_delay, desac_result.coord_dest_dome), )
                )
            )
            desac_result.desac_dome.gobj_dome_color.add_transition(
                squarity.TransitionSteps(
                    "coord",
                    ((dome_move_delay, desac_result.coord_desac), )
                )
            )
            delay_ms = dome_move_delay + 300
            desac_result.anim_step += 1

        #  TODO : animation avec une explosion dans le dôme. Boum !!!
        elif desac_result.anim_step == 2:
            all_revealed_around = True
            coord_desac = desac_result.coord_desac
            for c_around in iter_around(coord_desac, GAME_RECT):
                if not self.is_revealed(c_around):
                    all_revealed_around = False
                if not self.layer_radact.get_tile(c_around).barrel_strength:
                    self.crackle_block(c_around)
            if desac_result.desac_res == DesacRes.FAIL_BREAK_COLOR_MISMATCH:
                self.end_game_with_fail(
                    "Ce n'était pas la bonne couleur de radioactivité !! "
                    "Cliquez sur Exécuter pour recommencer une partie."
                )
                # TODO : plus besoin de la notion de cassage de dôme.
                # desac_result.desac_dome.break_dome()
            else:
                if self.layer_radact.get_tile(coord_desac).barrel_strength:
                    # Désactivation du baril radioactif
                    self.deradioactivize(coord_desac)
                    if all_revealed_around:
                        # Ajout du flask de loot, si la zone autour a été entièrement révélée
                        self.loot_manager.add_gobj_flask_from_desac(
                            desac_result.rad_color,
                            coord_desac
                        )
                else:
                    self.crackle_block(coord_desac)
            delay_ms = 300
            desac_result.anim_step += 1

        # Retour du dôme à sa position d'origine.
        elif desac_result.anim_step == 3:
            fixed_desac_dome = desac_result.desac_dome.get_fixed_dome_cur()
            dome_move_delay = desac_result.dome_travel_delay
            fixed_desac_dome.gobj_dome.add_transition(
                squarity.TransitionSteps(
                    "coord",
                    ((dome_move_delay, fixed_desac_dome.coord_dome), )
                )
            )
            coord_return_color = desac_result.desac_dome.coord_color_indic
            desac_result.desac_dome.gobj_dome_color.add_transition(
                squarity.TransitionSteps(
                    "coord",
                    ((dome_move_delay, coord_return_color), )
                )
            )
            delay_ms = dome_move_delay
            desac_result.anim_step += 1

        else:
            delay_ms = None

        ev = squarity.EventResult()
        if delay_ms is None:
            #print("ok release lock")
            ev.punlocks_custom.append("lock_desactivation")
        else:
            func = lambda: self.process_desactivation(desac_result)
            ev.add_delayed_callback(squarity.DelayedCallBack(delay_ms, func))
        return ev

    def place_building(self, pos_upleft):
        # TODO : une petite animation de construction de building, ce serait classe !
        selected_buyable = self.main_shop.selected_buyable
        if selected_buyable is None:
            print("Fail place building select buyable")
            return
        building = selected_buyable.associated_building
        if building is None:
            print("Fail place building building")
            return
        rect_dome = squarity.Rect(pos_upleft.x, pos_upleft.y, *building.size)
        self.loot_manager.buy(selected_buyable)
        self.main_shop.acknowledge_buying(selected_buyable)
        for c in squarity.Sequencer.iter_on_rect(rect_dome):
            # TODO : là on enlève le barrel, mais faut pas le faire à cet endroit là.
            tile_radact = self.layer_radact.get_tile(c)
            tile_radact.remove_inactive_barrel()
            tile_radact.compute_game_objects()
            tile = self.layer_has_building.get_tile(c)
            tile.has_b = True
        self.main_shop.unselect()
        building.func_place_on_area(pos_upleft)

    def place_ground_base(self, pos_upleft):
        desac_dome = DesacDome(self, pos_upleft, None, None)
        self.interact_mode_define_dome.add_empty_desac_dome(desac_dome)

    def define_dome(self, dome_to_define, rad_color, shape):
        dome_to_define.define_dome(rad_color, shape)
        self.interact_mode_define_dome.remove_empty_desac_dome(dome_to_define)
        self.interact_mode_define_dome.make_dome_unavailable(rad_color, shape)
        self.interact_mode_use_desac_dome.add_desac_dome(dome_to_define)

    def place_desac_dome(self, pos_upleft, rad_color):
        print("TODO place_desac_dome")
        desac_dome = DesacDome(self, pos_upleft, rad_color, DesacDomeShape.FULL)
        self.interact_mode_use_desac_dome.add_desac_dome(desac_dome)

    def end_game_with_fail(self, end_game_phrase):
        self.ended_game = True
        self.end_game_phrase = end_game_phrase
        for c in squarity.RectIterator(GAME_RECT):
            self.layer_block.remove_at_coord(c)
        print(self.end_game_phrase)
        score = self.loot_manager.get_score()
        print(f"score: {score}")

    def on_click(self, coord):
        # TODO : relire le truc ci-dessous et réactualiser. Et le mettre en docstring de interaction mode.
        # Faut définir un mode : "normal", "désactivation de baril", "nettoyage de baril", ...
        # Selon le mode, on exécute une fonction ou une autre.
        # Il y a des actions qui sont toujours valable quel que soit le mode.
        # Et il faut une fonction qui annule le mode en cours.
        # Exemple : en mode "nettoyage de baril", on clique sur le main shop.
        # Ça annule le truc en cours, et ça ouvre la boutique.
        # Autre exemple : en mode "désactivation de baril", on clique sur un dôme.
        # Ça annule la désactivation en cours, et ça en remet une autre, avec le nouveau dôme.
        # Éventuellement, un cadre blanc flashy, autour du building ou de la partie de building concernée,
        # qui indique le mode en cours.
        #
        # Quand il y a une interface d'ouvert (main shop, choix du dôme, ...) c'est aussi un mode.
        # Mais un mode que quand il est désactivé, on enlève l'interface concernée.
        #
        # Et peut-être que ces modes pourraient être définies par des classes héritées de InteractionMode.
        # Et le InteractionMode pourrait renvoyer un event, ou pas.
        #
        # Les fonctions exécutées par les modes sont des fonctions du GameModel. Comme ça y'a tout le bazar dedans.
        # Une classe InteractionMode est juste un ensemble de trucs dans lequel on met des infos et des fonctions.
        # Y'a pas vraiment de méthode dans InteractionMode.
        # Y'a aussi des infos du genre : est-ce que le mode est dans la game area ou pas ?
        # Ça permet de savoir si on détecte les clics sur la base ou les dômes, pour déclencher un changement de mode.
        # Exemple : en mode "achat dans la base", c'est non. En mode "désactivation de baril" c'est oui.

        # TODO : ceci devrait être un interaction mode, mais vu qu'il va dégager assez vite, on le garde là pour l'instant.
        if self.ended_game:
            print(self.end_game_phrase)
            return

        interac_result = None
        if not self.cur_interac_mode.block_other_interactions:
            for interac_mode_name, interaction_mode in self.interaction_modes.items():
                if interaction_mode.can_change_interaction_mode and self.cur_interac_mode != interaction_mode:
                    interac_result = interaction_mode.try_to_change_interaction_mode(coord)
                    if interac_result is not None:
                        break

        if interac_result is None:
            interac_result = self.cur_interac_mode.process_click(coord)

        if interac_result is not None:
            irt = interac_result.interac_res_type
            if irt == InteracResType.SET_INTERAC_MODE:
                self.cur_interac_mode.on_out()
                self.cur_interac_mode = self.interaction_modes[
                    interac_result.next_interac_id
                ]
                self.cur_interac_mode.on_enter()
                print("new interac mode:", self.cur_interac_mode.name)
            elif irt == InteracResType.STACK_INTERAC_MODE:
                self.stacked_interact_mode.append(self.cur_interac_mode)
                self.cur_interac_mode = self.interaction_modes[
                    interac_result.next_interac_id
                ]
                self.cur_interac_mode.on_enter()
                print("stack. new is:", self.cur_interac_mode.name)
            elif irt == InteracResType.UNSTACK_INTERAC_MODE:
                self.cur_interac_mode.on_out()
                self.cur_interac_mode = self.stacked_interact_mode.pop(0)
                print("unstack. back to:", self.cur_interac_mode.name)
            event_result = interac_result.event_result
        else:
            event_result = None

        self.loot_manager.remove_ended_anim_gobjs()

        return event_result

