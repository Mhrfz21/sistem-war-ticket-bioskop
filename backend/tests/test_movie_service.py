
import pytest

from app.services.movie_service import MovieService
from app.core.exceptions import (
    InvalidMovieDataError,
    MovieNotFoundError
)


class FakeMovieRepository:

    def get_by_id(self, movie_id):
        return None


def test_invalid_movie_duration():
    repository = FakeMovieRepository()
    service = MovieService(repository)

    with pytest.raises(InvalidMovieDataError):
        service.validate_movie_duration(0)


def test_negative_movie_duration():
    repository = FakeMovieRepository()
    service = MovieService(repository)

    with pytest.raises(InvalidMovieDataError):
        service.validate_movie_duration(-10)


def test_movie_not_found():
    repository = FakeMovieRepository()
    service = MovieService(repository)

    with pytest.raises(MovieNotFoundError):
        service.get_movie(999)
