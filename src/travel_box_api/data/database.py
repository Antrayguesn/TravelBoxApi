from sqlalchemy import create_engine

engine = create_engine("sqlite:///travelBox.db", echo=False)
