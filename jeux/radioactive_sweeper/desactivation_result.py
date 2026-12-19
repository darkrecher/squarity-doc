from enum import Enum


class DesacRes(Enum):
    FAIL_UNREVEALED_TILES = 0
    FAIL_MAIN_TILE_REVEALED = 1
    FAIL_BREAK_NO_BARREL = 2
    FAIL_BREAK_COLOR_MISMATCH = 3
    SUCCESS = 4


class DesactivationResult():
    """
    Mini-classe, représentant le résultat de la désactivation
    d'une tile contenant (ou pas) un baril radioactif.

    Résultats possibles :
    - refusé, car la tile principale est déjà révélée - failed_coords
    - refusé car tout n'est pas révélé, ou alors c'est au bord - failed_coords.
    - le dôme casse sur une tile vide.
    - le dôme casse sur une tile avec un baril n'ayant pas la bonne couleur.
    - ok

    Si il faut tourner le dôme, rot_steps sera une liste non vide,
    indiquant les offsets de rotation successifs.
    """

    # Temps, en milliseconde, pour parcourir une case du jeu.
    # C'est l'inverse d'une vitesse, c'est une "ralentesse".
    DEFAULT_DOME_SLOWNESS = 25

    def __init__(
        self,
        desac_res,
        failed_coords=[],
        rot_index=None,
        rot_steps=[],
        rad_color=None
    ):
        self.desac_res = desac_res
        self.failed_coords = failed_coords
        self.rot_index = rot_index
        self.rot_steps = rot_steps
        # Les variables ci-dessous ne sont utilisés
        # que pour les désactivations qui sont ok.
        self.desac_dome = None
        self.coord_dest_dome = None
        self.anim_step = None
        self.coord_desac = None
        self.dome_travel_delay = None
        self.rad_color = rad_color

    def has_failed_from_reveals(self):
        return self.desac_res in (
            DesacRes.FAIL_MAIN_TILE_REVEALED,
            DesacRes.FAIL_UNREVEALED_TILES
        )

    def must_show_dome_anim(self):
        return self.desac_res in (
            DesacRes.SUCCESS,
            DesacRes.FAIL_BREAK_COLOR_MISMATCH,
            DesacRes.FAIL_BREAK_NO_BARREL,
        )

    def compute_dome_travel_delay(self, coord_return_dome):
        dist = (
            (self.coord_dest_dome.x - coord_return_dome.x) ** 2
            + (self.coord_dest_dome.y - coord_return_dome.y) ** 2
        )
        dist = dist ** 0.5
        self.dome_travel_delay = int(dist * self.DEFAULT_DOME_SLOWNESS)
