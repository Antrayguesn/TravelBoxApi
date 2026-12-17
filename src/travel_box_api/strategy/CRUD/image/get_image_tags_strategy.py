from travel_box_api.data.association_table import TagImageModel
from travel_box_api.strategy.strategy import Strategy


class GetImageTagsStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "012"

    def process(self):
        try:
            image_id = self.listener_parameters["image_id"]
        except KeyError as e:
            self.log("EXCEPTION_002", e)
            self.log("ERROR_002", f"Strategy can't find parameter {e}", parameter=e)
            raise e

        tags = TagImageModel.find(image_id=image_id)

        return [tag.to_dict() for tag in tags]
