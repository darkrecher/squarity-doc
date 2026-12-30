import squarity
from squarity import GameObject

from radioactivity_definitions import RadColor, NAME_FROM_RAD_COLOR, NB_RAD_COLOR
from generic_game_functions import display_numeric_value


class RadTile(squarity.Tile):

    def __init__(self, layer_owner, coord):
        super().__init__(layer_owner, coord)
        self.rad_strengths = [0] * NB_RAD_COLOR
        # Lorsque le barrel a été trouvé, on garde la couleur, mais on indique une strength de 0.
        self.barrel_color = None
        self.barrel_strength = None
        self._update_previous_values()

    def deradioactivize(self):
        self.barrel_strength = 0

    def remove_inactive_barrel(self):
        if self.barrel_strength == 0:
            self.barrel_color = None

    def compute_game_objects(self):

        if not self._has_changed():
            return

        #print("change on", self._coord, self.rad_strengths, "b", self.barrel_strength, self.prev_rad_strengths, "prevb", self.prev_barrel_strength)
        while self.game_objects:
            gobj = self.game_objects[0]
            #print("remove", gobj.sprite_name)
            self.layer_owner.remove_game_object(gobj)
        #print("self.game_objects", self.game_objects)

        if self.barrel_color is not None:
            # Si y'a un baril sur la case, on affiche pas la valeur de radioactivité,
            # ni les indications de couleur.
            sprite_col = NAME_FROM_RAD_COLOR[self.barrel_color]
            if self.barrel_strength:
                # TO-DO LIB : ça fait du yo-yo. On devrait avoir une fonction dans Tile,
                # pour ajouter/supprimer des game objects directement dedans.
                gobj_src = GameObject(self._coord, f"rad_{sprite_col}_source")
                self.layer_owner.add_game_object(gobj_src)
            else:
                # TO-DO LIB : re du yo-yo.
                gobj_src = GameObject(self._coord, f"rad_indic_hid")
                self.layer_owner.add_game_object(gobj_src)
            gobj_barrel = GameObject(self._coord, "rad_barrel")
            self.layer_owner.add_game_object(gobj_barrel)

        else:
            for rad_color in RadColor:
                if self.rad_strengths[rad_color]:
                    spr_name = "rad_indic_" + NAME_FROM_RAD_COLOR[rad_color]
                    gobj_rad_indic_color = GameObject(self._coord, spr_name)
                    self.layer_owner.add_game_object(gobj_rad_indic_color)
            # Si la radioactivité est supérieure à 100, ce sera pas affiché.
            # Mais c'est pas censé arriver.
            # Au pire, on reprendra l'idée d'afficher un signe "infini".
            display_numeric_value(
                self.layer_owner, self._coord, sum(self.rad_strengths)
            )

        #print("self.game_objects", self.game_objects)
        self._update_previous_values()

    def _update_previous_values(self):
        self.prev_rad_strengths = list(self.rad_strengths)
        self.prev_barrel_color = self.barrel_color
        self.prev_barrel_strength = self.barrel_strength

    def _has_changed(self):
        return any(
            (
                self.prev_rad_strengths != self.rad_strengths,
                self.prev_barrel_color != self.barrel_color,
                self.prev_barrel_strength != self.barrel_strength,
            )
        )

