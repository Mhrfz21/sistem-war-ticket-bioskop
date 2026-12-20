
from datetime import datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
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
from app.models.ticket_queue import TicketQueue  # noqa: F401
from app.core.security import create_access_token, hash_password
from app.utils.time import utc_now_naive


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


def user_headers(user_id: int):
    token = create_access_token({"sub": str(user_id)})
    return {"Authorization": f"Bearer {token}"}


def join_queue(headers: dict, showtime_id: int):
    res = client.post("/queues/join", headers=headers, json={"showtime_id": showtime_id})
    assert res.status_code == 201
    return res.json()


def admin_headers():
    db = TestingSessionLocal()
    admin = User(
        name="Admin Pengujian",
        email="admin-booking@example.com",
        hashed_password=hash_password("Password123"),
        role="admin"
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    headers = user_headers(admin.id)
    db.close()
    return headers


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
    headers = user_headers(user_id)
    join_queue(headers, showtime_id)

    # CREATE BOOKING
    create_response = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1", "A2"]
    })

    assert create_response.status_code == 201

    booking_data = create_response.json()
    booking_id = booking_data["id"]

    assert float(booking_data["total_price"]) == 100000
    assert booking_data["status"] == "pending"

    # TIKET BELUM DITERBITKAN SEBELUM PEMBAYARAN
    ticket_response = client.get(
        f"/tickets/booking/{booking_id}",
        headers=headers
    )
    assert ticket_response.status_code == 200
    assert ticket_response.json() == []

    # SIMULASI PEMBAYARAN BERHASIL
    payment_response = client.post(
        f"/payments/{booking_id}/simulate",
        headers=headers,
        json={"payment_method": "qris", "simulate_result": "success"}
    )
    assert payment_response.status_code == 201
    assert payment_response.json()["status"] == "paid"

    duplicate_payment = client.post(
        f"/payments/{booking_id}/simulate",
        headers=headers,
        json={"payment_method": "qris", "simulate_result": "success"}
    )
    assert duplicate_payment.status_code == 400

    # E-TICKET DITERBITKAN SETELAH PEMBAYARAN
    ticket_response = client.get(
        f"/tickets/booking/{booking_id}",
        headers=headers
    )
    assert ticket_response.status_code == 200
    assert len(ticket_response.json()) == 2

    # READ ALL BOOKINGS
    read_response = client.get("/bookings/", headers=headers)

    assert read_response.status_code == 200
    assert len(read_response.json()) == 1

    # READ BOOKING DETAIL
    detail_response = client.get(
        f"/bookings/{booking_id}",
        headers=headers
    )

    assert detail_response.status_code == 200
    assert detail_response.json()["id"] == booking_id
    assert detail_response.json()["status"] == "confirmed"

    payment_history = client.get(
        f"/payments/booking/{booking_id}",
        headers=headers
    )
    assert payment_history.status_code == 200
    assert len(payment_history.json()) == 1

    # READ ALL TICKETS
    all_tickets_response = client.get("/tickets/", headers=headers)

    assert all_tickets_response.status_code == 200
    assert len(all_tickets_response.json()) == 2

    # DELETE BOOKING
    delete_response = client.delete(
        f"/bookings/{booking_id}",
        headers=headers
    )

    assert delete_response.status_code == 200

    # VERIFY BOOKING DELETED
    verify_response = client.get("/bookings/", headers=headers)

    assert verify_response.status_code == 200
    assert verify_response.json() == []

    # VERIFY TICKETS DELETED
    verify_tickets = client.get("/tickets/", headers=headers)

    assert verify_tickets.status_code == 200
    assert verify_tickets.json() == []


def test_booking_duplicate_seat():
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)

    response = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1", "A1"]
    })

    assert response.status_code == 422


def test_booking_user_not_found():
    _, showtime_id = create_test_data()
    headers = admin_headers()

    response = client.post("/bookings/", headers=headers, json={
        "user_id": 9999,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1"]
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "Pengguna tidak ditemukan"


def test_booking_showtime_not_found():
    user_id, _ = create_test_data()
    headers = user_headers(user_id)

    response = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": 9999,
        "seat_numbers": ["A1"]
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "Jadwal tayang tidak ditemukan"


def test_booking_seat_already_booked():
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)
    join_queue(headers, showtime_id)

    # PEMESANAN PERTAMA
    first_response = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1"]
    })

    assert first_response.status_code == 201

    # PEMESANAN KEDUA MENGGUNAKAN KURSI YANG SAMA
    join_queue(headers, showtime_id)
    second_response = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1"]
    })

    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Kursi A1 sudah dipesan"

def test_database_prevents_same_seat_for_same_showtime():
    user_id, showtime_id = create_test_data()
    db = TestingSessionLocal()

    try:
        first_booking = Booking(
            user_id=user_id,
            showtime_id=showtime_id,
            total_price=50000,
            status="confirmed"
        )
        second_booking = Booking(
            user_id=user_id,
            showtime_id=showtime_id,
            total_price=50000,
            status="confirmed"
        )
        db.add_all([first_booking, second_booking])
        db.flush()

        db.add(Ticket(
            booking_id=first_booking.id,
            showtime_id=showtime_id,
            seat_number="B1",
            ticket_code="TEST-SEAT-B1-1",
            status="active"
        ))
        db.commit()

        db.add(Ticket(
            booking_id=second_booking.id,
            showtime_id=showtime_id,
            seat_number="B1",
            ticket_code="TEST-SEAT-B1-2",
            status="active"
        ))

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()
    finally:
        db.close()

def test_user_cannot_access_another_users_booking_or_ticket():
    owner_id, showtime_id = create_test_data()
    owner_headers = user_headers(owner_id)
    join_queue(owner_headers, showtime_id)

    booking_response = client.post(
        "/bookings/",
        headers=owner_headers,
        json={
            "user_id": owner_id,
            "showtime_id": showtime_id,
            "seat_numbers": ["C1"]
        }
    )
    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]
    payment_response = client.post(
        f"/payments/{booking_id}/simulate",
        headers=owner_headers,
        json={"payment_method": "qris", "simulate_result": "success"}
    )
    assert payment_response.status_code == 201

    db = TestingSessionLocal()
    other_user = User(
        name="Pengguna Lain",
        email="pengguna-lain@example.com",
        hashed_password="password_hash",
        role="user"
    )
    db.add(other_user)
    db.commit()
    db.refresh(other_user)
    other_headers = user_headers(other_user.id)
    db.close()

    tickets = client.get(
        f"/tickets/booking/{booking_id}",
        headers=owner_headers
    ).json()
    ticket_id = tickets[0]["id"]

    booking_detail = client.get(
        f"/bookings/{booking_id}",
        headers=other_headers
    )
    ticket_detail = client.get(
        f"/tickets/{ticket_id}",
        headers=other_headers
    )
    ticket_list = client.get(
        f"/tickets/booking/{booking_id}",
        headers=other_headers
    )
    delete_response = client.delete(
        f"/bookings/{booking_id}",
        headers=other_headers
    )

    assert booking_detail.status_code == 403
    assert ticket_detail.status_code == 403
    assert ticket_list.status_code == 403
    assert delete_response.status_code == 403

def test_showtime_seat_availability_updates_after_booking():
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)

    before = client.get(f"/showtimes/{showtime_id}/seats")
    assert before.status_code == 200
    assert before.json()["available_seats"] == 100
    assert before.json()["seats"][0] == {
        "seat_number": "A1",
        "status": "available",
        "payment_status": "available"
    }

    join_queue(headers, showtime_id)
    booking = client.post(
        "/bookings/",
        headers=headers,
        json={
            "user_id": user_id,
            "showtime_id": showtime_id,
            "seat_numbers": ["A1"]
        }
    )
    assert booking.status_code == 201

    after = client.get(f"/showtimes/{showtime_id}/seats")
    assert after.status_code == 200
    assert after.json()["available_seats"] == 99
    assert after.json()["seats"][0] == {
        "seat_number": "A1",
        "status": "booked",
        "payment_status": "locked"
    }


def test_pending_ticket_reserves_seat():
    user_id, showtime_id = create_test_data()
    db = TestingSessionLocal()
    booking = Booking(
        user_id=user_id,
        showtime_id=showtime_id,
        total_price=50000,
        status="pending"
    )
    db.add(booking)
    db.flush()
    db.add(Ticket(
        booking_id=booking.id,
        showtime_id=showtime_id,
        seat_number="A1",
        ticket_code="PENDING-SEAT-A1",
        status="pending"
    ))
    db.commit()
    db.close()

    headers = user_headers(user_id)
    join_queue(headers, showtime_id)
    response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "user_id": user_id,
            "showtime_id": showtime_id,
            "seat_numbers": ["A1"]
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Kursi A1 sudah dipesan"


def test_failed_payment_cancels_booking_and_releases_seats():
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)
    join_queue(headers, showtime_id)

    booking_response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "user_id": user_id,
            "showtime_id": showtime_id,
            "seat_numbers": ["D1"]
        }
    )
    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]
    assert booking_response.json()["status"] == "pending"

    payment_response = client.post(
        f"/payments/{booking_id}/simulate",
        headers=headers,
        json={"payment_method": "e_wallet", "simulate_result": "failed"}
    )
    assert payment_response.status_code == 201
    assert payment_response.json()["status"] == "failed"

    booking_detail = client.get(
        f"/bookings/{booking_id}",
        headers=headers
    )
    assert booking_detail.json()["status"] == "cancelled"

    tickets = client.get(
        f"/tickets/booking/{booking_id}",
        headers=headers
    )
    assert tickets.status_code == 200
    assert tickets.json() == []

    seats = client.get(f"/showtimes/{showtime_id}/seats")
    seat_d1 = next(
        seat for seat in seats.json()["seats"]
        if seat["seat_number"] == "D1"
    )
    assert seat_d1["status"] == "available"

    join_queue(headers, showtime_id)
    retry_booking = client.post(
        "/bookings/",
        headers=headers,
        json={
            "user_id": user_id,
            "showtime_id": showtime_id,
            "seat_numbers": ["D1"]
        }
    )
    assert retry_booking.status_code == 201


def test_expired_booking_releases_reserved_seats():
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)
    join_queue(headers, showtime_id)
    created = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A1"]
    })
    assert created.status_code == 201
    booking_id = created.json()["id"]
    assert created.json()["expires_at"] is not None

    db = TestingSessionLocal()
    booking = db.query(Booking).filter_by(id=booking_id).one()
    booking.expires_at = utc_now_naive() - timedelta(minutes=1)
    db.commit()
    db.close()

    seats = client.get(f"/showtimes/{showtime_id}/seats")
    assert seats.status_code == 200
    seat_a1 = next(
        seat for seat in seats.json()["seats"]
        if seat["seat_number"] == "A1"
    )
    assert seat_a1["status"] == "available"

    db = TestingSessionLocal()
    expired = db.query(Booking).filter_by(id=booking_id).one()
    remaining_tickets = db.query(Ticket).filter_by(booking_id=booking_id).count()
    assert expired.status == "expired"
    assert remaining_tickets == 0
    db.close()


def test_expired_booking_cannot_be_paid():
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)
    join_queue(headers, showtime_id)
    created = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A2"]
    })
    assert created.status_code == 201
    booking_id = created.json()["id"]

    db = TestingSessionLocal()
    booking = db.query(Booking).filter_by(id=booking_id).one()
    booking.expires_at = utc_now_naive() - timedelta(minutes=1)
    db.commit()
    db.close()

    payment = client.post(
        f"/payments/{booking_id}/simulate",
        headers=headers,
        json={"payment_method": "qris", "simulate_result": "success"}
    )
    assert payment.status_code == 400
    assert "kedaluwarsa" in payment.json()["detail"]

    db = TestingSessionLocal()
    expired = db.query(Booking).filter_by(id=booking_id).one()
    assert expired.status == "expired"
    assert db.query(Ticket).filter_by(booking_id=booking_id).count() == 0
    db.close()


@pytest.mark.parametrize("payment_method", ["qris", "bank_transfer", "e_wallet", "virtual_account"])
def test_all_payment_processor_strategies_work(payment_method):
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)
    join_queue(headers, showtime_id)
    created = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A3"]
    })
    assert created.status_code == 201

    payment = client.post(
        f"/payments/{created.json()['id']}/simulate",
        headers=headers,
        json={"payment_method": payment_method, "simulate_result": "success"}
    )
    assert payment.status_code == 201
    assert payment.json()["payment_method"] == payment_method
    assert payment.json()["status"] == "paid"


def test_unsupported_payment_method_is_rejected_by_processor_registry():
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)
    join_queue(headers, showtime_id)
    booking = client.post("/bookings/", headers=headers, json={
        "user_id": user_id,
        "showtime_id": showtime_id,
        "seat_numbers": ["A4"]
    })
    assert booking.status_code == 201

    response = client.post(
        f"/payments/{booking.json()['id']}/simulate",
        headers=headers,
        json={"payment_method": "unsupported_method", "simulate_result": "success"}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Metode pembayaran tidak didukung"


def test_booking_rejects_seat_number_outside_showtime_layout():
    user_id, showtime_id = create_test_data()
    headers = user_headers(user_id)
    join_queue(headers, showtime_id)
    response = client.post(
        "/bookings/",
        headers=headers,
        json={
            "user_id": user_id,
            "showtime_id": showtime_id,
            "seat_numbers": ["Z99"]
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Kursi Z99 tidak tersedia pada jadwal ini"
