import uuid

from sqlalchemy import Column, Float, ForeignKey, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from travel_box_api.data.base import Base

cluster_image_association_table = Table(
    "cluster_image_association",
    Base.metadata,
    Column("image_id", ForeignKey("image.id"), primary_key=True),
    Column("cluster_id", ForeignKey("cluster.id"), primary_key=True),
)


class TagImageModel(Base):
    __tablename__ = "tag_image_association"

    image_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("image.id"),
        primary_key=True
    )

    tag_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tag.id"),
        primary_key=True
    )

    confidence: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    source: Mapped[str] = mapped_column(
        String(56),
        nullable=False
    )

    image = relationship("ImageModel", back_populates="tags", lazy="joined")
    tag = relationship("TagModel", back_populates="images", lazy="joined")

    def to_dict(self):
        return {
            "confidence": self.confidence,
            "source": self.source,
            "tag": {
                "id": str(self.tag.id) if self.tag.id else None,
                "label": self.tag.label,
            },
            "image": {
                "id": str(self.image.id),
                "coord": (
                    (self.image.lat, self.image.lon)
                    if self.image.lat is not None
                    and self.image.lon is not None
                    else None
                ),
                "path": self.image.path,
            },
        }
