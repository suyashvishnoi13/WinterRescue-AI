from math import radians, sin, cos, sqrt, asin

from ortools.graph.python import min_cost_flow


def haversine_distance(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(
        radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    return 6371 * 2 * asin(sqrt(min(1, a)))


def optimize_allocation(requests, shelters):
    solver = min_cost_flow.SimpleMinCostFlow()

    n = len(requests)
    m = len(shelters)

    source = 0
    sink = n + m + 1

    allocation_edges = {}

    total_demand = sum(r["demand"] for r in requests)
    total_capacity = sum(s["capacity"] for s in shelters)

    target_flow = min(total_demand, total_capacity)

    if target_flow == 0:
        return []

    # Source -> emergency requests
    for i, request in enumerate(requests):
        solver.add_arc_with_capacity_and_unit_cost(
            source,
            i + 1,
            request["demand"],
            0
        )

    # Emergency requests -> shelters
    for i, request in enumerate(requests):
        for j, shelter in enumerate(shelters):

            distance = haversine_distance(
                request["latitude"],
                request["longitude"],
                shelter["latitude"],
                shelter["longitude"]
            )

            cost = (
                int(distance * 100)
                - int(request["priority_score"] * 100)
            )

            capacity = min(
                request["demand"],
                shelter["capacity"]
            )

            edge = solver.add_arc_with_capacity_and_unit_cost(
                i + 1,
                n + j + 1,
                capacity,
                cost
            )

            allocation_edges[edge] = (
                request,
                shelter,
                distance
            )

    # Shelters -> sink
    for j, shelter in enumerate(shelters):
        solver.add_arc_with_capacity_and_unit_cost(
            n + j + 1,
            sink,
            shelter["capacity"],
            0
        )

    solver.set_node_supply(source, target_flow)
    solver.set_node_supply(sink, -target_flow)

    status = solver.solve()

    if status != solver.OPTIMAL:
        raise RuntimeError(
            f"Allocation optimization failed: {status}"
        )

    results = []

    for edge, data in allocation_edges.items():
        flow = solver.flow(edge)

        if flow > 0:
            request, shelter, distance = data

            results.append({
                "request_id": request["id"],
                "shelter_id": shelter["id"],
                "allocated_quantity": int(flow),
                "distance_km": round(distance, 3),
                "priority_score": request["priority_score"]
            })

    return results