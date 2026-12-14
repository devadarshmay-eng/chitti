"""Flask application factory and WSGI entry point for Chitti AI Chatbot."""

from __future__ import annotations

import logging
from typing import Any, Mapping

from dotenv import load_dotenv
from flask import Flask, Response, jsonify

from config import load_config
from routes import register_blueprints
from services.rate_limiter import SlidingWindowRateLimiter

load_dotenv()

CSP_POLICY = (
    "default-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "script-src 'self'; "
    "img-src 'self' data:; "
    "connect-src 'self'"
)


def _configure_logging() -> None:
    """Configure concise INFO logging without dumping request headers or secrets."""
    root_logger = logging.getLogger()
    if not root_logger.handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )


def _json_error(code: str, message: str, status_code: int, *, retryable: bool) -> tuple[Response, int]:
    """Return a consistent JSON error payload."""
    return (
        jsonify(
            {
                "error": {
                    "code": code,
                    "message": message,
                    "retryable": retryable,
                }
            }
        ),
        status_code,
    )


def create_app(test_config: Mapping[str, Any] | None = None) -> Flask:
    """Create and configure the Chitti Flask application."""
    _configure_logging()

    flask_app = Flask(__name__)
    cfg = load_config(test_config)
    flask_app.config.update(cfg)

    flask_app.extensions["rate_limiter"] = SlidingWindowRateLimiter(
        limit_per_minute=flask_app.config["RATE_LIMIT_PER_MINUTE"],
        limit_per_hour=flask_app.config["RATE_LIMIT_PER_HOUR"],
        daily_global_limit=flask_app.config["DAILY_GLOBAL_LIMIT"],
    )

    register_blueprints(flask_app)

    @flask_app.after_request
    def add_security_headers(response: Response) -> Response:
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Content-Security-Policy", CSP_POLICY)
        return response

    @flask_app.errorhandler(400)
    def handle_bad_request(_exc: Exception) -> tuple[Response, int]:
        return _json_error("INVALID_JSON", "Malformed request payload.", 400, retryable=False)

    @flask_app.errorhandler(404)
    def handle_not_found(_exc: Exception) -> tuple[Response, int]:
        return _json_error("NOT_FOUND", "The requested resource was not found.", 404, retryable=False)

    @flask_app.errorhandler(405)
    def handle_method_not_allowed(_exc: Exception) -> tuple[Response, int]:
        return _json_error("METHOD_NOT_ALLOWED", "HTTP method is not allowed for this endpoint.", 405, retryable=False)

    @flask_app.errorhandler(413)
    def handle_payload_too_large(_exc: Exception) -> tuple[Response, int]:
        return _json_error("PAYLOAD_TOO_LARGE", "Request body exceeds the 128 KB limit.", 413, retryable=False)

    @flask_app.errorhandler(415)
    def handle_unsupported_media_type(_exc: Exception) -> tuple[Response, int]:
        return _json_error("UNSUPPORTED_MEDIA_TYPE", "Content-Type must be application/json.", 415, retryable=False)

    @flask_app.errorhandler(429)
    def handle_rate_limited(_exc: Exception) -> tuple[Response, int]:
        return _json_error(
            "RATE_LIMITED",
            "Too many requests. Please wait a moment and try again.",
            429,
            retryable=True,
        )

    @flask_app.errorhandler(500)
    def handle_internal_error(_exc: Exception) -> tuple[Response, int]:
        return _json_error(
            "INTERNAL_ERROR",
            "An unexpected server error occurred. Please try again.",
            500,
            retryable=True,
        )

    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(app.config["PORT"]),
        debug=app.config["FLASK_ENV"] == "development",
    )
