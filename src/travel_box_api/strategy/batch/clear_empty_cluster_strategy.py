#!/bin/python3
from sqlalchemy import delete

from travel_box_api.data.cluster_model import ClusterModel
from travel_box_api.strategy.strategy import Strategy


class ClearEmptyClusterStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "001"

    def process(self):
        query = delete(ClusterModel).where(~ClusterModel.images.any())

        r = ClusterModel.execute_action_query(query)

        deleted_clusters = r.rowcount

        return {"clusters_delete": deleted_clusters}
