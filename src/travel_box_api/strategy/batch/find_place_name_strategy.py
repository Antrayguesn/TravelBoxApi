#!/bin/python3

import re
import time

import requests
from sqlalchemy import func, select

from travel_box_api.data.geocluster_model import GeoClusterModel
from travel_box_api.data.geodata_model import GeoDataModel
from travel_box_api.data.log import DEBUG_FIND_CLUSTER_PLACE
from travel_box_api.strategy.strategy import Strategy
from travel_box_api.utils.country_code import COUNTRY_CODE

# DUCKDUCK_URL = "https://duckduckgo.com/?q={search}&kl={locale}&format=json&kp=-2&kc=1&kaf=1"
DUCKDUCK_URL = "https://duckduckgo.com/?q={search}&format=json"
NOMINATIM_API = "https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"

LIMIT_BATCH = 20

CODE_NOMINATIM_TOO_MANY_REQUEST = 629


# Looking on Internet to find the name of the place where were taken the photos
class FindPlaceNameStrategy(Strategy):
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
        self.STRATEGY_CODE = "004"

    def _find_place_name(self):
        query = (
            select(GeoClusterModel)
            .where(
                GeoClusterModel.external_data_id.is_(None),
                GeoClusterModel.lon.is_not(None),
                GeoClusterModel.lat.is_not(None),
            )
            .limit(LIMIT_BATCH)
        )
        geoclusters = GeoClusterModel.execute_query(query=query)

        nb_fetch_data = 0
        geocoding_error = 0

        if len(geoclusters) == 0:
            self.log("INFO_1111", "No more cluster without GeoData")

        for cluster in geoclusters:
            if cluster.id in FindPlaceNameStrategy.get_bad_cluster():
                continue

            self.log(
                DEBUG_FIND_CLUSTER_PLACE,
                f"Finding the place for the cluster {cluster.cluster.id}",
                cluster_id=cluster.cluster.id,
            )

            try:
                url = NOMINATIM_API.format(lat=cluster.lat, lon=cluster.lon)
                ret = requests.get(
                    url,
                    headers={"User-agent": "classify - v0.1", "Accept-Language": "fr-FR, en;q=0.8"},
                    timeout=60,
                )
                if ret.status_code == CODE_NOMINATIM_TOO_MANY_REQUEST:
                    return {
                        "good_geocoding": 0,
                        "cluster_without_data": None,
                        "cluster_with_error": None,
                        "error": CODE_NOMINATIM_TOO_MANY_REQUEST,
                    }
                res = ret.json()
                self.log("DEBUG_777", f"Request {url}")
            except Exception as e:
                self.log("ERROR_003", e)
                self.log("EXCEPTION_002", e)
                geocoding_error += 1
                FindPlaceNameStrategy.add_bad_cluster(cluster.id)
                continue

            if "error" in res:
                self.log("ERROR_003", res["error"], cluster_id=cluster.id)
                geocoding_error += 1
                FindPlaceNameStrategy.add_bad_cluster(cluster.id)
                continue

            region = None
            if "city" in res["address"]:
                region = res["address"]["city"]
            elif "village" in res["address"]:
                region = res["address"]["village"]
            elif "hamlet" in res["address"]:
                region = res["address"]["hamlet"]
            elif "town" in res["address"] or "town" in res["address"]:
                region = res["address"]["town"]
            elif "county" in res["address"]:
                region = res["address"]["county"]
            else:
                region = ""

            country = res["address"]["country"]
            if "name" in res and res["name"]:
                place = res["name"]
            else:
                # On filtre les numero de rue
                display_name = res["display_name"]
                if re.match(r"^[0-9]* ", display_name):
                    place = display_name.split(",")[0]
                else:
                    place = display_name.split(",")[1]

            geodata = GeoDataModel()

            try:
                geodata.continent = COUNTRY_CODE[res["address"]["country_code"]]["continent"]["fr"]
            except KeyError as e:
                self.log("WARNING_997", f"Can't find key {e}", key=e)
                FindPlaceNameStrategy.add_bad_cluster(cluster.id)

            geodata.country = country.strip()
            geodata.city = region.strip()
            geodata.place = place.strip()
            cluster.external_data = geodata

            location_hash = geodata.get_location_sha1()
            cluster.location_hash = location_hash

            self.add_db_object(geodata)
            self.add_db_object(cluster)
            nb_fetch_data += 1

            self.log("INFO_0022", f"Fetching cluster {cluster.id} geocoding done")

            # L'API nominatim impose un delai de 1 sec entre chaque requete
            time.sleep(1)

        query = select(func.count()).select_from(GeoClusterModel).where(GeoClusterModel.external_data_id.is_(None))
        count = GeoClusterModel.execute_query(query=query)[0]

        return {"good_geocoding": nb_fetch_data, "cluster_without_data": count, "cluster_with_error": geocoding_error}

    def process(self):
        return self._find_place_name()
