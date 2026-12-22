from enum import Enum


class DesacRes(Enum):
    FAIL_MAIN_TILE_REVEALED = 0
    FAIL_BREAK_COLOR_MISMATCH = 1
    SUCCESS = 2


class DesactivationResult():
    """
    Mini-classe, représentant le résultat de la désactivation
    d'une tile contenant (ou pas) un baril radioactif.

    Résultats possibles :
    - refusé, car la tile principale est déjà révélée - failed_coords
    - échec, car le dôme est sur une tile avec un baril n'ayant pas la bonne couleur.
    - ok
    """

    # Temps, en milliseconde, pour parcourir une case du jeu.
    # C'est l'inverse d'une vitesse, c'est une "ralentesse".
    DEFAULT_DOME_SLOWNESS = 25

    def __init__(
        self, desac_res, desac_dome, coord_desac,
    ):
        self.desac_res = desac_res
        self.desac_dome = desac_dome
        self.coord_desac = coord_desac.clone()
        self.coord_dest_dome = coord_desac.clone().move_by_vect(x=-1, y=-1)
        self.anim_step = 0
        self.rad_color = self.desac_dome.rad_color

        # Calcul du temps de trajet du dôme
        coord_return_dome = self.desac_dome.coord_upleft
        # TO-DO-LIB : stupide calcul de distance entre 2 coord,
        # qui renvoie soit le carré de la dist, soit la dist elle-même.
        dist = (
            (self.coord_dest_dome.x - coord_return_dome.x) ** 2
            + (self.coord_dest_dome.y - coord_return_dome.y) ** 2
        )
        dist = dist ** 0.5
        self.dome_travel_delay = int(dist * self.DEFAULT_DOME_SLOWNESS)
