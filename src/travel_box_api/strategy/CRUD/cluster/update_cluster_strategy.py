from travel_box_api.strategy.strategy import Strategy
from travel_box_api.data.cluster_model import ClusterModel
from travel_box_api.data.geocluster_model import GeoClusterModel


class UpdateClusterStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "015"

    def process(self, cluster_id, data):
        cluster = self.session.get(ClusterModel, cluster_id)

        if cluster is None:
            self.log("DEBUG_9999", "Impossible de trouver le cluster")
            return {}

        try:
            # Mise à jour des données du cluster
            for key, value in data.items():
                if hasattr(cluster, key):
                    setattr(cluster, key, value)

            # Si les informations géographiques changent,
            # les coordonnées doivent être recalculées.
            location_fields = {
                "continent",
                "region",
                "country",
                "city",
                "place",
            }

            if location_fields.intersection(data.keys()):
                geo_cluster = self.session.query(GeoClusterModel).filter_by(
                    cluster_id=cluster_id
                ).first()

                if geo_cluster:
                    geo_cluster.lat = None
                    geo_cluster.lon = None

            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

        return {}