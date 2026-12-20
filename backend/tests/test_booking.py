
from datetime import datetime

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
from app.models.booking import Booking
from app.models.ticket import Ticket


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
    app.dependency_overrides[get_db] = override_get_db

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module():
    app.dependency_overrides.clear()


def create_test_data():
    db = TestingSessionLocal()

    user = User(
        name="Pengguna Pengujian",
        email="pengujian@example.com",
        hashed_password="password_hash",
        role="user"
    )

    movie = Movie(
        title="Film Pengujian Booking",
        genre="Action",
        duration=120,
        description="Film untuk pengujian booking",
        status="active"
    )

    db.add(user)
    db.add(movie)
    db.commit()

    db.refresh(user)
    db.refresh(movie)

    showtime = Showtime(
        movie_id=movie.id,
        start_time=datetime(2027, 1, 1, 14, 0),
        end_time=datetime(2027, 1, 1, 16, 0),
        price=50000,
        studio="Studio Uji",
        total_seats=100
    )

    db.add(showtime)
    db.commit()
    db.refresh(showtime)

    user_id = user.id
    showtime_id = showtime.id

    db.close()

    return user_id, showtime_id


def test_booking_crud():
    user_id, showtime_id = create_test_data()

    # CREATE BOOKING
    create_response = client.post("/bookings/", json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1", "A2"]
    })

    assert create_response.status_code == 201

    booking_data = create_response.json()
    booking_id = booking_data["id"]

    assert float(booking_data["total_price"]) == 100000
    assert booking_data["status"] == "confirmed"

    # VERIFY AUTOMATIC TICKET CREATION
    ticket_response = client.get(
        f"/tickets/booking/{booking_id}"
    )

    assert ticket_response.status_code == 200
    assert len(ticket_response.json()) == 2

    # READ ALL BOOKINGS
    read_response = client.get("/bookings/")

    assert read_response.status_code == 200
    assert len(read_response.json()) == 1

    # READ BOOKING DETAIL
    detail_response = client.get(
        f"/bookings/{booking_id}"
    )

    assert detail_response.status_code == 200
    assert detail_response.json()["id"] == booking_id

    # READ ALL TICKETS
    all_tickets_response = client.get("/tickets/")

    assert all_tickets_response.status_code == 200
    assert len(all_tickets_response.json()) == 2

    # DELETE BOOKING
    delete_response = client.delete(
        f"/bookings/{booking_id}"
    )

    assert delete_response.status_code == 200

    # VERIFY BOOKING DELETED
    verify_response = client.get("/bookings/")

    assert verify_response.status_code == 200
    assert verify_response.json() == []

    # VERIFY TICKETS DELETED
    verify_tickets = client.get("/tickets/")

    assert verify_tickets.status_code == 200
    assert verify_tickets.json() == []


def test_booking_duplicate_seat():
    user_id, showtime_id = create_test_data()

    response = client.post("/bookings/", json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1", "A1"]
    })

    assert response.status_code == 422


def test_booking_user_not_found():
    _, showtime_id = create_test_data()

    response = client.post("/bookings/", json={
        "user_id": 9999,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1"]
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "Pengguna tidak ditemukan"


def test_booking_showtime_not_found():
    user_id, _ = create_test_data()

    response = client.post("/bookings/", json={
        "user_id": user_id,
        "showtime_id": 9999,
        "seat_numbers": ["A1"]
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "Jadwal tayang tidak ditemukan"


def test_booking_seat_already_booked():
    user_id, showtime_id = create_test_data()

    # PEMESANAN PERTAMA
    first_response = client.post("/bookings/", json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1"]
    })

    assert first_response.status_code == 201

    # PEMESANAN KEDUA MENGGUNAKAN KURSI YANG SAMA
    second_response = client.post("/bookings/", json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1"]
    })

    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Kursi A1 sudah dipesan"
