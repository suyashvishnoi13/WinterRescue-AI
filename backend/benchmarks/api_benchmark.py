import json
import math
import statistics
import time

from pathlib import Path

import httpx


BASE_URL = "http://127.0.0.1:8000"

RESULT_DIR = (
    Path(__file__).resolve().parents[1]
    / "benchmark_results"
)

RESULT_DIR.mkdir(exist_ok=True)


ENDPOINTS = [
    "/api/health",
    "/api/dashboard/overview",
    "/api/inventory/summary",
    "/api/priority/queue",
    "/api/priority/compare",
    "/api/simulation/stats",
    "/api/agent/health"
]


def benchmark_endpoint(client, endpoint, repeats=20):

    durations = []
    failures = 0

    for _ in range(repeats):

        start = time.perf_counter()

        try:

            response = client.get(
                BASE_URL + endpoint
            )

            response.raise_for_status()

            durations.append(
                (time.perf_counter() - start)
                * 1000
            )

        except httpx.HTTPError:

            failures += 1

    durations.sort()

    return {
        "endpoint": endpoint,
        "total_requests": repeats,
        "successful_requests": len(durations),
        "failed_requests": failures,

        "average_ms": round(
            statistics.mean(durations), 2
        ) if durations else None,

        "median_ms": round(
            statistics.median(durations), 2
        ) if durations else None,

        "p95_ms": round(
            durations[
                math.ceil(0.95 * len(durations)) - 1
            ], 2
        ) if durations else None,

        "max_ms": round(
            max(durations), 2
        ) if durations else None,

        "success_rate_percentage": round(
            len(durations) / repeats * 100,
            2
        )
    }


def main():

    results = []

    with httpx.Client(timeout=60) as client:

        for endpoint in ENDPOINTS:

            print(f"\nBenchmarking {endpoint}")

            result = benchmark_endpoint(
                client, endpoint
            )

            results.append(result)

            print(json.dumps(result, indent=2))

    with open(
        RESULT_DIR / "api_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(results, file, indent=2)

    print("\nAPI BENCHMARK COMPLETED")


if __name__ == "__main__":

    main()