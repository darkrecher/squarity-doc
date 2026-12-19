import squarity
from squarity import GameObject

from interaction_base import InteractionBase, InteracResult


class InteractionUseDesacDome(InteractionBase):
    """
    Manager de tous les dômes placés dans l'aire de jeu.

    Gère les rotations, sélections/déselections, validation d'une désactivation,
    animation d'une désactivation, etc.

    Mais c'est toujours le GameModel qui désactive les barils.
    """

    def __init__(
        self,
        name,
        layer_ihm,
        end_game_with_fail,
        process_desactivation_anim
    ):
        super().__init__(name)
        self.can_change_interaction_mode = True
        self.layer_ihm = layer_ihm
        self.end_game_with_fail = end_game_with_fail
        self.process_desactivation_anim = process_desactivation_anim
        self.desac_domes = []
        self.selected_dome = None
        self.gobjs_red_crosses = []

    def try_to_change_interaction_mode(self, coord):
        for desac_dome in self.desac_domes:
            if (
                desac_dome.selection_rect.in_bounds(coord)
                and desac_dome.has_dome()
            ):
                self.selected_dome = desac_dome
                return InteracResult("use_desac_dome")

    def on_enter(self):
        self.selected_dome.select()

    def process_click(self, coord):

        for desac_dome in self.desac_domes:
            if desac_dome.selection_rect.in_bounds(coord):
                if self.selected_dome == desac_dome:
                    return InteracResult("reveal_tile")
                elif desac_dome.has_dome():
                    self.selected_dome.unselect()
                    self.selected_dome = desac_dome
                    self.selected_dome.select()
                    return

        desac_result = self.selected_dome.check_desactivation(coord)

        if desac_result.has_failed_from_reveals():
            for failed_coord in desac_result.failed_coords:
                gobj = GameObject(failed_coord, "red_cross")
                self.gobjs_red_crosses.append(gobj)
                self.layer_ihm.add_game_object(gobj)
            event_result = squarity.EventResult()
            event_result.add_delayed_callback(
                squarity.DelayedCallBack(
                    700,
                    self.remove_red_crosses
                )
            )
            return InteracResult(event_result=event_result)

        elif desac_result.must_show_dome_anim():
            self.selected_dome.unselect()
            fixed_desac_dome = self.selected_dome.dome_rotations[
                desac_result.rot_index
            ]
            coord_dest = coord.clone()
            coord_dest.move_by_vect(fixed_desac_dome.offset_sprite)
            coord_dest.move_by_vect(x=-1, y=-1)
            desac_result.desac_dome = self.selected_dome
            desac_result.coord_dest_dome = coord_dest
            desac_result.anim_step = 0 if desac_result.rot_steps else 1
            desac_result.coord_desac = coord
            desac_result.compute_dome_travel_delay(fixed_desac_dome.coord_dome)
            self.selected_dome = None
            event_result = squarity.EventResult()
            func = lambda: self.process_desactivation_anim(desac_result)
            event_result.add_delayed_callback(squarity.DelayedCallBack(1, func))
            event_result.plocks_custom.append("lock_desactivation")
            return InteracResult("reveal_tile", event_result=event_result)

    def on_out(self):
        print("on out use dome")
        if self.selected_dome:
            self.selected_dome.unselect()
        self.selected_dome = None

    def add_desac_dome(self, desac_dome):
        self.desac_domes.append(desac_dome)

    def remove_red_crosses(self):
        for gobj in self.gobjs_red_crosses:
            self.layer_ihm.remove_game_object(gobj)
        self.gobjs_red_crosses[:] = []
