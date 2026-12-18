import csv
import heapq
import json
import random
import statistics
import time

from pathlib import Path

from app.algorithms.min_cost_flow import (
    optimize_allocation,
    haversine_distance
)

from app.algorithms.route_optimizer import (
    optimize_routes,
    nearest_neighbour_distance
)


RESULT_DIR = (
    Path(__file__).resolve().parents[1]
    / "benchmark_results"
)

RESULT_DIR.mkdir(exist_ok=True)


def timed(function, repeats=3):

    durations = []
    result = None

    for _ in range(repeats):

        start = time.perf_counter()
        result = function()

        durations.append(
            (time.perf_counter() - start) * 1000
        )

    return result, round(
        statistics.median(durations), 4
    )


def generate_dataset(size, seed=42):

    rng = random.Random(seed)

    requests = []

    for i in range(size):

        severity = rng.randint(1, 5)
        medical = rng.random() < 0.10
        elderly = rng.random() < 0.30
        children = rng.random() < 0.35
        people = rng.randint(1, 6)

        priority = (
            severity * 20
            + medical * 50
            + elderly * 25
            + children * 20
            + people * 2
        )

        requests.append({
            "id": i + 1,
            "request_id": i + 1,
            "latitude": 26.4499 + rng.uniform(-0.07, 0.07),
            "longitude": 80.3319 + rng.uniform(-0.07, 0.07),
            "severity": severity,
            "medical_emergency": medical,
            "priority_score": priority,
            "demand": people,
            "people_count": people
        })

    return requests


def generate_shelters(size=20, seed=42):

    rng = random.Random(seed)

    shelters = []

    for i in range(size):

        capacity = rng.randint(15, 40)

        shelters.append({
            "id": i + 1,
            "shelter_id": i + 1,
            "latitude": 26.4499 + rng.uniform(-0.07, 0.07),
            "longitude": 80.3319 + rng.uniform(-0.07, 0.07),
            "capacity": capacity,
            "available_capacity": capacity
        })

    return shelters


def percentage_change(baseline, optimized):

    if baseline == 0:
        return 0.0

    return round(
        (optimized - baseline) / baseline * 100,
        2
    )


# ---------------------------------------
# BENCHMARK 1: EMERGENCY SCHEDULING
# ---------------------------------------

def fcfs_scheduling(requests, limit):

    return requests[:limit]


def heap_scheduling(requests, limit):

    queue = [
        (-r["priority_score"], r["id"], r)
        for r in requests
    ]

    heapq.heapify(queue)

    return [
        heapq.heappop(queue)[2]
        for _ in range(min(limit, len(queue)))
    ]


def scheduling_metrics(selected):

    count = len(selected)

    return {
        "selected_requests": count,

        "average_priority": round(
            sum(
                r["priority_score"]
                for r in selected
            ) / count, 2
        ) if count else 0,

        "critical_requests": sum(
            r["severity"] >= 4
            for r in selected
        ),

        "medical_emergencies": sum(
            r["medical_emergency"]
            for r in selected
        )
    }


def benchmark_scheduling(size):

    requests = generate_dataset(size)

    limit = max(1, size // 5)

    fcfs, fcfs_time = timed(
        lambda: fcfs_scheduling(requests, limit)
    )

    priority, priority_time = timed(
        lambda: heap_scheduling(requests, limit)
    )

    baseline = scheduling_metrics(fcfs)
    optimized = scheduling_metrics(priority)

    return {
        "requests": size,
        "selection_limit": limit,

        "fcfs_time_ms": fcfs_time,
        "priority_time_ms": priority_time,

        "fcfs_average_priority":
            baseline["average_priority"],

        "heap_average_priority":
            optimized["average_priority"],

        "priority_improvement_percentage":
            percentage_change(
                baseline["average_priority"],
                optimized["average_priority"]
            ),

        "fcfs_critical_requests":
            baseline["critical_requests"],

        "heap_critical_requests":
            optimized["critical_requests"],

        "fcfs_medical_emergencies":
            baseline["medical_emergencies"],

        "heap_medical_emergencies":
            optimized["medical_emergencies"]
    }


# ---------------------------------------
# BENCHMARK 2: SHELTER ALLOCATION
# ---------------------------------------

def greedy_allocation(requests, shelters):

    capacities = {
        s["id"]: s["capacity"]
        for s in shelters
    }

    allocations = []

    ordered_requests = sorted(
        requests,
        key=lambda r: (
            -r["priority_score"],
            r["id"]
        )
    )

    for request in ordered_requests:

        remaining = request["demand"]

        nearest = sorted(
            shelters,
            key=lambda s: haversine_distance(
                request["latitude"],
                request["longitude"],
                s["latitude"],
                s["longitude"]
            )
        )

        for shelter in nearest:

            shelter_id = shelter["id"]

            quantity = min(
                remaining,
                capacities[shelter_id]
            )

            if quantity <= 0:
                continue

            distance = haversine_distance(
                request["latitude"],
                request["longitude"],
                shelter["latitude"],
                shelter["longitude"]
            )

            allocations.append({
                "request_id": request["id"],
                "shelter_id": shelter_id,
                "allocated_quantity": quantity,
                "distance_km": distance,
                "priority_score":
                    request["priority_score"]
            })

            capacities[shelter_id] -= quantity
            remaining -= quantity

            if remaining == 0:
                break

        if sum(capacities.values()) == 0:
            break

    return allocations


def allocation_metrics(allocations, requests):

    total_demand = sum(
        r["demand"] for r in requests
    )

    allocated = sum(
        a["allocated_quantity"]
        for a in allocations
    )

    person_km = sum(
        a["allocated_quantity"] * a["distance_km"]
        for a in allocations
    )

    weighted_priority = sum(
        a["allocated_quantity"] * a["priority_score"]
        for a in allocations
    )

    return {
        "total_demand": total_demand,
        "allocated_people": allocated,

        "fulfillment_percentage": round(
            allocated / total_demand * 100, 2
        ) if total_demand else 0,

        "total_person_km": round(person_km, 4),

        "average_distance_km": round(
            person_km / allocated, 4
        ) if allocated else 0,

        "average_served_priority": round(
            weighted_priority / allocated, 4
        ) if allocated else 0
    }


def benchmark_allocation(size):

    requests = generate_dataset(size)
    shelters = generate_shelters()

    greedy, greedy_time = timed(
        lambda: greedy_allocation(
            requests, shelters
        )
    )

    optimized, optimized_time = timed(
        lambda: optimize_allocation(
            requests, shelters
        )
    )

    baseline = allocation_metrics(
        greedy, requests
    )

    improved = allocation_metrics(
        optimized, requests
    )

    return {
        "requests": size,
        "shelters": len(shelters),

        "greedy_time_ms": greedy_time,
        "min_cost_flow_time_ms": optimized_time,

        "greedy": baseline,
        "min_cost_flow": improved,

        "distance_reduction_percentage": round(
            -percentage_change(
                baseline["total_person_km"],
                improved["total_person_km"]
            ), 2
        )
    }


# ---------------------------------------
# BENCHMARK 3: VOLUNTEER ROUTING
# ---------------------------------------

def benchmark_routing(size=30):

    rng = random.Random(42)

    depot = {
        "latitude": 26.4499,
        "longitude": 80.3319
    }

    deliveries = [
        {
            "id": i + 1,
            "request_id": i + 1,
            "latitude": 26.4499 + rng.uniform(-0.05, 0.05),
            "longitude": 80.3319 + rng.uniform(-0.05, 0.05),
            "demand": rng.randint(1, 4),
            "priority_score": rng.randint(50, 180)
        }
        for i in range(size)
    ]

    volunteers = [
        {
            "id": i + 1,
            "volunteer_id": i + 1,
            "vehicle_type": "car",
            "capacity": 25,
            "carrying_capacity": 25
        }
        for i in range(8)
    ]

    start = time.perf_counter()

    result = optimize_routes(
        depot, deliveries, volunteers
    )

    optimized_time = round(
        (time.perf_counter() - start) * 1000,
        4
    )

    routes = result["routes"]

    baseline_distance = sum(
        nearest_neighbour_distance(
            depot, route["stops"]
        )
        for route in routes
    )

    optimized_distance = sum(
        route["distance_km"]
        for route in routes
    )

    assigned = sum(
        len(route["stops"])
        for route in routes
    )

    return {
        "deliveries": size,
        "assigned_deliveries": assigned,
        "unassigned_deliveries": size - assigned,
        "routes": len(routes),

        "nearest_neighbour_distance_km":
            round(baseline_distance, 4),

        "optimized_distance_km":
            round(optimized_distance, 4),

        "distance_reduction_percentage":
            round(
                -percentage_change(
                    baseline_distance,
                    optimized_distance
                ), 2
            ),

        "optimization_time_ms": optimized_time
    }


# ---------------------------------------
# SAVE RESULTS
# ---------------------------------------

def save_csv(filename, rows):

    if not rows:
        return

    with open(
        RESULT_DIR / filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def run_all_benchmarks():

    scheduling = []
    allocation = []
    routing = []

    print("\nWINTERRESCUE AI BENCHMARKS\n")

    for size in [500, 1000, 5000, 10000]:

        print(f"Scheduling: {size} requests")

        result = benchmark_scheduling(size)
        scheduling.append(result)

        print(json.dumps(result, indent=2))

    for size in [100, 500, 1000]:

        print(f"\nAllocation: {size} requests")

        result = benchmark_allocation(size)
        allocation.append(result)

        print(json.dumps(result, indent=2))

    for size in [10, 20, 30]:

        print(f"\nRouting: {size} deliveries")

        result = benchmark_routing(size)
        routing.append(result)

        print(json.dumps(result, indent=2))

    results = {
        "mode": "simulation",
        "seed": 42,
        "scheduling": scheduling,
        "allocation": allocation,
        "routing": routing
    }

    with open(
        RESULT_DIR / "benchmark_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(results, file, indent=2)

    save_csv(
        "scheduling_results.csv",
        scheduling
    )

    save_csv(
        "routing_results.csv",
        routing
    )

    print("\nBENCHMARKS COMPLETED")
    print(f"Results saved in: {RESULT_DIR}")

    return results


if __name__ == "__main__":

    run_all_benchmarks()