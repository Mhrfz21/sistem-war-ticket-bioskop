from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.user import User
from app.models.audit_log import AuditLog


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


def create_headers(role="user"):
    db = TestingSessionLocal()
    user = User(
        name="Pengguna Dashboard",
        email=f"{role}@dashboard.example",
        hashed_password=hash_password("Password123"),
        role=role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": str(user.id)})
    db.close()
    return {"Authorization": f"Bearer {token}"}


def test_user_dashboard_requires_login_and_returns_profile():
    unauthorized = client.get("/dashboard/me")
    assert unauthorized.status_code == 401

    headers = create_headers("user")
    response = client.get("/dashboard/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["user"]["role"] == "user"
    assert response.json()["total_bookings"] == 0
    assert response.json()["total_tickets"] == 0
    assert response.json()["recent_bookings"] == []


def test_admin_dashboard_and_report_require_admin():
    user_headers = create_headers("user")
    forbidden = client.get("/dashboard/admin", headers=user_headers)
    assert forbidden.status_code == 403

    admin_headers = create_headers("admin")
    dashboard = client.get("/dashboard/admin", headers=admin_headers)
    report = client.get("/reports/summary", headers=admin_headers)

    assert dashboard.status_code == 200
    assert dashboard.json()["total_users"] == 2
    assert dashboard.json()["total_movies"] == 0
    assert dashboard.json()["total_bookings"] == 0
    assert dashboard.json()["total_tickets"] == 0

    assert report.status_code == 200
    assert report.json()["total_users"] == 2


def test_audit_log_is_admin_only():
    user_headers = create_headers("user")
    admin_headers = create_headers("admin")

    db = TestingSessionLocal()
    db.add(AuditLog(
        ip_address="127.0.0.1",
        endpoint="/health",
        status_code=200
    ))
    db.commit()
    db.close()

    forbidden = client.get("/audit-logs", headers=user_headers)
    allowed = client.get("/audit-logs", headers=admin_headers)

    assert forbidden.status_code == 403
    assert allowed.status_code == 200
    assert allowed.json()["total_requests"] == 2
    assert allowed.json()["unique_ip_count"] >= 1
    assert allowed.json()["requests_by_status"]["200"] == 1
    assert allowed.json()["requests_by_status"]["403"] == 1
    assert allowed.json()["endpoints_by_status"]["200"] == ["/health"]
