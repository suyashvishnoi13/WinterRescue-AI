
# WinterRescue AI — System Architecture

## 1. Architecture Overview

WinterRescue AI follows a modular, layered architecture that separates user interfaces, REST APIs, business logic, optimization algorithms, AI agents and database operations.

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[Citizen Portal] --> C[FastAPI REST API]
    B[Admin Dashboard] --> C

    subgraph Frontend
        A
        B
        M[Leaflet Maps]
        N[Recharts Analytics]
    end

    B --> M
    B --> N

    subgraph Backend
        C --> D[Emergency Services]
        C --> E[Inventory Services]
        C --> F[Allocation Services]
        C --> G[Routing Services]
        C --> H[AWS Strands Agent]
    end

    subgraph Optimization Engine
        D --> P[Priority Heap]
        F --> Q[Min-Cost Max-Flow]
        G --> R[Capacitated Vehicle Routing]
    end

    D --> DB[(SQLite Database)]
    E --> DB
    F --> DB
    G --> DB

    H --> T[Eight Read-Only Agent Tools]
    H --> L[Ollama Qwen 2.5]
    T --> DB
    T --> F
    T --> G
```

## 3. Emergency Request Lifecycle

```mermaid
sequenceDiagram
    participant Citizen
    participant API as FastAPI
    participant DB as SQLite
    participant Admin
    participant Engine as Optimization Engine

    Citizen->>API: Submit emergency request
    API->>API: Calculate priority score
    API->>DB: Save pending request
    API-->>Citizen: Return tracking ID

    Admin->>API: Fetch dashboard data
    API->>DB: Retrieve incoming requests
    API-->>Admin: Display emergency statistics

    Admin->>API: Trigger resource allocation
    API->>Engine: Optimize resource distribution
    Engine->>DB: Save allocations
    API-->>Admin: Return allocation results

    Citizen->>API: Track request status
    API->>DB: Retrieve current status
    API-->>Citizen: Display allocation status
```

## 4. Database Design

```mermaid
erDiagram
    EMERGENCY_REQUEST ||--o{ ALLOCATION : receives
    SHELTER ||--o{ ALLOCATION : provides
    SHELTER ||--o{ INVENTORY : contains
    VOLUNTEER o|--o{ ALLOCATION : associated_with

    EMERGENCY_REQUEST {
        int id PK
        string name
        float latitude
        float longitude
        int severity
        int people_count
        float priority_score
        string resource_type
        string status
    }

    SHELTER {
        int id PK
        string name
        int total_capacity
        int available_capacity
        boolean is_active
    }

    INVENTORY {
        int id PK
        int shelter_id FK
        string resource_type
        int quantity
    }

    VOLUNTEER {
        int id PK
        string name
        string vehicle_type
        int carrying_capacity
        boolean is_available
    }

    ALLOCATION {
        int id PK
        int request_id FK
        int shelter_id FK
        int volunteer_id FK
        int allocated_quantity
        float distance_km
        string status
    }
```

This diagram presents the principal entities and selected attributes.

## 5. Optimization Algorithms

### Priority Scheduling

A max-priority scheduling mechanism implemented using Python's heap-based data structure.

Priority score:

    Severity × 20
    + Medical emergency × 50
    + Elderly presence × 25
    + Children presence × 20
    + People count × 2
    + Waiting-time bonus

Heap construction: O(n)

Individual insertion and extraction: O(log n)

### Shelter Allocation

Google OR-Tools Min-Cost Max-Flow assigns shelter capacity while considering emergency priority and geographic distance.

Constraints:

- Available shelter capacity
- Remaining emergency demand
- Active shelter availability
- Maximum feasible resource allocation

### Volunteer Routing

Google OR-Tools solves a capacitated vehicle routing problem using:

- Vehicle carrying capacities
- Delivery demands
- Geographic distance matrix
- Priority-aware penalties for unassigned stops

Routes are planning recommendations and are not confirmed dispatches.

### Inventory Allocation

Priority-based greedy allocation distributes supplies from nearby active shelters.

SQLite transactions protect inventory updates against concurrent allocation and restocking operations.

## 6. AWS Strands Agent Architecture

```mermaid
flowchart LR
    A[Administrator Question] --> B[FastAPI Agent Endpoint]
    B --> C[AWS Strands Agent]
    C <--> D[Ollama Qwen 2.5 1.5B]
    C --> E[Specialized Agent Tools]
    E --> F[(SQLite Database)]
    F --> E
    E --> C
    C --> G[Tool Execution Trace]
    C --> H[Grounded AI Response]
    H --> I[Dashboard AI Assistant]
```

The AWS Strands Agents SDK manages agent orchestration and tool calling.

Ollama provides local model inference.

The agent has eight specialized tools covering emergency statistics, inventory, shelter capacity, critical requests, volunteer availability, allocation previews, routing analysis and situation reports.

The assistant is read-only.

## 7. API Architecture

| API Group | Responsibility |
|---|---|
| /api/requests | Emergency requests |
| /api/shelters | Shelter management |
| /api/volunteers | Volunteer management |
| /api/simulation | Synthetic data generation |
| /api/priority | Priority scheduling |
| /api/allocation | Shelter allocation |
| /api/inventory | Resource inventory |
| /api/routing | Volunteer route optimization |
| /api/agent | AWS Strands AI assistant |
| /api/dashboard | Dashboard statistics |
| /api/admin | Administrative operations |
| /api/benchmark | Performance results |

## 8. Engineering Decisions

| Decision | Reason |
|---|---|
| FastAPI | Typed REST APIs and automatic documentation |
| SQLite | Lightweight local persistence |
| React | Component-based interactive interfaces |
| Priority Heap | Efficient emergency prioritization |
| Google OR-Tools | Constraint-based mathematical optimization |
| AWS Strands | Agent orchestration and tool integration |
| Ollama | Local inference without paid cloud services |
| Leaflet | Interactive geographic visualization |
| Periodic polling | Simple dashboard synchronization |

## 9. Current Limitations

- Synthetic data only.
- No production authentication or authorization.
- Local execution rather than managed AWS deployment.
- Geographic distances rather than actual road-network distances.
- Volunteer route plans are not persisted as confirmed dispatches.
- Resource allocation does not confirm physical delivery.
- AI responses require human verification.

## 10. Future Scalability

Potential production architecture improvements include:

- Amazon EC2 or ECS for backend hosting
- Amazon RDS for persistent relational storage
- Amazon SQS for asynchronous emergency processing
- Amazon Bedrock for managed model inference
- Amazon Cognito for secure authentication
- Amazon CloudWatch for monitoring

These AWS cloud services are proposed future improvements and are not implemented in the current prototype.
