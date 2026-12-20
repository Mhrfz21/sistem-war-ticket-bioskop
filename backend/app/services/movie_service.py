
from app.repositories.movie_repository import MovieRepository
from app.core.exceptions import (
    MovieNotFoundError,
    InvalidMovieDataError
)


class MovieService:

    def __init__(self, repository: MovieRepository):
        self.repository = repository

    def validate_movie_duration(self, duration):
        if duration <= 0:
            raise InvalidMovieDataError(
                "Durasi film harus lebih dari 0 menit"
            )

    def create_movie(self, movie_data):
        self.validate_movie_duration(movie_data.duration)
        return self.repository.create(movie_data)

    def get_movies(self):
        return self.repository.get_all()

    def get_movie(self, movie_id):
        movie = self.repository.get_by_id(movie_id)

        if not movie:
            raise MovieNotFoundError("Film tidak ditemukan")

        return movie

    def update_movie(self, movie_id, movie_data):
        movie = self.get_movie(movie_id)

        if movie_data.duration is not None:
            self.validate_movie_duration(movie_data.duration)

        return self.repository.update(movie, movie_data)

    def delete_movie(self, movie_id):
        movie = self.get_movie(movie_id)
        if self.repository.has_showtimes(movie_id):
            raise InvalidMovieDataError(
                "Film tidak dapat dihapus karena masih memiliki jadwal tayang"
            )
        self.repository.delete(movie)
        return True
