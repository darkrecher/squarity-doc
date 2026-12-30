import squarity
from squarity import Coord

from constants import GAME_RECT
from radioactivity_definitions import RadColor, PATTERN_RAD_YELLOW_1, PATTERN_RAD_GREEN_1, PATTERN_RAD_PURPLE_1, PATTERN_RAD_ORANGE_1, NB_RAD_COLOR
from rad_tile import RadTile


class RadioactivityLayer(squarity.Layer):

    PATTERN_FROM_COLOR = {
            RadColor.YELLOW: PATTERN_RAD_YELLOW_1,
            RadColor.GREEN: PATTERN_RAD_GREEN_1,
            RadColor.PURPLE: PATTERN_RAD_PURPLE_1,
            RadColor.ORANGE: PATTERN_RAD_ORANGE_1,
    }

    def init_with_rad_tiles(self):
        # TO-DO LIB : on doit pouvoir indiquer une autre classe Tile, que le Layer instanciera dans tiles.
        self.tiles = [
            [
                RadTile(self, Coord(x, y)) for x in range(self.w)
            ]
            for y in range(self.h)
        ]
        for y in range(self.h):
            for x in range(self.w):
                self.tiles[y][x].adjacencies = self._make_adjacencies(x, y)

    def add_barrel(self, coord_barrel, rad_color, strength=1):
        tile_dest = self.get_tile(coord_barrel)
        tile_dest.barrel_color = rad_color
        tile_dest.barrel_strength = strength

    def no_more_barrels(self):
        for c in squarity.RectIterator(GAME_RECT):
            if self.get_tile(c).barrel_strength:
                return False
        return True

    def compute_rad_indicators(self):

        for c in squarity.RectIterator(GAME_RECT):
            self.get_tile(c).rad_strengths[:] = [0] * NB_RAD_COLOR

        for c in squarity.RectIterator(GAME_RECT):
            tile_barrel = self.get_tile(c)
            pattern = (
                None if tile_barrel.barrel_strength != 1
                else self.PATTERN_FROM_COLOR.get(tile_barrel.barrel_color)
            )
            if pattern is not None:
                rad_color_index = tile_barrel.barrel_color
                for ofs_x, ofs_y, strength in pattern:
                    coord_indic = c.clone().move_by_vect(x=ofs_x, y=ofs_y)
                    if GAME_RECT.in_bounds(coord_indic):
                        tile_indic = self.get_tile(coord_indic)
                        tile_indic.rad_strengths[rad_color_index] += strength

        #print("----------------")
        for c in squarity.RectIterator(GAME_RECT):
            self.get_tile(c).compute_game_objects()

