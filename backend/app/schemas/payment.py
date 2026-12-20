from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PaymentSimulationCreate(BaseModel):
    payment_method: str = Field(default="qris", min_length=1, max_length=32)
    simulate_result: Literal["success", "failed"] = "success"


class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    amount: float
    payment_method: str
    status: str
    transaction_reference: str
    created_at: datetime
    paid_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
