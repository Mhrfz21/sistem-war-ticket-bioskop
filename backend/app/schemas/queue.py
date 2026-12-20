from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class QueueJoinRequest(BaseModel):
    showtime_id: int = Field(..., gt=0)


class QueueResponse(BaseModel):
    id: int
    user_id: int
    showtime_id: int
    queue_number: int
    queue_code: str
    status: str
    active_turn_number: int | None = None
    ahead_count: int = 0
    created_at: datetime
    activated_at: datetime | None = None
    expires_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class ShowtimeQueueStatusResponse(BaseModel):
    showtime_id: int
    active_slots: int
    active_count: int
    waiting_count: int
    active_turn_numbers: list[int]
    current_active_number: int | None = None
    my_queue: QueueResponse | None = None
