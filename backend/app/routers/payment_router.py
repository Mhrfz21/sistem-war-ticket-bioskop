from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.database import get_db
from app.core.exceptions import BookingNotFoundError, InvalidPaymentError
from app.models.booking import Booking
from app.models.user import User
from app.schemas.payment import PaymentSimulationCreate, PaymentResponse
from app.services.payment_service import PaymentService
from app.services.payment_processors import build_payment_processors


router = APIRouter(prefix="/payments", tags=["Payments"])


def ensure_booking_access(booking_id: int, current_user: User, db: Session):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking is None:
        raise HTTPException(status_code=404, detail="Pemesanan tidak ditemukan")
    if current_user.role != "admin" and booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Akses ditolak")
    return booking


@router.post(
    "/{booking_id}/simulate",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED
)
def simulate_payment(
    booking_id: int,
    payment_data: PaymentSimulationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ensure_booking_access(booking_id, current_user, db)
    service = PaymentService(db, build_payment_processors())
    try:
        return service.simulate_payment(
            booking_id,
            payment_data.payment_method,
            payment_data.simulate_result
        )
    except BookingNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidPaymentError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get(
    "/booking/{booking_id}",
    response_model=list[PaymentResponse]
)
def get_payment_history(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    ensure_booking_access(booking_id, current_user, db)
    return PaymentService(db, build_payment_processors()).get_payment_history(booking_id)
