from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.utils.time import utc_now_naive


class TicketQueue(Base):
    __tablename__ = "ticket_queues"
    __table_args__ = (
        UniqueConstraint(
            "showtime_id",
            "queue_number",
            name="uq_queue_showtime_number"
        ),
        Index(
            "ix_queue_showtime_status",
            "showtime_id",
            "status"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    showtime_id = Column(Integer, ForeignKey("showtimes.id"), nullable=False)
    queue_number = Column(Integer, nullable=False)
    queue_code = Column(String(32), unique=True, index=True, nullable=False)
    status = Column(String(20), default="waiting", nullable=False)
    created_at = Column(DateTime, default=utc_now_naive, nullable=False)
    activated_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)

    user = relationship("User")
    showtime = relationship("Showtime")
