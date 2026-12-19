from squarity import Coord, GameObject


class FixedDesacDome():
    """
    "Fixed desactivation dome", c'est à dire une rotation spécifique
    d'une shape spécifique d'un dôme.
    """

    def __init__(self, pos_upleft, dome_conf):
        self.pos_upleft = pos_upleft
        (
            self.sprite_name, self.offset_sprite,
            offsets_to_check, money_offset_details
        ) = dome_conf
        self.coord_dome = self.pos_upleft.clone()
        # TODO : Si cet histoire d'offset devient trop relou, on change tous les sprite de dôme en 3x3,
        # tant pis si y'aura du vide sur certaines cases.
        self.coord_dome.move_by_vect(self.offset_sprite)
        self.gobj_dome = GameObject(self.coord_dome, self.sprite_name)
        self.offset_positions_to_check = [
            Coord(ofs[0], ofs[1]) for ofs in offsets_to_check
        ]
        self.money_offset_details = money_offset_details
        # money_precise_positions ne devrait pas être ici, mais osef, parce que
        # la money va disparaître. (Le fonctionnement du jeu va changer).
        self.money_precise_positions = []
        for ofs in money_offset_details:
            money_coord_offset = Coord(x=ofs[0], y=ofs[1])
            if len(ofs) >= 4:
                money_modifier_offset = tuple(ofs[2:4])
            else:
                money_modifier_offset = (0.0, 0.0)
            self.money_precise_positions.append(
                (money_coord_offset, money_modifier_offset)
            )
        # Liste de gobj à ajouter/enlever pour montrer que ce dôme est sélectionné.
        self.gobjs_show_selection = tuple([
            GameObject(self.coord_dome, self.sprite_name)
            for _ in range(3)
        ])
        # Ça fait des quadruplons, car on a ce même game object dans les 4 dômes rotation,
        # alors qu'on aurait pu le mettre une seule fois dans le DesacDome et le gérer.
        # Mais ça aurait fait un peu plus de code, donc voilà.
        self.gobjs_show_selection += (
            GameObject(pos_upleft, "selection_rect_white"),
        )

    def break_dome(self):
        self.gobj_dome.sprite_name = "dome_broken"
        self.coord_dome = self.pos_upleft

    def repair_dome(self):
        self.gobj_dome.sprite_name = self.sprite_name
        old_coord_dome = self.coord_dome
        self.coord_dome = self.pos_upleft.clone()
        self.coord_dome.move_by_vect(self.offset_sprite)
        if old_coord_dome != self.coord_dome:
            self.gobj_dome.move_to(self.coord_dome)
