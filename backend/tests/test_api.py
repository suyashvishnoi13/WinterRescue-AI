import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db


@pytest.fixture
def client(tmp_path):
    test_db = tmp_path / "test.db"

    engine = create_engine(
        f"sqlite:///{test_db.as_posix()}",
        connect_args={"check_same_thread": False}
    )

    TestingSession = sessionmaker(bind=engine)

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_root(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_create_request(client):
    response = client.post(
        "/api/requests/",
        json={
            "name": "Test Citizen",
            "phone": "0000000000",
            "latitude": 26.45,
            "longitude": 80.33,
            "severity": 5,
            "resource_type": "shelter"
        }
    )

    assert response.status_code == 201
    assert response.json()["status"] == "pending"
    assert response.json()["is_simulated"] is True


def test_invalid_request(client):
    response = client.post(
        "/api/requests/",
        json={
            "name": "Test Citizen",
            "phone": "0000000000",
            "latitude": 26.45,
            "longitude": 80.33,
            "severity": 10,
            "resource_type": "shelter"
        }
    )

    assert response.status_code == 422


def test_create_shelter(client):
    response = client.post(
        "/api/shelters/",
        json={
            "name": "Test Shelter",
            "ngo_name": "Test NGO",
            "latitude": 26.45,
            "longitude": 80.33,
            "total_capacity": 100
        }
    )

    assert response.status_code == 201
    assert response.json()["available_capacity"] == 100


def test_create_volunteer(client):
    response = client.post(
        "/api/volunteers/",
        json={
            "name": "Test Volunteer",
            "phone": "0000000000",
            "latitude": 26.45,
            "longitude": 80.33,
            "vehicle_type": "bike"
        }
    )

    assert response.status_code == 201
    assert response.json()["is_available"] is True


def test_missing_request(client):
    response = client.get("/api/requests/999999")

    assert response.status_code == 404