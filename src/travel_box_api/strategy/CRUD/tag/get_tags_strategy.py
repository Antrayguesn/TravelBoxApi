from travel_box_api.data.tag_model import TagModel
from pilgrim_orchestrator.strategy.strategy import Strategy


class GetTagsStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "016"

    def process(self):
        tags = TagModel.get_all()

        return [tag.to_dict() for tag in tags]
