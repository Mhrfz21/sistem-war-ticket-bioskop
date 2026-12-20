
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_application_frontend_page():
    response = client.get("/app")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "War Ticket" in response.text
    assert "name=\"description\"" in response.text

    javascript = client.get("/assets/app.js")
    stylesheet = client.get("/assets/app.css")
    favicon = client.get("/assets/favicon.svg")
    assert javascript.status_code == 200
    assert stylesheet.status_code == 200
    assert favicon.status_code == 200


def test_not_found_request():
    response = client.get("/halaman-tidak-tersedia")

    assert response.status_code == 404
