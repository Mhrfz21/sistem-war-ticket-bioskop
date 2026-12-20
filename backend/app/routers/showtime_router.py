from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.ticket import Ticket
from app.core.auth import require_admin
from app.core.exceptions import (
    MovieNotFoundError,
    ShowtimeNotFoundError,
    InvalidMovieDataError
)
from app.schemas.showtime import (
    ShowtimeCreate,
    ShowtimeUpdate,
    ShowtimeResponse
)
from app.repositories.showtime_repository import ShowtimeRepository
from app.repositories.movie_repository import MovieRepository
from app.services.showtime_service import ShowtimeService
from app.services.booking_expiry_service import expire_due_bookings
from app.utils.seat_layout import generate_seat_numbers


router = APIRouter(
    prefix="/showtimes",
    tags=["Showtimes"]
)


def get_showtime_service(db: Session = Depends(get_db)):
    showtime_repository = ShowtimeRepository(db)
    movie_repository = MovieRepository(db)

    return ShowtimeService(
        showtime_repository,
        movie_repository
    )


@router.post("/", response_model=ShowtimeResponse, status_code=201)
def create_showtime(
    showtime_data: ShowtimeCreate,
    service: ShowtimeService = Depends(get_showtime_service),
    current_admin = Depends(require_admin)
):
    try:
        return service.create_showtime(showtime_data)
    except MovieNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidMovieDataError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/", response_model=list[ShowtimeResponse])
def get_showtimes(
    service: ShowtimeService = Depends(get_showtime_service)
):
    return service.get_showtimes()


@router.get("/movie/{movie_id}", response_model=list[ShowtimeResponse])
def get_showtimes_by_movie(
    movie_id: int,
    service: ShowtimeService = Depends(get_showtime_service)
):
    try:
        return service.get_showtimes_by_movie(movie_id)
    except MovieNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get("/{showtime_id}/seats")
def get_showtime_seats(
    showtime_id: int,
    service: ShowtimeService = Depends(get_showtime_service),
    db: Session = Depends(get_db)
):
    try:
        showtime = service.get_showtime(showtime_id)
    except ShowtimeNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    expire_due_bookings(db)

    booked_rows = (
        db.query(Ticket.seat_number, Ticket.status)
        .filter(
            Ticket.showtime_id == showtime_id,
            Ticket.status.in_(["active", "pending"])
        )
        .all()
    )
    seat_status_map = {row[0]: row[1] for row in booked_rows}

    seats = [
        {
            "seat_number": seat_number,
            "status": "booked" if seat_number in seat_status_map else "available",
            "payment_status": (
                "lunas" if seat_status_map.get(seat_number) == "active"
                else "locked" if seat_status_map.get(seat_number) == "pending"
                else "available"
            )
        }
        for seat_number in generate_seat_numbers(showtime.total_seats)
    ]

    return {
        "showtime_id": showtime_id,
        "total_seats": showtime.total_seats,
        "available_seats": sum(1 for seat in seats if seat["status"] == "available"),
        "seats": seats
    }


@router.get("/{showtime_id}", response_model=ShowtimeResponse)
def get_showtime(
    showtime_id: int,
    service: ShowtimeService = Depends(get_showtime_service)
):
    try:
        return service.get_showtime(showtime_id)
    except ShowtimeNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.put("/{showtime_id}", response_model=ShowtimeResponse)
def update_showtime(
    showtime_id: int,
    showtime_data: ShowtimeUpdate,
    service: ShowtimeService = Depends(get_showtime_service),
    current_admin = Depends(require_admin)
):
    try:
        return service.update_showtime(showtime_id, showtime_data)
    except ShowtimeNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except MovieNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidMovieDataError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.delete("/{showtime_id}")
def delete_showtime(
    showtime_id: int,
    service: ShowtimeService = Depends(get_showtime_service),
    current_admin = Depends(require_admin)
):
    try:
        service.delete_showtime(showtime_id)
        return {"message": "Jadwal tayang berhasil dihapus"}
    except ShowtimeNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidMovieDataError as error:
        raise HTTPException(status_code=409, detail=str(error))