# https://squarity.fr/game/#fetchez_githubgist_darkrecher/6ac1768472ecd954d4818ef1dbd59d6c/raw/radioactivesweeper.txt
# https://tinyurl.com/radswp123

# taille de l'aire de jeu : 30, 20 ??

# pif paf

# TODO : le crackled wall doit être plus craquelé que ça, et un peu foncé.

from constants import INDEX_LEVEL, GAME_RECT

import random
import squarity
from squarity import Coord, GameObject

from generic_game_functions import iter_around
from init_window_functions import init_window_background, init_window_frame
from radioactivity_definitions import RadColor, NB_RAD_COLOR
from radioactivity_layer import RadioactivityLayer
from interaction_base import InteracResType
from desactivation_result import DesacRes
from interaction_reveal_tile import InteractionRevealTile
from desac_dome import DesacDome
from interaction_use_desac_dome import InteractionUseDesacDome
from loot_manager import LootManager
from main_shop import MainShop
from isolation_zone_manager import IsolationZoneManager
from interaction_main_shop import InteractionMainShop
from interaction_select_building_pos import InteractionSelectBuildingPos
from interaction_isolate_zone import InteractionIsolateZone
from buyable_elem import BuyableElemDesacDome
from buildings import BuildingDesacDome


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
        #  - dome_full, cancel_shop,
        #  - le loot qui se déplace d'un baril désactivé vers la shop.
        self.layer_movable_objs_1 = squarity.Layer(self, self.w, self.h, True)
        self.layers.append(self.layer_movable_objs_1)
        # Contient les croix rouge indiquant qu'on a mal posé un dôme.
        # TODO : Faudrait plus, sinon ça mérite pas de créer un layer pour ça.
        self.layer_ihm = squarity.Layer(self, self.w, self.h, False)
        self.layers.append(self.layer_ihm)
        # Contient les objets : dome_color_xxxx et le isolation rect
        self.layer_movable_objs_2 = squarity.Layer(self, self.w, self.h, True)
        self.layers.append(self.layer_movable_objs_2)
        self.layer_window_bg = squarity.Layer(self, self.w, self.h, False)
        self.layer_window_frame = squarity.Layer(self, self.w, self.h, False)
        self.layer_shop_ihm = squarity.Layer(self, self.w, self.h, False)
        self.gobjs_red_crosses = []
        self.ended_game = False
        self.end_game_phrase = ""
        # Layer dans lequel on mettra juste des booleans, pour dire où se trouve les buildings.
        # TODO : Faudra le gérer autrement, parce qu'il y a les tiles buildables et les tiles pas buildable,
        # avec la super-idée de la zone qui s'étend autour de la main_shop.
        self.layer_has_building = squarity.Layer(self, self.w, self.h)
        for c in squarity.Sequencer.iter_on_rect(GAME_RECT):
            tile = self.layer_has_building.get_tile(c)
            tile.has_b = False
        self.rect_shop = squarity.Rect(SHOP_POSITION.x, SHOP_POSITION.y, 2, 2)
        self.loot_manager = LootManager(self.layer_movable_objs_1, self.rect_shop)

        price_and_color = (
            (5, RadColor.YELLOW),
            (5, RadColor.GREEN),
            (10, RadColor.PURPLE),
            (10, RadColor.ORANGE),
        )
        buyable_elements = []
        for price, rad_color in price_and_color:
            building_desac_dome = BuildingDesacDome(
                self.place_desac_dome, rad_color
            )
            buyable_desac_dome = BuyableElemDesacDome(
                price, [0] * NB_RAD_COLOR, rad_color, building_desac_dome
            )
            buyable_elements.append(buyable_desac_dome)
        self.main_shop = MainShop(
            self.rect_shop,
            self.layer_shop_ihm,
            self.loot_manager,
            buyable_elements,
        )
        self.isolation_zone_manager = IsolationZoneManager(
            self.layer_block,
            self.layer_movable_objs_2,
        )

        self.interact_mode_reveal = InteractionRevealTile(
            self.layer_radact,
            self.layer_block,
            self.loot_manager,
            self.end_game_with_fail
        )
        self.interact_mode_use_desac_dome = InteractionUseDesacDome(
            self.layer_ihm,
            self.end_game_with_fail,
            self.process_desactivation,
        )
        self.cur_interac_mode = self.interact_mode_reveal
        self.stacked_interact_mode = []
        for c in squarity.Sequencer.iter_on_rect(self.rect_shop):
            tile = self.layer_has_building.get_tile(c)
            tile.has_b = True
        init_window_background(self.layer_window_bg)
        init_window_frame(self.layer_window_frame)

        self.interact_mode_main_shop = InteractionMainShop(
            self.layers,
            self.main_shop,
            self.loot_manager,
            self.layer_window_bg,
            self.layer_window_frame,
            self.layer_shop_ihm,
        )
        self.interact_mode_select_building_pos = InteractionSelectBuildingPos(
            self.layer_ihm,
            self.layer_movable_objs_1,
            self.main_shop,
            self.is_tile_buildable,
            self.place_building,
        )
        self.interact_mode_isolate_zone = InteractionIsolateZone(
            self.isolation_zone_manager
        )

        interaction_modes_temp = (
            self.interact_mode_reveal,
            self.interact_mode_use_desac_dome,
            self.interact_mode_main_shop,
            self.interact_mode_select_building_pos,
            self.interact_mode_isolate_zone,
        )
        self.interaction_modes = {
            interact_mode.name: interact_mode
            for interact_mode
            in interaction_modes_temp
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
        # TODO : si on ajoute un dôme dans le jeu, faut notifier la shop,
        # pour faire comme si on l'avait acheté, pour réactualiser les prix.
        # ou alors, on définit juste une config de ce qu'il y a au début du niveau.
        # Si on dit que y'a des dômes, eh ben ils sont pas dispos dans la main_shop.
        # D'ailleurs y'aura des dômes pas présent ET pas dispo (pour les niveaux simples où y'a pas tous les types de barils)
        # Bref, faut rendre ce bordel configurable.
        if INDEX_LEVEL == 1:
            self.put_barrels_level_1()
        else:
            self.put_barrels_level_2()

        self.layer_radact.compute_rad_indicators()
        self.nb_crackled_blocks = 0

    def put_barrels_level_1(self):
        forbidden_rect_1 = squarity.Rect(0, 0, 9, 13)
        for _ in range(12):
            coord_barrel = Coord(
                random.randrange(0, self.w),
                random.randrange(0, self.h)
            )
            barrel_color = random.choice((RadColor.YELLOW, RadColor.GREEN, RadColor.PURPLE, RadColor.ORANGE))
            # booo !!
            if _ == 0:
                coord_barrel = Coord(9, 3)
                barrel_color = RadColor.ORANGE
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
            barrel_color = random.choice((RadColor.YELLOW, RadColor.GREEN, RadColor.PURPLE, RadColor.ORANGE))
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

        # Déplacement du dôme vers la case à désactiver
        if desac_result.anim_step == 0:
            gobj_dome = desac_result.desac_dome.gobj_dome
            dome_move_delay = desac_result.dome_travel_delay
            gobj_dome.add_transition(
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

        #  TODO : animation avec une explosion dans le dôme. Boum !!!
        elif desac_result.anim_step == 1:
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

        # Retour du dôme à sa position d'origine.
        elif desac_result.anim_step == 2:
            gobj_dome = desac_result.desac_dome.gobj_dome
            dome_move_delay = desac_result.dome_travel_delay
            gobj_dome.add_transition(
                squarity.TransitionSteps(
                    "coord",
                    ((dome_move_delay, desac_result.desac_dome.coord_upleft), )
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

        else:
            delay_ms = None

        ev = squarity.EventResult()
        if delay_ms is None:
            #print("ok release lock")
            ev.punlocks_custom.append("lock_desactivation")
        else:
            desac_result.anim_step += 1
            func = lambda: self.process_desactivation(desac_result)
            ev.add_delayed_callback(squarity.DelayedCallBack(delay_ms, func))
        return ev

    def place_building(self, coord_upleft):
        # TODO : une petite animation de construction de building, ce serait classe !
        selected_buyable = self.main_shop.selected_buyable
        if selected_buyable is None:
            print("Fail place building select buyable")
            return
        building = selected_buyable.associated_building
        if building is None:
            print("Fail place building building")
            return
        rect_dome = squarity.Rect(coord_upleft.x, coord_upleft.y, *building.size)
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
        building.func_place_on_area(coord_upleft)

    def place_desac_dome(self, coord_upleft, rad_color):
        desac_dome = DesacDome(self, coord_upleft, rad_color)
        self.interact_mode_use_desac_dome.add_desac_dome(desac_dome)

    def end_game_with_fail(self, end_game_phrase):
        self.ended_game = True
        self.end_game_phrase = end_game_phrase
        for c in squarity.RectIterator(GAME_RECT):
            self.layer_block.remove_at_coord(c)
        print(self.end_game_phrase)
        score = self.loot_manager.get_score()
        print(f"score: {score}")

    def process_interac_result(self, interac_result):
        irt = interac_result.interac_res_type
        if irt == InteracResType.SET_INTERAC_MODE:
            self.cur_interac_mode.on_out()
            self.cur_interac_mode = self.interaction_modes[
                interac_result.next_interac_id
            ]
            self.cur_interac_mode.on_enter()
            print("new interac mode:", self.cur_interac_mode.name)
        elif irt == InteracResType.STACK_INTERAC_MODE:
            # TODO : ne garder que les X derniers éléments de la stack, sinon ça n'a aucun sens.
            self.stacked_interact_mode.append(self.cur_interac_mode)
            self.cur_interac_mode = self.interaction_modes[
                interac_result.next_interac_id
            ]
            self.cur_interac_mode.on_enter()
            print("stacking. new is:", self.cur_interac_mode.name)
            print("stack is ", self.stacked_interact_mode)
        elif irt == InteracResType.UNSTACK_INTERAC_MODE:
            self.cur_interac_mode.on_out()
            self.cur_interac_mode = self.stacked_interact_mode.pop()
            print("unstack. back to:", self.cur_interac_mode.name)

    def on_click(self, coord):
        # TODO : ceci devrait être un interaction mode, mais vu qu'il va dégager assez vite, on le garde là pour l'instant.
        if self.ended_game:
            print(self.end_game_phrase)
            return

        interac_result = None
        if not self.cur_interac_mode.block_other_interactions:
            for interaction_mode in self.interaction_modes.values():
                if interaction_mode.can_change_interaction_mode and self.cur_interac_mode != interaction_mode:
                    interac_result = interaction_mode.try_to_change_interaction_mode(coord)
                    if interac_result is not None:
                        break

        if interac_result is None:
            interac_result = self.cur_interac_mode.process_click(coord)

        if interac_result is not None:
            self.process_interac_result(interac_result)
            event_result = interac_result.event_result
        else:
            event_result = None
        self.loot_manager.remove_ended_anim_gobjs()
        return event_result

    def on_button_action(self, action_name):
        print(action_name)
        interac_result = self.interact_mode_isolate_zone.process_action(self.cur_interac_mode)
        if interac_result is not None:
            self.process_interac_result(interac_result)

