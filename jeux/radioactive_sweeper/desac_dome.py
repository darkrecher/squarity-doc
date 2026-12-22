import squarity
from squarity import GameObject

from radioactivity_definitions import NAME_FROM_RAD_COLOR
from desactivation_result import DesacRes

class DesacDome():
    """
    Un dôme spécifique, placé dans l'aire de jeu.
    Gère les rotations et la validation d'une désactivation.
    Il peut être vide : on a la ground base (le carré gris), mais sans dôme.
    La personne qui joue devra définir le dôme à mettre dessus.
    """

    def __init__(self, game, coord_upleft, rad_color):
        self.game = game
        self.layer_dome = self.game.layer_movable_objs_1
        self.layer_color_indicator = self.game.layer_movable_objs_2
        self.coord_upleft = coord_upleft.clone()
        self.rad_color = rad_color
        self.gobj_dome = GameObject(self.coord_upleft, "dome_full")
        # Liste de gobj à ajouter/enlever pour montrer que ce dôme est sélectionné.
        self.gobjs_show_selection = [
            GameObject(self.coord_upleft, "dome_full")
            for _ in range(3)
        ]
        self.gobjs_show_selection.append(
            GameObject(coord_upleft, "selection_rect_white"),
        )
        self.gobjs_show_selection = tuple(self.gobjs_show_selection)
        self.selected = False
        self.selection_rect = squarity.Rect(
            self.coord_upleft.x, self.coord_upleft.y, 3, 3
        )
        # -- Placement du background --
        # TO-DO LIB : faudrait qu'on puisse directement itérer avec un rect.
        for coord_bg in squarity.Sequencer.iter_on_rect(self.selection_rect):
            self.game.layer_background.remove_at_coord(coord_bg)
        self.gobj_ground_base = GameObject(coord_upleft, "dome_ground_base")
        self.game.layer_background.add_game_object(self.gobj_ground_base)
        # -- Placement du game object indiquant la couleur du dôme --
        # TO-DO-LIB : y'en a marre de mettre des "coord.clone()" partout,
        # juste pour décaler une foutue coord.
        self.coord_color_indic = self.coord_upleft.clone().move_by_vect(x=1, y=1)
        self.gobj_dome_color = GameObject(
            self.coord_color_indic,
            "dome_color_" + NAME_FROM_RAD_COLOR[self.rad_color]
        )
        self.layer_color_indicator.add_game_object(self.gobj_dome_color)
        # -- Placement du game object représentant le dôme --
        self.layer_dome.add_game_object(self.gobj_dome)

    def select(self):
        self.selected = True
        for gobj in self.gobjs_show_selection:
            self.layer_dome.add_game_object(gobj)

    def unselect(self):
        self.selected = False
        for gobj in self.gobjs_show_selection:
            self.layer_dome.remove_game_object(gobj)

    def check_desactivation(self, coord_desac):
        if self.game.is_revealed(coord_desac):
            return DesacRes.FAIL_MAIN_TILE_REVEALED
        tile = self.game.layer_radact.get_tile(coord_desac)
        if tile.barrel_strength and tile.barrel_color != self.rad_color:
            print("EPIC FAIL! !!")
            return DesacRes.FAIL_BREAK_COLOR_MISMATCH
        else:
            return DesacRes.SUCCESS

