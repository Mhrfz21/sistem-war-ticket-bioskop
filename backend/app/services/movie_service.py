
from sqlalchemy.orm import Session

from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import MovieCreate, MovieUpdate


class MovieService:

    def __init__(self, db: Session):
        self.repository = MovieRepository(db)

    def create_movie(self, movie_data: MovieCreate):
        return self.repository.create(movie_data)

    def get_all_movies(self):
        return self.repository.get_all()

    def get_movie_by_id(self, movie_id: int):
        movie = self.repository.get_by_id(movie_id)

        if not movie:
            raise ValueError("Film tidak ditemukan")

        return movie

    def update_movie(self, movie_id: int, movie_data: MovieUpdate):
        movie = self.get_movie_by_id(movie_id)

        return self.repository.update(movie, movie_data)

    def delete_movie(self, movie_id: int):
        movie = self.get_movie_by_id(movie_id)

        self.repository.delete(movie)

        return {"message": "Film berhasil dihapus"}
