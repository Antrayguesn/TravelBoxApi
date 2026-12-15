import uuid

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from travel_box_api.data.association_table import tag_image_association_table
from travel_box_api.data.base import Base


class TagModel(Base):
    __tablename__ = "tag"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    label: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)

    images: Mapped[list["ImageModel"]] = relationship(secondary=tag_image_association_table, back_populates="tags")
