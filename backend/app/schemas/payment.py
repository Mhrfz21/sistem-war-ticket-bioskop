from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PaymentSimulationCreate(BaseModel):
    payment_method: Literal["qris", "bank_transfer", "e_wallet"] = "qris"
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
