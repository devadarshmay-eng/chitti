"""Tests for AI/token abuse protections (output token cap, hourly/daily limits, same-origin)."""

from __future__ import annotations

from app import create_app
from services.rate_limiter import SlidingWindowRateLimiter


def test_hourly_and_daily_rate_limits() -> None:
    """Hourly per-IP and global daily limits block excessive requests."""
    hourly = SlidingWindowRateLimiter(limit_per_minute=10, limit_per_hour=2)
    assert hourly.check("1.2.3.4", now=100.0)[0] is True
    assert hourly.check("1.2.3.4", now=200.0)[0] is True
    allowed, retry_after = hourly.check("1.2.3.4", now=300.0)
    assert allowed is False
    assert retry_after >= 1

    daily = SlidingWindowRateLimiter(limit_per_minute=10, daily_global_limit=2)
    assert daily.check("1.1.1.1", now=10.0)[0] is True
    assert daily.check("2.2.2.2", now=20.0)[0] is True
    allowed_daily, _ = daily.check("3.3.3.3", now=30.0)
    assert allowed_daily is False


def test_same_origin_blocks_cross_origin_in_production() -> None:
    """Cross-origin POST /api/chat is rejected with 403 when ENFORCE_SAME_ORIGIN is enabled."""
    app = create_app({"AI_PROVIDER": "local", "ENFORCE_SAME_ORIGIN": True, "RATE_LIMIT_PER_MINUTE": 0})
    client = app.test_client()

    blocked = client.post(
        "/api/chat",
        json={"message": "hello"},
        headers={"Host": "chitti.vercel.app", "Origin": "https://evil.example"},
    )
    assert blocked.status_code == 403
    assert blocked.get_json()["error"]["code"] == "FORBIDDEN_ORIGIN"

    allowed = client.post(
        "/api/chat",
        json={"message": "hello"},
        headers={"Host": "chitti.vercel.app", "Origin": "https://chitti.vercel.app"},
    )
    assert allowed.status_code == 200
