import datetime
import hashlib

from exif import Image

from travel_box_api.utils.geo_function import dms_to_dd


class ImageData:
    def __init__(self, file_path=None, **kwargs):
        self.image_id = kwargs.get("image_id", None)
        self.datetime = kwargs.get("created_time", None)
        self.coord = kwargs.get("coord", None)
        self.sha256 = kwargs.get("sha256", None)
        self.exif = False
        self.path = file_path
        if file_path and kwargs.get("exif_scan", True):
            self.load_exif_data()

    def parse_exif_datetime(self, value: str) -> datetime:
        for fmt in (
            "%Y:%m:%d %H:%M:%S.%f",
            "%Y:%m:%d %H:%M:%S",
        ):
            try:
                return datetime.datetime.strptime(value, fmt)
            except ValueError:
                continue

        raise ValueError(f"Unsupported EXIF datetime format: {value}")

    def load_exif_data(self):
        """Extract EXIF data from the image."""
        with open(self.path, "rb") as image_file:
            my_image = Image(image_file)
            if my_image.has_exif:
                self.exif = True
                self.datetime = self.parse_exif_datetime(my_image.datetime)
                self.coord = self.extract_gps_data(my_image)

            del my_image

            # On a déjà lu l'image, il faut donc remettre le pointeur à zéro
            image_file.seek(0)

            m = hashlib.sha256()

            for bloc in iter(lambda: image_file.read(4096), b""):
                m.update(bloc)
            self.sha256 = m.hexdigest()

    def to_json(self):
        if self.exif:
            return {"path": self.path, "datetime": self.datetime, "coord": self.coord}
        return {"path": self.path}

    def extract_gps_data(self, image):
        """Extract GPS coordinates from EXIF data and convert them to decimal degrees."""
        try:
            lat = dms_to_dd(*image.gps_latitude, image.gps_latitude_ref)
            lon = dms_to_dd(*image.gps_longitude, image.gps_longitude_ref)
            return lat, lon
        except AttributeError:
            return None
