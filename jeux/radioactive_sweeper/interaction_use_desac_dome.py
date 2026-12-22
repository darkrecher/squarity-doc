import squarity
from squarity import GameObject

from interaction_base import Interactions, InteractionBase, InteracResult
from desactivation_result import DesacRes, DesactivationResult


class InteractionUseDesacDome(InteractionBase):
    """
    Manager de tous les dômes placés dans l'aire de jeu.

    Gère les sélections/déselections, validation d'une désactivation,
    animation d'une désactivation, etc.

    Mais c'est toujours le GameModel qui désactive les barils.
    """

    def __init__(
        self,
        layer_ihm,
        end_game_with_fail,
        process_desactivation
    ):
        super().__init__(Interactions.USE_DESAC_DOME)
        self.can_change_interaction_mode = True
        self.layer_ihm = layer_ihm
        self.end_game_with_fail = end_game_with_fail
        self.process_desactivation = process_desactivation
        self.desac_domes = []
        self.selected_dome = None
        self.gobjs_red_crosses = []

    def try_to_change_interaction_mode(self, coord):
        for desac_dome in self.desac_domes:
            if desac_dome.selection_rect.in_bounds(coord):
                self.selected_dome = desac_dome
                return InteracResult(Interactions.USE_DESAC_DOME)

    def on_enter(self):
        self.selected_dome.select()

    def process_click(self, coord):

        for desac_dome in self.desac_domes:
            if desac_dome.selection_rect.in_bounds(coord):
                if self.selected_dome == desac_dome:
                    return InteracResult(Interactions.REVEAL_TILE)
                else:
                    self.selected_dome.unselect()
                    self.selected_dome = desac_dome
                    self.selected_dome.select()
                    return

        desac_res = self.selected_dome.check_desactivation(coord)

        if desac_res == DesacRes.FAIL_MAIN_TILE_REVEALED:
            gobj = GameObject(coord, "red_cross")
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

        elif desac_res in (
            DesacRes.SUCCESS,
            DesacRes.FAIL_BREAK_COLOR_MISMATCH,
        ):
            desac_result = DesactivationResult(
                desac_res, self.selected_dome, coord
            )
            self.selected_dome.unselect()
            self.selected_dome = None
            event_result = squarity.EventResult()
            func = lambda: self.process_desactivation(desac_result)
            event_result.add_delayed_callback(squarity.DelayedCallBack(1, func))
            event_result.plocks_custom.append("lock_desactivation")
            return InteracResult(
                Interactions.REVEAL_TILE,
                event_result=event_result,
            )

    def on_out(self):
        print("on out use dome")
        if self.selected_dome:
            self.selected_dome.unselect()
        self.selected_dome = None

    def add_desac_dome(self, desac_dome, auto_select=True):
        self.desac_domes.append(desac_dome)
        if auto_select:
            if self.selected_dome:
                self.selected_dome.unselect()
            self.selected_dome = desac_dome


    def remove_red_crosses(self):
        for gobj in self.gobjs_red_crosses:
            self.layer_ihm.remove_game_object(gobj)
        self.gobjs_red_crosses[:] = []
