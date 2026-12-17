from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Volunteer
from app.schemas import VolunteerCreate

router = APIRouter(
    prefix="/api/volunteers",
    tags=["Volunteers"]
)


@router.post("/", status_code=201)
def create_volunteer(
    volunteer: VolunteerCreate,
    db: Session = Depends(get_db)
):
    new_volunteer = Volunteer(
        **volunteer.model_dump()
    )

    db.add(new_volunteer)
    db.commit()
    db.refresh(new_volunteer)

    return new_volunteer


@router.get("/")
def get_volunteers(
    db: Session = Depends(get_db)
):
    return db.query(Volunteer).all()


@router.patch("/{volunteer_id}/availability")
def update_availability(
    volunteer_id: int,
    available: bool,
    db: Session = Depends(get_db)
):
    volunteer = db.get(Volunteer, volunteer_id)

    if volunteer is None:
        raise HTTPException(
            status_code=404,
            detail="Volunteer not found"
        )

    volunteer.is_available = available

    db.commit()
    db.refresh(volunteer)

    return volunteer