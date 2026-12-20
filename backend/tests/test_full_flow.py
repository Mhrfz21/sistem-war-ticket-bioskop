from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.models.movie import Movie


engine = create_engine(
    "sqlite://",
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
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db


def teardown_function():
    app.dependency_overrides.clear()


def test_complete_registration_booking_payment_ticket_flow():
    registration = client.post(
        "/users/register",
        json={
            "name": "Pengguna Alur Integrasi",
            "email": "full-flow@example.com",
            "password": "Password123"
        }
    )
    assert registration.status_code == 201

    login = client.post(
        "/users/login",
        json={
            "email": "full-flow@example.com",
            "password": "Password123"
        }
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    db = TestingSessionLocal()
    movie = Movie(
        title="Film Integrasi",
        genre="Drama",
        duration=110,
        description="Film untuk uji integrasi"
    )
    db.add(movie)
    db.commit()
    db.refresh(movie)
    movie_id = movie.id
    db.close()

    showtime = client.post(
        "/showtimes/",
        headers=headers,
        json={
            "movie_id": movie_id,
            "start_time": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            "end_time": (datetime.now(timezone.utc) + timedelta(days=1, hours=2)).isoformat(),
            "price": 50000,
            "studio": "Studio Integrasi",
            "total_seats": 20
        }
    )
    assert showtime.status_code == 403

    db = TestingSessionLocal()
    db.add(Movie(
        title="Film Admin",
        genre="Action",
        duration=100
    ))
    db.commit()
    db.refresh(db.query(Movie).filter_by(title="Film Admin").one())
    admin_movie_id = db.query(Movie).filter_by(title="Film Admin").one().id
    db.close()

    from app.models.user import User
    from app.core.security import hash_password, create_access_token
    db = TestingSessionLocal()
    admin = User(
        name="Admin Integrasi",
        email="admin-full-flow@example.com",
        hashed_password=hash_password("AdminPass123"),
        role="admin"
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_headers = {
        "Authorization": f"Bearer {create_access_token({'sub': str(admin.id)})}"
    }
    db.close()

    showtime = client.post(
        "/showtimes/",
        headers=admin_headers,
        json={
            "movie_id": admin_movie_id,
            "start_time": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            "end_time": (datetime.now(timezone.utc) + timedelta(days=1, hours=2)).isoformat(),
            "price": 50000,
            "studio": "Studio Integrasi",
            "total_seats": 20
        }
    )
    assert showtime.status_code == 201
    showtime_id = showtime.json()["id"]

    seats = client.get(f"/showtimes/{showtime_id}/seats")
    assert seats.status_code == 200
    assert any(seat["seat_number"] == "A1" and seat["status"] == "available"
               for seat in seats.json()["seats"])

    queue_join = client.post(
        "/queues/join",
        headers=headers,
        json={"showtime_id": showtime_id}
    )
    assert queue_join.status_code == 201
    assert queue_join.json()["status"] == "active"

    booking = client.post(
        "/bookings/",
        headers=headers,
        json={
            "user_id": registration.json()["id"],
            "showtime_id": showtime_id,
            "seat_numbers": ["A1", "A2"]
        }
    )
    assert booking.status_code == 201
    booking_id = booking.json()["id"]
    assert booking.json()["status"] == "pending"

    before_payment = client.get(
        f"/tickets/booking/{booking_id}",
        headers=headers
    )
    assert before_payment.status_code == 200
    assert before_payment.json() == []

    payment = client.post(
        f"/payments/{booking_id}/simulate",
        headers=headers,
        json={
            "payment_method": "qris",
            "simulate_result": "success"
        }
    )
    assert payment.status_code == 201
    assert payment.json()["status"] == "paid"

    confirmed = client.get(f"/bookings/{booking_id}", headers=headers)
    assert confirmed.status_code == 200
    assert confirmed.json()["status"] == "confirmed"

    tickets = client.get(
        f"/tickets/booking/{booking_id}",
        headers=headers
    )
    assert tickets.status_code == 200
    assert len(tickets.json()) == 2
    assert all(ticket["status"] == "active" for ticket in tickets.json())

    history = client.get(
        f"/payments/booking/{booking_id}",
        headers=headers
    )
    assert history.status_code == 200
    assert len(history.json()) == 1
