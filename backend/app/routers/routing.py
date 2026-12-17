from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.routing_service import generate_routes


router = APIRouter(
    prefix="/api/routing",
    tags=["Volunteer Routing"]
)


@router.get("/preview")
def preview_routes(
    db: Session = Depends(get_db)
):
    return generate_routes(db)


@router.post("/optimize")
def optimize(
    db: Session = Depends(get_db)
):
    return generate_routes(db)