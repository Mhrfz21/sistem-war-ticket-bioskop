
from datetime import date
from pydantic import BaseModel, ConfigDict, Field


class MovieCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    genre: str = Field(min_length=1, max_length=100)
    duration: int = Field(gt=0)
    description: str | None = None
    release_date: date | None = None
    poster_url: str | None = None
    status: str = "active"


class MovieUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    genre: str | None = Field(default=None, min_length=1, max_length=100)
    duration: int | None = Field(default=None, gt=0)
    description: str | None = None
    release_date: date | None = None
    poster_url: str | None = None
    status: str | None = None


class MovieResponse(BaseModel):
    id: int
    title: str
    genre: str
    duration: int
    description: str | None
    release_date: date | None
    poster_url: str | None
    status: str

    model_config = ConfigDict(from_attributes=True)
