from enum import IntEnum


class RadColor(IntEnum):
    YELLOW = 0
    GREEN = 1
    PURPLE = 2
    ORANGE = 3

NB_RAD_COLOR = len(RadColor)

NAME_FROM_RAD_COLOR = {
    RadColor.YELLOW: "ylw",
    RadColor.GREEN: "grn",
    RadColor.PURPLE: "prp",
    RadColor.ORANGE: "orn",
}


PATTERN_RAD_BASIC = (
    (0, -1, 3), (1, -1, 3), (1, 0, 3), (1, 1, 3),
    (0, 1, 3), (-1, 1, 3), (-1, 0, 3), (-1, -1, 3),
)

PATTERN_RAD_YELLOW_1 = PATTERN_RAD_BASIC + (
    (0, -2, 2), (2, 0, 2), (0, 2, 2), (-2, 0, 2),
    (0, -3, 1), (3, 0, 1), (0, 3, 1), (-3, 0, 1),
)

PATTERN_RAD_GREEN_1 = PATTERN_RAD_BASIC + (
    (-2, -2, 2), (2, -2, 2), (2, 2, 2), (-2, 2, 2),
    (-3, -3, 1), (3, -3, 1), (3, 3, 1), (-3, 3, 1),
)

PATTERN_RAD_PURPLE_1 = PATTERN_RAD_BASIC + (
    (0, -2, 1), (2, 0, 1), (0, 2, 1), (-2, 0, 1),
    (-2, -2, 1), (2, -2, 1), (2, 2, 1), (-2, 2, 1),
)

PATTERN_RAD_ORANGE_1 = PATTERN_RAD_BASIC + (
    (0, -2, 2), (1, -2, 1), (2, -1, 1),
    (2, 0, 2), (2, 1, 1), (1, 2, 1),
    (0, 2, 2), (-1, 2, 1), (-2, 1, 1),
    (-2, 0, 2), (-2, -1, 1), (-1, -2, 1),
)
