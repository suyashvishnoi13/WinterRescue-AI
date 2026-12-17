import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import (
    EmergencyRequest,
    Shelter,
    Volunteer,
    Inventory
)
from app.services.simulator import generate_simulation


@pytest.fixture
def db(tmp_path):
    engine = create_engine(
        f"sqlite:///{(tmp_path / 'simulation.db').as_posix()}"
    )

    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()

    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def test_simulation_counts(db):
    result = generate_simulation(db)

    assert result["requests"] == 500
    assert db.query(EmergencyRequest).count() == 500
    assert db.query(Shelter).count() == 20
    assert db.query(Volunteer).count() == 50
    assert db.query(Inventory).count() == 60


def test_reproducibility(db):
    first = generate_simulation(db, seed=42)
    second = generate_simulation(db, seed=42)

    assert first == second


def test_simulation_reset(db):
    generate_simulation(db)
    generate_simulation(db)

    assert db.query(EmergencyRequest).count() == 500
    assert db.query(Shelter).count() == 20


def test_valid_shelter_capacity(db):
    generate_simulation(db)

    for shelter in db.query(Shelter).all():
        assert 0 <= shelter.available_capacity <= shelter.total_capacity


def test_valid_inventory(db):
    generate_simulation(db)

    for item in db.query(Inventory).all():
        assert item.quantity >= 0


def test_simulated_requests(db):
    generate_simulation(db)

    for request in db.query(EmergencyRequest).all():
        assert request.is_simulated is True
        assert 1 <= request.severity <= 5
        assert request.status == "pending"


def test_custom_simulation_size(db):
    generate_simulation(
        db,
        request_count=100,
        shelter_count=5,
        volunteer_count=10
    )

    assert db.query(EmergencyRequest).count() == 100
    assert db.query(Shelter).count() == 5
    assert db.query(Volunteer).count() == 10
    assert db.query(Inventory).count() == 15