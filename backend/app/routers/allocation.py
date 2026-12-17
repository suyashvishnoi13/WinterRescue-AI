from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Allocation
from app.services.allocation_service import run_allocation


router = APIRouter(
    prefix="/api/allocation",
    tags=["Resource Allocation"]
)


@router.get("/preview")
def preview_allocation(
    db: Session = Depends(get_db)
):
    return run_allocation(db, preview=True)


@router.post("/run")
def execute_allocation(
    db: Session = Depends(get_db)
):
    return run_allocation(db, preview=False)


@router.get("/results")
def allocation_results(
    db: Session = Depends(get_db)
):
    allocations = db.query(Allocation).all()

    return {
        "count": len(allocations),
        "allocations": [
            {
                "id": a.id,
                "request_id": a.request_id,
                "shelter_id": a.shelter_id,
                "volunteer_id": a.volunteer_id,
                "allocated_quantity": a.allocated_quantity,
                "distance_km": a.distance_km,
                "status": a.status
            }
            for a in allocations
        ]
    }