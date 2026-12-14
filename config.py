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


def _parse_bool(value: Any, default: bool) -> bool:
    """Safely parse a boolean flag from an environment string."""
    if isinstance(value, bool):
        return value
    raw = str(value).strip().lower()
    if raw in {"1", "true", "yes", "on"}:
        return True
    if raw in {"0", "false", "no", "off"}:
        return False
    return default


def load_config(overrides: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Build application configuration from environment variables and optional overrides."""
    raw_provider = str(os.getenv("AI_PROVIDER", "auto")).strip().lower()
    ai_provider = raw_provider if raw_provider in VALID_AI_PROVIDERS else "auto"
    flask_env = os.getenv("FLASK_ENV", "production").strip().lower() or "production"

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
        "AI_MAX_OUTPUT_TOKENS": _parse_int(os.getenv("AI_MAX_OUTPUT_TOKENS", "600"), 600, minimum=64),
        "RATE_LIMIT_PER_MINUTE": _parse_int(os.getenv("RATE_LIMIT_PER_MINUTE", "10"), 10, minimum=0),
        "RATE_LIMIT_PER_HOUR": _parse_int(os.getenv("RATE_LIMIT_PER_HOUR", "40"), 40, minimum=0),
        "DAILY_GLOBAL_LIMIT": _parse_int(os.getenv("DAILY_GLOBAL_LIMIT", "250"), 250, minimum=0),
        "ENFORCE_SAME_ORIGIN": _parse_bool(os.getenv("ENFORCE_SAME_ORIGIN", ""), flask_env == "production"),
        "FLASK_ENV": flask_env,
        "PORT": _parse_int(os.getenv("PORT", "5000"), 5000, minimum=1),
    }

    if overrides:
        config.update(overrides)
        provider_override = str(config.get("AI_PROVIDER", "auto")).strip().lower()
        config["AI_PROVIDER"] = provider_override if provider_override in VALID_AI_PROVIDERS else "auto"

    return config
