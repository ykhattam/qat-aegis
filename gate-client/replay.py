"""Single-use request cache for Zervan-Gate tokens (idempotency/replay defence).

Adapted from the prior-art pattern in OpenClause (`idempotency_key`) and
Nomos (nonce-protected single-use Writ). The signed `request_id` is used as the
idempotency key, so no contract change is required on the issuer side.
"""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from typing import Callable


class ReplayCache:
    def __init__(
        self,
        *,
        ttl_seconds: float = 3600.0,
        max_entries: int = 10000,
        now: Callable[[], float] | None = None,
    ) -> None:
        if ttl_seconds <= 0 or max_entries < 1:
            raise ValueError("ttl_seconds must be positive and max_entries >= 1")
        self.ttl = float(ttl_seconds)
        self.max_entries = max_entries
        self._now = now or time.time
        self._seen: OrderedDict[str, float] = OrderedDict()
        self._lock = threading.Lock()

    def consume(self, key: str, now: float | None = None) -> bool:
        """Return True on first use, False on replay. Expired keys are reusable."""
        current = self._now() if now is None else now
        with self._lock:
            self._expire(current)
            if key in self._seen:
                return False
            self._seen[key] = current
            while len(self._seen) > self.max_entries:
                self._seen.popitem(last=False)
            return True

    def _expire(self, current: float) -> None:
        cutoff = current - self.ttl
        while self._seen and next(iter(self._seen.values())) <= cutoff:
            self._seen.popitem(last=False)

    def __len__(self) -> int:
        with self._lock:
            return len(self._seen)
