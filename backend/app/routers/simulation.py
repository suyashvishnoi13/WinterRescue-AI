from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.services.simulator import generate_simulation

from app.models import (
    EmergencyRequest,
    Shelter,
    Volunteer,
    Inventory,
    Allocation
)

router = APIRouter(
    prefix="/api/simulation",
    tags=["Simulation"]
)


@router.post("/generate")
def generate(
    requests: int = Query(500, ge=1, le=10000),
    shelters: int = Query(20, ge=1, le=500),
    volunteers: int = Query(50, ge=1, le=1000),
    seed: int = 42,
    db: Session = Depends(get_db)
):
    return generate_simulation(
        db=db,
        request_count=requests,
        shelter_count=shelters,
        volunteer_count=volunteers,
        seed=seed
    )


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    return {
        "mode": "simulation",
        "total_requests": db.query(EmergencyRequest).count(),
        "pending_requests": db.query(EmergencyRequest).filter_by(
            status="pending"
        ).count(),
        "critical_requests": db.query(EmergencyRequest).filter_by(
            severity=5
        ).count(),
        "total_shelters": db.query(Shelter).count(),
        "total_volunteers": db.query(Volunteer).count(),
        "available_volunteers": db.query(Volunteer).filter_by(
            is_available=True
        ).count(),
        "total_inventory_records": db.query(Inventory).count(),
        "total_allocations": db.query(Allocation).count(),
        "total_people": db.query(
            func.sum(EmergencyRequest.people_count)
        ).scalar() or 0,
        "total_shelter_capacity": db.query(
            func.sum(Shelter.total_capacity)
        ).scalar() or 0,
        "available_shelter_capacity": db.query(
            func.sum(Shelter.available_capacity)
        ).scalar() or 0,
        "severity_distribution": dict(
            db.query(
                EmergencyRequest.severity,
                func.count(EmergencyRequest.id)
            ).group_by(EmergencyRequest.severity).all()
        ),
        "resource_distribution": dict(
            db.query(
                EmergencyRequest.resource_type,
                func.count(EmergencyRequest.id)
            ).group_by(EmergencyRequest.resource_type).all()
        ),
        "inventory_distribution": dict(
            db.query(
                Inventory.resource_type,
                func.sum(Inventory.quantity)
            ).group_by(Inventory.resource_type).all()
        )
    }