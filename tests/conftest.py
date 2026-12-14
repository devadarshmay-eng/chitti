"""Pytest fixtures for Chitti backend tests."""

from __future__ import annotations

import pytest

from app import create_app


@pytest.fixture
def app(monkeypatch):
    """Create an isolated Flask app in Local Demonstration Mode by default."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("AI_PROVIDER", raising=False)

    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "auto",
            "GEMINI_API_KEY": "",
            "OPENAI_API_KEY": "",
            "RATE_LIMIT_PER_MINUTE": 30,
        }
    )
    yield flask_app


@pytest.fixture
def client(app):
    """Return a Flask test client."""
    return app.test_client()
