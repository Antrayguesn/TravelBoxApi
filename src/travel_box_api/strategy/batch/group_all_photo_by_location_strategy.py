import os

from travel_box_api.strategy.strategy import Strategy
from travel_box_api.utils.clusterization import clusterize
from travel_box_api.data.image_model import ImageModel
from travel_box_api.data.geocluster_model import GeoClusterModel
from travel_box_api.data.cluster_model import ClusterModel

ESP_KM = 4

DEFAULT_PHOTOS_DIR_PATH = "photos"
UNSORTED_PHOTOS_PATH_VAR = "TB_UNSORTED_PHOTOS_PATH"

UNSORTED_PHOTOS_PATH = os.environ.get(UNSORTED_PHOTOS_PATH_VAR, DEFAULT_PHOTOS_DIR_PATH)


# Create cluster of photo grouped by the location (find nearest ones)
class GroupAllPhotosByLocationStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "006"

    def process(self):
        images_model = ImageModel.get_all()

        images = [i.to_image_data() for i in images_model]
        id_to_model = {i.id: i for i in images_model}

        clusters = clusterize(images, ESP_KM)
        for k, v in clusters.items():
            print(f"{k} -- {v.coord} - {len(v.images)}")
            images_model_cluster = [id_to_model[id] for id in v.images]

            c = ClusterModel(images=images_model_cluster, type="FromDir")
            gc = GeoClusterModel(cluster=c, lat=v.coord[0], lon=v.coord[1], esp=v.esp)
            self.add_db_object(c)
            self.add_db_object(gc)
