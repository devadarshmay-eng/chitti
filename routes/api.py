"""JSON REST API routes for Chitti AI Chatbot."""

from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import Blueprint, Response, current_app, jsonify, request

from services.ai_service import AIProviderError, generate_reply, get_health_status
from services.validation import ValidationError, validate_chat_payload

logger = logging.getLogger(__name__)

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _utc_timestamp() -> str:
    """Return an ISO-8601 UTC timestamp with Z suffix."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _error_response(
    code: str,
    message: str,
    status_code: int,
    *,
    retryable: bool = False,
    headers: dict[str, str] | None = None,
) -> tuple[Response, int] | tuple[Response, int, dict[str, str]]:
    """Build a standardized JSON error envelope."""
    payload = {
        "error": {
            "code": code,
            "message": message,
            "retryable": retryable,
        }
    }
    if headers:
        return jsonify(payload), status_code, headers
    return jsonify(payload), status_code


def _client_ip() -> str:
    """Extract client IP for rate limiting without trusting arbitrary chains."""
    forwarded = request.headers.get("X-Forwarded-For", "").strip()
    if forwarded:
        return forwarded.split(",")[0].strip() or "unknown"
    return request.remote_addr or "unknown"


@api_bp.get("/health")
def health() -> tuple[Response, int]:
    """Return service health, active AI mode/provider, and request limits."""
    status = get_health_status(current_app.config)
    return (
        jsonify(
            {
                "status": "ok",
                "app": current_app.config.get("APP_NAME", "Chitti"),
                "mode": status["mode"],
                "provider": status["provider"],
                "model": status["model"],
                "ai_configured": status["ai_configured"],
                "max_message_length": current_app.config["MAX_MESSAGE_LENGTH"],
                "max_history_messages": current_app.config["MAX_HISTORY_MESSAGES"],
                "timestamp": _utc_timestamp(),
            }
        ),
        200,
    )


def _is_same_origin() -> bool:
    """Reject cross-origin POST /api/chat calls when Origin or Referer is present."""
    origin = request.headers.get("Origin", "").strip()
    referer = request.headers.get("Referer", "").strip()
    source = origin or referer
    if not source:
        return True
    parsed_source = urlparse(source)
    if not parsed_source.netloc:
        return False
    return parsed_source.netloc.lower() == (request.host or "").lower()


@api_bp.post("/chat")
def chat() -> tuple[Response, int] | tuple[Response, int, dict[str, str]]:
    """Validate a chat turn, route it to the active AI/demo provider, and return the reply."""
    started = time.monotonic()

    if current_app.config.get("ENFORCE_SAME_ORIGIN") and not _is_same_origin():
        logger.warning("Blocked cross-origin /api/chat request")
        return _error_response(
            "FORBIDDEN_ORIGIN",
            "Cross-origin requests are not allowed.",
            403,
            retryable=False,
        )

    limiter = current_app.extensions.get("rate_limiter")
    if limiter is not None:
        allowed, retry_after = limiter.check(_client_ip())
        if not allowed:
            return _error_response(
                "RATE_LIMITED",
                "Too many requests. Please wait a moment and try again.",
                429,
                retryable=True,
                headers={"Retry-After": str(retry_after)},
            )

    if not request.is_json:
        return _error_response(
            "UNSUPPORTED_MEDIA_TYPE",
            "Content-Type must be application/json.",
            415,
            retryable=False,
        )

    data = request.get_json(silent=True)
    if data is None:
        return _error_response(
            "INVALID_JSON",
            "Request body must contain valid JSON.",
            400,
            retryable=False,
        )

    try:
        validated = validate_chat_payload(
            data,
            max_message_length=current_app.config["MAX_MESSAGE_LENGTH"],
            max_history_messages=current_app.config["MAX_HISTORY_MESSAGES"],
            max_history_content_length=current_app.config["MAX_HISTORY_CONTENT_LENGTH"],
            max_conversation_id_length=current_app.config["MAX_CONVERSATION_ID_LENGTH"],
        )
    except ValidationError as exc:
        return _error_response(exc.code, exc.message, exc.status_code, retryable=exc.retryable)

    try:
        result = generate_reply(
            validated["message"],
            validated["history"],
            current_app.config,
        )
    except AIProviderError as exc:
        elapsed_ms = int((time.monotonic() - started) * 1000)
        logger.warning("Chat failed code=%s status=%s latency_ms=%d", exc.code, exc.status_code, elapsed_ms)
        return _error_response(exc.code, exc.message, exc.status_code, retryable=exc.retryable)

    elapsed_ms = int((time.monotonic() - started) * 1000)
    logger.info(
        "Chat completed mode=%s provider=%s status=200 latency_ms=%d",
        result["mode"],
        result["provider"],
        elapsed_ms,
    )

    return (
        jsonify(
            {
                "reply": result["reply"],
                "mode": result["mode"],
                "provider": result["provider"],
                "model": result["model"],
                "conversation_id": validated["conversation_id"],
                "timestamp": _utc_timestamp(),
            }
        ),
        200,
    )
