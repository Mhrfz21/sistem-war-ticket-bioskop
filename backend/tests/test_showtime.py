
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import Base, get_db

# Import model agar terdaftar pada metadata SQLAlchemy
from app.models.movie import Movie
from app.models.showtime import Showtime


TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


client = TestClient(app)


def setup_function():
    # Pastikan setiap pengujian menggunakan database SQLite
    app.dependency_overrides[get_db] = override_get_db

    # Bersihkan database sebelum setiap pengujian
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module():
    app.dependency_overrides.clear()


def test_showtime_crud():
    # CREATE MOVIE
    movie_response = client.post("/movies/", json={
        "title": "Film Pengujian Showtime",
        "genre": "Action",
        "duration": 120,
        "description": "Film untuk pengujian jadwal",
        "release_date": "2026-12-20",
        "status": "active"
    })

    assert movie_response.status_code == 201
    movie_id = movie_response.json()["id"]

    # CREATE SHOWTIME
    create_response = client.post("/showtimes/", json={
        "movie_id": movie_id,
        "start_time": "2027-01-01T14:00:00",
        "end_time": "2027-01-01T16:00:00",
        "price": 50000,
        "studio": "Studio Uji",
        "total_seats": 100
    })

    assert create_response.status_code == 201
    showtime_id = create_response.json()["id"]

    # READ ALL
    read_response = client.get("/showtimes/")
    assert read_response.status_code == 200
    assert len(read_response.json()) == 1

    # READ BY MOVIE
    movie_showtimes = client.get(
        f"/showtimes/movie/{movie_id}"
    )

    assert movie_showtimes.status_code == 200
    assert len(movie_showtimes.json()) == 1

    # READ DETAIL
    detail_response = client.get(
        f"/showtimes/{showtime_id}"
    )

    assert detail_response.status_code == 200
    assert detail_response.json()["studio"] == "Studio Uji"

    # UPDATE
    update_response = client.put(
        f"/showtimes/{showtime_id}",
        json={"price": 60000}
    )

    assert update_response.status_code == 200
    assert update_response.json()["price"] == 60000

    # DELETE
    delete_response = client.delete(
        f"/showtimes/{showtime_id}"
    )

    assert delete_response.status_code == 200

    # VERIFY DELETE
    verify_response = client.get("/showtimes/")

    assert verify_response.status_code == 200
    assert verify_response.json() == []


def test_showtime_invalid_time():
    movie_response = client.post("/movies/", json={
        "title": "Film Validasi",
        "genre": "Action",
        "duration": 120,
        "status": "active"
    })

    assert movie_response.status_code == 201
    movie_id = movie_response.json()["id"]

    response = client.post("/showtimes/", json={
        "movie_id": movie_id,
        "start_time": "2027-01-01T16:00:00",
        "end_time": "2027-01-01T14:00:00",
        "price": 50000,
        "studio": "Studio Uji",
        "total_seats": 100
    })

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Waktu mulai harus lebih awal dari waktu selesai"
    )


def test_showtime_movie_not_found():
    response = client.post("/showtimes/", json={
        "movie_id": 9999,
        "start_time": "2027-01-01T14:00:00",
        "end_time": "2027-01-01T16:00:00",
        "price": 50000,
        "studio": "Studio Uji",
        "total_seats": 100
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "Film tidak ditemukan"
