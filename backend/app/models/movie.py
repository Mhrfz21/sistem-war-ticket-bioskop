
from sqlalchemy import Column, Integer, String, Text, Date
from app.core.database import Base


class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    genre = Column(String(100), nullable=False)
    duration = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    release_date = Column(Date, nullable=True)
    poster_url = Column(String(255), nullable=True)
    status = Column(String(20), default="active", nullable=False)
