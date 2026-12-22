#!/bin/python3
from pilgrim_orchestrator.strategy.strategy import Strategy

from travel_box_api.data.geocluster_model import GeoClusterModel


# Get all clusters
class GetClustersStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "013"

    def process(self):
        return [gc.to_dict() for gc in GeoClusterModel.get_all()]
