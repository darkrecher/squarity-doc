import squarity

from constants import GAME_RECT
from generic_game_functions import iter_around
from interaction_base import Interactions, InteractionBase, InteracResType, InteracResult


class InteractionIsolateZone(InteractionBase):

    def __init__(
        self,
        layer_block,
    ):
        super().__init__(Interactions.ISOLATE_ZONE)
        self.layer_block = layer_block
        self.game_rect_ext = squarity.Rect(
            -1, -1, GAME_RECT.w + 2, GAME_RECT.h + 2
        )

    # TODO : temporaire, en attendant le building qui permet de gérer les zones d'isolations.
    def process_action(self, cur_interac_mode):
        if cur_interac_mode.name == self.name:
            return InteracResult(
                interac_res_type=InteracResType.UNSTACK_INTERAC_MODE
            )
        else:
            return InteracResult(
                next_interac_id=Interactions.ISOLATE_ZONE,
                interac_res_type=InteracResType.STACK_INTERAC_MODE,
            )

    def is_revealed_or_border(self, coord):
        if not self.game_rect_ext.in_bounds(coord):
            return False
        if not GAME_RECT.in_bounds(coord):
            return True
        return not bool(self.layer_block.get_game_objects(coord))

    def _is_around_revealed(self, coord):
        for c_around in iter_around(coord, GAME_RECT):
            if not self.is_revealed_or_border(c_around):
                return False
        return True

    def get_revealed_line_horiz(self, coord):
        """
        Renvoie None, ou bien un tuple de 3 éléments :
         - la coord la plus à gauche de la ligne,
         - la coord la plus à droite.
         - un set, contenant toutes les coord de la ligne.
        """
        if not self.is_revealed_or_border(coord):
            return None
        coord_left = coord.clone().move_by_vect(x=-1)
        coord_right = coord.clone().move_by_vect(x=1)
        line = [coord.clone()]
        while self.is_revealed_or_border(coord_left):
            line.insert(0, coord_left)
            coord_left = coord_left.clone().move_by_vect(x=-1)
        while self.is_revealed_or_border(coord_right):
            line.append(coord_right)
            coord_right = coord_right.clone().move_by_vect(x=1)
        if len(line) < 3:
            return None
        return (line[0], line[-1], set(line))

    def get_revealed_line_vertic(self, coord):
        """
        Renvoie None, ou bien un tuple de 3 éléments :
         - la coord la plus en haut de la ligne,
         - la coord la plus en bas.
         - un set, contenant toutes les coord de la ligne.
        """
        if not self.is_revealed_or_border(coord):
            return None
        coord_up = coord.clone().move_by_vect(y=-1)
        coord_down = coord.clone().move_by_vect(y=1)
        line = [coord.clone()]
        while self.is_revealed_or_border(coord_up):
            line.insert(0, coord_up)
            coord_up = coord_up.clone().move_by_vect(y=-1)
        while self.is_revealed_or_border(coord_down):
            line.append(coord_down)
            coord_down = coord_down.clone().move_by_vect(y=1)
        if len(line) < 3:
            return None
        return (line[0], line[-1], set(line))

    def get_revealed_lines(self, coord, dist_max):
        """
        Renvoie un tuple de 4 éléments, chacun d'eux étant une liste.
         - toutes les lignes horizontales de tiles révélées, partant d'une tile au-dessus du paramètre coord.
         - toutes les lignes verticales de tiles révélées, partant d'une tile à droite du paramètre coord.
         - horizontales, en-dessous.
         - verticales, à gauche.
        """
        best_width = GAME_RECT.w + 2
        best_height = GAME_RECT.h + 2
        config_walks = (
            (squarity.dirs.Up, best_width, self.get_revealed_line_horiz),
            (squarity.dirs.Right, best_height, self.get_revealed_line_vertic),
            (squarity.dirs.Down, best_width, self.get_revealed_line_horiz),
            (squarity.dirs.Left, best_height, self.get_revealed_line_vertic),
        )
        lines_around = []

        for step_dir, best_line_length, func_get_line in config_walks:
            coord_cur = coord.clone().move_dir(step_dir)
            lines_cur = []
            dist_cur = 1
            while (
                self.game_rect_ext.in_bounds(coord_cur)
                and dist_cur <= dist_max
            ):
                next_line = func_get_line(coord_cur)
                if next_line is not None:
                    lines_cur.append(next_line)
                    if len(next_line[2]) == best_line_length:
                        # On a trouvé une ligne de tile révélée qui prend
                        # toute la largeur/hauteur de l'aire de jeu.
                        # C'est la meilleure situation possible, on n'aura jamais besoin
                        # des lignes qui viennent après. On peut s'arrêter là.
                        break
                coord_cur.move_dir(step_dir)
                dist_cur += 1
            lines_around.append(lines_cur)
        return lines_around

    def process_click(self, coord):
        lines_around = self.get_revealed_lines(coord, 6)
        for lines_cur in lines_around:
            print("----------------")
            for c_1, c_2, coords in lines_cur:
                print(c_1, c_2, len(coords))

        return None

