
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import require_admin
from app.core.exceptions import (
    MovieNotFoundError,
    InvalidMovieDataError
)
from app.schemas.movie import MovieCreate, MovieUpdate, MovieResponse
from app.repositories.movie_repository import MovieRepository
from app.services.movie_service import MovieService


router = APIRouter(
    prefix="/movies",
    tags=["Movies"]
)


def get_movie_service(db: Session = Depends(get_db)):
    repository = MovieRepository(db)
    return MovieService(repository)


@router.post(
    "/",
    response_model=MovieResponse,
    status_code=status.HTTP_201_CREATED
)
def create_movie(
    movie_data: MovieCreate,
    service: MovieService = Depends(get_movie_service),
    current_admin = Depends(require_admin)
):
    try:
        return service.create_movie(movie_data)
    except InvalidMovieDataError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/", response_model=list[MovieResponse])
def get_movies(
    service: MovieService = Depends(get_movie_service)
):
    return service.get_movies()


@router.get("/{movie_id}", response_model=MovieResponse)
def get_movie(
    movie_id: int,
    service: MovieService = Depends(get_movie_service)
):
    try:
        return service.get_movie(movie_id)
    except MovieNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.put("/{movie_id}", response_model=MovieResponse)
def update_movie(
    movie_id: int,
    movie_data: MovieUpdate,
    service: MovieService = Depends(get_movie_service),
    current_admin = Depends(require_admin)
):
    try:
        return service.update_movie(movie_id, movie_data)
    except MovieNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidMovieDataError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.delete("/{movie_id}")
def delete_movie(
    movie_id: int,
    service: MovieService = Depends(get_movie_service),
    current_admin = Depends(require_admin)
):
    try:
        service.delete_movie(movie_id)
        return {"message": "Film berhasil dihapus"}
    except MovieNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except InvalidMovieDataError as error:
        raise HTTPException(status_code=409, detail=str(error))
