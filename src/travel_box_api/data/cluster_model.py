import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from travel_box_api.data.association_table import cluster_image_association_table
from travel_box_api.data.base import Base

if TYPE_CHECKING:
    from travel_box_api.data.image_model import ImageModel


class ClusterModel(Base):
    __tablename__ = "cluster"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    type: Mapped[str] = mapped_column(String(256), nullable=True)

    images: Mapped[list["ImageModel"]] = relationship(
        secondary=cluster_image_association_table, back_populates="clusters", lazy="joined"
    )

    def to_dict(self):
        return {"id": str(self.id), "type": self.type, "images": [i.to_dict() for i in self.images]}
