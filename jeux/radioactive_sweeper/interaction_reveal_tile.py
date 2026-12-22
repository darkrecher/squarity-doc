from interaction_base import Interactions, InteractionBase


class InteractionRevealTile(InteractionBase):

    def __init__(
        self,
        layer_radact,
        layer_block,
        loot_manager,
        end_game_with_fail,
    ):
        super().__init__(Interactions.REVEAL_TILE)
        self.layer_radact = layer_radact
        self.layer_block = layer_block
        self.loot_manager = loot_manager
        # TODO : peut-être que la fin d'une partie (échec ou victoire)
        # pourrait être un mode d'interaction spécifique.
        self.end_game_with_fail = end_game_with_fail

    def process_click(self, coord):
        if self.layer_radact.get_tile(coord).barrel_strength:
            self.end_game_with_fail(
                "Fail !!! Cliquez sur Exécuter pour recommencer une partie."
            )
        else:
            gobj_block = next(iter(
                self.layer_block.get_game_objects(coord)),
                None,
            )
            if gobj_block:
                if gobj_block.sprite_name == "block":
                    self.loot_manager.earn_money_from_tile(coord)
                self.layer_block.remove_at_coord(coord)
