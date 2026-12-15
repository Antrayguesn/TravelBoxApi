import time
import re

import requests

from travel_box_api.strategy.strategy import Strategy
from travel_box_api.data.geocluster_model import GeoClusterModel

from sqlalchemy import select, func

API_URL_NOMINATIM = "https://nominatim.openstreetmap.org/search.php?city={place}&country={country}&format=jsonv2"

LIMIT_BATCH = 20


# Find coord by place name when centroid doesn't exist
class ClusterGeocodingStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "010"

    def camel_case_to_human_case(self, camelcase):
        location = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", camelcase)
        return location.strip()

    def __search_cluster_coord(self):
        query = (
            select(GeoClusterModel)
            .where(
                GeoClusterModel.lat.is_(None), GeoClusterModel.lon.is_(None), GeoClusterModel.human_data.has()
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
                if req.status_code == 629:
                    return {"modified_cluster": 0, "cluster_without_data": None, "error": 629}
                time.sleep(1)
            except KeyError as e:
                self.log("WARNING_0010", f"Impossible de trouver la clé {e}")

            try:
                res = req.json()
            except Exception as e:
                self.log(
                    "WARNIG_995", f"Error occuring while fecthing cluster data {cluster.id}", cluster_id=cluster.id
                )
                self.log("EXCEPTION_003", e)
                continue

            details = None

            if res:
                details = res[0]
            else:
                continue

            try:
                cluster.lat = float(details["lat"])
                cluster.lon = float(details["lon"])
                self.add_db_object(cluster)
                modified_cluster += 1
            except KeyError:
                continue

        query = (
            select(func.count())
            .select_from(GeoClusterModel)
            .where(
                GeoClusterModel.lat.is_(None), GeoClusterModel.lon.is_(None), GeoClusterModel.human_data.has()
            )
        )

        count = GeoClusterModel.execute_query(query=query)[0]

        return {"modified_cluster": modified_cluster, "cluster_without_data": count}

    def process(self):
        return self.__search_cluster_coord()
