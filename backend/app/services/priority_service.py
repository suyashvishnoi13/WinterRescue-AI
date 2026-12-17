from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import EmergencyRequest
from app.algorithms.priority_queue import (
    EmergencyPriorityQueue,
    calculate_priority
)


def serialize_request(request, score):
    return {
        "id": request.id,
        "name": request.name,
        "severity": request.severity,
        "priority_score": score,
        "people_count": request.people_count,
        "resource_type": request.resource_type,
        "medical_emergency": request.medical_emergency,
        "has_children": request.has_children,
        "has_elderly": request.has_elderly,
        "latitude": request.latitude,
        "longitude": request.longitude,
        "status": request.status,
        "created_at": request.created_at.isoformat()
    }


def get_priority_queue(db: Session, limit=500):
    requests = db.query(EmergencyRequest).filter_by(
        status="pending"
    ).all()

    now = datetime.now(timezone.utc)

    queue = EmergencyPriorityQueue()
    queue.build(requests, now)

    results = []

    while not queue.is_empty() and len(results) < limit:
        request, score = queue.pop()

        results.append(
            serialize_request(request, score)
        )

    return results


def refresh_priorities(db: Session):
    requests = db.query(EmergencyRequest).filter_by(
        status="pending"
    ).all()

    now = datetime.now(timezone.utc)

    try:
        for request in requests:
            request.priority_score = calculate_priority(
                request, now
            )

        db.commit()

        return {
            "status": "success",
            "updated_requests": len(requests)
        }

    except Exception:
        db.rollback()
        raise


def compare_scheduling(db: Session, limit=100):
    requests = db.query(EmergencyRequest).filter_by(
        status="pending"
    ).order_by(
        EmergencyRequest.created_at.asc(),
        EmergencyRequest.id.asc()
    ).all()

    now = datetime.now(timezone.utc)

    fcfs = [
        (request, calculate_priority(request, now))
        for request in requests[:limit]
    ]

    queue = EmergencyPriorityQueue()
    queue.build(requests, now)

    priority = []

    while not queue.is_empty() and len(priority) < limit:
        priority.append(queue.pop())

    def metrics(items):
        count = len(items)

        return {
            "selected_requests": count,
            "critical_requests": sum(
                request.severity == 5
                for request, score in items
            ),
            "medical_emergencies": sum(
                request.medical_emergency
                for request, score in items
            ),
            "vulnerable_requests": sum(
                request.has_children or request.has_elderly
                for request, score in items
            ),
            "people_affected": sum(
                request.people_count
                for request, score in items
            ),
            "average_priority_score": round(
                sum(score for request, score in items)
                / max(count, 1),
                2
            )
        }

    return {
        "mode": "simulation",
        "selection_limit": limit,
        "fcfs": metrics(fcfs),
        "priority_heap": metrics(priority)
    }