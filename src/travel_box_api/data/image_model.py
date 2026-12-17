import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from travel_box_api.data.association_table import cluster_image_association_table
from travel_box_api.data.base import Base
from travel_box_api.data.image_data import ImageData

if TYPE_CHECKING:
    from travel_box_api.data.cluster_model import ClusterModel
    from travel_box_api.data.tag_model import TagModel
    from travel_box_api.data.association_table import TagImageModel


class ImageModel(Base):
    __tablename__ = "image"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)

    image_snap_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    path: Mapped[str] = mapped_column(String(256), nullable=False)

    sha256: Mapped[str] = mapped_column(String(256), nullable=False)

    clusters: Mapped[list["ClusterModel"]] = relationship(
        secondary=cluster_image_association_table, back_populates="images", lazy="joined"
    )

    tags: Mapped[list["TagImageModel"]] = relationship(
        back_populates="image",
        cascade="all, delete-orphan",
        lazy="joined"
    )

    def to_dict(self):
        coord = None
        if self.lat and self.lon:
            coord = (self.lat, self.lon)
        return {"id": str(self.id), "coord": coord, "path": self.path}

    def to_image_data(self):
        coord = None
        if self.lat and self.lon:
            coord = (self.lat, self.lon)
        return ImageData(
            file_path=self.path, image_id=self.id, created_time=self.image_snap_time, coord=coord, sha256=self.sha256
        )
