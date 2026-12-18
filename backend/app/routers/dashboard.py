from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db

from app.models import (
    EmergencyRequest,
    Shelter,
    Volunteer
)

from app.agents.tools import (
    emergency_statistics,
    shelter_statistics,
    shortage_statistics
)

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


@router.get("/overview")
def dashboard_overview(db: Session = Depends(get_db)):

    requests = db.query(EmergencyRequest).filter(
        EmergencyRequest.is_simulated == True
    ).all()

    shelters = db.query(Shelter).all()
    volunteers = db.query(Volunteer).all()

    severity = [
        {
            "severity": str(level),
            "count": sum(
                r.severity == level for r in requests
            )
        }
        for level in range(1, 6)
    ]

    priority = sorted(
        [
            r for r in requests
            if r.status in [
                "pending", "partially_allocated"
            ]
        ],
        key=lambda r: (-r.priority_score, r.id)
    )

    return {
        "status": "success",
        "mode": "simulation",
        "emergencies": emergency_statistics(db),
        "shelters": shelter_statistics(db),
        "inventory": shortage_statistics(db),
        "volunteers": {
            "total": len(volunteers),
            "available": sum(
                v.is_available for v in volunteers
            )
        },
        "severity_distribution": severity,
        "requests": [
            {
                "id": r.id,
                "latitude": r.latitude,
                "longitude": r.longitude,
                "severity": r.severity,
                "people_count": r.people_count,
                "resource_type": r.resource_type,
                "priority_score": r.priority_score,
                "status": r.status
            }
            for r in requests
        ],
        "shelter_locations": [
            {
                "id": s.id,
                "name": s.name,
                "latitude": s.latitude,
                "longitude": s.longitude,
                "total_capacity": s.total_capacity,
                "available_capacity": s.available_capacity,
                "is_active": s.is_active
            }
            for s in shelters
        ],
        "volunteer_locations": [
            {
                "id": v.id,
                "latitude": v.latitude,
                "longitude": v.longitude,
                "vehicle_type": v.vehicle_type,
                "carrying_capacity": v.carrying_capacity,
                "is_available": v.is_available
            }
            for v in volunteers
        ],
        "priority_queue": [
            {
                "id": r.id,
                "severity": r.severity,
                "priority_score": r.priority_score,
                "people_count": r.people_count,
                "resource_type": r.resource_type,
                "status": r.status
            }
            for r in priority[:50]
        ]
    }