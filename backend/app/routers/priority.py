from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.priority_service import (
    get_priority_queue,
    refresh_priorities,
    compare_scheduling
)


router = APIRouter(
    prefix="/api/priority",
    tags=["Priority Allocation"]
)


@router.get("/queue")
def priority_queue(
    limit: int = Query(500, ge=1, le=10000),
    db: Session = Depends(get_db)
):
    results = get_priority_queue(db, limit)

    return {
        "mode": "simulation",
        "count": len(results),
        "requests": results
    }


@router.post("/refresh")
def update_priorities(
    db: Session = Depends(get_db)
):
    return refresh_priorities(db)


@router.get("/compare")
def compare(
    limit: int = Query(100, ge=1, le=10000),
    db: Session = Depends(get_db)
):
    return compare_scheduling(db, limit)