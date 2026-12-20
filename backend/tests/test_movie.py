
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import Base, get_db

from app.models.movie import Movie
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
        email="admin-movie@example.com",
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
    # Bersihkan seluruh tabel sebelum setiap pengujian
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    # Pastikan endpoint menggunakan database pengujian
    app.dependency_overrides[get_db] = override_get_db


def teardown_module():
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_movie_crud():
    headers = admin_headers()

    # CREATE
    create_response = client.post("/movies/", headers=headers, json={
        "title": "Film Pengujian",
        "genre": "Action",
        "duration": 120,
        "description": "Film untuk pengujian CRUD",
        "release_date": "2026-12-20",
        "status": "active"
    })

    assert create_response.status_code == 201
    movie_id = create_response.json()["id"]

    # READ
    read_response = client.get("/movies/")
    assert read_response.status_code == 200
    assert len(read_response.json()) == 1

    # READ DETAIL
    detail_response = client.get(f"/movies/{movie_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["title"] == "Film Pengujian"

    # UPDATE
    update_response = client.put(
        f"/movies/{movie_id}",
        headers=headers,
        json={"title": "Film Pengujian Updated"}
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Film Pengujian Updated"

    # DELETE
    delete_response = client.delete(
        f"/movies/{movie_id}", headers=headers
    )
    assert delete_response.status_code == 200

    # VERIFY DELETE
    verify_response = client.get("/movies/")
    assert verify_response.status_code == 200
    assert verify_response.json() == []



def test_movie_write_requires_admin():
    movie_data = {
        "title": "Film Terproteksi",
        "genre": "Drama",
        "duration": 100,
        "status": "active"
    }

    unauthorized = client.post("/movies/", json=movie_data)
    assert unauthorized.status_code == 401

    client.post(
        "/users/register",
        json={
            "name": "Pengguna Biasa",
            "email": "user-authz@example.com",
            "password": "Password123"
        }
    )
    login = client.post(
        "/users/login",
        json={
            "email": "user-authz@example.com",
            "password": "Password123"
        }
    )
    user_headers = {
        "Authorization": f"Bearer {login.json()['access_token']}"
    }

    forbidden = client.post(
        "/movies/",
        headers=user_headers,
        json=movie_data
    )
    assert forbidden.status_code == 403
    assert forbidden.json()["detail"] == "Akses khusus admin"

def test_movie_mutation_requires_authentication():
    response = client.post("/movies/", json={
        "title": "Film Tanpa Otorisasi",
        "genre": "Drama",
        "duration": 100,
        "status": "active"
    })

    assert response.status_code == 401


def test_movie_mutation_rejects_regular_user():
    db = TestingSessionLocal()
    user = User(
        name="Pengguna Biasa",
        email="user-movie@example.com",
        hashed_password=hash_password("Password123"),
        role="user"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": str(user.id)})
    db.close()

    response = client.post(
        "/movies/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Film Bukan Admin",
            "genre": "Drama",
            "duration": 100,
            "status": "active"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Akses khusus admin"


def test_movie_cannot_be_deleted_while_showtimes_exist():
    headers = admin_headers()
    movie_response = client.post("/movies/", headers=headers, json={
        "title": "Film Memiliki Jadwal",
        "genre": "Drama",
        "duration": 100,
        "status": "active"
    })
    assert movie_response.status_code == 201
    movie_id = movie_response.json()["id"]

    showtime_response = client.post("/showtimes/", headers=headers, json={
        "movie_id": movie_id,
        "start_time": "2027-01-01T14:00:00",
        "end_time": "2027-01-01T16:00:00",
        "price": 50000,
        "studio": "Studio Film",
        "total_seats": 50
    })
    assert showtime_response.status_code == 201

    response = client.delete(f"/movies/{movie_id}", headers=headers)
    assert response.status_code == 409
    assert "masih memiliki jadwal tayang" in response.json()["detail"]
