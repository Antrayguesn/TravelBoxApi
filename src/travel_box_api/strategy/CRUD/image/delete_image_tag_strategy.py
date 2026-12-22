from pilgrim_orchestrator.strategy.strategy import Strategy

from travel_box_api.data.association_table import TagImageModel
from travel_box_api.data.log import ERROR_STRATEGY_PARAMETER, EXCEPTION_STRATEGY_PARAMETER


class DeleteImageTagStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "017"

    def process(self):
        try:
            image_id = self.listener_parameters["image_id"]
            tag_id = self.listener_parameters["tag_id"]
        except KeyError as e:
            self.log(EXCEPTION_STRATEGY_PARAMETER, e)
            self.log(ERROR_STRATEGY_PARAMETER, f"Strategy can't find parameter {e}", parameter=e)
            raise e

        deleted = TagImageModel.delete_for_image_and_tag(image_id, tag_id)
        return {"deleted": deleted}
