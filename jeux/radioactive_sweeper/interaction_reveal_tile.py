from interaction_base import InteractionBase


class InteractionRevealTile(InteractionBase):

    def __init__(
        self,
        name,
        layer_radact,
        layer_block,
        end_game_with_fail,
    ):
        super().__init__(name)
        self.layer_radact = layer_radact
        self.layer_block = layer_block
        # TODO : peut-être que la fin d'une partie (échec ou victoire)
        # pourrait être un mode d'interaction spécifique.
        self.end_game_with_fail = end_game_with_fail

    def process_click(self, coord):
        if self.layer_radact.get_tile(coord).barrel_strength:
            self.end_game_with_fail(
                "Fail !!! Cliquez sur Exécutez pour recommencer une partie."
            )
        else:
            self.layer_block.remove_at_coord(coord)
