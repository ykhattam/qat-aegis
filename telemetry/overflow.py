"""Per-source rate limiting with bounded quarantine buffers.

A noisy source is isolated into its own quarantine queue instead of being
allowed to drop events globally. When a queue is full, the oldest quarantined
event is discarded, so a single flood cannot starve other sources.
"""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class IngestResult:
    accepted: bool
    quarantined: bool = False
    dropped: bool = False
    reason: str = ""


class QuarantineBuffer:
    def __init__(
        self,
        *,
        rate_per_sec: float = 100.0,
        queue_size: int = 1000,
        now: Callable[[], float] | None = None,
    ) -> None:
        if rate_per_sec <= 0 or queue_size < 1:
            raise ValueError("rate_per_sec must be positive and queue_size >= 1")
        self.rate = float(rate_per_sec)
        self.capacity = float(rate_per_sec)
        self.queue_size = queue_size
        self._now = now or (lambda: 0.0)
        self._buckets: dict[str, list[float]] = {}
        self._queues: dict[str, deque[tuple[float, Any]]] = defaultdict(deque)
        self.total = 0
        self.accepted = 0
        self.quarantined = 0
        self.dropped = 0

    def ingest(self, source: str, event: Any) -> IngestResult:
        now = self._now()
        bucket = self._buckets.setdefault(source, [self.capacity, now])
        elapsed = max(0.0, now - bucket[1])
        bucket[0] = min(self.capacity, bucket[0] + elapsed * self.rate)
        bucket[1] = now
        self.total += 1

        if bucket[0] >= 1.0:
            bucket[0] -= 1.0
            self.accepted += 1
            return IngestResult(True)

        queue = self._queues[source]
        if len(queue) >= self.queue_size:
            queue.popleft()
            self.dropped += 1
        queue.append((now, event))
        self.quarantined += 1
        return IngestResult(False, quarantined=True, reason="rate_limit")

    def drain(self, source: str) -> list[Any]:
        """Release a source's quarantined events for later deterministic processing."""
        queue = self._queues.get(source)
        if not queue:
            return []
        events = [event for _timestamp, event in queue]
        queue.clear()
        return events

    def drop_rate(self) -> float:
        return self.dropped / self.total if self.total else 0.0

    def stats(self) -> dict[str, int | float]:
        return {
            "total": self.total,
            "accepted": self.accepted,
            "quarantined": self.quarantined,
            "dropped": self.dropped,
            "drop_rate": self.drop_rate(),
        }
