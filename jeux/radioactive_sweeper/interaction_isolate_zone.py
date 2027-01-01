from interaction_base import Interactions, InteractionBase, InteracResType, InteracResult


class InteractionIsolateZone(InteractionBase):

    def __init__(
        self,
        isolation_zone_manager,
    ):
        super().__init__(Interactions.ISOLATE_ZONE)
        self.isolation_zone_manager = isolation_zone_manager

    # TODO : temporaire, en attendant le building qui permet de gérer les zones d'isolations.
    def process_action(self, cur_interac_mode):
        if cur_interac_mode.name == self.name:
            return InteracResult(
                interac_res_type=InteracResType.UNSTACK_INTERAC_MODE
            )
        else:
            return InteracResult(
                next_interac_id=Interactions.ISOLATE_ZONE,
                interac_res_type=InteracResType.STACK_INTERAC_MODE,
            )

    def process_click(self, coord):
        self.isolation_zone_manager.get_isolation_rect(coord, 9)
        return None

