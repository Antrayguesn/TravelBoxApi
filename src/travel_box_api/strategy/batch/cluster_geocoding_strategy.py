import re
import time

import requests
from pilgrim_orchestrator.strategy.strategy import Strategy
from sqlalchemy import func, select

from travel_box_api.data.geocluster_model import GeoClusterModel
from travel_box_api.data.log import (
    EXCEPTION_CLUSTER_GEOCODING,
    WARNING_GEOCODING_RESPONSE,
    WARNING_MISSING_CLUSTER_KEY,
)

API_URL_NOMINATIM = "https://nominatim.openstreetmap.org/search.php?city={place}&country={country}&format=jsonv2"

LIMIT_BATCH = 20

CODE_NOMINATIM_TOO_MANY_REQUEST = 629


# Find coord by place name when centroid doesn't exist
class ClusterGeocodingStrategy(Strategy):
    _bad_cluster: list = []

    @classmethod
    def get_bad_cluster(cls):
        return cls._bad_cluster

    @classmethod
    def add_bad_cluster(cls, cluster_id):
        if cluster_id not in cls._bad_cluster:
            cls._bad_cluster.append(cluster_id)

    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "010"

    def camel_case_to_human_case(self, camelcase):
        location = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", camelcase)
        return location.strip()

    def __search_cluster_coord(self):
        bad_cluster_ids = ClusterGeocodingStrategy.get_bad_cluster()
        query = (
            select(GeoClusterModel)
            .where(
                GeoClusterModel.lat.is_(None),
                GeoClusterModel.lon.is_(None),
                GeoClusterModel.human_data.has(),
                GeoClusterModel.id.not_in(bad_cluster_ids),
            )
            .limit(LIMIT_BATCH)
        )

        geoclusters = GeoClusterModel.execute_query(query=query)

        modified_cluster = 0

        for cluster in geoclusters:
            try:
                place = cluster.human_data.city if cluster.human_data.city else cluster.human_data.place
                country = cluster.human_data.country

                place = self.camel_case_to_human_case(place)
                country = self.camel_case_to_human_case(country)

                req = requests.get(
                    API_URL_NOMINATIM.format(place=place, country=country),
                    headers={"User-agent": "classify - v0.1", "Accept-Language": "fr-FR, en;q=0.8"},
                    timeout=60,
                )
                self.log("INFO_001", f"Fetching data for cluster {cluster.id}", cluster_id=cluster.id)
                if req.status_code == CODE_NOMINATIM_TOO_MANY_REQUEST:
                    return {
                        "modified_cluster": 0,
                        "cluster_without_data": None,
                        "error": CODE_NOMINATIM_TOO_MANY_REQUEST,
                    }
                time.sleep(1)
            except KeyError as e:
                self.log(WARNING_MISSING_CLUSTER_KEY, f"Impossible de trouver la clé {e}")

            try:
                res = req.json()
            except Exception as e:
                self.log(
                    WARNING_GEOCODING_RESPONSE,
                    f"Error occuring while fecthing cluster data {cluster.id}",
                    cluster_id=cluster.id,
                )
                self.log(EXCEPTION_CLUSTER_GEOCODING, e)
                continue

            details = None

            if res:
                details = res[0]
            else:
                self.log("WARNING_001", f"no data for cluster {cluster.id}", cluster_id=cluster.id)
                ClusterGeocodingStrategy.add_bad_cluster(cluster.id)
                continue

            try:
                cluster.lat = float(details["lat"])
                cluster.lon = float(details["lon"])
                self.add_object(cluster)
                modified_cluster += 1
            except KeyError:
                continue

        query = (
            select(func.count())
            .select_from(GeoClusterModel)
            .where(
                GeoClusterModel.lat.is_(None),
                GeoClusterModel.lon.is_(None),
                GeoClusterModel.human_data.has(),
                GeoClusterModel.id.not_in(ClusterGeocodingStrategy.get_bad_cluster()),
            )
        )

        count = GeoClusterModel.execute_query(query=query)[0]

        return {"modified_cluster": modified_cluster, "cluster_without_data": count}

    def process(self):
        return self.__search_cluster_coord()
