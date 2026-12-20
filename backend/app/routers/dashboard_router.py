from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.auth import get_current_user, require_admin
from app.core.database import get_db
from app.models.booking import Booking
from app.models.movie import Movie
from app.models.showtime import Showtime
from app.models.ticket import Ticket
from app.models.user import User


router = APIRouter(tags=["Dashboard dan Laporan"])


def build_admin_summary(db: Session) -> dict:
    booking_status_rows = (
        db.query(Booking.status, func.count(Booking.id))
        .group_by(Booking.status)
        .all()
    )
    confirmed_revenue = (
        db.query(func.coalesce(func.sum(Booking.total_price), 0))
        .filter(Booking.status == "confirmed")
        .scalar()
    )

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_users": db.query(User).count(),
        "total_movies": db.query(Movie).count(),
        "total_showtimes": db.query(Showtime).count(),
        "total_bookings": db.query(Booking).count(),
        "total_tickets": db.query(Ticket).count(),
        "booking_statuses": {
            status: total for status, total in booking_status_rows
        },
        "confirmed_booking_revenue": float(confirmed_revenue or 0)
    }


@router.get("/dashboard/me")
def get_user_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bookings = (
        db.query(Booking)
        .filter(Booking.user_id == current_user.id)
        .order_by(Booking.booking_time.desc())
        .limit(10)
        .all()
    )
    ticket_count = (
        db.query(func.count(Ticket.id))
        .join(Booking, Ticket.booking_id == Booking.id)
        .filter(Booking.user_id == current_user.id, Ticket.status == "active")
        .scalar()
    )

    return {
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": current_user.role
        },
        "total_bookings": (
            db.query(func.count(Booking.id))
            .filter(Booking.user_id == current_user.id)
            .scalar()
        ),
        "total_tickets": ticket_count or 0,
        "recent_bookings": [
            {
                "id": booking.id,
                "showtime_id": booking.showtime_id,
                "total_price": float(booking.total_price),
                "status": booking.status,
                "booking_time": booking.booking_time.isoformat()
            }
            for booking in bookings
        ]
    }


@router.get("/dashboard/admin")
def get_admin_dashboard(
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    return build_admin_summary(db)


@router.get("/reports/summary")
def get_admin_report(
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    return build_admin_summary(db)
