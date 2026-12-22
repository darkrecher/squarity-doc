import random
import squarity
from squarity import GameObject

from constants import GAME_RECT
from generic_game_functions import display_ihm_rect
from interaction_base import Interactions, InteractionBase, InteracResType, InteracResult


class InteractionSelectBuildingPos(InteractionBase):

    def __init__(
        self,
        layer_ihm,
        layer_movable_objs,
        main_shop,
        is_tile_buildable,
        place_building
    ):
        super().__init__(Interactions.SELECT_BUILDING_POS)
        self.layer_ihm = layer_ihm
        self.layer_movable_objs = layer_movable_objs
        self.main_shop = main_shop
        self.is_tile_buildable = is_tile_buildable
        self.place_building = place_building
        self.block_other_interactions = True
        self.gobj_cancel_shakable = GameObject(
            self.main_shop.rect_shop.coord_upleft(),
            "cancel_shop",
            image_modifier=squarity.ComponentImageModifier(
                img_size_x=64, img_size_y=64,
            ),
        )
        self.current_building = None
        self.building_size = None
        self.building_coord_to_confirm = None
        self.ihm_gobjs = []

    # TODO : si on pouvait passer des paramètres à cette fonction, ce serait cool.
    # Parce que là, le building à construire est transmis par une imbrication de variables,
    # qui part de la main_shop. C'est un peu n'importe quoi.
    def on_enter(self):
        self.layer_movable_objs.add_game_object(self.gobj_cancel_shakable)
        if (
            self.main_shop.selected_buyable
            and self.main_shop.selected_buyable.associated_building
        ):
            self.current_building = self.main_shop.selected_buyable.associated_building
            self.building_size = self.current_building.size
        else:
            raise Exception(
                "We must find other ways to transfer the building to build"
            )
        self.building_coord_to_confirm = None
        self.shake_counter = 0

    def process_click(self, coord):
        if self.main_shop.rect_shop.in_bounds(coord):
            return InteracResult(None, InteracResType.UNSTACK_INTERAC_MODE)

        rect_to_check = squarity.Rect(coord.x, coord.y, *self.building_size)
        print("rect_to_check", rect_to_check)
        showable_failed_coords = []
        can_build = True
        for c in squarity.Sequencer.iter_on_rect(rect_to_check):
            if not GAME_RECT.in_bounds(c):
                can_build = False
            elif not self.is_tile_buildable(c):
                showable_failed_coords.append(c.clone())
                can_build = False
        if not can_build:
            if self.building_coord_to_confirm is not None:
                self.remove_ihm_gobjs()
                self.building_coord_to_confirm = None
            if not self.ihm_gobjs:
                for c in showable_failed_coords:
                    gobj = GameObject(c, "red_cross")
                    self.ihm_gobjs.append(gobj)
                    self.layer_ihm.add_game_object(gobj)
                red_rect_gobjs = display_ihm_rect(
                    self.layer_ihm,
                    squarity.Rect(coord.x, coord.y, 3, 3),
                    "red",
                )
                self.ihm_gobjs.extend(red_rect_gobjs)
                self.shake_counter += 1
                if self.shake_counter > 3:
                    # La personne qui joue a échoué trop souvent à placer un building.
                    # On shake le bouton permettant d'annuler le placement.
                    # Car on comprend pas forcément qu'on peut annuler en cliquant sur la shop.
                    self.shake_gobj_cancel()
                event_result = squarity.EventResult()
                event_result.add_delayed_callback(
                    squarity.DelayedCallBack(
                        800, self.remove_ihm_gobjs_with_check
                    )
                )
                return InteracResult(event_result=event_result)
            return

        self.remove_ihm_gobjs()
        self.shake_counter = 0
        if self.building_coord_to_confirm is None or self.building_coord_to_confirm != coord:
            self.building_coord_to_confirm = coord.clone()
            green_rect_gobjs = display_ihm_rect(
                self.layer_ihm,
                squarity.Rect(coord.x, coord.y, 3, 3),
                "green",
            )
            self.ihm_gobjs.extend(green_rect_gobjs)
            gobj = GameObject(coord, "ihm_green_tick")
            self.ihm_gobjs.append(gobj)
            self.layer_ihm.add_game_object(gobj)
        else:
            self.place_building(coord)
            if self.current_building.interaction_mode_on_placement:
                print("interaction building paf", self.current_building.interaction_mode_on_placement)
                return InteracResult(
                    self.current_building.interaction_mode_on_placement
                )
            else:
                return InteracResult(Interactions.REVEAL_TILE)

    def on_out(self):
        self.remove_ihm_gobjs()
        self.layer_movable_objs.remove_game_object(self.gobj_cancel_shakable)

    def remove_ihm_gobjs(self):
        for gobj in self.ihm_gobjs:
            self.layer_ihm.remove_game_object(gobj)
        self.ihm_gobjs[:] = []

    def remove_ihm_gobjs_with_check(self):
        if self.building_coord_to_confirm is None:
            self.remove_ihm_gobjs()

    def shake_gobj_cancel(self):
        self.gobj_cancel_shakable.image_modifier.add_transition(
            squarity.TransitionSteps("area_scale_x", ((25, 1.5), (250, 1.5), (25, 1)))
        )
        self.gobj_cancel_shakable.image_modifier.add_transition(
            squarity.TransitionSteps("area_scale_y", ((25, 1.5), (250, 1.5), (25, 1)))
        )
        offsets_x = (
            [(25, -0.5)]
            + [ (25, random.random() - 1.0) for _ in range(10) ]
            + [(25, 0.0)]
        )
        offsets_y = (
            [(25, -0.5)]
            + [ (25, random.random() - 1.0) for _ in range(10) ]
            + [(25, 0.0)]
        )
        self.gobj_cancel_shakable.image_modifier.add_transition(
            squarity.TransitionSteps("area_offset_x", tuple(offsets_x))
        )
        self.gobj_cancel_shakable.image_modifier.add_transition(
            squarity.TransitionSteps("area_offset_y", tuple(offsets_y))
        )
