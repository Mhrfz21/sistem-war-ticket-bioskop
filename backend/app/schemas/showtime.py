
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ShowtimeCreate(BaseModel):
    movie_id: int = Field(gt=0)
    start_time: datetime
    end_time: datetime
    price: float = Field(gt=0)
    studio: str = Field(min_length=1, max_length=50)
    total_seats: int = Field(gt=0)


class ShowtimeUpdate(BaseModel):
    movie_id: int | None = Field(default=None, gt=0)
    start_time: datetime | None = None
    end_time: datetime | None = None
    price: float | None = Field(default=None, gt=0)
    studio: str | None = Field(default=None, min_length=1, max_length=50)
    total_seats: int | None = Field(default=None, gt=0)


class ShowtimeResponse(BaseModel):
    id: int
    movie_id: int
    start_time: datetime
    end_time: datetime
    price: float
    studio: str
    total_seats: int

    model_config = ConfigDict(from_attributes=True)
