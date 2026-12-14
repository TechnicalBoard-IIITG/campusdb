"""HTTP checks. These run without a database: they test the error handling."""

import pytest
from fastapi.testclient import TestClient

from app import queries
from app.config import get_settings
from app.database import todo
from app.main import app

client = TestClient(app)


@pytest.fixture
def no_database(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "db_host", "127.0.0.1")
    monkeypatch.setattr(settings, "db_port", 1)  # nothing listens on port 1


def test_frontend_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "CampusDB" in response.text
    assert client.get("/app.js").status_code == 200
    assert client.get("/style.css").status_code == 200


def test_health_without_database(no_database):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["database"] in {"unavailable", "unverified"}


def test_database_down_gives_503_without_secrets(no_database):
    response = client.get("/api/students")
    if response.status_code == 501:
        pytest.skip("incomplete exercise E11")
    assert response.status_code == 503
    body = response.json()
    assert body["error"] == "database_unavailable"
    assert "Traceback" not in response.text
    settings = get_settings()
    for secret in (settings.db_password, settings.test_db_password):
        if secret:
            assert secret not in response.text


def test_incomplete_exercise_gives_501(monkeypatch):
    monkeypatch.setattr(queries, "list_projects", lambda limit=200: todo("E06"))
    response = client.get("/api/projects")
    assert response.status_code == 501
    body = response.json()
    assert body["error"] == "exercise_incomplete"
    assert body["exercise"] == "E06"
    assert body["file"] == "app/queries.py"


def test_validation_rejects_bad_category():
    response = client.post("/api/projects", json={"name": "Valid name", "category": "Cooking"})
    assert response.status_code == 422


def test_validation_rejects_unknown_fields():
    response = client.post(
        "/api/projects", json={"name": "Valid", "category": "Other", "admin": True}
    )
    assert response.status_code == 422


def test_unknown_exercise_is_404():
    assert client.post("/api/exercises/E99/verify").status_code == 404


def test_playground_lists_databases():
    ids = [item["id"] for item in client.get("/api/playground").json()]
    assert ids[0] == "postgres" and {"mongodb", "redis", "neo4j", "qdrant"} <= set(ids)
