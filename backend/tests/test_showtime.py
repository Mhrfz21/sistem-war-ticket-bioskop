
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import Base, get_db

# Import model agar terdaftar pada metadata SQLAlchemy
from app.models.movie import Movie
from app.models.showtime import Showtime
from app.models.user import User
from app.core.security import hash_password, create_access_token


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


def admin_headers():
    db = TestingSessionLocal()
    admin = User(
        name="Admin Pengujian",
        email="admin-showtime@example.com",
        hashed_password=hash_password("Password123"),
        role="admin"
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    token = create_access_token({"sub": str(admin.id)})
    db.close()
    return {"Authorization": f"Bearer {token}"}


def setup_function():
    # Pastikan setiap pengujian menggunakan database SQLite
    app.dependency_overrides[get_db] = override_get_db

    # Bersihkan database sebelum setiap pengujian
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module():
    app.dependency_overrides.clear()


def test_showtime_crud():
    headers = admin_headers()

    # CREATE MOVIE
    movie_response = client.post("/movies/", headers=headers, json={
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
    create_response = client.post("/showtimes/", headers=headers, json={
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
        headers=headers,
        json={"price": 60000}
    )

    assert update_response.status_code == 200
    assert update_response.json()["price"] == 60000

    # DELETE
    delete_response = client.delete(
        f"/showtimes/{showtime_id}", headers=headers
    )

    assert delete_response.status_code == 200

    # VERIFY DELETE
    verify_response = client.get("/showtimes/")

    assert verify_response.status_code == 200
    assert verify_response.json() == []


def test_showtime_invalid_time():
    headers = admin_headers()
    movie_response = client.post("/movies/", headers=headers, json={
        "title": "Film Validasi",
        "genre": "Action",
        "duration": 120,
        "status": "active"
    })

    assert movie_response.status_code == 201
    movie_id = movie_response.json()["id"]

    response = client.post("/showtimes/", headers=headers, json={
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
    headers = admin_headers()
    response = client.post("/showtimes/", headers=headers, json={
        "movie_id": 9999,
        "start_time": "2027-01-01T14:00:00",
        "end_time": "2027-01-01T16:00:00",
        "price": 50000,
        "studio": "Studio Uji",
        "total_seats": 100
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "Film tidak ditemukan"


def test_showtime_rejects_overlapping_schedule_in_same_studio():
    headers = admin_headers()
    movie_response = client.post("/movies/", headers=headers, json={
        "title": "Film Bentrok",
        "genre": "Drama",
        "duration": 100,
        "status": "active"
    })
    movie_id = movie_response.json()["id"]

    first = client.post("/showtimes/", headers=headers, json={
        "movie_id": movie_id,
        "start_time": "2027-01-01T14:00:00",
        "end_time": "2027-01-01T16:00:00",
        "price": 50000,
        "studio": "Studio Bentrok",
        "total_seats": 50
    })
    assert first.status_code == 201

    overlapping = client.post("/showtimes/", headers=headers, json={
        "movie_id": movie_id,
        "start_time": "2027-01-01T15:30:00",
        "end_time": "2027-01-01T17:00:00",
        "price": 50000,
        "studio": "Studio Bentrok",
        "total_seats": 50
    })
    assert overlapping.status_code == 400
    assert "sudah memiliki jadwal" in overlapping.json()["detail"]


def test_showtime_update_rejects_overlap_with_another_schedule():
    headers = admin_headers()
    movie_response = client.post("/movies/", headers=headers, json={
        "title": "Film Update Bentrok",
        "genre": "Drama",
        "duration": 100,
        "status": "active"
    })
    movie_id = movie_response.json()["id"]

    first = client.post("/showtimes/", headers=headers, json={
        "movie_id": movie_id,
        "start_time": "2027-01-01T14:00:00",
        "end_time": "2027-01-01T16:00:00",
        "price": 50000,
        "studio": "Studio Update",
        "total_seats": 50
    })
    second = client.post("/showtimes/", headers=headers, json={
        "movie_id": movie_id,
        "start_time": "2027-01-01T17:00:00",
        "end_time": "2027-01-01T19:00:00",
        "price": 50000,
        "studio": "Studio Update",
        "total_seats": 50
    })
    assert first.status_code == 201
    assert second.status_code == 201

    conflict = client.put(
        f"/showtimes/{second.json()['id']}",
        headers=headers,
        json={"start_time": "2027-01-01T15:00:00"}
    )
    assert conflict.status_code == 400
    assert "sudah memiliki jadwal" in conflict.json()["detail"]


def test_showtime_cannot_be_deleted_when_booking_exists():
    headers = admin_headers()
    movie_response = client.post("/movies/", headers=headers, json={
        "title": "Film Dengan Booking",
        "genre": "Drama",
        "duration": 100,
        "status": "active"
    })
    showtime_response = client.post("/showtimes/", headers=headers, json={
        "movie_id": movie_response.json()["id"],
        "start_time": "2027-01-01T14:00:00",
        "end_time": "2027-01-01T16:00:00",
        "price": 50000,
        "studio": "Studio Booking",
        "total_seats": 50
    })
    assert showtime_response.status_code == 201

    db = TestingSessionLocal()
    admin = db.query(User).filter_by(email="admin-showtime@example.com").one()
    from app.models.booking import Booking
    db.add(Booking(
        user_id=admin.id,
        showtime_id=showtime_response.json()["id"],
        total_price=50000,
        status="pending"
    ))
    db.commit()
    db.close()

    response = client.delete(
        f"/showtimes/{showtime_response.json()['id']}",
        headers=headers
    )
    assert response.status_code == 409
    assert "riwayat pemesanan" in response.json()["detail"]


def test_showtime_capacity_cannot_change_after_booking_but_price_can():
    headers = admin_headers()
    movie_response = client.post("/movies/", headers=headers, json={
        "title": "Film Proteksi Jadwal",
        "genre": "Drama",
        "duration": 100,
        "status": "active"
    })
    showtime_response = client.post("/showtimes/", headers=headers, json={
        "movie_id": movie_response.json()["id"],
        "start_time": "2027-01-02T14:00:00",
        "end_time": "2027-01-02T16:00:00",
        "price": 50000,
        "studio": "Studio Proteksi",
        "total_seats": 50
    })
    assert showtime_response.status_code == 201

    db = TestingSessionLocal()
    admin = db.query(User).filter_by(email="admin-showtime@example.com").one()
    from app.models.booking import Booking
    db.add(Booking(
        user_id=admin.id,
        showtime_id=showtime_response.json()["id"],
        total_price=50000,
        status="pending"
    ))
    db.commit()
    db.close()

    blocked = client.put(
        f"/showtimes/{showtime_response.json()['id']}",
        headers=headers,
        json={"total_seats": 60}
    )
    assert blocked.status_code == 400
    assert "tidak dapat diubah" in blocked.json()["detail"]

    price_update = client.put(
        f"/showtimes/{showtime_response.json()['id']}",
        headers=headers,
        json={"price": 60000}
    )
    assert price_update.status_code == 200
    assert price_update.json()["price"] == 60000
