import squarity

from constants import GAME_RECT
from generic_game_functions import iter_around, generate_gobj_details_for_rect


class IsolationZoneManager():

    def __init__(
        self,
        layer_block,
        layer_isolation_rect,
    ):
        self.layer_block = layer_block
        self.layer_isolation_rect = layer_isolation_rect
        self.game_rect_ext = squarity.Rect(
            -1, -1, GAME_RECT.w + 2, GAME_RECT.h + 2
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

    def get_revealed_bounding_corners(self, lines_around):
        corners = []
        current_line_indexes = [0, 0]
        while current_line_indexes:
            # print("get bound rect", current_line_indexes)
            dir_index = len(current_line_indexes) - 1
            dir_index_prev = dir_index - 1
            _, __, coords_line_cur = lines_around[dir_index][current_line_indexes[dir_index]]
            _, __, coords_line_prev = lines_around[dir_index_prev][current_line_indexes[dir_index_prev]]
            advanced_a_group = False
            common_coords = coords_line_prev.intersection(coords_line_cur)
            # print("common_coords", common_coords)
            if common_coords:
                # on a trouvé un point commun, si c'est la 4ème ligne, il faut faire une dernière verif.
                if len(current_line_indexes) == 4:
                    # print("Check last lines")
                    _, __, coords_line_first = lines_around[0][current_line_indexes[0]]
                    # print(coords_line_cur)
                    # print(coords_line_first)
                    common_coords_last_and_first = coords_line_cur.intersection(coords_line_first)
                    if common_coords_last_and_first:
                        # On a un point commun entre la 1ère ligne et la dernière. On a refermé le rectangle !
                        corners.append(next(iter(common_coords)))
                        corners.append(next(iter(common_coords_last_and_first)))
                        return corners
                    # print("check last failed")
                else:
                    # On a un point commun, mais c'est pas la 4ème ligne. On passer au groupe de ligne suivante.
                    corners.append(next(iter(common_coords)))
                    current_line_indexes.append(0)
                    advanced_a_group = True

            if not advanced_a_group:
                current_line_indexes[-1] += 1
                while current_line_indexes and current_line_indexes[-1] >= len(lines_around[len(current_line_indexes) - 1]):
                    current_line_indexes.pop()
                    if current_line_indexes:
                        current_line_indexes[-1] += 1
                    if corners:
                        corners.pop()
                if len(current_line_indexes) == 1:
                    if current_line_indexes[0] >= len(lines_around[0]):
                        return None
                    else:
                        current_line_indexes.append(0)

        return None

    def get_isolation_rect(self, coord, max_inner_surface):
        lines_around = self.get_revealed_lines(coord, max_inner_surface + 2)
        for lines_group in lines_around:
            if not lines_group:
                return None
        # TODO : debug code
        #for lines_cur in lines_around:
        #    print("----------------")
        #    for c_1, c_2, coords in lines_cur:
        #        print(c_1, c_2, len(coords))
        # print("------------------------------")
        bounding_corners = self.get_revealed_bounding_corners(lines_around)
        print("bounding_corners", bounding_corners)
        if bounding_corners is None:
            return None
        isolation_rect = squarity.Rect.from_coords(
            bounding_corners[3], bounding_corners[1].move_by_vect(x=1, y=1)
        )
        inner_surface = (isolation_rect.w - 2) * (isolation_rect.h - 2)
        if inner_surface > max_inner_surface:
            return None
        print("isolation_rect", isolation_rect)

        gobj_details = generate_gobj_details_for_rect(
            "isolation_rect_", isolation_rect
        )
        # TODO : faire un joli mouvement des gobjs pour que le rectangle grossisse progressivement.
        # TODO : gérer le cas où le rect est sur le bord. Pour l'instant ça fait planter.
        # TODO : autoriser un seul rect dans tout le jeu (mais du coup, faut gérer la suppression du rect)
        for coord, sprite_name in gobj_details:
            gobj = squarity.GameObject(coord, sprite_name)
            self.layer_isolation_rect.add_game_object(gobj)
        return isolation_rect

