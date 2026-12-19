import squarity
from squarity import GameObject

from radioactivity_definitions import NAME_FROM_RAD_COLOR
from constants import GAME_RECT
from desac_dome_config import DESAC_DOME_CONFIGS
from fixed_desac_dome import FixedDesacDome
from desactivation_result import DesacRes, DesactivationResult


class DesacDome():
    """
    Un dôme spécifique, placé dans l'aire de jeu.
    Gère les rotations et la validation d'une désactivation.
    Il peut être vide : on a la ground base (le carré gris), mais sans dôme.
    La personne qui joue devra définir le dôme à mettre dessus.
    """

    def __init__(self, game, pos_upleft, rad_color, shape):
        self.game = game
        self.layer_dome = self.game.layer_movable_objs_1
        self.layer_color_indicator = self.game.layer_movable_objs_2
        self.shape = shape
        self.pos_upleft = pos_upleft.clone()
        self.rad_color = rad_color
        # Devient False quand le dôme se casse.
        self.valid = True
        self.gobj_dome_cur = None
        self.gobjs_show_selection = []
        self.gobj_dome_broken = None
        self.rot_index_cur = 0
        self.selected = False
        self.selection_rect = squarity.Rect(
            self.pos_upleft.x, self.pos_upleft.y, 3, 3
        )
        # -- Placement du background --
        # TO-DO LIB : faudrait qu'on puisse directement itérer avec un rect.
        for coord_bg in squarity.Sequencer.iter_on_rect(self.selection_rect):
            self.game.layer_background.remove_at_coord(coord_bg)
        self.gobj_ground_base = GameObject(pos_upleft, "dome_ground_base")
        self.game.layer_background.add_game_object(self.gobj_ground_base)

        if rad_color is not None and shape is not None:
            self.define_dome(rad_color, shape)
        else:
            self.rad_color = None
            self.shape = None

    def define_dome(self, rad_color, shape):
        self.rad_color = rad_color
        self.shape = shape
        # -- Création des Fixed desactivation dome --
        # Au max, on a 4 instances de DesacDome, indiquant les différentes positions du dôme.
        # Quand c'est le dôme circulaire, on a une seule instance.
        self.dome_rotations = [
            FixedDesacDome(self.pos_upleft, dome_conf)
            for dome_conf in DESAC_DOME_CONFIGS[shape]
        ]
        # -- Placement du game object indiquant la couleur du dôme --
        sprite_name_col = "dome_color_" + NAME_FROM_RAD_COLOR[self.rad_color]
        # TO-DO lib : y'en a marre de mettre des "coord.clone()" partout,
        # juste pour décaler une foutue coord.
        self.coord_color_indic = self.pos_upleft.clone().move_by_vect(x=1, y=1)
        self.gobj_dome_color = GameObject(
            self.coord_color_indic,
            sprite_name_col
        )
        self.layer_color_indicator.add_game_object(self.gobj_dome_color)
        # -- Placement du game object représentant le dôme --
        self._show_current_dome()

    def has_dome(self):
        return (
            self.rad_color is not None
            and self.shape is not None
            and self.valid
        )

    def get_fixed_dome_cur(self):
        return self.dome_rotations[self.rot_index_cur]

    def select(self):
        print("aaaaa select", self.pos_upleft)
        self.selected = True
        for gobj in self.gobjs_show_selection:
            self.layer_dome.add_game_object(gobj)

    def unselect(self):
        print("aaaaa unselect", self.pos_upleft)
        self.selected = False
        for gobj in self.gobjs_show_selection:
            self.layer_dome.remove_game_object(gobj)

    def break_dome(self):
        self.valid = False
        for fixed_desac_dome in self.dome_rotations:
            fixed_desac_dome.break_dome()

    def repair_dome(self):
        self.valid = True
        for fixed_desac_dome in self.dome_rotations:
            fixed_desac_dome.repair_dome()

    def _show_current_dome(self):
        was_selected = self.selected
        if was_selected:
            self.unselect()
        if self.gobj_dome_cur is not None:
            self.layer_dome.remove_game_object(self.gobj_dome_cur)

        dome_rotation_cur = self.get_fixed_dome_cur()
        self.gobj_dome_cur = dome_rotation_cur.gobj_dome
        if self.valid:
            self.gobjs_show_selection = dome_rotation_cur.gobjs_show_selection
        else:
            self.gobjs_show_selection = []

        self.layer_dome.add_game_object(self.gobj_dome_cur)
        if was_selected:
            self.select()

    def rotate(self, rot_offset):
        self.rot_index_cur += rot_offset
        self.rot_index_cur %= len(self.dome_rotations)
        #print(self.rot_index_cur)
        self._show_current_dome()

    def check_desactivation(self, coord_desac):

        if self.game.is_revealed(coord_desac):
            return DesactivationResult(
                DesacRes.FAIL_MAIN_TILE_REVEALED,
                failed_coords=[coord_desac]
            )

        possible_rotations = [
            (self.rot_index_cur, [])
        ]
        if len(self.dome_rotations) == 4:
            possible_rotations.extend(
                [
                    ((self.rot_index_cur + 1) % 4, (+1, )),
                    ((self.rot_index_cur - 1) % 4, (-1, )),
                    ((self.rot_index_cur + 2) % 4, (+1, +1))
                ]
            )

        possible_rot_ok = None
        for rot_index_try, rot_steps in possible_rotations:
            dome_rotation = self.dome_rotations[rot_index_try]
            offsets = dome_rotation.offset_positions_to_check
            all_around_ok = True
            for offset in offsets:
                coord_to_check = coord_desac.clone().move_by_vect(offset)
                if not GAME_RECT.in_bounds(coord_to_check):
                    #print("coord_to_check out of bounds", coord_to_check, GAME_RECT)
                    all_around_ok = False
                    break
                if not self.game.is_revealed(coord_to_check):
                    #print("coord_to_check fails", coord_to_check)
                    all_around_ok = False
                    break
            if all_around_ok:
                possible_rot_ok = rot_index_try, rot_steps
                break

        if possible_rot_ok is None:
            failed_coords = [coord_desac]
            for d in squarity.dirs.as_list:
                c = coord_desac.clone().move_dir(d)
                if GAME_RECT.in_bounds(c) and not self.game.is_revealed(c):
                    failed_coords.append(c)
            return DesactivationResult(
                DesacRes.FAIL_UNREVEALED_TILES,
                failed_coords=failed_coords
            )

        rot_index_ok, rot_steps_ok = possible_rot_ok
        if rot_index_ok == self.rot_index_cur:
            rot_steps = None
        else:
            rot_steps = list(rot_steps_ok)

        tile_radac = self.game.layer_radact.get_tile(coord_desac)
        if tile_radac.barrel_color is None:
            print("EPIC FAIL! Vous méritez de perdre la partie !!")
            desac_res = DesacRes.FAIL_BREAK_NO_BARREL
            rad_color_res = None
        elif tile_radac.barrel_color != self.rad_color:
            print("EPIC FAIL! Vous méritez de perdre la partie !!")
            desac_res = DesacRes.FAIL_BREAK_COLOR_MISMATCH
            rad_color_res = None
        else:
            desac_res = DesacRes.SUCCESS
            rad_color_res=self.rad_color

        return DesactivationResult(
            desac_res,
            rot_index=rot_index_ok,
            rot_steps=rot_steps,
            rad_color=rad_color_res,
        )

