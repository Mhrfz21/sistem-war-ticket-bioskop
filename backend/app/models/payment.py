from sqlalchemy import Column, Integer, ForeignKey, Numeric, String, DateTime
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.utils.time import utc_now_naive


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    payment_method = Column(String(30), nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    transaction_reference = Column(String(64), unique=True, nullable=False)
    created_at = Column(DateTime, default=utc_now_naive)
    paid_at = Column(DateTime, nullable=True)

    booking = relationship("Booking", back_populates="payments")
