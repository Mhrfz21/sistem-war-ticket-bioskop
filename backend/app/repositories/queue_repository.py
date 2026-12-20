from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.ticket_queue import TicketQueue


class QueueRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, queue_id: int) -> TicketQueue | None:
        return self.db.query(TicketQueue).filter(TicketQueue.id == queue_id).first()

    def get_user_open_queue(self, user_id: int, showtime_id: int) -> TicketQueue | None:
        return (
            self.db.query(TicketQueue)
            .filter(
                TicketQueue.user_id == user_id,
                TicketQueue.showtime_id == showtime_id,
                TicketQueue.status.in_(["waiting", "active"])
            )
            .order_by(TicketQueue.id.desc())
            .first()
        )

    def get_user_queues(self, user_id: int) -> list[TicketQueue]:
        return (
            self.db.query(TicketQueue)
            .filter(TicketQueue.user_id == user_id)
            .order_by(TicketQueue.id.desc())
            .all()
        )

    def get_max_queue_number(self, showtime_id: int) -> int:
        max_num = (
            self.db.query(func.max(TicketQueue.queue_number))
            .filter(TicketQueue.showtime_id == showtime_id)
            .scalar()
        )
        return int(max_num or 0)

    def get_active_queues(self, showtime_id: int) -> list[TicketQueue]:
        return (
            self.db.query(TicketQueue)
            .filter(
                TicketQueue.showtime_id == showtime_id,
                TicketQueue.status == "active"
            )
            .order_by(TicketQueue.queue_number.asc())
            .all()
        )

    def get_waiting_queues(self, showtime_id: int) -> list[TicketQueue]:
        return (
            self.db.query(TicketQueue)
            .filter(
                TicketQueue.showtime_id == showtime_id,
                TicketQueue.status == "waiting"
            )
            .order_by(TicketQueue.queue_number.asc())
            .all()
        )

    def create(self, data: dict, commit: bool = True) -> TicketQueue:
        queue = TicketQueue(**data)
        self.db.add(queue)
        if commit:
            self.db.commit()
            self.db.refresh(queue)
        else:
            self.db.flush()
        return queue
