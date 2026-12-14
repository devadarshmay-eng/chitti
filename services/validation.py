"""Input validation and sanitization for Chitti chat requests."""

from __future__ import annotations

from typing import Any

from config import (
    MAX_CONVERSATION_ID_LENGTH,
    MAX_HISTORY_CONTENT_LENGTH,
    MAX_HISTORY_MESSAGES,
    MAX_MESSAGE_LENGTH,
)

ALLOWED_ROLES = {"user", "assistant"}
ALLOWED_CONTROL_CHARS = {"\n", "\r", "\t"}


class ValidationError(Exception):
    """Raised when a chat request payload fails schema or constraint checks."""

    def __init__(self, code: str, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.retryable = False


def sanitize_text(value: str) -> str:
    """Strip unsafe control characters (preserving \\n, \\r, \\t) and outer whitespace."""
    filtered = "".join(
        ch for ch in value if (ord(ch) >= 32 and ord(ch) != 127) or ch in ALLOWED_CONTROL_CHARS
    )
    return filtered.strip()


def validate_chat_payload(
    data: Any,
    *,
    max_message_length: int = MAX_MESSAGE_LENGTH,
    max_history_messages: int = MAX_HISTORY_MESSAGES,
    max_history_content_length: int = MAX_HISTORY_CONTENT_LENGTH,
    max_conversation_id_length: int = MAX_CONVERSATION_ID_LENGTH,
) -> dict[str, Any]:
    """Validate and normalize the POST /api/chat JSON body."""
    if not isinstance(data, dict):
        raise ValidationError("INVALID_JSON", "Request body must be a JSON object.")

    raw_message = data.get("message")
    if not isinstance(raw_message, str):
        raise ValidationError("EMPTY_MESSAGE", "Type a message before sending.")

    message = sanitize_text(raw_message)
    if not message:
        raise ValidationError("EMPTY_MESSAGE", "Type a message before sending.")
    if len(message) > max_message_length:
        raise ValidationError(
            "MESSAGE_TOO_LONG",
            f"Message must be at most {max_message_length} characters.",
        )

    raw_conversation_id = data.get("conversation_id")
    conversation_id: str | None = None
    if raw_conversation_id is not None:
        if not isinstance(raw_conversation_id, str) or len(raw_conversation_id) > max_conversation_id_length:
            raise ValidationError(
                "INVALID_CONVERSATION_ID",
                f"conversation_id must be a string of at most {max_conversation_id_length} characters.",
            )
        conversation_id = raw_conversation_id

    raw_history = data.get("history")
    history: list[dict[str, str]] = []
    if raw_history is not None:
        if not isinstance(raw_history, list):
            raise ValidationError("INVALID_HISTORY", "history must be an array of turn objects.")
        if len(raw_history) > max_history_messages:
            raise ValidationError(
                "INVALID_HISTORY",
                f"history cannot contain more than {max_history_messages} messages.",
            )

        for item in raw_history:
            if not isinstance(item, dict):
                raise ValidationError("INVALID_HISTORY", "Each history item must be an object.")
            role = item.get("role")
            content = item.get("content")
            if role not in ALLOWED_ROLES or not isinstance(content, str):
                raise ValidationError(
                    "INVALID_HISTORY",
                    "Each history item must include role ('user' or 'assistant') and string content.",
                )
            cleaned_content = sanitize_text(content)
            if not cleaned_content or len(cleaned_content) > max_history_content_length:
                raise ValidationError(
                    "INVALID_HISTORY",
                    f"History content must be non-empty and at most {max_history_content_length} characters.",
                )
            history.append({"role": role, "content": cleaned_content})

    return {
        "message": message,
        "conversation_id": conversation_id,
        "history": history,
    }
