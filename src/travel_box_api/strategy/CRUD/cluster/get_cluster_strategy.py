from travel_box_api.data.geocluster_model import GeoClusterModel
from travel_box_api.data.log import ERROR_STRATEGY_PARAMETER, EXCEPTION_STRATEGY_PARAMETER
from travel_box_api.strategy.strategy import Strategy


# Return the clusters
class GetClusterStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "012"

    def process(self):
        try:
            cluster_id = self.listener_parameters["cluster_id"]
        except KeyError as e:
            self.log(EXCEPTION_STRATEGY_PARAMETER, e)
            self.log(ERROR_STRATEGY_PARAMETER, f"Strategy can't find parameter {e}", parameter=e)
            raise e

        geocluster = GeoClusterModel.find(cluster_id=cluster_id)[0]

        return geocluster.to_dict()
