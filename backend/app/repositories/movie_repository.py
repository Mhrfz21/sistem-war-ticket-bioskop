
from sqlalchemy.orm import Session

from app.models.movie import Movie
from app.models.showtime import Showtime
from app.schemas.movie import MovieCreate, MovieUpdate


class MovieRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, movie_data: MovieCreate):
        movie = Movie(**movie_data.model_dump())

        self.db.add(movie)
        self.db.commit()
        self.db.refresh(movie)

        return movie

    def get_all(self):
        return self.db.query(Movie).all()

    def get_by_id(self, movie_id: int):
        return self.db.query(Movie).filter(
            Movie.id == movie_id
        ).first()

    def update(self, movie: Movie, movie_data: MovieUpdate):
        update_data = movie_data.model_dump(exclude_unset=True, exclude_none=True)

        for key, value in update_data.items():
            setattr(movie, key, value)

        self.db.commit()
        self.db.refresh(movie)

        return movie

    def has_showtimes(self, movie_id: int) -> bool:
        return self.db.query(Showtime.id).filter(
            Showtime.movie_id == movie_id
        ).first() is not None

    def delete(self, movie: Movie):
        self.db.delete(movie)
        self.db.commit()
