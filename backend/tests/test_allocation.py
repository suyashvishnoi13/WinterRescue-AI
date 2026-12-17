from app.algorithms.min_cost_flow import (
    haversine_distance,
    optimize_allocation
)


def request(id=1, demand=10, priority=100):
    return {
        "id": id,
        "latitude": 26.4499,
        "longitude": 80.3319,
        "demand": demand,
        "priority_score": priority
    }


def shelter(id=1, capacity=20):
    return {
        "id": id,
        "latitude": 26.4600,
        "longitude": 80.3400,
        "capacity": capacity
    }


def test_zero_distance():
    assert haversine_distance(
        26.45, 80.33, 26.45, 80.33
    ) == 0


def test_valid_distance():
    assert haversine_distance(
        26.45, 80.33, 28.61, 77.20
    ) > 0


def test_full_allocation():
    result = optimize_allocation(
        [request(demand=10)],
        [shelter(capacity=20)]
    )

    assert sum(
        r["allocated_quantity"] for r in result
    ) == 10


def test_capacity_constraint():
    result = optimize_allocation(
        [request(demand=20)],
        [shelter(capacity=5)]
    )

    assert sum(
        r["allocated_quantity"] for r in result
    ) == 5


def test_priority_allocation():
    result = optimize_allocation(
        [
            request(id=1, demand=5, priority=20),
            request(id=2, demand=5, priority=200)
        ],
        [shelter(capacity=5)]
    )

    assert result[0]["request_id"] == 2


def test_multiple_shelters():
    result = optimize_allocation(
        [request(demand=15)],
        [
            shelter(id=1, capacity=5),
            shelter(id=2, capacity=10)
        ]
    )

    assert sum(
        r["allocated_quantity"] for r in result
    ) == 15


def test_empty_requests():
    assert optimize_allocation(
        [], [shelter()]
    ) == []


def test_empty_shelters():
    assert optimize_allocation(
        [request()], []
    ) == []


def test_nearest_shelter():
    near = shelter(id=1)

    far = shelter(id=2)
    far["latitude"] = 28.61
    far["longitude"] = 77.20

    result = optimize_allocation(
        [request(demand=5)],
        [near, far]
    )

    assert result[0]["shelter_id"] == 1


def test_no_overallocation():
    result = optimize_allocation(
        [
            request(id=1, demand=3),
            request(id=2, demand=4)
        ],
        [shelter(capacity=100)]
    )

    assert sum(
        r["allocated_quantity"] for r in result
    ) == 7