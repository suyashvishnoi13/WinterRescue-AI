from collections import defaultdict

from sqlalchemy.orm import Session

from app.models import (
    EmergencyRequest,
    Shelter,
    Volunteer,
    Allocation
)

from app.algorithms.min_cost_flow import haversine_distance

from app.algorithms.route_optimizer import (
    optimize_routes,
    nearest_neighbour_distance
)


def generate_routes(db: Session):

    allocations = db.query(Allocation).filter(
        Allocation.volunteer_id.is_(None),
        Allocation.status == "allocated"
    ).all()

    volunteers = db.query(Volunteer).filter(
        Volunteer.is_available == True,
        Volunteer.carrying_capacity > 0
    ).all()

    shelters = {
        s.id: s for s in db.query(Shelter).all()
    }

    requests = {
        r.id: r for r in db.query(EmergencyRequest).all()
    }

    grouped_deliveries = defaultdict(list)
    grouped_volunteers = defaultdict(list)

    for allocation in allocations:

        request = requests.get(allocation.request_id)

        if request is None or not request.is_simulated:
            continue

        grouped_deliveries[allocation.shelter_id].append({
            "id": allocation.id,
            "request_id": request.id,
            "latitude": request.latitude,
            "longitude": request.longitude,
            "demand": allocation.allocated_quantity,
            "priority_score": request.priority_score or 0
        })

    active_shelters = [
        shelters[sid]
        for sid in grouped_deliveries
        if sid in shelters
        and shelters[sid].is_active
    ]

    for volunteer in volunteers:

        if not active_shelters:
            break

        nearest = min(
            active_shelters,
            key=lambda shelter: haversine_distance(
                volunteer.latitude,
                volunteer.longitude,
                shelter.latitude,
                shelter.longitude
            )
        )

        grouped_volunteers[nearest.id].append({
            "id": volunteer.id,
            "vehicle_type": volunteer.vehicle_type,
            "capacity": volunteer.carrying_capacity
        })

    all_routes = []
    unassigned = []
    total_distance = 0
    baseline_distance = 0

    for shelter_id, deliveries in grouped_deliveries.items():

        shelter = shelters.get(shelter_id)

        if shelter is None or not shelter.is_active:
            unassigned.extend(
                d["id"] for d in deliveries
            )
            continue

        depot = {
            "latitude": shelter.latitude,
            "longitude": shelter.longitude
        }

        result = optimize_routes(
            depot,
            deliveries,
            grouped_volunteers[shelter_id]
        )

        for route in result["routes"]:

            route["shelter_id"] = shelter_id
            route["shelter_name"] = shelter.name
            route["depot"] = depot

            baseline_distance += nearest_neighbour_distance(
                depot,
                route["stops"]
            )

            all_routes.append(route)

        unassigned.extend(result["unassigned"])
        total_distance += result["total_distance_km"]

    improvement = (
        (baseline_distance - total_distance)
        / baseline_distance * 100
        if baseline_distance > 0
        else 0
    )

    return {
        "status": "success",
        "mode": "simulation",
        "algorithm": "Capacitated Vehicle Routing Problem",
        "total_routes": len(all_routes),
        "volunteers_used": len(all_routes),
        "assigned_deliveries": sum(
            len(route["stops"])
            for route in all_routes
        ),
        "unassigned_deliveries": len(unassigned),
        "total_distance_km": round(total_distance, 3),
        "nearest_neighbour_distance_km": round(
            baseline_distance, 3
        ),
        "distance_improvement_percentage": round(
            improvement, 2
        ),
        "unassigned_allocation_ids": unassigned,
        "routes": all_routes
    }