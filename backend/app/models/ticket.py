
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from app.utils.time import utc_now_naive

from app.core.database import Base


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        UniqueConstraint(
            "showtime_id",
            "seat_number",
            name="uq_ticket_showtime_seat"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    showtime_id = Column(Integer, ForeignKey("showtimes.id"), nullable=False)
    seat_number = Column(String(10), nullable=False)
    ticket_code = Column(String(50), unique=True, nullable=False)
    status = Column(String(20), default="active", nullable=False)
    issued_at = Column(DateTime, default=utc_now_naive)

    booking = relationship("Booking")
