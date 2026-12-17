from math import radians, sin, cos, sqrt, asin

from sqlalchemy import text, func
from sqlalchemy.orm import Session

from app.models import (
    Inventory,
    Shelter,
    EmergencyRequest,
    Allocation
)


RESOURCE_TYPES = {"blanket", "food", "medical"}


def distance_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(
        radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2)
        * sin(dlon / 2) ** 2
    )

    return 6371 * 2 * asin(sqrt(min(1, a)))


def get_inventory(db: Session):
    records = (
        db.query(Inventory, Shelter)
        .join(Shelter, Inventory.shelter_id == Shelter.id)
        .order_by(Inventory.shelter_id)
        .all()
    )

    return {
        "status": "success",
        "mode": "simulation",
        "total_records": len(records),
        "inventory": [
            {
                "inventory_id": item.id,
                "shelter_id": shelter.id,
                "shelter_name": shelter.name,
                "resource_type": item.resource_type,
                "quantity": item.quantity
            }
            for item, shelter in records
        ]
    }


def inventory_summary(db: Session):
    summary = {
        resource: 0
        for resource in sorted(RESOURCE_TYPES)
    }

    records = (
        db.query(
            Inventory.resource_type,
            func.sum(Inventory.quantity)
        )
        .group_by(Inventory.resource_type)
        .all()
    )

    for resource, quantity in records:
        summary[resource] = int(quantity or 0)

    return {
        "status": "success",
        "mode": "simulation",
        "total_units": sum(summary.values()),
        "resources": summary,
        "out_of_stock_records": (
            db.query(Inventory)
            .filter(Inventory.quantity == 0)
            .count()
        ),
        "low_stock_records": (
            db.query(Inventory)
            .filter(
                Inventory.quantity > 0,
                Inventory.quantity <= 5
            )
            .count()
        )
    }


def restock_inventory(
    db: Session,
    shelter_id: int,
    resource_type: str,
    quantity: int
):
    if resource_type not in RESOURCE_TYPES:
        raise ValueError("Invalid resource type")

    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    try:
        db.execute(text("BEGIN IMMEDIATE"))

        shelter = db.get(Shelter, shelter_id)

        if shelter is None:
            raise ValueError("Shelter not found")

        item = (
            db.query(Inventory)
            .filter(
                Inventory.shelter_id == shelter_id,
                Inventory.resource_type == resource_type
            )
            .first()
        )

        if item is None:
            item = Inventory(
                shelter_id=shelter_id,
                resource_type=resource_type,
                quantity=0
            )
            db.add(item)

        previous_quantity = item.quantity
        item.quantity += quantity

        result = {
            "status": "success",
            "shelter_id": shelter_id,
            "resource_type": resource_type,
            "previous_quantity": previous_quantity,
            "added_quantity": quantity,
            "current_quantity": item.quantity
        }

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise


def allocate_inventory(db: Session):
    try:
        # SQLite permits only one writer at a time.
        # Acquire the write lock before reading inventory.
        db.execute(text("BEGIN IMMEDIATE"))

        requests = (
            db.query(EmergencyRequest)
            .filter(
                EmergencyRequest.resource_type.in_(
                    RESOURCE_TYPES
                ),
                EmergencyRequest.status.in_(
                    ["pending", "partially_allocated"]
                ),
                EmergencyRequest.is_simulated == True
            )
            .order_by(
                EmergencyRequest.priority_score.desc(),
                EmergencyRequest.created_at.asc(),
                EmergencyRequest.id.asc()
            )
            .all()
        )

        total_allocated = 0
        total_demand = 0
        fully_served = 0
        partially_served = 0
        unserved = 0

        allocations = []

        for request in requests:

            previously_allocated = (
                db.query(
                    func.coalesce(
                        func.sum(
                            Allocation.allocated_quantity
                        ),
                        0
                    )
                )
                .filter(
                    Allocation.request_id == request.id
                )
                .scalar()
            )

            remaining = max(
                0,
                request.people_count - previously_allocated
            )

            if remaining == 0:
                request.status = "allocated"
                continue

            total_demand += remaining

            candidates = (
                db.query(Inventory, Shelter)
                .join(
                    Shelter,
                    Inventory.shelter_id == Shelter.id
                )
                .filter(
                    Inventory.resource_type
                    == request.resource_type,
                    Inventory.quantity > 0,
                    Shelter.is_active == True
                )
                .all()
            )

            ranked = []

            for item, shelter in candidates:
                distance = distance_km(
                    request.latitude,
                    request.longitude,
                    shelter.latitude,
                    shelter.longitude
                )

                ranked.append(
                    (distance, shelter.id, item, shelter)
                )

            ranked.sort(key=lambda x: (x[0], x[1]))

            allocated_now = 0

            for distance, _, item, shelter in ranked:

                if remaining <= 0:
                    break

                quantity = min(
                    remaining,
                    item.quantity
                )

                if quantity <= 0:
                    continue

                item.quantity -= quantity

                allocation = Allocation(
                    request_id=request.id,
                    shelter_id=shelter.id,
                    allocated_quantity=quantity,
                    distance_km=round(distance, 3),
                    status="allocated"
                )

                db.add(allocation)

                remaining -= quantity
                allocated_now += quantity
                total_allocated += quantity

                allocations.append({
                    "request_id": request.id,
                    "shelter_id": shelter.id,
                    "resource_type": request.resource_type,
                    "allocated_quantity": quantity,
                    "distance_km": round(distance, 3)
                })

            if remaining == 0:
                request.status = "allocated"
                fully_served += 1

            elif previously_allocated + allocated_now > 0:
                request.status = "partially_allocated"
                partially_served += 1

            else:
                request.status = "pending"
                unserved += 1

        db.commit()

        return {
            "status": "success",
            "mode": "simulation",
            "algorithm": "Priority-based inventory allocation",
            "total_requests": len(requests),
            "total_demand": total_demand,
            "total_allocated": total_allocated,
            "unfulfilled_demand": (
                total_demand - total_allocated
            ),
            "fully_served_requests": fully_served,
            "partially_served_requests": partially_served,
            "unserved_requests": unserved,
            "fulfillment_percentage": round(
                total_allocated / total_demand * 100, 2
            ) if total_demand else 0,
            "allocations": allocations
        }

    except Exception:
        db.rollback()
        raise