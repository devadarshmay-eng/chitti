"""AI provider router and REST clients (Gemini, OpenAI-compatible, and Local Demo)."""

from __future__ import annotations

import logging
from typing import Any, Mapping, Sequence

import requests

from services.demo_responder import DEMO_MODEL_NAME, generate_demo_reply

logger = logging.getLogger(__name__)

CHITTI_SYSTEM_PROMPT = (
    "You are Chitti, a helpful, concise study and project companion for students "
    "(built for the μLearn CHN AI Interest Group). Help students explore AI concepts, "
    "plan study roadmaps, brainstorm practical projects, and debug code step by step. "
    "Format responses in clean Markdown using `###` headings, `- ` bullet lists, "
    "`1. ` numbered lists, `**bold**` emphasis, and fenced code blocks (```lang) where helpful. "
    "Be accurate, encouraging, and clear."
)


class AIProviderError(Exception):
    """Raised when an upstream AI provider fails, times out, or is misconfigured."""

    def __init__(self, code: str, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.retryable = True


def resolve_provider(config: Mapping[str, Any]) -> tuple[str, str, str, bool]:
    """Resolve (mode, provider, model, ai_configured) from config."""
    setting = str(config.get("AI_PROVIDER", "auto")).strip().lower()
    gemini_key = str(config.get("GEMINI_API_KEY", "")).strip()
    openai_key = str(config.get("OPENAI_API_KEY", "")).strip()
    gemini_model = str(config.get("GEMINI_MODEL", "gemini-3.5-flash-lite"))
    openai_model = str(config.get("OPENAI_MODEL", "gpt-4o-mini"))

    if setting == "local":
        return "demo", "local-demo", DEMO_MODEL_NAME, False

    if setting == "gemini":
        configured = bool(gemini_key)
        return ("live" if configured else "demo"), "gemini", gemini_model, configured

    if setting == "openai":
        configured = bool(openai_key)
        return ("live" if configured else "demo"), "openai", openai_model, configured

    # "auto" (default)
    if gemini_key:
        return "live", "gemini", gemini_model, True
    if openai_key:
        return "live", "openai", openai_model, True
    return "demo", "local-demo", DEMO_MODEL_NAME, False


def get_health_status(config: Mapping[str, Any]) -> dict[str, Any]:
    """Return provider/mode metadata for GET /api/health."""
    mode, provider, model, ai_configured = resolve_provider(config)
    return {
        "mode": mode,
        "provider": provider,
        "model": model,
        "ai_configured": ai_configured,
    }


def _call_gemini(
    message: str,
    history: Sequence[dict[str, str]],
    config: Mapping[str, Any],
) -> dict[str, str]:
    """Call Google Gemini generateContent REST API."""
    api_key = str(config.get("GEMINI_API_KEY", "")).strip()
    model = str(config.get("GEMINI_MODEL", "gemini-3.5-flash-lite"))
    timeout = float(config.get("AI_TIMEOUT_SECONDS", 25.0))

    if not api_key:
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "Gemini provider is selected, but GEMINI_API_KEY is not configured.",
            status_code=502,
        )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }

    contents: list[dict[str, Any]] = []
    for turn in history:
        gemini_role = "model" if turn["role"] == "assistant" else "user"
        contents.append({"role": gemini_role, "parts": [{"text": turn["content"]}]})
    contents.append({"role": "user", "parts": [{"text": message}]})

    max_output_tokens = int(config.get("AI_MAX_OUTPUT_TOKENS", 600))
    payload = {
        "systemInstruction": {"parts": [{"text": CHITTI_SYSTEM_PROMPT}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": max_output_tokens,
        },
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout)
    except requests.Timeout as exc:
        logger.warning("Gemini request timed out after %.1fs", timeout)
        raise AIProviderError(
            "GATEWAY_TIMEOUT",
            "The AI provider timed out. Please try again.",
            status_code=504,
        ) from exc
    except requests.RequestException as exc:
        logger.warning("Gemini request failed: %s", type(exc).__name__)
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "Could not reach the AI provider. Please try again.",
            status_code=502,
        ) from exc

    if response.status_code != 200:
        logger.warning("Gemini returned HTTP %s", response.status_code)
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "The AI provider returned an error. Please try again.",
            status_code=502,
        )

    try:
        data = response.json()
        candidates = data.get("candidates") or []
        parts = candidates[0]["content"]["parts"]
        reply_text = "".join(
            part.get("text", "") for part in parts if isinstance(part, dict)
        ).strip()
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        logger.warning("Gemini returned malformed payload")
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "The AI provider returned an invalid response. Please try again.",
            status_code=502,
        ) from exc

    if not reply_text:
        logger.warning("Gemini returned empty reply text")
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "The AI provider returned an empty response. Please try again.",
            status_code=502,
        )

    return {
        "reply": reply_text,
        "mode": "live",
        "provider": "gemini",
        "model": model,
    }


def _call_openai(
    message: str,
    history: Sequence[dict[str, str]],
    config: Mapping[str, Any],
) -> dict[str, str]:
    """Call an OpenAI-compatible /chat/completions REST API."""
    api_key = str(config.get("OPENAI_API_KEY", "")).strip()
    base_url = str(config.get("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
    model = str(config.get("OPENAI_MODEL", "gpt-4o-mini"))
    timeout = float(config.get("AI_TIMEOUT_SECONDS", 25.0))

    if not api_key:
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "OpenAI provider is selected, but OPENAI_API_KEY is not configured.",
            status_code=502,
        )

    url = f"{base_url}/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    messages: list[dict[str, str]] = [{"role": "system", "content": CHITTI_SYSTEM_PROMPT}]
    for turn in history:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": message})

    max_output_tokens = int(config.get("AI_MAX_OUTPUT_TOKENS", 600))
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": max_output_tokens,
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout)
    except requests.Timeout as exc:
        logger.warning("OpenAI-compatible request timed out after %.1fs", timeout)
        raise AIProviderError(
            "GATEWAY_TIMEOUT",
            "The AI provider timed out. Please try again.",
            status_code=504,
        ) from exc
    except requests.RequestException as exc:
        logger.warning("OpenAI-compatible request failed: %s", type(exc).__name__)
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "Could not reach the AI provider. Please try again.",
            status_code=502,
        ) from exc

    if response.status_code != 200:
        logger.warning("OpenAI-compatible provider returned HTTP %s", response.status_code)
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "The AI provider returned an error. Please try again.",
            status_code=502,
        )

    try:
        data = response.json()
        choices = data.get("choices") or []
        content = choices[0]["message"]["content"]
        if not isinstance(content, str):
            raise TypeError("content is not a string")
        reply_text = content.strip()
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        logger.warning("OpenAI-compatible provider returned malformed payload")
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "The AI provider returned an invalid response. Please try again.",
            status_code=502,
        ) from exc

    if not reply_text:
        logger.warning("OpenAI-compatible provider returned empty reply text")
        raise AIProviderError(
            "AI_PROVIDER_ERROR",
            "The AI provider returned an empty response. Please try again.",
            status_code=502,
        )

    return {
        "reply": reply_text,
        "mode": "live",
        "provider": "openai",
        "model": model,
    }


def generate_reply(
    message: str,
    history: Sequence[dict[str, str]],
    config: Mapping[str, Any],
) -> dict[str, str]:
    """Route a validated chat request to the active provider or Local Demo Mode."""
    _, provider, _, _ = resolve_provider(config)

    if provider == "gemini":
        return _call_gemini(message, history, config)
    if provider == "openai":
        return _call_openai(message, history, config)

    return {
        "reply": generate_demo_reply(message, history),
        "mode": "demo",
        "provider": "local-demo",
        "model": DEMO_MODEL_NAME,
    }
