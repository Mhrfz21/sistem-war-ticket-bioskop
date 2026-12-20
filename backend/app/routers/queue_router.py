from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.database import get_db
from app.core.exceptions import (
    InvalidQueueError,
    QueueNotFoundError,
    ShowtimeNotFoundError,
    UserNotFoundError,
)
from app.repositories.queue_repository import QueueRepository
from app.repositories.showtime_repository import ShowtimeRepository
from app.repositories.user_repository import UserRepository
from app.schemas.queue import (
    QueueJoinRequest,
    QueueResponse,
    ShowtimeQueueStatusResponse,
)
from app.services.queue_service import QueueService


router = APIRouter(prefix="/queues", tags=["Queues"])


def get_queue_service(db: Session = Depends(get_db)) -> QueueService:
    return QueueService(
        QueueRepository(db),
        ShowtimeRepository(db),
        UserRepository(db),
    )


@router.post("/join", response_model=QueueResponse, status_code=status.HTTP_201_CREATED)
def join_queue(
    payload: QueueJoinRequest,
    service: QueueService = Depends(get_queue_service),
    current_user=Depends(get_current_user),
):
    try:
        return service.join_queue(current_user.id, payload.showtime_id)
    except (UserNotFoundError, ShowtimeNotFoundError) as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get("/my", response_model=list[QueueResponse])
def get_my_queues(
    service: QueueService = Depends(get_queue_service),
    current_user=Depends(get_current_user),
):
    return service.get_my_queues(current_user.id)


@router.get("/showtime/{showtime_id}/status", response_model=ShowtimeQueueStatusResponse)
def get_showtime_queue_status(
    showtime_id: int,
    service: QueueService = Depends(get_queue_service),
    current_user=Depends(get_current_user),
):
    try:
        return service.get_showtime_queue_status(showtime_id, user_id=current_user.id)
    except ShowtimeNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.delete("/{queue_id}", response_model=QueueResponse)
def cancel_queue(
    queue_id: int,
    service: QueueService = Depends(get_queue_service),
    current_user=Depends(get_current_user),
):
    try:
        return service.cancel_queue(
            queue_id,
            user_id=current_user.id,
            is_admin=current_user.role == "admin",
        )
    except QueueNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidQueueError as error:
        status_code = 403 if "pengguna lain" in str(error) else 400
        raise HTTPException(status_code=status_code, detail=str(error))
