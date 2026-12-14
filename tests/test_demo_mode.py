"""Tests for Local Demonstration Mode and multi-turn conversation context."""

from __future__ import annotations


def test_demo_mode_starter_topics(client):
    cases = [
        ("Explain how a neural network learns", "Forward pass"),
        ("Make me a 6-week AI study roadmap", "Week 1: Data handling"),
        ("Suggest a beginner AI project", "Campus FAQ search"),
        ("Help me debug a Python error", "traceback"),
    ]
    for prompt, expected_snippet in cases:
        resp = client.post("/api/chat", json={"message": prompt, "conversation_id": "starter"})
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["mode"] == "demo"
        assert data["provider"] == "local-demo"
        assert data["model"] == "chitti-local-demo-v1"
        assert expected_snippet.lower() in data["reply"].lower()


def test_demo_mode_social_and_unexpected_inputs(client):
    for prompt in ["Hello Chitti!", "Thanks!", "Tell me a joke", "Goodbye", "??!! 🚀"]:
        resp = client.post("/api/chat", json={"message": prompt})
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["mode"] == "demo"
        assert len(data["reply"]) > 10


def test_demo_mode_multi_turn_history_context(client):
    history = [
        {"role": "user", "content": "Explain how a neural network learns"},
        {"role": "assistant", "content": "A neural network learns by guessing..."},
    ]
    resp_simpler = client.post(
        "/api/chat",
        json={"message": "Explain simpler please", "history": history},
    )
    assert resp_simpler.status_code == 200
    assert "free throws" in resp_simpler.get_json()["reply"].lower()

    resp_recall = client.post(
        "/api/chat",
        json={"message": "What did I just ask?", "history": history},
    )
    assert resp_recall.status_code == 200
    assert "neural network" in resp_recall.get_json()["reply"].lower()
