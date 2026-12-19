import squarity
from squarity import Coord, GameObject

from constants import GAME_RECT
from radioactivity_definitions import RadColor, NAME_FROM_RAD_COLOR
from desac_dome_config import DesacDomeShape, DESAC_DOME_CONFIGS
from interaction_base import InteractionBase, InteracResType, InteracResult


class InteractionDefineDome(InteractionBase):

    def __init__(
        self,
        layers,
        layer_window_bg,
        layer_window_frame,
        layer_define_dome_ihm,
        layer_movable_objs,
        define_dome,
    ):
        super().__init__("define_dome")
        self.can_change_interaction_mode = True
        self.block_other_interactions = True
        self.layers = layers
        self.layer_window_bg = layer_window_bg
        self.layer_window_frame = layer_window_frame
        self.layer_define_dome_ihm = layer_define_dome_ihm
        self.layer_movable_objs = layer_movable_objs
        self.define_dome = define_dome
        self.empty_desac_domes = []
        self.selected_dome = None
        self.active_ihm_layer_indexes = []
        # Dict stockant les dômes définissables. (pas de classe juste pour ça)
        # clé : rad_color, shape
        # valeur : available, gobj_dome, gobj_color, rect d'interaction
        self.available_domes = {}
        for rad_color in RadColor:
            for shape in DesacDomeShape:
                self.available_domes[(rad_color, shape)] = (
                    False, None, None, None
                )
        self.gobj_ground_base = GameObject(
            Coord(0, 0),
            "dome_ground_base",
            image_modifier=squarity.ComponentImageModifier()
        )
        self.gobj_ground_base.plock_transi = squarity.PlayerLockTransi.INVISIBLE
        self.gobj_ground_base.set_callback_end_transi(self._show_layers)
        # TODO : mettre un sprite de ground_dome_base en haut à gauche. Avec une transition classe, comme la tête du robot (qu'est pas encore faite mais ça va bien)

    def try_to_change_interaction_mode(self, coord):
        for desac_dome in self.empty_desac_domes:
            if desac_dome.selection_rect.in_bounds(coord):
                self.selected_dome = desac_dome
                return InteracResult(
                    "define_dome",
                    InteracResType.STACK_INTERAC_MODE,
                )

    def on_enter(self):
        self.gobj_ground_base.move_to(self.selected_dome.pos_upleft)
        self.gobj_ground_base.image_modifier.area_scale_x = 1.0
        self.gobj_ground_base.image_modifier.area_scale_y = 1.0
        # TO-DO LIB : je devrais pas avoir besoin de définir ça.
        self.gobj_ground_base.image_modifier.img_size_x = 3 * 32
        self.gobj_ground_base.image_modifier.img_size_y = 3 * 32
        self.layer_movable_objs.add_game_object(self.gobj_ground_base)
        self.gobj_ground_base.add_transition(
            squarity.TransitionSteps(
                "coord",
                ((250, Coord(1, 1)), )
            )
        )
        self.gobj_ground_base.image_modifier.add_transition(
            squarity.TransitionSteps("area_scale_x", ((250, 0.8), ))
        )
        self.gobj_ground_base.image_modifier.add_transition(
            squarity.TransitionSteps("area_scale_y", ((250, 0.8), ))
        )

    def _show_layers(self):
        self.layer_movable_objs.remove_game_object(self.gobj_ground_base)
        self.layer_define_dome_ihm.add_game_object(self.gobj_ground_base)
        self.layers.append(self.layer_window_bg)
        self.active_ihm_layer_indexes.append(len(self.layers) - 1)
        self.layers.append(self.layer_window_frame)
        self.active_ihm_layer_indexes.append(len(self.layers) - 1)
        self.layers.append(self.layer_define_dome_ihm)
        self.active_ihm_layer_indexes.append(len(self.layers) - 1)

    def process_click(self, coord):
        close_shop = GAME_RECT.on_border(coord)
        if not close_shop:
            sprite_names_on_coord = [
                gobj.sprite_name for gobj
                in self.layer_window_frame.get_game_objects(coord)
            ]
            close_shop = "window_button_close" in sprite_names_on_coord
        if close_shop:
            return InteracResult(None, InteracResType.UNSTACK_INTERAC_MODE)

        for key_dome, val_dome in self.available_domes.items():
            active, _, __, rect_interac = val_dome
            if active and rect_interac.in_bounds(coord):
                rad_color, shape = key_dome
                self.define_dome(self.selected_dome, rad_color, shape)
                return InteracResult(None, InteracResType.UNSTACK_INTERAC_MODE)

        return None

    def on_out(self):
        self.layer_define_dome_ihm.remove_game_object(self.gobj_ground_base)
        # TO-DO LIB : non mais là, j'aurais du gérer la variable "visible" des layers.
        # C'est nimp ce qui se passe, là.
        for layer_index in self.active_ihm_layer_indexes[::-1]:
            del self.layers[layer_index]
        self.active_ihm_layer_indexes = []
        self.selected_dome = None

    def make_rad_color_available(self, rad_color):
        # TODO : mettre des cadres bleus autour de chaque dôme.
        y = 6 + int(rad_color) * 4
        x = 5
        for shape in DesacDomeShape:
            sprite_name_dome, coord_offset, *_ =  DESAC_DOME_CONFIGS[shape][0]
            gobj_dome = GameObject(
                Coord(x, y).move_by_vect(coord_offset),
                sprite_name_dome
            )
            gobj_color = GameObject(
                Coord(x, y).move_by_vect(x=1, y=1),
                "dome_color_" + NAME_FROM_RAD_COLOR[rad_color]
            )
            rect_interac = squarity.Rect(x, y, 3, 3)
            self.available_domes[(rad_color, shape)] = (
                True, gobj_dome, gobj_color, rect_interac
            )
            self.layer_define_dome_ihm.add_game_object(gobj_dome)
            self.layer_define_dome_ihm.add_game_object(gobj_color)
            x += 5

    def make_dome_unavailable(self, rad_color, shape):
        _, gobj_dome, gobj_color, __ = self.available_domes[(rad_color, shape)]
        self.layer_define_dome_ihm.remove_game_object(gobj_dome)
        self.layer_define_dome_ihm.remove_game_object(gobj_color)
        self.available_domes[(rad_color, shape)] = (
            False, None, None, None
        )

    def add_empty_desac_dome(self, desac_dome):
        self.empty_desac_domes.append(desac_dome)

    def remove_empty_desac_dome(self, desac_dome):
        self.empty_desac_domes.remove(desac_dome)

