
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import Base, get_db
from app.models.user import User
from app.core.security import verify_password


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


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db


def teardown_function():
    app.dependency_overrides.clear()


client = TestClient(app)


def test_register_user_success():
    response = client.post(
        "/users/register",
        json={
            "name": "Pengguna Tes",
            "email": "tes@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Pengguna Tes"
    assert response.json()["email"] == "tes@example.com"
    assert "password" not in response.json()
    assert "hashed_password" not in response.json()

    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(
            User.email == "tes@example.com"
        ).first()

        assert user is not None
        assert user.hashed_password != "Password123"
        assert verify_password(
            "Password123",
            user.hashed_password
        )
    finally:
        db.close()


def test_register_duplicate_email():
    client.post(
        "/users/register",
        json={
            "name": "Pengguna Tes",
            "email": "tes@example.com",
            "password": "Password123"
        }
    )

    response = client.post(
        "/users/register",
        json={
            "name": "Pengguna Kedua",
            "email": "tes@example.com",
            "password": "Password456"
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email sudah terdaftar"


def test_login_success():
    client.post(
        "/users/register",
        json={
            "name": "Pengguna Tes",
            "email": "tes@example.com",
            "password": "Password123"
        }
    )

    response = client.post(
        "/users/login",
        json={
            "email": "tes@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password():
    client.post(
        "/users/register",
        json={
            "name": "Pengguna Tes",
            "email": "tes@example.com",
            "password": "Password123"
        }
    )

    response = client.post(
        "/users/login",
        json={
            "email": "tes@example.com",
            "password": "PasswordSalah123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Email atau password salah"


def test_login_unregistered_email():
    response = client.post(
        "/users/login",
        json={
            "email": "tidakada@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Email atau password salah"


def test_register_invalid_email():
    response = client.post(
        "/users/register",
        json={
            "name": "Pengguna Tes",
            "email": "email-salah",
            "password": "Password123"
        }
    )

    assert response.status_code == 422


def test_current_user_profile():
    register = client.post(
        "/users/register",
        json={
            "name": "Profil Pengguna",
            "email": "profile@example.com",
            "password": "Password123"
        }
    )
    assert register.status_code == 201

    unauthorized = client.get("/users/me")
    assert unauthorized.status_code == 401

    login = client.post(
        "/users/login",
        json={
            "email": "profile@example.com",
            "password": "Password123"
        }
    )
    token = login.json()["access_token"]

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == "profile@example.com"
    assert response.json()["role"] == "user"
    assert "hashed_password" not in response.json()

def test_get_current_user_profile():
    client.post(
        "/users/register",
        json={
            "name": "Profil Pengguna",
            "email": "profile@example.com",
            "password": "Password123"
        }
    )
    login_response = client.post(
        "/users/login",
        json={
            "email": "profile@example.com",
            "password": "Password123"
        }
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "profile@example.com"


def test_get_current_user_profile_requires_token():
    response = client.get("/users/me")

    assert response.status_code == 401
