from sqlalchemy import Column, Float, ForeignKey, String, Table

from travel_box_api.data.base import Base

cluster_image_association_table = Table(
    "cluster_image_association",
    Base.metadata,
    Column("image_id", ForeignKey("image.id"), primary_key=True),
    Column("cluster_id", ForeignKey("cluster.id"), primary_key=True),
)

tag_image_association_table = Table(
    "tag_image_association",
    Base.metadata,
    Column("image_id", ForeignKey("image.id"), primary_key=True),
    Column("tag_id", ForeignKey("tag.id"), primary_key=True),
    Column("confidence", Float, nullable=False),
    Column("source", String(56), nullable=False),
)
