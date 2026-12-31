from enum import Enum


class Interactions(Enum):
    REVEAL_TILE = "reveal_tile"
    USE_DESAC_DOME = "use_desac_dome"
    MAIN_SHOP = "main_shop"
    SELECT_BUILDING_POS = "select_building_pos"
    ISOLATE_ZONE = "isolate_zone"


class InteracResType(Enum):
    NO_CHANGE = 0
    SET_INTERAC_MODE = 1
    STACK_INTERAC_MODE = 2
    UNSTACK_INTERAC_MODE = 3


class InteracResult():
    def __init__(
        self,
        next_interac_id=None,
        interac_res_type=None,
        event_result=None
    ):
        if next_interac_id is not None and interac_res_type is None:
            interac_res_type = InteracResType.SET_INTERAC_MODE
        if interac_res_type is None:
            interac_res_type = InteracResType.NO_CHANGE
        self.interac_res_type = interac_res_type
        self.next_interac_id = next_interac_id
        self.event_result = event_result


class InteractionBase():
    """
    Définit un "interaction mode" : les actions à effectuer lors d'un clic,
    le passage vers un autre mode d'interaction, etc.
    Exemple d'interaction mode : révéler les tiles dans l'aire de jeu,
    sélectionner l'endroit pour placer un bâtiment, etc.

    Il n'y a toujours qu'un seul interaction mode actif. Il gère les clics
    avec sa fonction process_click.
    Si un interaction mode a la variable can_change_interaction_mode à True,
    il peut s'activer à tout moment. Sa fonction try_to_change_interaction_mode
    sera appelée à chaque clic, avant le process_click.
    Exemples :
     - On est en mode "révélation de tile", et on clique sur un dôme.
       On passe directement en mode "utilisation du dôme".
     - On est en mode "utilisation d'un dôme" et on clique sur la shop.
       On passe directement en mode "choix d'un objet à acheter".

    Les fonctions try_to_change_interaction_mode et process_click peuvent
    renvoyer une classe InteracResult, pour indiquer un changement d'interaction mode,
    et aussi pour renvoyer un EventResult (objet du moteur Squarity, permettant un tas
    de trucs, voir la documentation).
    Différentes manières de changer le mode d'interaction, défini par le param interac_res_type :
     - SET_INTERAC_MODE : changement de l'interaction mode, défini par next_interac_id
     - STACK_INTERAC_MODE : changement, défini par next_interac_id, mais on se garde
       l'ancien interaction mode pour y revenir plus tard.
     - UNSTACK_INTERAC_MODE : changement, on reprend le dernier interaction mode enregistré.

    Exemple de stack-unstack : bof, rien pour l'instant.

    Lorsqu'on change d'interaction mode (de quelque manière que ce soit),
    la fonction on_out du mode précédent est appelée, suivi de la fonction on_enter du nouveau mode.

    Si la variable block_other_interactions est True, alors le mode d'interaction ne
    permet pas aux autres modes de prendre la main.
    Les fonctions try_to_change_interaction_mode ne seront pas appelées.
    Exemple de blocage : on est dans le mode "main shop", pour sélectionner quelque chose
    à acheter. Si on clique sur une case contenant un dôme, ça n'active pas le dôme,
    parce que c'est pas du tout ça qu'on est en train de faire à ce moment là.
    """
    def __init__(self, name):
        self.name = name
        self.can_change_interaction_mode = False
        self.block_other_interactions = False

    def try_to_change_interaction_mode(self, coord):
        return None

    def on_enter(self):
        pass

    def process_click(self, coord):
        return None

    def on_out(self):
        pass
