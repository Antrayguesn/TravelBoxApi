#!/bin/python3
from travel_box_api.strategy.strategy import Strategy
from travel_box_api.data.geocluster_model import GeoClusterModel


# Return the clusters
class GetClusterStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "012"

    def process(self, cluster_id):
        geocluster = GeoClusterModel.find(cluster_id=cluster_id)[0]

        return geocluster.to_dict()
