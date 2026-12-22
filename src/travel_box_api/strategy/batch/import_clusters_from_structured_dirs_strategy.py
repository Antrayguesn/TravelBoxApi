import os

from pilgrim_orchestrator.strategy.strategy import Strategy

from travel_box_api.data.cluster_model import ClusterModel
from travel_box_api.data.geocluster_model import GeoClusterModel
from travel_box_api.data.geodata_model import GeoDataModel
from travel_box_api.data.image_model import ImageModel
from travel_box_api.data.log import (
    DEBUG_EXISTING_GEOCLUSTER,
    DEBUG_IMPORT_DIRECTORY,
    DEBUG_PARSING_DIR,
    WARNING_INVALID_DIRECTORY_STRUCTURE,
    WARNING_MULTIPLE_GEOCLUSTERS,
)
from travel_box_api.utils.load_images import load_images_from_paths_list

DEFAULT_IMPORT_DIR_PATH = "sorted/"
IMPORTED_DIR_PATH_VAR = "TB_IMPORTED_DIR_PATH"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}

MIN_LOCATION = 3


class ImportClustersFromStructuredDirsStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "020"

    def _get_geodata(self, parts_location):
        geodata = GeoDataModel()

        geodata.continent = parts_location[0].strip()
        geodata.country = parts_location[1].strip()
        geodata.city = parts_location[2].strip()
        geodata.place = parts_location[3].strip() if len(parts_location) > MIN_LOCATION else ""

        return geodata

    def _get_images(self, images_path, existing_cluster=None):
        images = []

        # Hashes already present in this cluster
        existing_hashes = set()

        if existing_cluster:
            existing_hashes = {image.sha256 for image in existing_cluster.images}

        for photo in load_images_from_paths_list(images_path):
            # Ignore already imported images
            if photo.sha256 in existing_hashes:
                continue

            db_image = ImageModel()
            db_image.image_snap_time = photo.datetime
            db_image.path = photo.path
            db_image.sha256 = photo.sha256

            images.append(db_image)
            existing_hashes.add(photo.sha256)

        return images

    def _import_from_dir(self):
        created_cluster = 0
        modified_cluster = 0

        import_dir_path = os.environ.get(IMPORTED_DIR_PATH_VAR, DEFAULT_IMPORT_DIR_PATH)

        self.log(DEBUG_PARSING_DIR, f"Imported dir path : {import_dir_path}", path=import_dir_path)

        for root, _, files in os.walk(import_dir_path, followlinks=True):
            images_path = [
                os.path.join(root, filename)
                for filename in files
                if os.path.splitext(filename)[1].lower() in IMAGE_EXTENSIONS
            ]

            if not images_path:
                continue

            location = os.path.relpath(root, import_dir_path)
            self.log(DEBUG_IMPORT_DIRECTORY, f"Parsing directory : {location}", location=location)
            parts_location = location.split(os.sep)

            if len(parts_location) < MIN_LOCATION:
                self.log(WARNING_INVALID_DIRECTORY_STRUCTURE, f"{location} is not a valid struct")
                continue

            geodata = self._get_geodata(parts_location)
            location_hash = geodata.get_location_sha1()

            gcms = GeoClusterModel.find(location_hash=location_hash)

            if len(gcms) > 1:
                self.log(WARNING_MULTIPLE_GEOCLUSTERS, f"Multiple GeoClusters found for {location}")
                continue

            already_exist_cluster = False

            if len(gcms) == 1:
                geocluster = gcms[0]
                cluster = geocluster.cluster

                self.log(DEBUG_EXISTING_GEOCLUSTER, f"Existing GeoCluster found for {location}")
                already_exist_cluster = True

            else:
                cluster = ClusterModel(type="FromStructuredDir")
                geocluster = GeoClusterModel(cluster=cluster, location_hash=location_hash, human_data=geodata)

            images = self._get_images(images_path, cluster)
            if not images:
                continue

            if already_exist_cluster:
                modified_cluster += 1
            else:
                created_cluster += 1

            cluster.images.extend(images)

            self.add_object(geocluster)

        return {"created_cluster": created_cluster, "modified_cluster": modified_cluster}

    def process(self):
        return self._import_from_dir()
