"""Thread-safe in-memory per-IP and global sliding-window rate limiter."""

from __future__ import annotations

import math
import threading
import time
from collections import defaultdict, deque


def _prune(bucket: deque[float], cutoff: float) -> None:
    while bucket and bucket[0] <= cutoff:
        bucket.popleft()


class SlidingWindowRateLimiter:
    """Tracks per-IP (minute & hour) and global daily request counts."""

    def __init__(
        self,
        limit_per_minute: int = 10,
        window_seconds: float = 60.0,
        limit_per_hour: int = 0,
        daily_global_limit: int = 0,
    ) -> None:
        self.limit_per_minute = max(0, int(limit_per_minute))
        self.window_seconds = float(window_seconds)
        self.limit_per_hour = max(0, int(limit_per_hour))
        self.daily_global_limit = max(0, int(daily_global_limit))
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._hour_hits: dict[str, deque[float]] = defaultdict(deque)
        self._global_hits: deque[float] = deque()
        self._lock = threading.Lock()

    def check(self, key: str, now: float | None = None) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds) for the given client key."""
        if self.limit_per_minute <= 0 and self.limit_per_hour <= 0 and self.daily_global_limit <= 0:
            return True, 0

        current = time.monotonic() if now is None else now
        minute_cutoff = current - self.window_seconds
        hour_cutoff = current - 3600.0
        day_cutoff = current - 86400.0

        with self._lock:
            if self.daily_global_limit > 0:
                _prune(self._global_hits, day_cutoff)
                if len(self._global_hits) >= self.daily_global_limit:
                    retry_after = max(1, math.ceil(86400.0 - (current - self._global_hits[0])))
                    return False, retry_after

            if self.limit_per_hour > 0:
                hour_bucket = self._hour_hits[key]
                _prune(hour_bucket, hour_cutoff)
                if len(hour_bucket) >= self.limit_per_hour:
                    retry_after = max(1, math.ceil(3600.0 - (current - hour_bucket[0])))
                    return False, retry_after

            if self.limit_per_minute > 0:
                minute_bucket = self._hits[key]
                _prune(minute_bucket, minute_cutoff)
                if len(minute_bucket) >= self.limit_per_minute:
                    retry_after = max(1, math.ceil(self.window_seconds - (current - minute_bucket[0])))
                    return False, retry_after
                minute_bucket.append(current)

            if self.limit_per_hour > 0:
                self._hour_hits[key].append(current)
            if self.daily_global_limit > 0:
                self._global_hits.append(current)
            return True, 0

    def reset(self) -> None:
        """Clear all recorded rate-limit buckets."""
        with self._lock:
            self._hits.clear()
            self._hour_hits.clear()
            self._global_hits.clear()
