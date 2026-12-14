"""Tests for GET /, GET /api/health, security headers, and error handlers."""

from __future__ import annotations

import os

from app import create_app


def test_health_demo_mode(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["app"] == "Chitti"
    assert data["mode"] == "demo"
    assert data["provider"] == "local-demo"
    assert data["model"] == "chitti-local-demo-v1"
    assert data["ai_configured"] is False
    assert data["max_message_length"] == 4000
    assert data["max_history_messages"] == 20
    assert data["timestamp"].endswith("Z")

    # Security headers
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "Content-Security-Policy" in resp.headers


def test_health_live_gemini_mode():
    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "auto",
            "GEMINI_API_KEY": "test-gemini-key",
            "GEMINI_MODEL": "gemini-3.5-flash-lite",
            "OPENAI_API_KEY": "",
        }
    )
    resp = flask_app.test_client().get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["mode"] == "live"
    assert data["provider"] == "gemini"
    assert data["model"] == "gemini-3.5-flash-lite"
    assert data["ai_configured"] is True


def test_health_live_openai_mode():
    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "auto",
            "GEMINI_API_KEY": "",
            "OPENAI_API_KEY": "test-openai-key",
            "OPENAI_MODEL": "gpt-4o-mini",
        }
    )
    resp = flask_app.test_client().get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["mode"] == "live"
    assert data["provider"] == "openai"
    assert data["model"] == "gpt-4o-mini"
    assert data["ai_configured"] is True


def test_health_local_override_even_with_keys():
    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "local",
            "GEMINI_API_KEY": "test-gemini-key",
            "OPENAI_API_KEY": "test-openai-key",
        }
    )
    resp = flask_app.test_client().get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["mode"] == "demo"
    assert data["provider"] == "local-demo"
    assert data["ai_configured"] is False


def test_web_index_route(tmp_path):
    flask_app = create_app({"TESTING": True})
    if not os.path.exists(os.path.join(flask_app.template_folder or "templates", "index.html")):
        tpl_dir = tmp_path / "templates"
        tpl_dir.mkdir()
        (tpl_dir / "index.html").write_text("<!doctype html><title>Chitti</title>", encoding="utf-8")
        flask_app.template_folder = str(tpl_dir)

    resp = flask_app.test_client().get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.content_type
    assert b"Chitti" in resp.data


def test_not_found_and_method_not_allowed(client):
    resp_404 = client.get("/api/does-not-exist")
    assert resp_404.status_code == 404
    assert resp_404.get_json()["error"]["code"] == "NOT_FOUND"
    assert resp_404.get_json()["error"]["retryable"] is False

    resp_405 = client.get("/api/chat")
    assert resp_405.status_code == 405
    assert resp_405.get_json()["error"]["code"] == "METHOD_NOT_ALLOWED"
    assert resp_405.get_json()["error"]["retryable"] is False
