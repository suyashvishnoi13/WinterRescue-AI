from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.models import Shelter
from app.algorithms.priority_queue import calculate_priority
from app.models import EmergencyRequest
from app.schemas import RequestCreate

router = APIRouter(
    prefix="/api/admin",
    tags=["Demo Administration"]
)


class ShelterUpdate(BaseModel):
    total_capacity: int = Field(gt=0)
    is_active: bool = True


@router.patch("/shelters/{shelter_id}")
def update_shelter(
    shelter_id: int,
    data: ShelterUpdate,
    db: Session = Depends(get_db)
):
    db.execute(text("BEGIN IMMEDIATE"))

    shelter = db.get(Shelter, shelter_id)

    if not shelter:
        db.rollback()
        raise HTTPException(404, "Shelter not found")

    reserved = (
        shelter.total_capacity
        - shelter.available_capacity
    )

    if data.total_capacity < reserved:
        db.rollback()
        raise HTTPException(
            400,
            f"Capacity cannot be below {reserved} reserved spaces"
        )

    shelter.total_capacity = data.total_capacity
    shelter.available_capacity = data.total_capacity - reserved
    shelter.is_active = data.is_active

    db.commit()
    db.refresh(shelter)

    return shelter


@router.post("/report", status_code=201)
def report_emergency(
    data: RequestCreate,
    db: Session = Depends(get_db)
):
    request = EmergencyRequest(
        **data.model_dump(),
        status="pending"
    )

    db.add(request)
    db.flush()

    request.priority_score = calculate_priority(request)

    db.commit()
    db.refresh(request)

    return {
        "id": request.id,
        "status": request.status,
        "priority_score": request.priority_score,
        "mode": "simulation"
    }