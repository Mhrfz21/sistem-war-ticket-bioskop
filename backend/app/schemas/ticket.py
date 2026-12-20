
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TicketCreate(BaseModel):
    booking_id: int = Field(gt=0)
    seat_number: str = Field(min_length=1, max_length=10)


class TicketResponse(BaseModel):
    id: int
    booking_id: int
    seat_number: str
    ticket_code: str
    status: str
    issued_at: datetime

    model_config = ConfigDict(from_attributes=True)
