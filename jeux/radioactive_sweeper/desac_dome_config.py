from enum import Enum
from squarity import Coord


class DesacDomeShape(Enum):
    FULL = 0
    BORDER = 1
    CORNER = 2
    TSHAPE = 3


# Clé : un DesacDomeShape
# Valeur : une liste, dont chaque élément représente une rotation du dome.
#          (liste de taille 1 ou 4)
#          Dans chaque élément de la liste, un tuple, avec :
#           - sprite_name
#           - coord. offset_sprite_pos. décalage (en tiles) du sprite à afficher.
#           - liste de coords. offset_positions_to_check.
#           - décalage des cases à vérifier quand on essaye une désactivation.
#           - liste des offsets de coordonnées, pour les pièces de monnaie.
DESAC_DOME_CONFIGS = {
    DesacDomeShape.FULL: [
        (
            "dome_full",
            Coord(0, 0),
            (
                (0, -1), (1, -1), (1, 0), (1, 1),
                (0, 1), (-1, 1), (-1, 0), (-1, -1),
            ),
            (
                (-1, -1), (-1, 0), (-1, +1), (0, -1), (0, +1),
                (+1, -1), (+1, 0), (+1, +1),
                (-1, -1, 0.5, 0.5), (-1, +1, 0.5, -0.5),
                (+1, -1, -0.5, 0.5), (+1, +1, -0.5, -0.5),
            )
        ),
    ],
    DesacDomeShape.BORDER: [
        (
            "dome_border_0",
            Coord(0, 0),
            ((0, -1), (1, -1), (1, 0), (-1, 0), (-1, -1), ),
            (
                (0, 0), (0, -1), (1, -1), (1, 0), (-1, 0), (-1, -1),
                (-1, -1, 0.5, 0.5), (+1, -1, -0.5, 0.5),
            ),
        ),
        (
            "dome_border_1",
            Coord(1, 0),
            ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), ),
            (
                (0, 0), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1),
                (+1, -1, -0.5, 0.5), (+1, +1, -0.5, -0.5),
            ),
        ),
        (
            "dome_border_2",
            Coord(0, 1),
            ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), ),
            (
                (0, 0), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0),
                (+1, +1, -0.5, -0.5), (-1, +1, 0.5, -0.5),
            )
        ),
        (
            "dome_border_3",
            Coord(0, 0),
            ((0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), ),
            (
                (0, 0), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1),
                (-1, +1, 0.5, -0.5), (-1, -1, 0.5, 0.5),
            )
        ),
    ],
    DesacDomeShape.CORNER: [
        (
            "dome_corner_0",
            Coord(1, 0),
            ((0, -1), (1, -1), (1, 0), ),
            ((0, 0), (0, -1), (1, -1), (1, 0), (1, -1, -0.5, 0.5))
        ),
        (
            "dome_corner_1",
            Coord(1, 1),
            ((1, 0), (1, 1), (0, 1), ),
            ((0, 0), (1, 0), (1, 1), (0, 1), (1, 1, -0.5, -0.5))
        ),
        (
            "dome_corner_2",
            Coord(0, 1),
            ((0, 1), (-1, 1), (-1, 0), ),
            ((0, 0), (0, 1), (-1, 1), (-1, 0), (-1, 1, 0.5, -0.5))
        ),
        (
            "dome_corner_3",
            Coord(0, 0),
            ((-1, 0), (-1, -1), (0, -1), ),
            ((0, 0), (-1, 0), (-1, -1), (0, -1), (-1, -1, 0.5, 0.5))
        ),
    ],
    DesacDomeShape.TSHAPE: [
        (
            "dome_tshape_0",
            Coord(0, 0),
            ((0, -1), (1, -1), (-1, -1), ),
            ((0, 0), (0, -1), (1, -1), (-1, -1), )
        ),
        (
            "dome_tshape_1",
            Coord(1, 0),
            ((1, -1), (1, 0), (1, 1), ),
            ((0, 0), (1, -1), (1, 0), (1, 1), )
        ),
        (
            "dome_tshape_2",
            Coord(0, 1),
            ((1, 1), (0, 1), (-1, 1), ),
            ((0, 0), (1, 1), (0, 1), (-1, 1), )
        ),
        (
            "dome_tshape_3",
            Coord(0, 0),
            ((-1, 1), (-1, 0), (-1, -1), ),
            ((0, 0), (-1, 1), (-1, 0), (-1, -1), )
        ),
    ]
}
