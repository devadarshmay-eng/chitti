# Backend Documentation — Chitti AI Chatbot

This document describes the Python/Flask backend implementation for **Chitti** (`Chitti: a study and project companion`).

---

## 1. Module Overview

| File | Responsibility |
|---|---|
| `app.py` | Loads `.env` via `python-dotenv`, defines `create_app(test_config=None)` and WSGI entry point `app`, registers blueprints, attaches security headers, and registers JSON error handlers (`400`, `404`, `405`, `413`, `415`, `429`, `500`). |
| `config.py` | Defines payload/validation constants (`MAX_CONTENT_LENGTH = 131072`, `MAX_MESSAGE_LENGTH = 4000`, `MAX_HISTORY_MESSAGES = 20`, `MAX_HISTORY_CONTENT_LENGTH = 8000`, `MAX_CONVERSATION_ID_LENGTH = 64`) and `load_config(overrides)` for environment variables. |
| `routes/__init__.py` | `register_blueprints(app)` registers `web_bp` and `api_bp`. |
| `routes/web.py` | `GET /` renders `templates/index.html`. |
| `routes/api.py` | Implements `GET /api/health` and `POST /api/chat` with rate limiting, JSON/content-type checks, validation, provider routing, and standardized JSON error envelopes. |
| `services/validation.py` | `sanitize_text()` strips unsafe ASCII control characters (preserving `\n`, `\r`, `\t`) and outer whitespace; `validate_chat_payload()` enforces all request schema constraints. |
| `services/rate_limiter.py` | `SlidingWindowRateLimiter` provides a thread-safe (`threading.Lock`) per-IP 60-second sliding window (`RATE_LIMIT_PER_MINUTE`, default `30`, `0` disables) returning `Retry-After` seconds on `429`. |
| `services/ai_service.py` | Resolves `AI_PROVIDER` (`auto`, `gemini`, `openai`, `local`), prepends `CHITTI_SYSTEM_PROMPT`, calls Google Gemini REST (`generateContent`) or OpenAI-compatible REST (`/chat/completions`) via `requests`, and maps timeouts (`504 GATEWAY_TIMEOUT`) and upstream failures (`502 AI_PROVIDER_ERROR`). |
| `services/demo_responder.py` | Explicitly labelled Local Demonstration Mode (`mode: "demo"`, `provider: "local-demo"`, `model: "chitti-local-demo-v1"`). Handles the 4 starter topics, greetings, thanks, farewells, jokes, μLearn/Chitti questions, multi-turn `history` follow-ups, and unexpected inputs. |

---

## 2. Configuration & Environment Variables

See `.env.example` for the full template:

- `AI_PROVIDER` (`auto` | `gemini` | `openai` | `local`, default `auto`)
- `GEMINI_API_KEY`, `GEMINI_MODEL` (default `gemini-2.5-flash`)
- `OPENAI_API_KEY`, `OPENAI_BASE_URL` (default `https://api.openai.com/v1`), `OPENAI_MODEL` (default `gpt-4o-mini`)
- `AI_TIMEOUT_SECONDS` (default `25`)
- `RATE_LIMIT_PER_MINUTE` (default `30`, `0` disables)
- `FLASK_ENV` (default `production`), `PORT` (default `5000`)

---

## 3. Security & Logging Controls

- **Security Headers:** Every response includes `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Content-Security-Policy`.
- **Payload Bounds:** `MAX_CONTENT_LENGTH = 131072` (128 KB) enforced by Flask (`413 PAYLOAD_TOO_LARGE`).
- **No Secret Exposure:** `GEMINI_API_KEY`, `OPENAI_API_KEY`, auth headers, and raw tracebacks are never logged or included in JSON error responses.

---

## 4. Running & Testing

```bash
# Run locally
python app.py

# Run test suite
pytest -v
```

Test coverage in `tests/`:
- `tests/test_health.py`: `GET /`, `GET /api/health` (demo, live Gemini, live OpenAI, `local` override), security headers, `404`/`405` JSON handlers.
- `tests/test_chat_validation.py`: `415`, `400` (`INVALID_JSON`, `EMPTY_MESSAGE`, `MESSAGE_TOO_LONG`, `INVALID_CONVERSATION_ID`, `INVALID_HISTORY`), control-character sanitization, `413 PAYLOAD_TOO_LARGE`, and `429 RATE_LIMITED` with `Retry-After`.
- `tests/test_ai_providers.py`: Mocked Gemini and OpenAI-compatible REST calls, `504 GATEWAY_TIMEOUT`, `502 AI_PROVIDER_ERROR` (HTTP error & missing forced key), and secret non-leakage checks.
- `tests/test_demo_mode.py`: Starter topics, social/unexpected inputs, and multi-turn `history` follow-ups in Local Demonstration Mode.
