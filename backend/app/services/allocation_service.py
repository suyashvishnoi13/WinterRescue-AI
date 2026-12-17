from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import EmergencyRequest, Shelter, Allocation

from app.algorithms.priority_queue import calculate_priority
from app.algorithms.min_cost_flow import optimize_allocation


def run_allocation(db: Session, preview=True):

    requests = db.query(EmergencyRequest).filter(
        EmergencyRequest.status.in_(["pending", "partial"]),
        EmergencyRequest.resource_type == "shelter",
        EmergencyRequest.is_simulated == True
    ).all()

    shelters = db.query(Shelter).filter(
        Shelter.is_active == True,
        Shelter.available_capacity > 0
    ).all()

    existing = defaultdict(int)

    for allocation in db.query(Allocation).all():
        existing[allocation.request_id] += (
            allocation.allocated_quantity
        )

    now = datetime.now(timezone.utc)

    request_data = []

    for request in requests:
        remaining = max(
            0,
            request.people_count - existing[request.id]
        )

        if remaining > 0:
            request_data.append({
                "id": request.id,
                "latitude": request.latitude,
                "longitude": request.longitude,
                "demand": remaining,
                "priority_score": calculate_priority(
                    request, now
                )
            })

    shelter_data = [
        {
            "id": shelter.id,
            "latitude": shelter.latitude,
            "longitude": shelter.longitude,
            "capacity": shelter.available_capacity
        }
        for shelter in shelters
    ]

    results = optimize_allocation(
        request_data,
        shelter_data
    )

    allocated_by_request = defaultdict(int)
    allocated_by_shelter = defaultdict(int)

    for result in results:
        allocated_by_request[result["request_id"]] += (
            result["allocated_quantity"]
        )

        allocated_by_shelter[result["shelter_id"]] += (
            result["allocated_quantity"]
        )

    total_demand = sum(
        request["demand"] for request in request_data
    )

    total_allocated = sum(
        result["allocated_quantity"] for result in results
    )

    fully_served = sum(
        allocated_by_request[r["id"]] == r["demand"]
        for r in request_data
    )

    partially_served = sum(
        0 < allocated_by_request[r["id"]] < r["demand"]
        for r in request_data
    )

    if not preview:
        try:
            for result in results:
                db.add(Allocation(
                    request_id=result["request_id"],
                    shelter_id=result["shelter_id"],
                    volunteer_id=None,
                    allocated_quantity=result["allocated_quantity"],
                    distance_km=result["distance_km"],
                    status="allocated"
                ))

            for shelter in shelters:
                shelter.available_capacity -= (
                    allocated_by_shelter[shelter.id]
                )

            for request in requests:
                assigned = (
                    existing[request.id]
                    + allocated_by_request[request.id]
                )

                if assigned >= request.people_count:
                    request.status = "allocated"
                elif assigned > 0:
                    request.status = "partial"

                request.priority_score = calculate_priority(
                    request, now
                )

            db.commit()

        except Exception:
            db.rollback()
            raise

    return {
        "status": "success",
        "mode": "simulation",
        "algorithm": "Min-Cost Max-Flow",
        "preview": preview,
        "total_requests": len(request_data),
        "available_shelters": len(shelter_data),
        "total_demand": total_demand,
        "total_allocated": total_allocated,
        "unfulfilled_demand": total_demand - total_allocated,
        "fully_served_requests": fully_served,
        "partially_served_requests": partially_served,
        "unserved_requests": (
            len(request_data)
            - fully_served
            - partially_served
        ),
        "fulfillment_percentage": round(
            total_allocated / max(total_demand, 1) * 100,
            2
        ),
        "average_distance_km": round(
            sum(
                r["distance_km"] * r["allocated_quantity"]
                for r in results
            ) / max(total_allocated, 1),
            2
        ),
        "allocations": results
    }