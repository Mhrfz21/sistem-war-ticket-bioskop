from datetime import timedelta
import secrets

from app.core.config import settings
from app.core.exceptions import (
    InvalidQueueError,
    QueueNotFoundError,
    ShowtimeNotFoundError,
    UserNotFoundError,
)
from app.models.ticket_queue import TicketQueue
from app.repositories.queue_repository import QueueRepository
from app.repositories.showtime_repository import ShowtimeRepository
from app.repositories.user_repository import UserRepository
from app.utils.time import utc_now_naive


class QueueService:
    def __init__(
        self,
        queue_repository: QueueRepository,
        showtime_repository: ShowtimeRepository,
        user_repository: UserRepository,
    ):
        self.queue_repository = queue_repository
        self.showtime_repository = showtime_repository
        self.user_repository = user_repository

    def expire_and_promote(self, showtime_id: int, commit: bool = True) -> None:
        db = self.queue_repository.db
        now = utc_now_naive()

        expired = (
            db.query(TicketQueue)
            .filter(
                TicketQueue.showtime_id == showtime_id,
                TicketQueue.status == "active",
                TicketQueue.expires_at.isnot(None),
                TicketQueue.expires_at <= now,
            )
            .all()
        )
        changed = False
        for item in expired:
            item.status = "expired"
            changed = True

        active_queues = self.queue_repository.get_active_queues(showtime_id)
        available_slots = settings.QUEUE_ACTIVE_SLOTS - len(active_queues)

        if available_slots > 0:
            waiting = self.queue_repository.get_waiting_queues(showtime_id)
            for item in waiting[:available_slots]:
                item.status = "active"
                item.activated_at = now
                item.expires_at = now + timedelta(minutes=settings.QUEUE_EXPIRY_MINUTES)
                changed = True

        if changed and commit:
            db.commit()

    def _serialize_queue(self, queue: TicketQueue) -> dict:
        active_queues = self.queue_repository.get_active_queues(queue.showtime_id)
        active_turn_number = active_queues[0].queue_number if active_queues else None

        ahead_count = 0
        if queue.status == "waiting":
            waiting = self.queue_repository.get_waiting_queues(queue.showtime_id)
            ahead_waiting = sum(1 for item in waiting if item.queue_number < queue.queue_number)
            ahead_count = len(active_queues) + ahead_waiting

        return {
            "id": queue.id,
            "user_id": queue.user_id,
            "showtime_id": queue.showtime_id,
            "queue_number": queue.queue_number,
            "queue_code": queue.queue_code,
            "status": queue.status,
            "active_turn_number": active_turn_number,
            "ahead_count": ahead_count,
            "created_at": queue.created_at,
            "activated_at": queue.activated_at,
            "expires_at": queue.expires_at,
        }

    def join_queue(self, user_id: int, showtime_id: int) -> dict:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFoundError("Pengguna tidak ditemukan")

        showtime = self.showtime_repository.get_by_id_for_update(showtime_id)
        if not showtime:
            raise ShowtimeNotFoundError("Jadwal tayang tidak ditemukan")

        self.expire_and_promote(showtime_id, commit=False)

        existing = self.queue_repository.get_user_open_queue(user_id, showtime_id)
        if existing is not None:
            self.queue_repository.db.commit()
            self.queue_repository.db.refresh(existing)
            return self._serialize_queue(existing)

        next_number = self.queue_repository.get_max_queue_number(showtime_id) + 1
        queue_code = f"Q-{showtime_id}-{next_number:04d}-{secrets.token_hex(2).upper()}"
        queue = self.queue_repository.create(
            {
                "user_id": user_id,
                "showtime_id": showtime_id,
                "queue_number": next_number,
                "queue_code": queue_code,
                "status": "waiting",
            },
            commit=False,
        )

        self.expire_and_promote(showtime_id, commit=False)
        self.queue_repository.db.commit()
        self.queue_repository.db.refresh(queue)
        return self._serialize_queue(queue)

    def get_showtime_queue_status(self, showtime_id: int, user_id: int | None = None) -> dict:
        showtime = self.showtime_repository.get_by_id(showtime_id)
        if not showtime:
            raise ShowtimeNotFoundError("Jadwal tayang tidak ditemukan")

        self.expire_and_promote(showtime_id, commit=True)
        active_queues = self.queue_repository.get_active_queues(showtime_id)
        waiting_queues = self.queue_repository.get_waiting_queues(showtime_id)
        my_queue = None
        if user_id is not None:
            found = self.queue_repository.get_user_open_queue(user_id, showtime_id)
            if found is not None:
                my_queue = self._serialize_queue(found)

        active_numbers = [item.queue_number for item in active_queues]
        return {
            "showtime_id": showtime_id,
            "active_slots": settings.QUEUE_ACTIVE_SLOTS,
            "active_count": len(active_queues),
            "waiting_count": len(waiting_queues),
            "active_turn_numbers": active_numbers,
            "current_active_number": active_numbers[0] if active_numbers else None,
            "my_queue": my_queue,
        }

    def get_my_queues(self, user_id: int) -> list[dict]:
        queues = self.queue_repository.get_user_queues(user_id)
        seen_showtimes = {item.showtime_id for item in queues}
        for sid in seen_showtimes:
            self.expire_and_promote(sid, commit=True)
        queues = self.queue_repository.get_user_queues(user_id)
        return [self._serialize_queue(item) for item in queues]

    def cancel_queue(self, queue_id: int, user_id: int, is_admin: bool = False) -> dict:
        queue = self.queue_repository.get_by_id(queue_id)
        if not queue:
            raise QueueNotFoundError("Nomor antrian tidak ditemukan")
        if not is_admin and queue.user_id != user_id:
            raise InvalidQueueError("Tidak boleh membatalkan antrian pengguna lain")
        if queue.status not in {"waiting", "active"}:
            raise InvalidQueueError("Nomor antrian sudah tidak aktif")

        queue.status = "cancelled"
        self.expire_and_promote(queue.showtime_id, commit=False)
        self.queue_repository.db.commit()
        self.queue_repository.db.refresh(queue)
        return self._serialize_queue(queue)

    def consume_active_queue(self, user_id: int, showtime_id: int, commit: bool = False) -> TicketQueue:
        self.expire_and_promote(showtime_id, commit=False)
        queue = self.queue_repository.get_user_open_queue(user_id, showtime_id)

        if queue is None:
            raise InvalidQueueError(
                "Anda harus mengambil nomor antrian untuk jadwal ini terlebih dahulu"
            )

        if queue.status != "active":
            active_queues = self.queue_repository.get_active_queues(showtime_id)
            active_num = active_queues[0].queue_number if active_queues else "-"
            raise InvalidQueueError(
                f"Nomor antrian #{queue.queue_number} masih menunggu giliran (giliran aktif: #{active_num})"
            )

        queue.status = "completed"
        self.expire_and_promote(showtime_id, commit=commit)
        return queue
