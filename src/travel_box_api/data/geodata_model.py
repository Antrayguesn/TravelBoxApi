import hashlib
import uuid

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from travel_box_api.data.base import Base


class GeoDataModel(Base):
    __tablename__ = "geodata"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    continent: Mapped[str] = mapped_column(String(256), nullable=False)
    country: Mapped[str] = mapped_column(String(256), nullable=False)
    city: Mapped[str] = mapped_column(String(256), nullable=True)
    place: Mapped[str] = mapped_column(String(256), nullable=True)

    def to_dict(self):
        return {
            "id": str(self.id),
            "continent": self.continent,
            "country": self.country,
            "city": self.city,
            "place": self.place,
        }

    def get_location_sha1(self) -> str:
        location = "|".join(
            [
                self.continent.strip().lower(),
                self.country.strip().lower(),
                self.city.strip().lower(),
                self.place.strip().lower(),
            ]
        )

        return hashlib.sha256(location.encode("utf-8")).hexdigest()

    def get_location(self):
        return "/".join(
            [
                self.continent.strip(),
                self.country.strip(),
                self.city.strip(),
                self.place.strip(),
            ]
        ).replace("//", "/")
