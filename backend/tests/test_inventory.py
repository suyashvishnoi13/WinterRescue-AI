import pytest

from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker

from app.database import Base

from app.models import (
    Inventory,
    EmergencyRequest,
    Shelter,
    Allocation
)

from app.services.inventory_service import (
    get_inventory,
    inventory_summary,
    restock_inventory,
    allocate_inventory
)


@pytest.fixture
def session_factory(tmp_path):

    engine = create_engine(
        f"sqlite:///{tmp_path / 'inventory_test.db'}",
        connect_args={
            "check_same_thread": False,
            "timeout": 30
        }
    )

    Base.metadata.create_all(bind=engine)

    factory = sessionmaker(
        bind=engine,
        autoflush=True
    )

    yield factory

    engine.dispose()


def seed_data(factory, stock=10, demand=8):

    with factory() as db:

        shelter = Shelter(
            name="Test Shelter",
            ngo_name="Test NGO",
            latitude=26.45,
            longitude=80.32,
            total_capacity=100,
            available_capacity=100,
            is_active=True
        )

        db.add(shelter)
        db.flush()

        db.add(
            Inventory(
                shelter_id=shelter.id,
                resource_type="blanket",
                quantity=stock
            )
        )

        db.add(
            EmergencyRequest(
                name="Test Request",
                phone="9999999999",
                latitude=26.46,
                longitude=80.33,
                people_count=demand,
                severity=5,
                has_children=True,
                has_elderly=False,
                medical_emergency=False,
                resource_type="blanket",
                priority_score=100,
                status="pending",
                is_simulated=True
            )
        )

        shelter_id = shelter.id

        db.commit()

        return shelter_id


def test_inventory_listing(session_factory):

    seed_data(session_factory)

    with session_factory() as db:
        result = get_inventory(db)

        assert result["total_records"] == 1
        assert result["inventory"][0]["quantity"] == 10


def test_inventory_summary(session_factory):

    seed_data(session_factory)

    with session_factory() as db:
        result = inventory_summary(db)

        assert result["total_units"] == 10
        assert result["resources"]["blanket"] == 10


def test_restock(session_factory):

    shelter_id = seed_data(session_factory)

    with session_factory() as db:
        result = restock_inventory(
            db, shelter_id, "blanket", 20
        )

        assert result["current_quantity"] == 30


def test_invalid_restock(session_factory):

    shelter_id = seed_data(session_factory)

    with session_factory() as db:

        with pytest.raises(ValueError):
            restock_inventory(
                db, shelter_id, "blanket", -5
            )

        assert db.query(Inventory).first().quantity == 10


def test_full_inventory_allocation(session_factory):

    seed_data(session_factory, stock=10, demand=8)

    with session_factory() as db:
        result = allocate_inventory(db)

        assert result["total_allocated"] == 8
        assert result["fully_served_requests"] == 1
        assert db.query(Inventory).first().quantity == 2


def test_partial_allocation(session_factory):

    seed_data(session_factory, stock=5, demand=8)

    with session_factory() as db:
        result = allocate_inventory(db)

        assert result["total_allocated"] == 5
        assert result["unfulfilled_demand"] == 3
        assert result["partially_served_requests"] == 1


def test_no_negative_inventory(session_factory):

    seed_data(session_factory, stock=2, demand=10)

    with session_factory() as db:

        allocate_inventory(db)

        assert db.query(Inventory).first().quantity == 0


def test_no_duplicate_allocation(session_factory):

    seed_data(session_factory)

    with session_factory() as db:
        first = allocate_inventory(db)
        second = allocate_inventory(db)

        assert first["total_allocated"] == 8
        assert second["total_allocated"] == 0

        assert db.query(Allocation).count() == 1


def test_concurrent_allocation(session_factory):

    seed_data(session_factory, stock=10, demand=8)

    def worker():
        with session_factory() as db:
            return allocate_inventory(db)

    with ThreadPoolExecutor(max_workers=5) as executor:

        results = list(
            executor.map(
                lambda _: worker(),
                range(5)
            )
        )

    total = sum(
        result["total_allocated"]
        for result in results
    )

    assert total == 8

    with session_factory() as db:

        assert db.query(Inventory).first().quantity == 2

        allocated = db.query(
            func.sum(Allocation.allocated_quantity)
        ).scalar()

        assert allocated == 8


def test_partial_allocation_after_restock(session_factory):

    shelter_id = seed_data(
        session_factory,
        stock=3,
        demand=8
    )

    with session_factory() as db:

        first = allocate_inventory(db)

        assert first["total_allocated"] == 3

        restock_inventory(
            db, shelter_id, "blanket", 10
        )

        second = allocate_inventory(db)

        assert second["total_allocated"] == 5

        assert db.query(Inventory).first().quantity == 5

        assert (
            db.query(EmergencyRequest).first().status
            == "allocated"
        )


def test_transaction_rollback(session_factory):

    seed_data(session_factory)

    with session_factory() as db:

        original_commit = db.commit

        def failing_commit():
            db.flush()
            raise RuntimeError("Simulated transaction failure")

        db.commit = failing_commit

        with pytest.raises(RuntimeError):
            allocate_inventory(db)

        db.commit = original_commit

        assert db.query(Inventory).first().quantity == 10
        assert db.query(Allocation).count() == 0

        assert (
            db.query(EmergencyRequest).first().status
            == "pending"
        )


def test_concurrent_restock(session_factory):

    shelter_id = seed_data(session_factory)

    def worker():
        with session_factory() as db:
            return restock_inventory(
                db, shelter_id, "blanket", 5
            )

    with ThreadPoolExecutor(max_workers=5) as executor:
        list(
            executor.map(
                lambda _: worker(),
                range(5)
            )
        )

    with session_factory() as db:
        assert db.query(Inventory).first().quantity == 35