import uuid
from collections.abc import Iterable
from datetime import datetime, timezone

from sqlalchemy import DateTime, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from travel_box_api.data.database import engine


class Base(DeclarativeBase):
    #created_time: Mapped[datetime] = mapped_column(
    #    DateTime(timezone=True), nullable=True, default=lambda: datetime.now(timezone.utc)
    #)
    #modified_time: Mapped[datetime] = mapped_column(
    #    DateTime(timezone=True), nullable=True, default=lambda: datetime.now(timezone.utc)
    #)

    @classmethod
    def get_all(cls):
        with Session(engine) as session:
            return session.scalars(select(cls)).unique().all()

    def save(self):
        with Session(engine) as session:
            obj = session.merge(self)
            session.commit()
            session.refresh(obj)
            return obj

    @classmethod
    def save_all(cls, objects: Iterable["Base"]):
        """Save multiple objects in a single transaction."""

        objects = list(objects)

        if not objects:
            return

        with Session(engine) as session, session.begin():
            session.add_all(objects)

    @classmethod
    def find_by_id(cls, id_to_find):
        if type(id_to_find) is str:
            uuid_to_find = uuid.UUID(id_to_find)
        elif type(id_to_find) is uuid.UUID:
            uuid_to_find = id_to_find
        else:
            return None
        with Session(engine) as session:
            query = select(cls).filter_by(id=uuid_to_find)
            result = session.scalars(query)
            return result.first()

    @classmethod
    def find(cls, **kwargs):
        with Session(engine) as session:
            query = select(cls).filter_by(**kwargs)
            result = session.scalars(query)
            return result.unique().all()

    @classmethod
    def execute_query(cls, query):
        with Session(engine) as session:
            result = session.scalars(query)
            return result.unique().all()

    @classmethod
    def execute_action_query(cls, query):
        with Session(engine) as session:
            return session.execute(query)

    def to_dict(self):
        raise NotImplementedError("Method 'to_dict' should be implemented by sub-classes")

    def __repr__(self):
        return repr(self.to_dict())
