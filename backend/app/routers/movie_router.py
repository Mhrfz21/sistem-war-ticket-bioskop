
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.movie import MovieCreate, MovieUpdate, MovieResponse
from app.services.movie_service import MovieService


router = APIRouter(
    prefix="/movies",
    tags=["Movies"]
)


@router.post(
    "/",
    response_model=MovieResponse,
    status_code=status.HTTP_201_CREATED
)
def create_movie(
    movie_data: MovieCreate,
    db: Session = Depends(get_db)
):
    service = MovieService(db)
    return service.create_movie(movie_data)


@router.get("/", response_model=list[MovieResponse])
def get_movies(db: Session = Depends(get_db)):
    service = MovieService(db)
    return service.get_all_movies()


@router.get("/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    service = MovieService(db)

    try:
        return service.get_movie_by_id(movie_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.put("/{movie_id}", response_model=MovieResponse)
def update_movie(
    movie_id: int,
    movie_data: MovieUpdate,
    db: Session = Depends(get_db)
):
    service = MovieService(db)

    try:
        return service.update_movie(movie_id, movie_data)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.delete("/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    service = MovieService(db)

    try:
        return service.delete_movie(movie_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
