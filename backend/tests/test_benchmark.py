from app.main import app

from benchmarks.run_benchmarks import (
    generate_dataset,
    generate_shelters,
    fcfs_scheduling,
    heap_scheduling,
    scheduling_metrics,
    greedy_allocation,
    allocation_metrics,
    percentage_change,
    benchmark_scheduling
)


def test_dataset_size():

    assert len(generate_dataset(500)) == 500


def test_dataset_reproducibility():

    assert generate_dataset(100) == generate_dataset(100)


def test_shelter_capacity():

    shelters = generate_shelters()

    assert all(
        s["capacity"] > 0
        for s in shelters
    )


def test_fcfs_limit():

    requests = generate_dataset(100)

    result = fcfs_scheduling(requests, 20)

    assert len(result) == 20


def test_heap_limit():

    requests = generate_dataset(100)

    result = heap_scheduling(requests, 20)

    assert len(result) == 20


def test_heap_priority_order():

    requests = generate_dataset(100)

    result = heap_scheduling(requests, 20)

    scores = [
        r["priority_score"] for r in result
    ]

    assert scores == sorted(scores, reverse=True)


def test_priority_improvement():

    requests = generate_dataset(500)

    baseline = scheduling_metrics(
        fcfs_scheduling(requests, 100)
    )

    optimized = scheduling_metrics(
        heap_scheduling(requests, 100)
    )

    assert (
        optimized["average_priority"]
        >= baseline["average_priority"]
    )


def test_greedy_capacity_constraint():

    requests = generate_dataset(500)
    shelters = generate_shelters()

    allocations = greedy_allocation(
        requests, shelters
    )

    for shelter in shelters:

        allocated = sum(
            a["allocated_quantity"]
            for a in allocations
            if a["shelter_id"] == shelter["id"]
        )

        assert allocated <= shelter["capacity"]


def test_greedy_demand_constraint():

    requests = generate_dataset(100)
    shelters = generate_shelters()

    allocations = greedy_allocation(
        requests, shelters
    )

    for request in requests:

        allocated = sum(
            a["allocated_quantity"]
            for a in allocations
            if a["request_id"] == request["id"]
        )

        assert allocated <= request["demand"]


def test_allocation_metrics():

    requests = generate_dataset(100)

    result = allocation_metrics([], requests)

    assert result["allocated_people"] == 0
    assert result["fulfillment_percentage"] == 0


def test_percentage_change():

    assert percentage_change(100, 120) == 20
    assert percentage_change(100, 80) == -20
    assert percentage_change(0, 100) == 0


def test_scheduling_benchmark():

    result = benchmark_scheduling(500)

    assert result["requests"] == 500

    assert result["priority_time_ms"] >= 0

    assert (
        result["heap_average_priority"]
        >= result["fcfs_average_priority"]
    )


def test_benchmark_routes_registered():

    paths = app.openapi()["paths"]

    assert "/api/benchmark/results" in paths
    assert "/api/benchmark/api-performance" in paths