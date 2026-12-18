
# ❄️ WinterRescue AI

### Intelligent Cold Wave Emergency Resource Allocation System

**WeMakeDevs Winter Hacks 2026 × AWS Builder Center**

An AI-powered emergency management platform combining intelligent resource allocation, mathematical optimization, geospatial visualization and AWS Strands Agents to support cold-wave emergency response.

---

## Problem Statement

During severe winter conditions, vulnerable communities face shortages of shelter, blankets, food and medical supplies.

Traditional emergency response systems can suffer from:

- Inefficient resource distribution
- Delayed identification of critical emergencies
- Limited visibility into shelter capacity
- Unoptimized volunteer delivery routes
- Fragmented emergency information
- Manual decision-making

WinterRescue AI addresses these challenges through a centralized, intelligent emergency management platform.

## Proposed Solution

WinterRescue AI connects citizens, emergency administrators, shelters and volunteers through a unified system.

It combines deterministic optimization algorithms with an AI-powered decision-support assistant to prioritize emergencies, allocate limited resources and optimize volunteer routes.

## Key Features

### Citizen Emergency Portal

- Submit emergency assistance requests
- Request shelter, blankets, food or medical supplies
- Provide geographic location
- Identify vulnerable individuals
- Receive a unique tracking ID
- Track allocation status

### Emergency Command Dashboard

- Automatically refreshed emergency statistics
- Incoming emergency request monitoring
- Severity-based filtering
- Interactive geographic visualization
- Resource shortage alerts
- Shelter and volunteer monitoring
- Allocation analytics

### Intelligent Priority Scheduling

A heap-based priority scheduling algorithm considers:

- Emergency severity
- Medical emergencies
- Elderly individuals
- Children
- Number of affected people
- Waiting duration

High-priority requests receive greater consideration during resource allocation.

### Optimized Shelter Allocation

Uses Google OR-Tools Min-Cost Max-Flow optimization to:

- Respect shelter capacity constraints
- Maximize allocated shelter spaces
- Consider emergency priorities
- Reduce geographic allocation distances
- Handle limited resource availability

### Volunteer Route Optimization

Implements the Capacitated Vehicle Routing Problem (CVRP) using Google OR-Tools.

- Vehicle carrying capacity constraints
- Multiple delivery stops
- Priority-aware delivery selection
- Geographic distance optimization
- Comparison against nearest-neighbor routing

### Resource Inventory Management

- Blanket, food and medical supply tracking
- Inventory restocking
- Automatic resource allocation
- Shortage detection
- Transaction-based concurrency control
- Duplicate allocation prevention

### Administrative Controls

- Register shelters
- Update shelter capacity
- Register volunteers
- Manage volunteer availability
- Restock emergency supplies
- Submit and track emergency requests

### AWS-Powered AI Assistant

An intelligent decision-support assistant built using the AWS Strands Agents SDK.

The assistant accesses application data through specialized tools instead of relying exclusively on language-model knowledge.

---

## AWS Integration

### AWS Strands Agents SDK

WinterRescue AI uses the open-source AWS Strands Agents SDK to implement an agentic emergency management assistant.

The agent integrates eight specialized tools:

| Tool | Purpose |
|---|---|
| get_emergency_statistics | Analyze emergency statistics |
| get_inventory_status | Monitor resource availability |
| get_shelter_status | Analyze shelter capacity |
| get_critical_requests | Identify critical emergencies |
| get_volunteer_status | Check volunteer availability |
| preview_shelter_allocation | Preview optimized allocations |
| analyze_delivery_routes | Analyze volunteer routes |
| get_situation_report | Generate emergency reports |

### Model Integration

- AWS Strands Agents SDK
- Ollama model provider
- Qwen 2.5 1.5B
- Python-based tool calling
- Tool execution tracing
- Database-grounded context

The agent operates locally without requiring paid cloud inference.

Actual tool invocation was verified through execution traces, including successful calls to the volunteer statistics tool.

The assistant is read-only and does not autonomously dispatch volunteers or modify resource allocations.

---

## System Architecture

```mermaid
flowchart TD
    A[Citizen Emergency Portal] --> C[FastAPI REST API]
    B[Emergency Command Dashboard] --> C
    C --> D[Emergency Management Services]
    D --> E[Priority Heap]
    D --> F[Min-Cost Max-Flow]
    D --> G[Vehicle Route Optimization]
    D --> H[Inventory Management]
    D --> I[(SQLite Database)]
    C --> J[AWS Strands Agent]
    J --> K[Eight Specialized Tools]
    K --> D
    K --> I
    J --> L[Ollama - Qwen 2.5]
    B --> M[Leaflet and OpenStreetMap]
    B --> N[Analytics and Charts]
```

## Application Screenshots

### Admin Panel

![admin-panel](docs/screenshots/admin-panel.png)

### Ai Assistant

![ai-assistant](docs/screenshots/ai-assistant.png)

### Citizen Portal

![citizen-portal](docs/screenshots/citizen-portal.png)

### Dashboard

![dashboard](docs/screenshots/dashboard.png)

### Emergency Map

![emergency-map](docs/screenshots/emergency-map.png)

### Incoming Requests

![incoming-requests](docs/screenshots/incoming-requests.png)

### Priority Queue

![priority-queue](docs/screenshots/priority-queue.png)

### Route Optimization

![route-optimization](docs/screenshots/route-optimization.png)

## Additional Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [Performance Benchmarks](docs/BENCHMARKS.md)

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| Agentic AI | AWS Strands Agents SDK |
| Language Model | Ollama, Qwen 2.5 |
| Optimization | Google OR-Tools |
| Algorithms | Priority Heap, Min-Cost Max-Flow, CVRP |
| Maps | Leaflet, OpenStreetMap |
| Visualization | Recharts, Matplotlib |
| Testing | Pytest |
| Version Control | Git, GitHub |

---

## Performance Benchmarks

All results were obtained using synthetic emergency datasets in a local development environment.

| Benchmark | Observed Result |
|---|---|
| Priority scheduling improvement | Up to 72.54% higher average selected priority |
| Critical requests selected | 87 vs 31 using FCFS, for 500 requests |
| Shelter allocation distance reduction | Up to 28.04% |
| Volunteer route distance reduction | Up to 19.32% |
| Scheduling scalability | 10,000 requests |
| Heap scheduling runtime at 10,000 requests | Approximately 10.05 ms |
| Sequential API requests | 140/140 successful |
| Automated backend tests | 77/77 passed |
| Frontend production build | Successful |

### Priority Scheduling

![Priority Comparison](backend/benchmark_results/priority_comparison.png)

### Critical Emergency Selection

![Critical Requests](backend/benchmark_results/critical_requests.png)

### Algorithm Scalability

![Scalability](backend/benchmark_results/scalability.png)

### Shelter Allocation Optimization

![Allocation Comparison](backend/benchmark_results/allocation_comparison.png)

### Volunteer Route Optimization

![Routing Comparison](backend/benchmark_results/routing_comparison.png)

### API Performance

![API Performance](backend/benchmark_results/api_performance.png)

These benchmarks demonstrate prototype behavior under controlled conditions and are not production-scale performance guarantees.

---

## Simulation Results

A reproducible emergency simulation was generated using seed 42.

| Parameter | Value |
|---|---:|
| Emergency requests | 500 |
| Affected people | 1,771 |
| Shelters | 20 |
| Volunteers | 50 |
| Initial shelter capacity | 543 |
| Initial inventory units | 1,750 |
| Fully allocated requests | 441 |
| Pending requests | 59 |
| Request allocation rate | 88.2% |

### Resource Allocation

- 543 shelter spaces allocated
- 1,023 inventory units allocated
- 100% fulfillment of simulated non-shelter resource demand in this run

### Remaining Inventory

| Resource | Available Units |
|---|---:|
| Blankets | 22 |
| Food | 251 |
| Medical supplies | 454 |
| Total | 727 |

Allocation represents resource reservation in the simulation, not confirmed physical delivery.

---

## Project Structure

```text
WinterRescue-AI/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── algorithms/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── database.py
│   │   └── main.py
│   ├── benchmarks/
│   ├── benchmark_results/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
├── docs/
├── .gitignore
└── README.md
```

---

## Installation and Setup

### Prerequisites

- Python 3.10
- Node.js compatible with Vite 8
- npm
- Git
- Ollama

### 1. Clone the Repository

```bash
git clone https://github.com/suyashvishnoi13/WinterRescue-AI.git
cd WinterRescue-AI
```

### 2. Backend Setup

```bash
cd backend

python -m venv venv
```

Windows Git Bash:

```bash
source venv/Scripts/activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt

cp .env.example .env
```

### 3. Configure Ollama

Install Ollama from https://ollama.com/

Download the model:

```bash
ollama pull qwen2.5:1.5b
```

Start Ollama if it is not already running:

```bash
ollama serve
```

### 4. Start the Backend

From the backend directory:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Backend:

http://localhost:8000

Swagger API documentation:

http://localhost:8000/docs

### 5. Start the Frontend

Open another terminal from the repository root:

```bash
cd frontend

npm ci

npm run dev
```

Emergency command dashboard:

http://localhost:5173

Citizen emergency portal:

http://localhost:5173/emergency

### 6. Generate Simulation Data

Open the dashboard and select Reset Simulation under Simulation Controls.

Alternatively:

```bash
curl -X POST "http://localhost:8000/api/simulation/generate?requests=500&shelters=20&volunteers=50&seed=42"
```

Simulation reset replaces existing demonstration records.

---

## Running Tests

From the backend directory with the virtual environment activated:

```bash
python -m pytest -q
```

Latest verified result:

```text
77 passed, 4 warnings
```

Frontend production build:

```bash
cd frontend
npm run build
```

---

## Running Benchmarks

From the backend directory:

```bash
python -m benchmarks.run_benchmarks
```

With the backend server running:

```bash
python -m benchmarks.api_benchmark
```

Generate benchmark visualizations:

```bash
python -m benchmarks.generate_charts
```

Results are stored in `backend/benchmark_results/`.

---

## Social Impact

WinterRescue AI demonstrates how intelligent optimization and agentic AI can support:

- Faster identification of vulnerable individuals
- More efficient emergency resource distribution
- Better utilization of limited shelter capacity
- Improved coordination between shelters and volunteers
- Reduced unnecessary travel
- Data-driven emergency response decisions

## Future Improvements

- Secure role-based authentication
- Cloud deployment and distributed databases
- Road-network-based route optimization
- Multilingual emergency assistance
- Weather forecasting integration
- Real-time notifications
- Verified delivery confirmation
- Comprehensive AI accuracy evaluation

## Limitations

- Built as a hackathon research and demonstration prototype.
- Uses synthetic emergency data.
- Administrative access is unrestricted in the local demo.
- Geographic routing distances are approximations, not road distances.
- Dashboard updates use periodic polling.
- AI-generated responses may contain errors.
- Automated tests do not comprehensively cover the latest frontend and administrative workflows.
- AWS Strands Agents is used locally; no managed AWS cloud service is required.
- Not intended for real emergency response without further validation and security improvements.

## Author

**Suyash Vishnoi**

B.Tech Computer Science and Engineering

Jaypee Institute of Information Technology

- GitHub: https://github.com/suyashvishnoi13
- LinkedIn: https://www.linkedin.com/in/suyash-vishnoi-a98179343/

---

Built for **WeMakeDevs Winter Hacks 2026 × AWS Builder Center**.

Technology for a warmer, safer and more coordinated tomorrow.
