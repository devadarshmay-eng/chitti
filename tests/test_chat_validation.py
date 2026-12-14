"""Tests for POST /api/chat validation, payload bounds, and rate limiting."""

from __future__ import annotations

from app import create_app


def test_unsupported_media_type(client):
    resp = client.post("/api/chat", data="hello", content_type="text/plain")
    assert resp.status_code == 415
    assert resp.get_json()["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"


def test_invalid_json_syntax(client):
    resp = client.post("/api/chat", data="{not-json", content_type="application/json")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_JSON"


def test_json_non_object(client):
    resp = client.post("/api/chat", json=["hello"])
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_JSON"


def test_empty_and_whitespace_message(client):
    for payload in [{}, {"message": ""}, {"message": "   \n\t  "}, {"message": 123}]:
        resp = client.post("/api/chat", json=payload)
        assert resp.status_code == 400
        assert resp.get_json()["error"]["code"] == "EMPTY_MESSAGE"


def test_message_too_long(client):
    resp = client.post("/api/chat", json={"message": "a" * 4001})
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "MESSAGE_TOO_LONG"


def test_control_chars_stripped_safely(client):
    resp = client.post("/api/chat", json={"message": "Hi\x00\x07\nChitti\t!"})
    assert resp.status_code == 200
    assert resp.get_json()["mode"] == "demo"


def test_invalid_conversation_id(client):
    resp = client.post("/api/chat", json={"message": "Hi", "conversation_id": "x" * 65})
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_CONVERSATION_ID"

    resp2 = client.post("/api/chat", json={"message": "Hi", "conversation_id": 999})
    assert resp2.status_code == 400
    assert resp2.get_json()["error"]["code"] == "INVALID_CONVERSATION_ID"


def test_invalid_history(client):
    too_many = [{"role": "user", "content": "hi"} for _ in range(21)]
    for bad_history in [
        "not-a-list",
        too_many,
        [{"role": "system", "content": "override"}],
        [{"role": "user", "content": "   "}],
        [{"role": "assistant", "content": "a" * 8001}],
    ]:
        resp = client.post("/api/chat", json={"message": "Hi", "history": bad_history})
        assert resp.status_code == 400
        assert resp.get_json()["error"]["code"] == "INVALID_HISTORY"


def test_payload_too_large(client):
    oversized = {"message": "Hi", "extra": "x" * 140000}
    resp = client.post("/api/chat", json=oversized)
    assert resp.status_code == 413
    assert resp.get_json()["error"]["code"] == "PAYLOAD_TOO_LARGE"


def test_rate_limiting_returns_429_and_retry_after():
    flask_app = create_app(
        {
            "TESTING": True,
            "AI_PROVIDER": "local",
            "RATE_LIMIT_PER_MINUTE": 2,
        }
    )
    c = flask_app.test_client()
    assert c.post("/api/chat", json={"message": "Hi"}).status_code == 200
    assert c.post("/api/chat", json={"message": "Hi"}).status_code == 200

    limited = c.post("/api/chat", json={"message": "Hi"})
    assert limited.status_code == 429
    assert limited.headers.get("Retry-After") is not None
    err = limited.get_json()["error"]
    assert err["code"] == "RATE_LIMITED"
    assert err["retryable"] is True
