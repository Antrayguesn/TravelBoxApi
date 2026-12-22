import os

from pilgrim_orchestrator.strategy.strategy import Strategy

from travel_box_api.data.image_model import ImageModel
from travel_box_api.data.log import DEBUG_IMAGE_ALREADY_IMPORTED
from travel_box_api.utils.load_images import image_data_factory

DEFAULT_PHOTOS_DIR_PATH = "photos"
UNSORTED_PHOTOS_PATH_VAR = "TB_UNSORTED_PHOTOS_PATH"

UNSORTED_PHOTOS_PATH = os.environ.get(UNSORTED_PHOTOS_PATH_VAR, DEFAULT_PHOTOS_DIR_PATH)


# Create cluster of photo grouped by the location (find nearest ones)
class ImportImageStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "011"

    def process(self):
        for image in image_data_factory(UNSORTED_PHOTOS_PATH, []):
            if ImageModel.find(sha256=image.sha256):
                self.log(DEBUG_IMAGE_ALREADY_IMPORTED, f"{image.path} déjà importer", image_path=image.path)
                continue

            db_image = ImageModel()

            if image.coord:
                db_image.lat, db_image.lon = image.coord

            db_image.image_snap_time = image.datetime

            db_image.path = image.path

            db_image.sha256 = image.sha256
            self.add_object(db_image)
