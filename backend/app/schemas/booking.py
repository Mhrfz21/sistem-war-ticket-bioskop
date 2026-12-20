
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BookingCreate(BaseModel):
    user_id: int = Field(gt=0)
    showtime_id: int = Field(gt=0)
    seat_numbers: list[str] = Field(min_length=1)

    @field_validator("seat_numbers")
    @classmethod
    def validate_seat_numbers(cls, seats):
        cleaned_seats = [seat.strip().upper() for seat in seats]

        if any(not seat for seat in cleaned_seats):
            raise ValueError("Nomor kursi tidak boleh kosong")

        if len(cleaned_seats) != len(set(cleaned_seats)):
            raise ValueError("Nomor kursi tidak boleh duplikat")

        return cleaned_seats


class BookingResponse(BaseModel):
    id: int
    user_id: int
    showtime_id: int
    total_price: Decimal
    status: str
    booking_time: datetime
    expires_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
