from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.algorithms.priority_queue import (
    EmergencyPriorityQueue,
    calculate_priority
)

NOW = datetime(2026, 12, 17, 18, tzinfo=timezone.utc)


def make_request(
    id=1,
    severity=1,
    medical=False,
    elderly=False,
    children=False,
    people=1,
    waiting=0
):
    return SimpleNamespace(
        id=id,
        severity=severity,
        medical_emergency=medical,
        has_elderly=elderly,
        has_children=children,
        people_count=people,
        created_at=NOW - timedelta(minutes=waiting)
    )


def test_priority_score():
    request = make_request(
        severity=5,
        medical=True,
        elderly=True,
        children=True,
        people=4,
        waiting=30
    )

    assert calculate_priority(request, NOW) == 206


def test_medical_priority():
    normal = make_request()
    medical = make_request(medical=True)

    assert calculate_priority(medical, NOW) > calculate_priority(normal, NOW)


def test_waiting_time_priority():
    recent = make_request(waiting=0)
    older = make_request(waiting=120)

    assert calculate_priority(older, NOW) > calculate_priority(recent, NOW)


def test_heap_order():
    queue = EmergencyPriorityQueue()

    queue.push(make_request(id=1, severity=1), NOW)
    queue.push(make_request(id=2, severity=5), NOW)
    queue.push(make_request(id=3, severity=3), NOW)

    assert queue.pop()[0].id == 2
    assert queue.pop()[0].id == 3
    assert queue.pop()[0].id == 1


def test_empty_heap():
    queue = EmergencyPriorityQueue()

    assert queue.is_empty()
    assert queue.pop() is None
    assert queue.peek() is None


def test_heap_build():
    requests = [
        make_request(id=i, severity=(i % 5) + 1)
        for i in range(1, 501)
    ]

    queue = EmergencyPriorityQueue()
    queue.build(requests, NOW)

    assert queue.size() == 500

    scores = []

    while not queue.is_empty():
        _, score = queue.pop()
        scores.append(score)

    assert scores == sorted(scores, reverse=True)


def test_tie_breaking():
    queue = EmergencyPriorityQueue()

    queue.push(make_request(id=2), NOW)
    queue.push(make_request(id=1), NOW)

    assert queue.pop()[0].id == 1


def test_peek():
    queue = EmergencyPriorityQueue()

    queue.push(make_request(id=1, severity=5), NOW)

    assert queue.peek()[0].id == 1
    assert queue.size() == 1