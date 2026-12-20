
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Numeric, String, Index
from sqlalchemy.orm import relationship
from app.utils.time import utc_now_naive

from app.core.database import Base


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        Index("ix_bookings_status_expires_at", "status", "expires_at"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    showtime_id = Column(Integer, ForeignKey("showtimes.id"), nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    booking_time = Column(DateTime, default=utc_now_naive)
    expires_at = Column(DateTime, nullable=True)

    user = relationship("User")
    showtime = relationship("Showtime")
    payments = relationship(
        "Payment",
        back_populates="booking",
        cascade="all, delete-orphan"
    )
