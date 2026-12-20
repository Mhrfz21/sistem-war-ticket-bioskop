from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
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
    service: ShowtimeService = Depends(get_showtime_service)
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
    service: ShowtimeService = Depends(get_showtime_service)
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
    service: ShowtimeService = Depends(get_showtime_service)
):
    try:
        service.delete_showtime(showtime_id)
        return {"message": "Jadwal tayang berhasil dihapus"}
    except ShowtimeNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))