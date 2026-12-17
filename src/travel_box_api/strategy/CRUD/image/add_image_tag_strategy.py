from travel_box_api.data.image_model import ImageModel
from travel_box_api.data.tag_model import TagModel
from travel_box_api.data.association_table import TagImageModel
from travel_box_api.strategy.strategy import Strategy


class AddImageTagStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "012"

    def process(self):
        try:
            image_id = self.listener_parameters["image_id"]
            tag_label = self.listener_parameters["tag_label"]
        except KeyError as e:
            self.log("EXCEPTION_002", e)
            self.log("ERROR_002", f"Strategy can't find parameter {e}", parameter=e)
            raise e

        image = ImageModel.find_by_id(image_id)
        try:
            tag = TagModel.find(label=tag_label)[0]
        except IndexError:
            tag = TagModel(label=tag_label)

        association = TagImageModel(
            image=image,
            tag=tag,
            confidence=1,
            source="Human"
        )

        self.add_db_object(tag)
        self.add_db_object(association)

        return association.to_dict()
