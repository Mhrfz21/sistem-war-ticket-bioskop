
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.core.exceptions import (
    UserNotFoundError,
    ShowtimeNotFoundError,
    BookingNotFoundError,
    InvalidBookingError,
    InvalidQueueError,
)

from app.repositories.booking_repository import BookingRepository
from app.repositories.user_repository import UserRepository
from app.repositories.showtime_repository import ShowtimeRepository
from app.repositories.ticket_repository import TicketRepository

from app.services.booking_service import BookingService
from app.services.ticket_service import TicketService

from app.schemas.booking import BookingCreate, BookingResponse


router = APIRouter(prefix="/bookings", tags=["Bookings"])


def get_booking_service(db: Session = Depends(get_db)):
    booking_repository = BookingRepository(db)
    user_repository = UserRepository(db)
    showtime_repository = ShowtimeRepository(db)
    ticket_repository = TicketRepository(db)

    ticket_service = TicketService(ticket_repository)

    return BookingService(
        booking_repository,
        user_repository,
        showtime_repository,
        ticket_repository,
        ticket_service
    )


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking_data: BookingCreate,
    service: BookingService = Depends(get_booking_service),
    current_user = Depends(get_current_user)
):
    if current_user.role != "admin" and booking_data.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Tidak boleh membuat pemesanan untuk pengguna lain")

    try:
        return service.create_booking(
            booking_data.user_id,
            booking_data.showtime_id,
            booking_data.seat_numbers
        )
    except UserNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ShowtimeNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidBookingError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except InvalidQueueError as error:
        raise HTTPException(status_code=403, detail=str(error))


@router.get("/", response_model=list[BookingResponse])
def get_bookings(
    service: BookingService = Depends(get_booking_service),
    current_user = Depends(get_current_user)
):
    bookings = service.get_bookings()
    if current_user.role == "admin":
        return bookings
    return [booking for booking in bookings if booking.user_id == current_user.id]


@router.get("/my", response_model=list[BookingResponse])
def get_my_bookings(
    service: BookingService = Depends(get_booking_service),
    current_user = Depends(get_current_user)
):
    return service.get_bookings_by_user_id(current_user.id)


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    service: BookingService = Depends(get_booking_service),
    current_user = Depends(get_current_user)
):
    try:
        booking = service.get_booking(booking_id)
        if current_user.role != "admin" and booking.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Tidak boleh mengakses pemesanan pengguna lain")
        return booking
    except BookingNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    service: BookingService = Depends(get_booking_service),
    current_user = Depends(get_current_user)
):
    try:
        booking = service.get_booking(booking_id)
        if current_user.role != "admin" and booking.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Tidak boleh membatalkan pemesanan pengguna lain")
        return service.cancel_booking(booking_id)
    except BookingNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidBookingError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.delete("/{booking_id}")
def delete_booking(
    booking_id: int,
    service: BookingService = Depends(get_booking_service),
    current_user = Depends(get_current_user)
):
    try:
        booking = service.get_booking(booking_id)
        if current_user.role != "admin" and booking.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Tidak boleh menghapus pemesanan pengguna lain")
        service.delete_booking(booking_id)
        return {"message": "Pemesanan berhasil dihapus"}
    except BookingNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
