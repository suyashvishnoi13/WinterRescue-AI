from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Shelter
from app.schemas import ShelterCreate

router = APIRouter(
    prefix="/api/shelters",
    tags=["Shelters"]
)


@router.post("/", status_code=201)
def create_shelter(
    shelter: ShelterCreate,
    db: Session = Depends(get_db)
):
    new_shelter = Shelter(
        **shelter.model_dump(),
        available_capacity=shelter.total_capacity
    )

    db.add(new_shelter)
    db.commit()
    db.refresh(new_shelter)

    return new_shelter


@router.get("/")
def get_shelters(
    db: Session = Depends(get_db)
):
    return db.query(Shelter).all()


@router.get("/{shelter_id}")
def get_shelter(
    shelter_id: int,
    db: Session = Depends(get_db)
):
    shelter = db.get(Shelter, shelter_id)

    if shelter is None:
        raise HTTPException(
            status_code=404,
            detail="Shelter not found"
        )

    return shelter