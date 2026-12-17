from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError

from app.database import get_db

from app.services.inventory_service import (
    get_inventory,
    inventory_summary,
    restock_inventory,
    allocate_inventory
)


router = APIRouter(
    prefix="/api/inventory",
    tags=["Inventory Management"]
)


class RestockRequest(BaseModel):
    shelter_id: int = Field(gt=0)

    resource_type: Literal[
        "blanket",
        "food",
        "medical"
    ]

    quantity: int = Field(gt=0, le=100000)


@router.get("/")
def list_inventory(
    db: Session = Depends(get_db)
):
    return get_inventory(db)


@router.get("/summary")
def summary(
    db: Session = Depends(get_db)
):
    return inventory_summary(db)


@router.post("/restock")
def restock(
    data: RestockRequest,
    db: Session = Depends(get_db)
):
    try:
        return restock_inventory(
            db,
            data.shelter_id,
            data.resource_type,
            data.quantity
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except OperationalError as error:
        if "locked" in str(error).lower():
            raise HTTPException(
                status_code=503,
                detail="Database busy. Please retry."
            )
        raise


@router.post("/allocate")
def allocate(
    db: Session = Depends(get_db)
):
    try:
        return allocate_inventory(db)

    except OperationalError as error:
        if "locked" in str(error).lower():
            raise HTTPException(
                status_code=503,
                detail="Database busy. Please retry."
            )
        raise