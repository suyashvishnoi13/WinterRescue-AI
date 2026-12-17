from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Float,
    Boolean, DateTime, ForeignKey,
    CheckConstraint
)

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class EmergencyRequest(Base):
    __tablename__ = "emergency_requests"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    people_count = Column(Integer, default=1)
    severity = Column(Integer, nullable=False)

    has_children = Column(Boolean, default=False)
    has_elderly = Column(Boolean, default=False)
    medical_emergency = Column(Boolean, default=False)

    resource_type = Column(String(50), nullable=False)

    priority_score = Column(Float, default=0, index=True)

    status = Column(
        String(30),
        default="pending",
        index=True
    )

    is_simulated = Column(Boolean, default=True)

    created_at = Column(DateTime, default=utc_now)


class Shelter(Base):
    __tablename__ = "shelters"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    ngo_name = Column(String(100), nullable=False)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    total_capacity = Column(Integer, nullable=False)
    available_capacity = Column(Integer, nullable=False)

    is_active = Column(Boolean, default=True)

    __table_args__ = (
        CheckConstraint("total_capacity > 0"),
        CheckConstraint("available_capacity >= 0"),
        CheckConstraint(
            "available_capacity <= total_capacity"
        ),
    )


class Volunteer(Base):
    __tablename__ = "volunteers"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    vehicle_type = Column(String(30), default="bike")
    carrying_capacity = Column(Integer, default=10)

    is_available = Column(Boolean, default=True)


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True)

    shelter_id = Column(
        Integer,
        ForeignKey("shelters.id"),
        nullable=False,
        index=True
    )

    resource_type = Column(String(50), nullable=False)
    quantity = Column(Integer, default=0)

    __table_args__ = (
        CheckConstraint("quantity >= 0"),
    )


class Allocation(Base):
    __tablename__ = "allocations"

    id = Column(Integer, primary_key=True)

    request_id = Column(
        Integer,
        ForeignKey("emergency_requests.id"),
        nullable=False,
        index=True
    )

    shelter_id = Column(
        Integer,
        ForeignKey("shelters.id"),
        nullable=False
    )

    volunteer_id = Column(
        Integer,
        ForeignKey("volunteers.id"),
        nullable=True
    )

    allocated_quantity = Column(Integer, default=1)
    distance_km = Column(Float, default=0)
    status = Column(String(30), default="assigned")

    created_at = Column(DateTime, default=utc_now)