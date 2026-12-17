from sqlalchemy import func
from strands import tool

from app.database import SessionLocal

from app.models import (
    EmergencyRequest,
    Shelter,
    Volunteer,
    Inventory,
    Allocation
)

from app.services.inventory_service import inventory_summary
from app.services.allocation_service import run_allocation
from app.services.routing_service import generate_routes


def emergency_statistics(db):

    requests = (
        db.query(EmergencyRequest)
        .filter(EmergencyRequest.is_simulated == True)
    )

    total = requests.count()

    allocated = requests.filter(
        EmergencyRequest.status == "allocated"
    ).count()

    pending = requests.filter(
        EmergencyRequest.status == "pending"
    ).count()

    partial = requests.filter(
        EmergencyRequest.status == "partially_allocated"
    ).count()

    critical = requests.filter(
        EmergencyRequest.severity >= 4,
        EmergencyRequest.status.in_(
            ["pending", "partially_allocated"]
        )
    ).count()

    total_people = requests.with_entities(
        func.sum(EmergencyRequest.people_count)
    ).scalar() or 0

    return {
        "mode": "simulation",
        "total_requests": total,
        "total_people": total_people,
        "fully_allocated_requests": allocated,
        "pending_requests": pending,
        "partially_allocated_requests": partial,
        "critical_unfulfilled_requests": critical,
        "request_fulfillment_percentage": round(
            allocated / total * 100, 2
        ) if total else 0
    }


def shelter_statistics(db):

    shelters = db.query(Shelter).filter(
        Shelter.is_active == True
    ).all()

    capacity = sum(
        s.total_capacity for s in shelters
    )

    available = sum(
        s.available_capacity for s in shelters
    )

    return {
        "active_shelters": len(shelters),
        "total_capacity": capacity,
        "available_capacity": available,
        "reserved_capacity": capacity - available,
        "occupancy_percentage": round(
            (capacity - available) / capacity * 100, 2
        ) if capacity else 0
    }


def shortage_statistics(db):

    result = inventory_summary(db)

    alerts = []

    for resource, quantity in result["resources"].items():

        if quantity == 0:
            alerts.append({
                "resource": resource,
                "remaining": quantity,
                "severity": "critical",
                "recommendation": "Restock immediately"
            })

        elif quantity <= 50:
            alerts.append({
                "resource": resource,
                "remaining": quantity,
                "severity": "high",
                "recommendation": "Prioritize restocking"
            })

    return {
        "resources": result["resources"],
        "total_units": result["total_units"],
        "out_of_stock_records": result[
            "out_of_stock_records"
        ],
        "low_stock_records": result[
            "low_stock_records"
        ],
        "alerts": alerts
    }


@tool
def get_emergency_statistics() -> dict:
    """Get current simulated emergency request statistics,
    including pending and critical unfulfilled requests."""

    with SessionLocal() as db:
        return emergency_statistics(db)


@tool
def get_inventory_status() -> dict:
    """Get current quantities of blankets, food and medical
    supplies and identify resource shortages."""

    with SessionLocal() as db:
        return shortage_statistics(db)


@tool
def get_shelter_status() -> dict:
    """Get active shelter count, reserved capacity,
    available capacity and occupancy percentage."""

    with SessionLocal() as db:
        return shelter_statistics(db)


@tool
def get_critical_requests(limit: int = 5) -> dict:
    """Find the highest-priority unresolved simulated requests.

    Args:
        limit: Maximum number of requests to return.
    """

    limit = max(1, min(limit, 10))

    with SessionLocal() as db:

        requests = (
            db.query(EmergencyRequest)
            .filter(
                EmergencyRequest.is_simulated == True,
                EmergencyRequest.status.in_(
                    ["pending", "partially_allocated"]
                )
            )
            .order_by(
                EmergencyRequest.priority_score.desc(),
                EmergencyRequest.created_at.asc(),
                EmergencyRequest.id.asc()
            )
            .limit(limit)
            .all()
        )

        return {
            "count": len(requests),
            "requests": [
                {
                    "request_id": r.id,
                    "severity": r.severity,
                    "priority_score": r.priority_score,
                    "people_count": r.people_count,
                    "resource_type": r.resource_type,
                    "medical_emergency": r.medical_emergency,
                    "has_children": r.has_children,
                    "has_elderly": r.has_elderly,
                    "status": r.status
                }
                for r in requests
            ]
        }


@tool
def get_volunteer_status() -> dict:
    """Get volunteer availability and vehicle distribution."""

    with SessionLocal() as db:

        total = db.query(Volunteer).count()

        available = db.query(Volunteer).filter(
            Volunteer.is_available == True
        ).count()

        vehicles = (
            db.query(
                Volunteer.vehicle_type,
                func.count(Volunteer.id)
            )
            .group_by(Volunteer.vehicle_type)
            .all()
        )

        return {
            "total_volunteers": total,
            "available_volunteers": available,
            "unavailable_volunteers": total - available,
            "vehicle_distribution": dict(vehicles)
        }


@tool
def preview_shelter_allocation() -> dict:
    """Preview shelter allocation using Min-Cost Max-Flow.
    This tool does not reserve or modify resources."""

    with SessionLocal() as db:

        result = run_allocation(db, preview=True)

        return {
            key: value
            for key, value in result.items()
            if key != "allocations"
        }


@tool
def analyze_delivery_routes() -> dict:
    """Calculate simulated volunteer delivery routes using
    capacitated vehicle routing without dispatching volunteers."""

    with SessionLocal() as db:

        result = generate_routes(db)

        return {
            key: value
            for key, value in result.items()
            if key not in [
                "routes",
                "unassigned_allocation_ids"
            ]
        }


@tool
def get_situation_report() -> dict:
    """Generate a consolidated emergency situation report
    containing requests, shelter capacity and inventory alerts."""

    with SessionLocal() as db:

        return {
            "mode": "simulation",
            "emergencies": emergency_statistics(db),
            "shelters": shelter_statistics(db),
            "inventory": shortage_statistics(db),
            "allocation_records": db.query(
                Allocation
            ).count()
        }


AGENT_TOOLS = [
    get_emergency_statistics,
    get_inventory_status,
    get_shelter_status,
    get_critical_requests,
    get_volunteer_status,
    preview_shelter_allocation,
    analyze_delivery_routes,
    get_situation_report
]