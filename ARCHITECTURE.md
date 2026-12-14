# Architecture — Chitti AI Chatbot

**Product Name:** Chitti (`Chitti: a study and project companion`)  
**Backend Stack:** Python 3.11+ / Flask 3.x  
**Frontend Stack:** Vanilla HTML5, CSS3, ES6+ JavaScript (preserving 100% of `ui-reference.html`)  
**Target Deployment:** Local Flask dev server + Gunicorn WSGI (`Procfile` / `render.yaml`)

---

## 1. Architectural Overview & Design Principles

Chitti is a lightweight, stateless, single-service web application designed as a study and project companion for students (μLearn CHN AI Interest Group). The architecture follows three core principles:

1. **Zero Unnecessary Infrastructure:** No database, no user accounts/authentication, and no heavy frontend build pipeline. Flask serves the HTML/CSS/JS frontend and provides a clean JSON REST API.
2. **100% Visual & UX Fidelity:** All layout, typography, pine/paper/gold color tokens, SVG marks, responsive mobile drawer (`<=760px`), and interactive controls from `ui-reference.html` are preserved without modification.
3. **Configurable AI with Transparent Fallback:** Live generative AI is configured exclusively via environment variables (`GEMINI_API_KEY` or `OPENAI_API_KEY`). When no API key is present, Chitti automatically operates in an explicitly labelled **Local Demonstration Mode**—never disguising local fallback replies as live AI.

```
┌─────────────────────────────────────────────────────────────┐
│ Browser (Client)                                            │
│  - templates/index.html + static/css/styles.css             │
│  - static/js/app.js (UI state, AbortController, Markdown)   │
│  - localStorage ("chitti-v1"): multi-conversation history     │
└───────────────┬─────────────────────────────┬───────────────┘
                │ GET /api/health             │ POST /api/chat
                ▼                             ▼
┌─────────────────────────────────────────────────────────────┐
│ Flask Application (app.py)                                  │
│  - Security headers, payload limit (128 KB), rate limiter   │
│  - routes/web.py  -> GET /                                  │
│  - routes/api.py  -> GET /api/health, POST /api/chat        │
│  - services/validation.py -> input & history sanitization   │
│  - services/ai_service.py -> Provider Router                │
│      ├── Gemini REST Provider (GEMINI_API_KEY)              │
│      ├── OpenAI-Compatible REST Provider (OPENAI_API_KEY)   │
│      └── Local Demonstration Mode (no key configured)       │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Frontend Architecture

### 2.1 Structure & Visual Preservation
The approved `ui-reference.html` is decomposed into standard Flask template/static assets without altering any CSS rules, DOM IDs, ARIA attributes, or visual behavior:
- `templates/index.html`: Exact HTML structure (`#app`, `#side`, `#shade`, `#main`, `header`, `#scroll`, `#log`, `#form`, `#box`, `#input`, `#send`, `#warn`, `#confirm`, `#toast`, inline `<svg hidden>` logo symbol).
- `static/css/styles.css`: Exact stylesheet from `ui-reference.html` (`:root` tokens, desktop sidebar, mobile slide-over drawer at `@media(max-width:760px)`, reduced-motion rules, dialog and toast styles).
- `static/js/app.js`: Preserves all UI rendering, `md(t)` Markdown-to-HTML parser, `copy(btn)`, `drawer(open)`, `grow()`, `toast(t)`, keyboard shortcuts (`Enter` to send, `Shift+Enter` for newline, `Escape` to close mobile drawer), and `visualViewport` resize handling.

### 2.2 Production Wiring vs. Prototype Behavior
In `ui-reference.html`, `reply(c, retry)` used a `setTimeout` with 4 hardcoded regex responses. In the Flask application:
- **Boot Mode Check:** On load, `app.js` calls `GET /api/health` to determine whether the backend is in `live` or `demo` mode, updating the status `<p class="note">` beneath the composer (distinct from `#warn`):
  - `live` mode: `"Chitti can make mistakes. Verify important technical details."` (with active provider/model info if helpful).
  - `demo` mode: `"Local Demonstration Mode: no AI API key configured. Replies are generated locally."`
- **Live Request & Stop/Abort:** `reply(c, retry)` uses `fetch("/api/chat", { method: "POST", signal: controller.signal, ... })` with an `AbortController` stored per conversation (`controllers[c.id]`). Clicking `#send` while busy calls `controller.abort()`, sets `c.stopped = true`, saves state, and renders `"You stopped this reply."` with a working **Retry** button.
- **Simulated Error Control (`#fail`):** The `"Simulate a failed reply"` button in `.about` is preserved and wired so that when toggled (`failNext = true`), the next send simulates a failed request without mutating conversation history, allowing users and QA to verify error + retry UX at any time.

---

## 3. Backend Architecture

### 3.1 Application Factory (`app.py` & `config.py`)
- `create_app(test_config=None)` initializes Flask, loads configuration from environment variables (via `python-dotenv` in local development), registers blueprints (`web_bp`, `api_bp`), configures `MAX_CONTENT_LENGTH`, attaches security headers (`after_request`), and registers JSON error handlers (`400`, `404`, `405`, `413`, `415`, `429`, `500`).
- Module-level `app = create_app()` is exposed for WSGI servers (`gunicorn app:app`).

### 3.2 Request Flow (`POST /api/chat`)
1. **Rate Limit Check:** Lightweight in-memory per-IP sliding window (`RATE_LIMIT_PER_MINUTE`, default `30`). Returns `429` if exceeded.
2. **Content-Type & JSON Parsing:** Requires `application/json`; malformed JSON returns `400`.
3. **Validation (`services/validation.py`):**
   - Trims `message`; rejects empty/whitespace-only (`400 EMPTY_MESSAGE`) or `> 4000` chars (`400 MESSAGE_TOO_LONG`).
   - Validates optional `history` array (max `20` turns, each `{role: "user"|"assistant", content: string}` with `content` <= `8000` chars).
   - Validates optional `conversation_id` (string <= `64` chars).
4. **AI Provider Execution (`services/ai_service.py`):**
   - Prepends Chitti's system persona prompt (concise, accurate study & project companion for students; formats responses using `###`, `- `, `1. `, `**bold**`, and fenced code blocks compatible with `md(t)`).
   - Routes to the configured provider (`gemini`, `openai`, or `local-demo`).
5. **Response:** Returns `200 OK` JSON with `reply`, `mode`, `provider`, `model`, `conversation_id`, and `timestamp`.

---

## 4. Conversation & Session Handling

Chitti uses **client-synced stateless conversation history**:
- **Client Storage:** Conversations (`{ id, title, msgs: [{ r: "u"|"a", t: "..." }], stopped?: bool }`) and `cur` (active conversation ID) are persisted in browser `localStorage` under key `"chitti-v1"`.
- **Context Transmission:** On each `POST /api/chat`, the frontend extracts the prior turns of the active conversation (excluding the just-appended user message, capped at the last `20` messages) as `history: [{ role: "user"|"assistant", content: "..." }]` alongside `message` and `conversation_id`.
- **Why Client-Synced History:**
  - Requires **no database** and **no server-side session store**.
  - Survives Flask/Gunicorn worker restarts and scales across multiple Gunicorn workers without shared state.
  - Avoids Flask's 4 KB signed-cookie size limit.
  - Keeps **New conversation**, **History switching**, and **Clear conversation** instantaneous on the client.

---

## 5. AI Provider Integration & Local Demonstration Mode

### 5.1 Provider Selection (`AI_PROVIDER`)
| `AI_PROVIDER` Value | Behavior |
|---|---|
| `auto` *(default)* | Uses `gemini` if `GEMINI_API_KEY` is non-empty; else `openai` if `OPENAI_API_KEY` is non-empty; else `local-demo`. |
| `gemini` | Forces Google Gemini REST API (`GEMINI_API_KEY` required; raises config/provider error if missing). |
| `openai` | Forces OpenAI-compatible Chat Completions REST API (`OPENAI_API_KEY` required). |
| `local` | Forces **Local Demonstration Mode** even if keys are present. |

### 5.2 REST Integration Strategy
Both live providers use `requests` with explicit timeouts (`AI_TIMEOUT_SECONDS`, default `25`):
- **Google Gemini:** `POST https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent` (header `x-goog-api-key: <GEMINI_API_KEY>`). Default model: `gemini-2.5-flash`.
- **OpenAI-Compatible:** `POST {OPENAI_BASE_URL}/chat/completions` (header `Authorization: Bearer <OPENAI_API_KEY>`). Default base URL: `https://api.openai.com/v1`, default model: `gpt-4o-mini`. Supports OpenAI, Groq, OpenRouter, Together, or local Ollama endpoints.

Using direct HTTPS REST calls via `requests` avoids heavy SDK dependency trees on Python 3.13, keeps `requirements.txt` minimal, and makes unit testing deterministic with `unittest.mock`.

### 5.3 Local Demonstration Mode (`services/demo_responder.py`)
When no API key is configured, Chitti runs in **Local Demonstration Mode**:
- **Explicit Labelling:** `mode: "demo"`, `provider: "local-demo"`, and visible UI notice below the input box.
- **Capabilities:**
  - Handles the 4 starter prompts (neural networks, 6-week AI roadmap, beginner AI projects, Python debugging).
  - Handles greetings, thanks, farewells, jokes, μLearn / AI study questions, and general follow-ups.
  - Inspects `history` to support multi-turn context (e.g., referencing the previous topic on follow-ups like `"tell me more"`, `"explain simpler"`, or `"what did I just ask?"`).
  - Gracefully handles edge cases (special characters, emojis, repeated messages, nonsensical input, long messages).

---

## 6. Environment Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `AI_PROVIDER` | No | `auto` | `auto`, `gemini`, `openai`, or `local` |
| `GEMINI_API_KEY` | No* | `""` | Google Gemini API key (*required for Gemini live mode) |
| `GEMINI_MODEL` | No | `gemini-2.5-flash` | Gemini model identifier |
| `OPENAI_API_KEY` | No* | `""` | OpenAI-compatible API key (*required for OpenAI live mode) |
| `OPENAI_BASE_URL` | No | `https://api.openai.com/v1` | Base URL for OpenAI-compatible API |
| `OPENAI_MODEL` | No | `gpt-4o-mini` | Model identifier for OpenAI-compatible API |
| `AI_TIMEOUT_SECONDS` | No | `25` | Upstream AI request timeout (seconds) |
| `RATE_LIMIT_PER_MINUTE` | No | `30` | Max `/api/chat` requests per IP per minute (`0` disables) |
| `FLASK_ENV` | No | `production` | `development` or `production` |
| `PORT` | No | `5000` | HTTP port for local run / WSGI |

---

## 7. Error Handling & Security Architecture

### 7.1 Error Handling
- Upstream timeouts (`requests.Timeout`) -> `504 GATEWAY_TIMEOUT` (`retryable: true`).
- Upstream HTTP errors / invalid payloads -> `502 AI_PROVIDER_ERROR` (`retryable: true`), without leaking API keys or raw stack traces.
- Validation failures -> `400` with specific error code (`EMPTY_MESSAGE`, `MESSAGE_TOO_LONG`, `INVALID_HISTORY`, `INVALID_JSON`).
- Frontend displays the `.error` banner (`"No reply was received. Your message is saved. Try sending it again."`) with a working **Retry** button.

### 7.2 Logging Without Secrets
- Standard Python `logging` is configured at `INFO` level (no debug dumps of request headers or environment variables).
- Logs record only non-sensitive metadata: request method/path, HTTP status, active `provider`/`mode`, latency, and sanitized error codes.
- `GEMINI_API_KEY`, `OPENAI_API_KEY`, raw `Authorization` / `x-goog-api-key` headers, and full user prompt payloads are **never** written to logs or returned in error responses.

### 7.3 Security Controls
- **No Secrets in Code or Repo:** `.env` is gitignored; `.env.example` contains only empty/placeholder values. API keys are never logged or returned in API responses or error messages.
- **XSS Prevention:** User messages and bot Markdown output are HTML-escaped via `esc(s)` before DOM insertion. No `eval` or unescaped HTML injection.
- **Security Headers:** Every response includes `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and a strict `Content-Security-Policy` (`default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; connect-src 'self'`).
- **Payload & Rate Bounds:** `MAX_CONTENT_LENGTH = 131072` (128 KB), message max `4000` chars, history max `20` turns, and per-IP rate limiting.

---

## 8. Deployment Architecture

- **Local Development:** `python app.py` (uses `PORT` env var, default `5000`).
- **Production WSGI (`Procfile`):**
  ```text
  web: gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60
  ```
- **Render Blueprint (`render.yaml`):** Configures a Python web service running `pip install -r requirements.txt` and `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`, with `AI_PROVIDER=auto`, `FLASK_ENV=production`, and secret env vars (`GEMINI_API_KEY`, `OPENAI_API_KEY`) marked `sync: false` so they are entered securely in the Render dashboard.

---

## 9. External Requirements (Credentials & Services)

| Requirement | Purpose | Required for Local Demo? | Required for Live AI / Delivery? |
|---|---|---|---|
| `GEMINI_API_KEY` or `OPENAI_API_KEY` | Live generative AI responses via Google Gemini or OpenAI-compatible API | No (falls back to Local Demonstration Mode) | Yes (for live AI mode & live AI QA verification) |
| GitHub Authentication (`gh` CLI or SSH/PAT) | Pushing repository to a public GitHub repo (`DEL-1`) | No | Yes (for Stage 7 GitHub push) |
| PaaS Hosting Account (e.g., Render / Railway / PythonAnywhere) | Publicly deployed URL (`DEL-3`) | No | Optional if submitting a recorded demo video instead of a live URL |
