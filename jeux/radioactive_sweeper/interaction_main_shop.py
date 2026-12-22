import squarity

from constants import GAME_RECT
from interaction_base import Interactions, InteractionBase, InteracResType, InteracResult


"""
Comment on gère le placement d'un building dans l'aire de jeu ?
C'est le MainShop qui le gère, parce que y'a que ce truc là qui déclenche des placements de building.
Il y a des buildings qui demandent de sélectionner une case (genre le nettoyeur de baril),
mais aucun building (à part le MainShop) qui demandent de construire un autre building.

On a le booleen shop_opened qui doit être dans le MainShop. Pour capter les clics, ou pas.

Dans le MainShop, on a aussi un rect de placement, qui peut être None.
Quand il est pas None, on capte les clics et on exécute la fonction de vérif de placement.
(qu'il faut confirmer en cliquant 2 fois, donc y'a un autre état pour ça).

On peut annuler un placement, en cliquant sur le MainShop.
Il faudra un icône d'annulation, genre une flèche bleue vers l'arrière.

Il faut une classe générique Building, avec :
 - le rect,
 - le game object de représentation dans le MainShop, quand on veut l'acheter,
 - la fonction à exécuter quand le building est placé. (en paramètre, le layer des buildings).
"""

class InteractionMainShop(InteractionBase):

    def __init__(
        self,
        layers,
        main_shop,
        loot_manager,
        layer_window_bg,
        layer_window_frame,
        layer_shop_ihm,
    ):
        super().__init__(Interactions.MAIN_SHOP)
        self.can_change_interaction_mode = True
        self.block_other_interactions = True

        self.active_ihm_layer_indexes = []
        self.layers = layers
        self.main_shop = main_shop
        self.loot_manager = loot_manager
        self.layer_window_bg = layer_window_bg
        self.layer_window_frame = layer_window_frame
        self.layer_shop_ihm = layer_shop_ihm

    def on_enter(self):
        money, flasks = self.loot_manager.get_amount()
        print(f"Vous avez {money} moulageiger et {flasks} fioles.")
        self.main_shop.render_resources()
        self.layers.append(self.layer_window_bg)
        self.active_ihm_layer_indexes.append(len(self.layers) - 1)
        self.layers.append(self.layer_window_frame)
        self.active_ihm_layer_indexes.append(len(self.layers) - 1)
        self.layers.append(self.layer_shop_ihm)
        self.active_ihm_layer_indexes.append(len(self.layers) - 1)

    def try_to_change_interaction_mode(self, coord):
        if self.main_shop.rect_shop.in_bounds(coord):
            return InteracResult(
                Interactions.MAIN_SHOP,
                InteracResType.STACK_INTERAC_MODE,
            )

    def process_click(self, coord):
        close_shop = GAME_RECT.on_border(coord)
        if not close_shop:
            sprite_names_on_coord = [
                gobj.sprite_name for gobj
                in self.layer_window_frame.get_game_objects(coord)
            ]
            close_shop = "window_button_close" in sprite_names_on_coord
        if close_shop:
            return InteracResult(None, InteracResType.UNSTACK_INTERAC_MODE)

        if self.main_shop.select_buyable(coord) is not None:
            print("selected buyable", self.main_shop.selected_buyable)
            if not self.loot_manager.can_buy(self.main_shop.selected_buyable):
                self.main_shop.feedback_too_expensive()
                event_result = squarity.EventResult()
                event_result.add_delayed_callback(
                    squarity.DelayedCallBack(
                        500, self.main_shop.remove_feedback_too_expensive
                    )
                )
                return InteracResult(event_result=event_result)
            else:
                # Si le buyable n'a pas d'associated building, il faut faire autre chose ici.
                # Mais pour l'instant, on n'a pas d'exemple, donc on laisse comme ça.
                return InteracResult(Interactions.SELECT_BUILDING_POS)
        return None

    def on_out(self):
        # TO-DO LIB : non mais là, j'aurais du gérer la variable "visible" des layers.
        # C'est nimp ce qui se passe, là.
        for layer_index in self.active_ihm_layer_indexes[::-1]:
            del self.layers[layer_index]
        self.active_ihm_layer_indexes = []
