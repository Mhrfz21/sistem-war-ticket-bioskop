from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.movie import Movie
from app.models.showtime import Showtime
from app.models.ticket_queue import TicketQueue  # noqa: F401
from app.models.user import User


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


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


def _create_users_and_showtime():
    db = TestingSessionLocal()
    users = []
    for idx in range(1, 4):
        user = User(
            name=f"User {idx}",
            email=f"queue-user-{idx}@example.com",
            hashed_password=hash_password("Password123"),
            role="user",
        )
        db.add(user)
        users.append(user)

    movie = Movie(
        title="Film Antrian",
        genre="Action",
        duration=120,
        status="active",
    )
    db.add(movie)
    db.commit()
    for u in users:
        db.refresh(u)
    db.refresh(movie)

    showtime = Showtime(
        movie_id=movie.id,
        start_time=datetime(2027, 1, 1, 19, 0),
        end_time=datetime(2027, 1, 1, 21, 0),
        price=55000,
        studio="Studio 1",
        total_seats=20,
    )
    db.add(showtime)
    db.commit()
    db.refresh(showtime)

    user_ids = [u.id for u in users]
    showtime_id = showtime.id
    db.close()
    return user_ids, showtime_id


def _headers(user_id: int) -> dict[str, str]:
    token = create_access_token({"sub": str(user_id)})
    return {"Authorization": f"Bearer {token}"}


def test_booking_without_queue_is_rejected():
    user_ids, showtime_id = _create_users_and_showtime()
    res = client.post(
        "/bookings/",
        headers=_headers(user_ids[0]),
        json={
            "user_id": user_ids[0],
            "showtime_id": showtime_id,
            "seat_numbers": ["A1"],
        },
    )
    assert res.status_code == 403
    assert "nomor antrian" in res.json()["detail"].lower()


def test_queue_ordering_waiting_and_promotion():
    user_ids, showtime_id = _create_users_and_showtime()

    # User 1 & User 2 join -> active (QUEUE_ACTIVE_SLOTS=2)
    q1 = client.post("/queues/join", headers=_headers(user_ids[0]), json={"showtime_id": showtime_id})
    q2 = client.post("/queues/join", headers=_headers(user_ids[1]), json={"showtime_id": showtime_id})
    q3 = client.post("/queues/join", headers=_headers(user_ids[2]), json={"showtime_id": showtime_id})

    assert q1.status_code == 201 and q1.json()["status"] == "active"
    assert q1.json()["queue_number"] == 1
    assert q2.status_code == 201 and q2.json()["status"] == "active"
    assert q2.json()["queue_number"] == 2
    assert q3.status_code == 201 and q3.json()["status"] == "waiting"
    assert q3.json()["queue_number"] == 3
    assert q3.json()["ahead_count"] == 2

    # User 3 (waiting) cannot book yet
    blocked = client.post(
        "/bookings/",
        headers=_headers(user_ids[2]),
        json={"user_id": user_ids[2], "showtime_id": showtime_id, "seat_numbers": ["A1"]},
    )
    assert blocked.status_code == 403

    # User 1 completes booking -> User 3 automatically promoted to active
    booked = client.post(
        "/bookings/",
        headers=_headers(user_ids[0]),
        json={"user_id": user_ids[0], "showtime_id": showtime_id, "seat_numbers": ["A1"]},
    )
    assert booked.status_code == 201

    status_u3 = client.get(f"/queues/showtime/{showtime_id}/status", headers=_headers(user_ids[2]))
    assert status_u3.status_code == 200
    assert status_u3.json()["my_queue"]["status"] == "active"

    # Now User 3 can book another seat
    booked_u3 = client.post(
        "/bookings/",
        headers=_headers(user_ids[2]),
        json={"user_id": user_ids[2], "showtime_id": showtime_id, "seat_numbers": ["A2"]},
    )
    assert booked_u3.status_code == 201


def test_cancel_booking_releases_seat_and_virtual_account_payment():
    user_ids, showtime_id = _create_users_and_showtime()
    h1 = _headers(user_ids[0])
    h2 = _headers(user_ids[1])

    client.post("/queues/join", headers=h1, json={"showtime_id": showtime_id})
    b1 = client.post(
        "/bookings/",
        headers=h1,
        json={"user_id": user_ids[0], "showtime_id": showtime_id, "seat_numbers": ["A1"]},
    )
    assert b1.status_code == 201
    booking_id = b1.json()["id"]

    # Seat A1 is locked
    seats_locked = client.get(f"/showtimes/{showtime_id}/seats").json()["seats"]
    a1_locked = next(s for s in seats_locked if s["seat_number"] == "A1")
    assert a1_locked["status"] == "booked"
    assert a1_locked["payment_status"] == "locked"

    # Cancel booking -> releases seat A1
    cancelled = client.post(f"/bookings/{booking_id}/cancel", headers=h1)
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"

    seats_released = client.get(f"/showtimes/{showtime_id}/seats").json()["seats"]
    a1_released = next(s for s in seats_released if s["seat_number"] == "A1")
    assert a1_released["status"] == "available"
    assert a1_released["payment_status"] == "available"

    # User 2 books A1 and pays with virtual_account -> lunas
    client.post("/queues/join", headers=h2, json={"showtime_id": showtime_id})
    b2 = client.post(
        "/bookings/",
        headers=h2,
        json={"user_id": user_ids[1], "showtime_id": showtime_id, "seat_numbers": ["A1"]},
    )
    assert b2.status_code == 201
    b2_id = b2.json()["id"]

    pay = client.post(
        f"/payments/{b2_id}/simulate",
        headers=h2,
        json={"payment_method": "virtual_account", "simulate_result": "success"},
    )
    assert pay.status_code == 201
    assert pay.json()["payment_method"] == "virtual_account"
    assert pay.json()["status"] == "paid"

    seats_paid = client.get(f"/showtimes/{showtime_id}/seats").json()["seats"]
    a1_paid = next(s for s in seats_paid if s["seat_number"] == "A1")
    assert a1_paid["status"] == "booked"
    assert a1_paid["payment_status"] == "lunas"
