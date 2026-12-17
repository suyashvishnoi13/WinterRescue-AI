from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EmergencyRequest
from app.schemas import RequestCreate

router = APIRouter(
    prefix="/api/requests",
    tags=["Emergency Requests"]
)


@router.post("/", status_code=201)
def create_request(
    request: RequestCreate,
    db: Session = Depends(get_db)
):
    new_request = EmergencyRequest(
        **request.model_dump()
    )

    db.add(new_request)
    db.commit()
    db.refresh(new_request)

    return new_request


@router.get("/")
def get_requests(
    db: Session = Depends(get_db)
):
    return db.query(EmergencyRequest).order_by(
        EmergencyRequest.created_at.desc()
    ).all()


@router.get("/{request_id}")
def get_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    request = db.get(EmergencyRequest, request_id)

    if request is None:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    return request