from datetime import datetime

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.ticket import Ticket
from app.utils.time import utc_now_naive


def expire_due_bookings(
    db: Session,
    now: datetime | None = None
) -> int:
    """Expire pending bookings and release their reserved seats."""
    current_time = now or utc_now_naive()
    due_ids = [
        row[0]
        for row in (
            db.query(Booking.id)
            .filter(
                Booking.status == "pending",
                Booking.expires_at.isnot(None),
                Booking.expires_at <= current_time
            )
            .with_for_update()
            .all()
        )
    ]

    if not due_ids:
        return 0

    try:
        db.query(Ticket).filter(
            Ticket.booking_id.in_(due_ids),
            Ticket.status == "pending"
        ).delete(synchronize_session=False)
        db.query(Booking).filter(
            Booking.id.in_(due_ids),
            Booking.status == "pending"
        ).update(
            {Booking.status: "expired"},
            synchronize_session=False
        )
        db.commit()
        return len(due_ids)
    except Exception:
        db.rollback()
        raise
