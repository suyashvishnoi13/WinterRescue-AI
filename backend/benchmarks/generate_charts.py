import json

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


RESULT_DIR = (
    Path(__file__).resolve().parents[1]
    / "benchmark_results"
)


def save_chart(filename):

    plt.tight_layout()

    plt.savefig(
        RESULT_DIR / filename,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()


def main():

    with open(
        RESULT_DIR / "benchmark_results.json",
        encoding="utf-8"
    ) as file:

        results = json.load(file)

    scheduling = results["scheduling"]
    allocation = results["allocation"]
    routing = results["routing"]

    plt.style.use("dark_background")

    # CHART 1: Priority comparison

    x = np.arange(len(scheduling))
    width = 0.35

    plt.figure(figsize=(10, 5))

    plt.bar(
        x - width / 2,
        [r["fcfs_average_priority"] for r in scheduling],
        width,
        label="FCFS",
        color="#64748b"
    )

    plt.bar(
        x + width / 2,
        [r["heap_average_priority"] for r in scheduling],
        width,
        label="Priority Heap",
        color="#22d3ee"
    )

    plt.xticks(
        x,
        [r["requests"] for r in scheduling]
    )

    plt.xlabel("Emergency Requests")
    plt.ylabel("Average Selected Priority")
    plt.title("FCFS vs Priority-Based Scheduling")
    plt.legend()

    save_chart("priority_comparison.png")

    # CHART 2: Critical request selection

    plt.figure(figsize=(10, 5))

    plt.bar(
        x - width / 2,
        [r["fcfs_critical_requests"] for r in scheduling],
        width,
        label="FCFS",
        color="#64748b"
    )

    plt.bar(
        x + width / 2,
        [r["heap_critical_requests"] for r in scheduling],
        width,
        label="Priority Heap",
        color="#22c55e"
    )

    plt.xticks(
        x,
        [r["requests"] for r in scheduling]
    )

    plt.xlabel("Emergency Requests")
    plt.ylabel("Critical Requests Selected")
    plt.title("Critical Emergency Prioritization")
    plt.legend()

    save_chart("critical_requests.png")

    # CHART 3: Scalability

    plt.figure(figsize=(10, 5))

    plt.plot(
        [r["requests"] for r in scheduling],
        [r["priority_time_ms"] for r in scheduling],
        marker="o",
        color="#22d3ee",
        linewidth=2
    )

    plt.xlabel("Number of Requests")
    plt.ylabel("Median Execution Time (ms)")
    plt.title("Priority Scheduling Scalability")
    plt.grid(alpha=0.2)

    save_chart("scalability.png")

    # CHART 4: Allocation comparison

    x = np.arange(len(allocation))

    plt.figure(figsize=(10, 5))

    plt.bar(
        x - width / 2,
        [
            r["greedy"]["average_distance_km"]
            for r in allocation
        ],
        width,
        label="Greedy",
        color="#64748b"
    )

    plt.bar(
        x + width / 2,
        [
            r["min_cost_flow"]["average_distance_km"]
            for r in allocation
        ],
        width,
        label="Min-Cost Max-Flow",
        color="#22d3ee"
    )

    plt.xticks(
        x,
        [r["requests"] for r in allocation]
    )

    plt.xlabel("Emergency Requests")
    plt.ylabel("Average Distance per Person (km)")
    plt.title("Shelter Allocation Comparison")
    plt.legend()

    save_chart("allocation_comparison.png")

    # CHART 5: Routing comparison

    x = np.arange(len(routing))

    plt.figure(figsize=(10, 5))

    plt.bar(
        x - width / 2,
        [
            r["nearest_neighbour_distance_km"]
            for r in routing
        ],
        width,
        label="Nearest Neighbor",
        color="#64748b"
    )

    plt.bar(
        x + width / 2,
        [
            r["optimized_distance_km"]
            for r in routing
        ],
        width,
        label="OR-Tools",
        color="#22c55e"
    )

    plt.xticks(
        x,
        [r["deliveries"] for r in routing]
    )

    plt.xlabel("Delivery Requests")
    plt.ylabel("Total Distance (km)")
    plt.title("Volunteer Route Optimization")
    plt.legend()

    save_chart("routing_comparison.png")

    # CHART 6: API performance

    api_file = RESULT_DIR / "api_results.json"

    if api_file.exists():

        with open(
            api_file,
            encoding="utf-8"
        ) as file:

            api_results = json.load(file)

        valid = [
            r for r in api_results
            if r["average_ms"] is not None
        ]

        plt.figure(figsize=(11, 6))

        plt.barh(
            [r["endpoint"] for r in valid],
            [r["average_ms"] for r in valid],
            color="#22d3ee"
        )

        plt.xlabel("Average Response Time (ms)")
        plt.title("FastAPI Endpoint Performance")

        save_chart("api_performance.png")

    print("BENCHMARK CHARTS GENERATED")


if __name__ == "__main__":

    main()