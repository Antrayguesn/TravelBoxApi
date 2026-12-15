import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from travel_box_api.data.base import Base

if TYPE_CHECKING:
    from travel_box_api.data.cluster_model import ClusterModel
    from travel_box_api.data.geodata_model import GeoDataModel


class GeoClusterModel(Base):
    __tablename__ = "geocluster"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    lat: Mapped[float] = mapped_column(Float, nullable=True)
    lon: Mapped[float] = mapped_column(Float, nullable=True)

    esp: Mapped[float] = mapped_column(Float, nullable=True)

    external_data_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("geodata.id"), nullable=True)

    human_data_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("geodata.id"), nullable=True)

    cluster_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("cluster.id"), nullable=False)

    external_data: Mapped["GeoDataModel | None"] = relationship(foreign_keys=[external_data_id], lazy="joined")

    human_data: Mapped["GeoDataModel | None"] = relationship(foreign_keys=[human_data_id], lazy="joined")

    location_hash: Mapped[str] = mapped_column(String(256), nullable=True)

    cluster: Mapped["ClusterModel"] = relationship(foreign_keys=[cluster_id], lazy="joined")

    def to_dict(self):
        if self.human_data:
            data = self.human_data.to_dict()
        elif self.external_data:
            data = self.external_data.to_dict()
        else:
            data = {}

        return {
            "id": str(self.id),
            "coord": (self.lat, self.lon),
            "esp": self.esp,
            "cluster": self.cluster.to_dict(),
            "data": data,
        }
