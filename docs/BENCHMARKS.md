
# WinterRescue AI — Performance Benchmarks

## 1. Evaluation Overview

WinterRescue AI was evaluated using reproducible synthetic emergency datasets to measure algorithm efficiency, resource allocation quality, routing performance and API responsiveness.

All experiments were conducted in a local development environment using seed 42.

## 2. Key Results

| Metric | Observed Result |
|---|---:|
| Maximum priority score improvement | 72.54% |
| Maximum shelter allocation distance reduction | 28.04% |
| Maximum volunteer routing distance reduction | 19.32% |
| Largest scheduling dataset | 10,000 requests |
| Successful sequential API requests | 140/140 |
| Automated backend tests | 77/77 |
| Frontend production build | Successful |

## 3. Priority Scheduling

### Objective

Compare First-Come, First-Served (FCFS) scheduling against heap-based emergency prioritization.

Both approaches select 20% of the available requests.

### Results

| Requests | FCFS Average Priority | Heap Average Priority | Improvement |
|---:|---:|---:|---:|
| 500 | 82.05 | 141.57 | 72.54% |
| 1,000 | 85.69 | 136.59 | 59.40% |
| 5,000 | 84.86 | 136.72 | 61.11% |
| 10,000 | 84.90 | 137.29 | 61.71% |

![Priority Comparison](../backend/benchmark_results/priority_comparison.png)

### Critical Emergency Selection

| Requests | FCFS | Priority Heap |
|---:|---:|---:|
| 500 | 31 | 87 |
| 1,000 | 73 | 160 |
| 5,000 | 383 | 805 |
| 10,000 | 786 | 1,666 |

![Critical Requests](../backend/benchmark_results/critical_requests.png)

### Medical Emergency Selection

| Requests | FCFS | Priority Heap |
|---:|---:|---:|
| 500 | 8 | 36 |
| 1,000 | 18 | 68 |
| 5,000 | 94 | 354 |
| 10,000 | 187 | 688 |

### Scalability

| Requests | Heap Scheduling Time |
|---:|---:|
| 500 | 0.251 ms |
| 1,000 | 0.811 ms |
| 5,000 | 5.258 ms |
| 10,000 | 10.047 ms |

![Scalability](../backend/benchmark_results/scalability.png)

### Interpretation

Priority scheduling selects more critical and medical emergencies than FCFS at the cost of additional computation.

The scheduling benchmark uses a standalone implementation of the heap strategy with synthetic priority scores.

It does not measure real-world emergency response times.

## 4. Shelter Allocation Optimization

### Objective

Compare priority-based greedy allocation against Google OR-Tools Min-Cost Max-Flow optimization.

### Results

| Requests | Greedy Average Distance | Optimized Average Distance | Reduction |
|---:|---:|---:|---:|
| 100 | 1.9332 km | 1.7690 km | 8.50% |
| 500 | 3.7882 km | 2.7260 km | 28.04% |
| 1,000 | 3.6099 km | 2.6135 km | 27.60% |

![Allocation Comparison](../backend/benchmark_results/allocation_comparison.png)

### Resource Fulfillment

| Requests | Total Demand | Greedy Allocation | Optimized Allocation |
|---:|---:|---:|---:|
| 100 | 360 | 360 | 360 |
| 500 | 1,776 | 550 | 550 |
| 1,000 | 3,535 | 550 | 550 |

### Execution Time

| Requests | Greedy | Min-Cost Max-Flow |
|---:|---:|---:|
| 100 | 6.22 ms | 25.84 ms |
| 500 | 12.69 ms | 109.47 ms |
| 1,000 | 15.82 ms | 214.13 ms |

### Interpretation

Min-Cost Max-Flow reduced average allocation distances while maintaining the same allocated resource quantity.

The optimization required additional computation and produced a small reduction in average served priority in capacity-constrained experiments.

This demonstrates the trade-off between computational cost, emergency priority and geographic efficiency.

## 5. Volunteer Route Optimization

### Objective

Compare capacitated vehicle routing against nearest-neighbor routing for the same assigned delivery stops.

### Results

| Deliveries | Nearest Neighbor | Optimized Distance | Reduction |
|---:|---:|---:|---:|
| 10 | 41.896 km | 36.740 km | 12.31% |
| 20 | 61.262 km | 49.425 km | 19.32% |
| 30 | 60.369 km | 55.398 km | 8.23% |

![Routing Comparison](../backend/benchmark_results/routing_comparison.png)

### Execution Time

| Deliveries | Routes | Assigned | Optimization Time |
|---:|---:|---:|---:|
| 10 | 1 | 10 | 2.114 seconds |
| 20 | 2 | 20 | 2.006 seconds |
| 30 | 3 | 30 | 2.011 seconds |

All delivery stops were assigned in these benchmark scenarios.

Distances are geographic approximations rather than actual road-network distances.

## 6. API Performance

Seven API endpoints were evaluated using 20 sequential requests per endpoint.

| Endpoint | Average Response Time |
|---|---:|
| /api/health | 18.81 ms |
| /api/dashboard/overview | 78.56 ms |
| /api/inventory/summary | 13.87 ms |
| /api/priority/queue | 26.72 ms |
| /api/priority/compare | 19.09 ms |
| /api/simulation/stats | 24.36 ms |
| /api/agent/health | 75.87 ms |

![API Performance](../backend/benchmark_results/api_performance.png)

### Summary

- Total requests: 140
- Successful requests: 140
- Failed requests: 0
- Observed success rate: 100%
- Overall average response time: approximately 36.75 ms

These were sequential local API tests, not concurrent production load tests.

The agent health endpoint measures model availability, not language-model inference latency.

## 7. AWS Strands Agent Verification

The AI assistant was evaluated through live requests to the locally running AWS Strands Agent.

### Configuration

- Framework: AWS Strands Agents SDK
- Model provider: Ollama
- Model: Qwen 2.5 1.5B
- Specialized tools: 8
- Agent permissions: Read-only

### Verified Tool Execution

The get_volunteer_status tool was successfully invoked during a live agent request.

| Metric | Observed Value |
|---|---:|
| Tool calls | 1 |
| Successful executions | 1 |
| Failed executions | 0 |
| Available volunteers reported | 50 |
| Agent response time | 24.54 seconds |

This verifies actual agent tool invocation rather than only static prompt-based responses.

It does not establish comprehensive AI accuracy or reliability.

## 8. Integrated Simulation Results

| Parameter | Value |
|---|---:|
| Emergency requests | 500 |
| Affected people | 1,771 |
| Shelters | 20 |
| Volunteers | 50 |
| Initial shelter capacity | 543 |
| Initial inventory | 1,750 units |
| Fully allocated requests | 441 |
| Pending requests | 59 |
| Request allocation rate | 88.2% |

### Shelter Allocation

| Metric | Value |
|---|---:|
| Shelter requests | 203 |
| Total shelter demand | 748 |
| Allocated shelter spaces | 543 |
| Unfulfilled demand | 205 |
| Fulfillment rate | 72.59% |

### Inventory Allocation

| Metric | Value |
|---|---:|
| Non-shelter requests | 297 |
| Total resource demand | 1,023 |
| Allocated units | 1,023 |
| Unfulfilled demand | 0 |
| Fulfillment rate | 100% |

### Remaining Inventory

| Resource | Units |
|---|---:|
| Blankets | 22 |
| Food | 251 |
| Medical supplies | 454 |
| Total | 727 |

Allocation represents reservation of resources in a simulated environment, not confirmed delivery.

## 9. Automated Testing

Latest verified backend test result:

    77 passed, 4 warnings in 29.44s

Test coverage includes:

- REST API functionality
- Simulation generation
- Priority scheduling
- Shelter allocation
- Volunteer routing
- Inventory management
- Concurrent inventory operations
- AI agent integration
- Benchmark functionality

The latest frontend production build also completed successfully.

Dedicated automated tests for the latest administrative and citizen portal workflows remain future work.

## 10. Reproducing Benchmarks

Activate the backend Python virtual environment.

Run algorithm benchmarks:

```bash
python -m benchmarks.run_benchmarks
```

Start the backend server in a separate terminal:

```bash
python -m uvicorn app.main:app --port 8000
```

Run API benchmarks:

```bash
python -m benchmarks.api_benchmark
```

Generate charts:

```bash
python -m benchmarks.generate_charts
```

## 11. Raw Benchmark Data

- [Complete benchmark results](../backend/benchmark_results/benchmark_results.json)
- [API performance results](../backend/benchmark_results/api_results.json)
- [Scheduling CSV](../backend/benchmark_results/scheduling_results.csv)
- [Routing CSV](../backend/benchmark_results/routing_results.csv)

## 12. Evaluation Limitations

- Synthetic datasets rather than real emergency records.
- Local hardware and execution environment.
- No distributed or concurrent API load testing.
- Geographic rather than road-network distances.
- Limited language-model accuracy evaluation.
- No measurement of actual lives saved or physical deliveries.
- Results may vary with hardware and dataset characteristics.

## 13. Conclusion

WinterRescue AI demonstrates how deterministic optimization algorithms and AWS Strands agentic AI can be combined to support emergency resource management.

The experiments show measurable improvements in priority selection, geographic allocation efficiency and volunteer route planning under controlled simulation conditions.
