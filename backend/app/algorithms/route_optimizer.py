from ortools.constraint_solver import (
    pywrapcp,
    routing_enums_pb2
)

from app.algorithms.min_cost_flow import haversine_distance


def optimize_routes(depot, deliveries, volunteers):

    if not deliveries or not volunteers:
        return {
            "routes": [],
            "unassigned": [d["id"] for d in deliveries],
            "total_distance_km": 0
        }

    locations = [depot] + deliveries

    matrix = [
        [
            int(haversine_distance(
                a["latitude"],
                a["longitude"],
                b["latitude"],
                b["longitude"]
            ) * 1000)
            for b in locations
        ]
        for a in locations
    ]

    demands = [0] + [
        d["demand"] for d in deliveries
    ]

    capacities = [
        v["capacity"] for v in volunteers
    ]

    manager = pywrapcp.RoutingIndexManager(
        len(locations),
        len(volunteers),
        0
    )

    routing = pywrapcp.RoutingModel(manager)

    def distance_callback(from_index, to_index):
        return matrix[
            manager.IndexToNode(from_index)
        ][
            manager.IndexToNode(to_index)
        ]

    distance_index = routing.RegisterTransitCallback(
        distance_callback
    )

    routing.SetArcCostEvaluatorOfAllVehicles(
        distance_index
    )

    def demand_callback(index):
        return demands[manager.IndexToNode(index)]

    demand_index = routing.RegisterUnaryTransitCallback(
        demand_callback
    )

    routing.AddDimensionWithVehicleCapacity(
        demand_index,
        0,
        capacities,
        True,
        "Capacity"
    )

    # Allow unassigned deliveries when capacity is limited.
    for node in range(1, len(locations)):
        penalty = (
            1000000
            + int(deliveries[node - 1].get(
                "priority_score", 0
            )) * 1000
        )

        routing.AddDisjunction(
            [manager.NodeToIndex(node)],
            penalty
        )

    parameters = pywrapcp.DefaultRoutingSearchParameters()

    parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy
        .PATH_CHEAPEST_ARC
    )

    parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic
        .GUIDED_LOCAL_SEARCH
    )

    parameters.time_limit.seconds = 2

    solution = routing.SolveWithParameters(parameters)

    if not solution:
        return {
            "routes": [],
            "unassigned": [d["id"] for d in deliveries],
            "total_distance_km": 0
        }

    routes = []
    assigned = set()
    total_distance = 0

    for vehicle_id, volunteer in enumerate(volunteers):

        index = routing.Start(vehicle_id)

        stops = []
        route_distance = 0
        route_load = 0

        while not routing.IsEnd(index):

            node = manager.IndexToNode(index)

            if node != 0:
                delivery = deliveries[node - 1]

                stops.append(delivery)
                assigned.add(delivery["id"])

                route_load += delivery["demand"]

            next_index = solution.Value(
                routing.NextVar(index)
            )

            route_distance += (
                routing.GetArcCostForVehicle(
                    index,
                    next_index,
                    vehicle_id
                )
            )

            index = next_index

        if stops:
            routes.append({
                "volunteer_id": volunteer["id"],
                "vehicle_type": volunteer["vehicle_type"],
                "capacity": volunteer["capacity"],
                "total_load": route_load,
                "stops": stops,
                "distance_km": round(
                    route_distance / 1000, 3
                )
            })

            total_distance += route_distance

    return {
        "routes": routes,
        "unassigned": [
            d["id"] for d in deliveries
            if d["id"] not in assigned
        ],
        "total_distance_km": round(
            total_distance / 1000, 3
        )
    }


def nearest_neighbour_distance(depot, stops):

    remaining = list(stops)
    current = depot
    distance = 0

    while remaining:

        nearest = min(
            remaining,
            key=lambda stop: haversine_distance(
                current["latitude"],
                current["longitude"],
                stop["latitude"],
                stop["longitude"]
            )
        )

        distance += haversine_distance(
            current["latitude"],
            current["longitude"],
            nearest["latitude"],
            nearest["longitude"]
        )

        current = nearest
        remaining.remove(nearest)

    distance += haversine_distance(
        current["latitude"],
        current["longitude"],
        depot["latitude"],
        depot["longitude"]
    )

    return round(distance, 3)