import json

from pathlib import Path

from fastapi import APIRouter, HTTPException


router = APIRouter(
    prefix="/api/benchmark",
    tags=["Performance Benchmarks"]
)


RESULT_DIR = (
    Path(__file__).resolve().parents[2]
    / "benchmark_results"
)


@router.get("/results")
def benchmark_results():

    file = RESULT_DIR / "benchmark_results.json"

    if not file.exists():

        raise HTTPException(
            status_code=404,
            detail="Run benchmarks first"
        )

    with open(file, encoding="utf-8") as f:

        return json.load(f)


@router.get("/api-performance")
def api_performance():

    file = RESULT_DIR / "api_results.json"

    if not file.exists():

        raise HTTPException(
            status_code=404,
            detail="Run API benchmarks first"
        )

    with open(file, encoding="utf-8") as f:

        return json.load(f)