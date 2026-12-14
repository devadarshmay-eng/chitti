"""Thread-safe in-memory per-IP sliding window rate limiter."""

from __future__ import annotations

import math
import threading
import time
from collections import defaultdict, deque


class SlidingWindowRateLimiter:
    """Tracks per-key request timestamps within a 60-second sliding window."""

    def __init__(self, limit_per_minute: int = 30, window_seconds: float = 60.0) -> None:
        self.limit_per_minute = max(0, int(limit_per_minute))
        self.window_seconds = float(window_seconds)
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str, now: float | None = None) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds) for the given client key."""
        if self.limit_per_minute <= 0:
            return True, 0

        current = time.monotonic() if now is None else now
        cutoff = current - self.window_seconds

        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= self.limit_per_minute:
                oldest = bucket[0]
                retry_after = max(1, math.ceil(self.window_seconds - (current - oldest)))
                return False, retry_after

            bucket.append(current)
            return True, 0

    def reset(self) -> None:
        """Clear all recorded rate-limit buckets."""
        with self._lock:
            self._hits.clear()
