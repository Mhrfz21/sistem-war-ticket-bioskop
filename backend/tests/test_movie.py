
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import Base, get_db

from app.models.movie import Movie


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
    # Bersihkan seluruh tabel sebelum setiap pengujian
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    # Pastikan endpoint menggunakan database pengujian
    app.dependency_overrides[get_db] = override_get_db


def teardown_module():
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_movie_crud():
    # CREATE
    create_response = client.post("/movies/", json={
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
        json={"title": "Film Pengujian Updated"}
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Film Pengujian Updated"

    # DELETE
    delete_response = client.delete(f"/movies/{movie_id}")
    assert delete_response.status_code == 200

    # VERIFY DELETE
    verify_response = client.get("/movies/")
    assert verify_response.status_code == 200
    assert verify_response.json() == []
