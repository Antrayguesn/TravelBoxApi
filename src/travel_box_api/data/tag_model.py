import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from travel_box_api.data.base import Base

if TYPE_CHECKING:
    from travel_box_api.data.image_model import ImageModel
    from travel_box_api.data.association_table import TagImageModel


class TagModel(Base):
    __tablename__ = "tag"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    label: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)

    images: Mapped[list["TagImageModel"]] = relationship(
        back_populates="tag",
        cascade="all, delete-orphan",
        lazy="joined"
    )

    def to_dict(self):
        return {"id": self.id, "label": self.label, "images": self.images}
