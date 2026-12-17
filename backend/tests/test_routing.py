from app.algorithms.route_optimizer import (
    optimize_routes,
    nearest_neighbour_distance
)


DEPOT = {
    "latitude": 26.4499,
    "longitude": 80.3319
}


def delivery(id=1, demand=5):
    return {
        "id": id,
        "latitude": 26.4499 + id * 0.001,
        "longitude": 80.3319 + id * 0.001,
        "demand": demand,
        "priority_score": 100
    }


def volunteer(id=1, capacity=20):
    return {
        "id": id,
        "vehicle_type": "car",
        "capacity": capacity
    }


def test_empty_deliveries():
    result = optimize_routes(
        DEPOT, [], [volunteer()]
    )

    assert result["routes"] == []


def test_no_volunteers():
    result = optimize_routes(
        DEPOT, [delivery()], []
    )

    assert result["unassigned"] == [1]


def test_single_delivery():
    result = optimize_routes(
        DEPOT,
        [delivery()],
        [volunteer()]
    )

    assert len(result["routes"]) == 1
    assert result["unassigned"] == []


def test_capacity_constraint():
    result = optimize_routes(
        DEPOT,
        [delivery(demand=30)],
        [volunteer(capacity=10)]
    )

    assert result["routes"] == []
    assert result["unassigned"] == [1]


def test_multiple_deliveries():
    result = optimize_routes(
        DEPOT,
        [delivery(id=i) for i in range(1, 4)],
        [volunteer(capacity=20)]
    )

    assert len(result["routes"][0]["stops"]) == 3


def test_multiple_volunteers():
    result = optimize_routes(
        DEPOT,
        [
            delivery(id=1, demand=10),
            delivery(id=2, demand=10)
        ],
        [
            volunteer(id=1, capacity=10),
            volunteer(id=2, capacity=10)
        ]
    )

    assert len(result["routes"]) == 2
    assert result["unassigned"] == []


def test_positive_distance():
    result = optimize_routes(
        DEPOT,
        [delivery()],
        [volunteer()]
    )

    assert result["total_distance_km"] > 0


def test_nearest_neighbour():
    distance = nearest_neighbour_distance(
        DEPOT,
        [delivery(id=1), delivery(id=2)]
    )

    assert distance > 0


def test_no_duplicate_deliveries():
    result = optimize_routes(
        DEPOT,
        [delivery(id=i) for i in range(1, 5)],
        [
            volunteer(id=1),
            volunteer(id=2)
        ]
    )

    ids = [
        stop["id"]
        for route in result["routes"]
        for stop in route["stops"]
    ]

    assert len(ids) == len(set(ids))


def test_route_load():
    result = optimize_routes(
        DEPOT,
        [delivery(id=i) for i in range(1, 6)],
        [
            volunteer(id=1, capacity=15),
            volunteer(id=2, capacity=10)
        ]
    )

    for route in result["routes"]:
        assert route["total_load"] <= route["capacity"]