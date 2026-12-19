import uuid

from sqlalchemy import Column, Float, ForeignKey, String, Table, delete, select
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from travel_box_api.data.base import Base
from travel_box_api.data.database import engine
from travel_box_api.data.tag_model import TagModel

cluster_image_association_table = Table(
    "cluster_image_association",
    Base.metadata,
    Column("image_id", ForeignKey("image.id"), primary_key=True),
    Column("cluster_id", ForeignKey("cluster.id"), primary_key=True),
)


class TagImageModel(Base):
    __tablename__ = "tag_image_association"

    image_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("image.id"), primary_key=True)

    tag_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tag.id"), primary_key=True)

    confidence: Mapped[float] = mapped_column(Float, nullable=False)

    source: Mapped[str] = mapped_column(String(56), nullable=False)

    image = relationship("ImageModel", back_populates="tags", lazy="joined")
    tag = relationship("TagModel", back_populates="images", lazy="joined")

    @classmethod
    def add_for_image_and_tag_label(cls, image_id: uuid.UUID, tag_label: str):
        # Import here to avoid a cycle: ImageModel imports this association table.
        from travel_box_api.data.image_model import ImageModel

        with Session(engine) as session, session.begin():
            image = session.get(ImageModel, image_id)
            tag = session.scalar(select(TagModel).where(TagModel.label == tag_label))

            if tag is None:
                tag = TagModel(label=tag_label)
                session.add(tag)
                session.flush()

            association = session.get(cls, (image_id, tag.id))
            if association is None:
                association = cls(
                    image=image,
                    tag=tag,
                    confidence=1,
                    source="Human",
                )
                session.add(association)
                session.flush()

            return association.to_dict()

    @classmethod
    def delete_for_image_and_tag(cls, image_id: uuid.UUID, tag_id: uuid.UUID):

        with Session(engine) as session, session.begin():
            result = session.execute(
                delete(cls).where(
                    cls.image_id == image_id,
                    cls.tag_id == tag_id,
                )
            )
            return result.rowcount > 0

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
                    if self.image.lat is not None and self.image.lon is not None
                    else None
                ),
                "path": self.image.path,
            },
        }
