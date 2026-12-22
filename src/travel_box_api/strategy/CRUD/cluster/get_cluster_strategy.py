from pilgrim_orchestrator.strategy.strategy import Strategy
from pilgrim_orchestrator.error.errors import BadArgumentError, NotFoundError

from travel_box_api.data.geocluster_model import GeoClusterModel
from travel_box_api.data.log import ERROR_STRATEGY_PARAMETER, EXCEPTION_STRATEGY_PARAMETER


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
            raise BadArgumentError(f"Missing parameter {e}") from e

        geoclusters = GeoClusterModel.find(cluster_id=cluster_id)
        if len(geoclusters) == 0:
            self.log(ERROR_STRATEGY_PARAMETER, f"No cluster found for id {cluster_id}", cluster_id=cluster_id)
            raise NotFoundError(f"No clusters found for id  {cluster_id}")

        geocluster = geoclusters[0]

        return geocluster.to_dict()
