"""Configuration loader and constants for Chitti AI Chatbot."""

from __future__ import annotations

import os
from typing import Any, Mapping

MAX_CONTENT_LENGTH = 131072  # 128 KB
MAX_MESSAGE_LENGTH = 4000
MAX_HISTORY_MESSAGES = 20
MAX_HISTORY_CONTENT_LENGTH = 8000
MAX_CONVERSATION_ID_LENGTH = 64

VALID_AI_PROVIDERS = {"auto", "gemini", "openai", "local"}


def _parse_int(value: Any, default: int, minimum: int = 0) -> int:
    """Safely parse an integer with a lower bound."""
    try:
        parsed = int(value)
        return parsed if parsed >= minimum else default
    except (TypeError, ValueError):
        return default


def _parse_float(value: Any, default: float, minimum: float = 1.0) -> float:
    """Safely parse a float with a lower bound."""
    try:
        parsed = float(value)
        return parsed if parsed >= minimum else default
    except (TypeError, ValueError):
        return default


def load_config(overrides: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Build application configuration from environment variables and optional overrides."""
    raw_provider = str(os.getenv("AI_PROVIDER", "auto")).strip().lower()
    ai_provider = raw_provider if raw_provider in VALID_AI_PROVIDERS else "auto"

    config: dict[str, Any] = {
        "APP_NAME": "Chitti",
        "MAX_CONTENT_LENGTH": MAX_CONTENT_LENGTH,
        "MAX_MESSAGE_LENGTH": MAX_MESSAGE_LENGTH,
        "MAX_HISTORY_MESSAGES": MAX_HISTORY_MESSAGES,
        "MAX_HISTORY_CONTENT_LENGTH": MAX_HISTORY_CONTENT_LENGTH,
        "MAX_CONVERSATION_ID_LENGTH": MAX_CONVERSATION_ID_LENGTH,
        "AI_PROVIDER": ai_provider,
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", "").strip(),
        "GEMINI_MODEL": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite",
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", "").strip(),
        "OPENAI_BASE_URL": (
            os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")
            or "https://api.openai.com/v1"
        ),
        "OPENAI_MODEL": os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini",
        "AI_TIMEOUT_SECONDS": _parse_float(os.getenv("AI_TIMEOUT_SECONDS", "25"), 25.0, minimum=1.0),
        "RATE_LIMIT_PER_MINUTE": _parse_int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"), 30, minimum=0),
        "FLASK_ENV": os.getenv("FLASK_ENV", "production").strip().lower() or "production",
        "PORT": _parse_int(os.getenv("PORT", "5000"), 5000, minimum=1),
    }

    if overrides:
        config.update(overrides)
        provider_override = str(config.get("AI_PROVIDER", "auto")).strip().lower()
        config["AI_PROVIDER"] = provider_override if provider_override in VALID_AI_PROVIDERS else "auto"

    return config
