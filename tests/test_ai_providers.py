"""Mocked unit/integration tests for Gemini and OpenAI-compatible providers."""

from __future__ import annotations

from unittest.mock import MagicMock

import requests

from app import create_app


def test_gemini_provider_success(monkeypatch):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "candidates": [
            {"content": {"parts": [{"text": "Here is how **gradient descent** works."}]}}
        ]
    }
    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        captured["timeout"] = timeout
        return mock_resp

    monkeypatch.setattr("services.ai_service.requests.post", fake_post)

    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "gemini",
            "GEMINI_API_KEY": "secret-gemini-key",
            "GEMINI_MODEL": "gemini-3.5-flash-lite",
            "AI_TIMEOUT_SECONDS": 15,
        }
    )
    resp = flask_app.test_client().post(
        "/api/chat",
        json={
            "message": "Explain gradient descent",
            "conversation_id": "conv-1",
            "history": [
                {"role": "user", "content": "Hi"},
                {"role": "assistant", "content": "Hello!"},
            ],
        },
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["reply"] == "Here is how **gradient descent** works."
    assert data["mode"] == "live"
    assert data["provider"] == "gemini"
    assert data["model"] == "gemini-3.5-flash-lite"
    assert data["conversation_id"] == "conv-1"

    assert "gemini-3.5-flash-lite:generateContent" in captured["url"]
    assert captured["headers"]["x-goog-api-key"] == "secret-gemini-key"
    assert captured["timeout"] == 15.0
    assert len(captured["json"]["contents"]) == 3
    assert captured["json"]["contents"][1]["role"] == "model"


def test_openai_provider_success(monkeypatch):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "choices": [{"message": {"content": "Use `enumerate()` for clean index tracking."}}]
    }
    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers
        captured["json"] = json
        return mock_resp

    monkeypatch.setattr("services.ai_service.requests.post", fake_post)

    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "openai",
            "OPENAI_API_KEY": "secret-openai-key",
            "OPENAI_BASE_URL": "https://api.example.com/v1/",
            "OPENAI_MODEL": "gpt-4o-mini",
        }
    )
    resp = flask_app.test_client().post(
        "/api/chat",
        json={"message": "Python loop tip", "history": [{"role": "user", "content": "Hi"}]},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["mode"] == "live"
    assert data["provider"] == "openai"
    assert data["model"] == "gpt-4o-mini"
    assert captured["url"] == "https://api.example.com/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer secret-openai-key"
    assert captured["json"]["messages"][0]["role"] == "system"


def test_provider_timeout_returns_504(monkeypatch):
    def fake_post(*args, **kwargs):
        raise requests.Timeout("timed out")

    monkeypatch.setattr("services.ai_service.requests.post", fake_post)

    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "gemini",
            "GEMINI_API_KEY": "secret-gemini-key",
        }
    )
    resp = flask_app.test_client().post("/api/chat", json={"message": "Hello"})
    assert resp.status_code == 504
    err = resp.get_json()["error"]
    assert err["code"] == "GATEWAY_TIMEOUT"
    assert err["retryable"] is True
    assert "secret-gemini-key" not in resp.get_data(as_text=True)


def test_provider_http_error_and_missing_key_return_502(monkeypatch):
    mock_resp = MagicMock()
    mock_resp.status_code = 500
    monkeypatch.setattr("services.ai_service.requests.post", lambda *a, **kw: mock_resp)

    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "openai",
            "OPENAI_API_KEY": "secret-openai-key",
        }
    )
    resp = flask_app.test_client().post("/api/chat", json={"message": "Hello"})
    assert resp.status_code == 502
    assert resp.get_json()["error"]["code"] == "AI_PROVIDER_ERROR"
    assert "secret-openai-key" not in resp.get_data(as_text=True)

    # Forced provider without key -> 502
    no_key_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "gemini",
            "GEMINI_API_KEY": "",
        }
    )
    resp2 = no_key_app.test_client().post("/api/chat", json={"message": "Hello"})
    assert resp2.status_code == 502
    assert resp2.get_json()["error"]["code"] == "AI_PROVIDER_ERROR"
