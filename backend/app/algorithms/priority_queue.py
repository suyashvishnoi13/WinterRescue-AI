import heapq
from datetime import datetime, timezone


def normalize_time(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def calculate_priority(request, now=None):
    now = normalize_time(now or datetime.now(timezone.utc))
    created_at = normalize_time(request.created_at)

    waiting_minutes = max(
        0,
        (now - created_at).total_seconds() / 60
    )

    score = request.severity * 20

    if request.medical_emergency:
        score += 50

    if request.has_elderly:
        score += 25

    if request.has_children:
        score += 20

    score += request.people_count * 2
    score += int(waiting_minutes // 10)

    return score


class EmergencyPriorityQueue:

    def __init__(self):
        self.heap = []

    def push(self, request, now=None):
        score = calculate_priority(request, now)

        heapq.heappush(
            self.heap,
            (
                -score,
                normalize_time(request.created_at).timestamp(),
                request.id,
                request
            )
        )

    def build(self, requests, now=None):
        now = now or datetime.now(timezone.utc)

        self.heap = [
            (
                -calculate_priority(request, now),
                normalize_time(request.created_at).timestamp(),
                request.id,
                request
            )
            for request in requests
        ]

        heapq.heapify(self.heap)

    def pop(self):
        if not self.heap:
            return None

        score, _, _, request = heapq.heappop(self.heap)

        return request, -score

    def peek(self):
        if not self.heap:
            return None

        score, _, _, request = self.heap[0]

        return request, -score

    def size(self):
        return len(self.heap)

    def is_empty(self):
        return len(self.heap) == 0