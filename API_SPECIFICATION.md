# API Specification — Chitti AI Chatbot

**Base URL (Local):** `http://127.0.0.1:5000`  
**Content-Type (API):** `application/json; charset=utf-8`  
**Maximum Request Body Size:** `131072` bytes (`128 KB`)

---

## 1. Endpoints Overview

| Method | Path | Purpose | Auth |
|---|---|---|---|
| `GET` | `/` | Serves the Chitti web interface (`templates/index.html`) | None |
| `GET` | `/api/health` | Returns service health, active AI mode (`live` / `demo`), provider, and limits | None |
| `POST` | `/api/chat` | Accepts user message + conversation history and returns Chitti's reply | None |

---

## 2. `GET /`

Renders `templates/index.html` (preserving 100% of `ui-reference.html` UI).

- **Response `200 OK`:** `text/html; charset=utf-8`

---

## 3. `GET /api/health`

Used by the frontend on page load (and by deployment health checks) to inspect backend readiness and whether live AI or Local Demonstration Mode is active.

### Response `200 OK`
```json
{
  "status": "ok",
  "app": "Chitti",
  "mode": "demo",
  "provider": "local-demo",
  "model": "chitti-local-demo-v1",
  "ai_configured": false,
  "max_message_length": 4000,
  "max_history_messages": 20,
  "timestamp": "2026-12-14T10:15:00Z"
}
```

#### Field Definitions
| Field | Type | Values / Description |
|---|---|---|
| `status` | `string` | `"ok"` |
| `app` | `string` | `"Chitti"` |
| `mode` | `string` | `"live"` when a generative AI API key is active; `"demo"` when running in Local Demonstration Mode |
| `provider` | `string` | `"gemini"`, `"openai"`, or `"local-demo"` |
| `model` | `string` | Active model name (e.g. `"gemini-2.5-flash"`, `"gpt-4o-mini"`, or `"chitti-local-demo-v1"`) |
| `ai_configured` | `boolean` | `true` if `mode === "live"`, else `false` |
| `max_message_length` | `integer` | `4000` (matches `<textarea maxlength="4000">` in `ui-reference.html`) |
| `max_history_messages` | `integer` | `20` |
| `timestamp` | `string` | ISO-8601 UTC timestamp |

---

## 4. `POST /api/chat`

Processes a user message with optional prior conversation history and returns Chitti's reply.

### Request Headers
- `Content-Type: application/json`

### Request Body Schema
```json
{
  "message": "Explain how a neural network learns",
  "conversation_id": "n",
  "history": [
    {
      "role": "user",
      "content": "Hi Chitti!"
    },
    {
      "role": "assistant",
      "content": "Hello! I'm Chitti, your study and project companion. What are you working on today?"
    }
  ]
}
```

#### Request Validation Rules
| Field | Type | Required | Constraints |
|---|---|---|---|
| `message` | `string` | **Yes** | Must be a string. After `.strip()`, length must be `>= 1` and `<= 4000` characters. |
| `conversation_id` | `string` | No | Optional identifier from client `localStorage`. If provided, must be a string `<= 64` characters. |
| `history` | `array` | No | Optional array of prior turn objects (default `[]`). Maximum `20` items. |
| `history[].role` | `string` | Yes (if item present) | Must be `"user"` or `"assistant"`. |
| `history[].content` | `string` | Yes (if item present) | Must be a non-empty string, `<= 8000` characters. |

> **Note on Trimming:** Leading/trailing whitespace on `message` is trimmed for validation and generation. Control characters other than `\n`, `\r`, and `\t` are stripped safely.

### Success Response `200 OK`
```json
{
  "reply": "A neural network learns by guessing, measuring how wrong the guess was, and adjusting...",
  "mode": "live",
  "provider": "gemini",
  "model": "gemini-2.5-flash",
  "conversation_id": "n",
  "timestamp": "2026-12-14T10:15:05Z"
}
```

---

## 5. Error Responses & Status Codes

All API error responses use a consistent JSON envelope:

```json
{
  "error": {
    "code": "EMPTY_MESSAGE",
    "message": "Type a message before sending.",
    "retryable": false
  }
}
```

### Error Code Reference

| HTTP Status | `error.code` | `retryable` | Trigger Condition |
|---|---|---|---|
| `400` | `INVALID_JSON` | `false` | Request body is not valid JSON or not a JSON object. |
| `400` | `EMPTY_MESSAGE` | `false` | `message` is missing, not a string, or empty/whitespace-only. |
| `400` | `MESSAGE_TOO_LONG` | `false` | `message` exceeds `4000` characters after trimming. |
| `400` | `INVALID_HISTORY` | `false` | `history` is not a list, exceeds `20` items, or an item has invalid `role`/`content`. |
| `400` | `INVALID_CONVERSATION_ID` | `false` | `conversation_id` is not a string or exceeds `64` characters. |
| `404` | `NOT_FOUND` | `false` | Unknown route under `/api/*`. |
| `405` | `METHOD_NOT_ALLOWED` | `false` | Wrong HTTP method (e.g., `GET /api/chat`). |
| `413` | `PAYLOAD_TOO_LARGE` | `false` | Request body exceeds `128 KB`. |
| `415` | `UNSUPPORTED_MEDIA_TYPE` | `false` | `POST /api/chat` missing `application/json` Content-Type. |
| `429` | `RATE_LIMITED` | `true` | Client IP exceeded `RATE_LIMIT_PER_MINUTE` (default `30` req/min). Includes `Retry-After` header. |
| `502` | `AI_PROVIDER_ERROR` | `true` | Upstream AI provider returned an HTTP error, invalid response, or missing API key when forced. |
| `504` | `GATEWAY_TIMEOUT` | `true` | Upstream AI provider timed out (`AI_TIMEOUT_SECONDS`, default `25s`). |
| `500` | `INTERNAL_ERROR` | `true` | Unexpected unhandled server error (no stack traces or secrets exposed). |

---

## 6. Frontend Integration Contract

1. **Boot & Mode Note:** On page load, `app.js` calls `GET /api/health` and updates the mode status `<p class="note">` (distinct from `#warn`) to show whether `live` AI or `demo` (Local Demonstration Mode) is active.
2. **Send & History:** On submit, `app.js` appends `{ r: "u", t }` to `cur().msgs`, moves the conversation to the top of `data.list`, saves to `localStorage` (`"chitti-v1"`), and sends `POST /api/chat` with `message`, `conversation_id`, and `history` (up to the last `20` prior turns).
3. **Abort / Stop:** When the user clicks **Stop** (`#send` while busy), `app.js` aborts the in-flight `fetch("/api/chat")` via `AbortController`. The browser catches `AbortError`, sets `c.stopped = true`, and renders the `.error.stopped` card (`"You stopped this reply."`) with a **Retry** button.
4. **Error & Retry:** On any non-2xx response or network failure, `app.js` does **not** append an assistant message, leaving the last message in `c.msgs` as `{ r: "u", t: "..." }`. `render()` automatically displays the `.error` card (`"No reply was received. Your message is saved. Try sending it again."`) with a **Retry** button that re-invokes `POST /api/chat` with the same `message` and preceding `history`.
5. **History Switching (`#history`):** Clicking a conversation in `#history` switches `data.cur` in `localStorage` and re-renders its messages locally; the next `POST /api/chat` sends that conversation's `history`.
6. **New Conversation (`#new`):** Focuses an existing empty conversation or prepends a new `{ id, title: "New conversation", msgs: [] }` in `localStorage`; its next `POST /api/chat` sends `history: []`.
7. **Clear Conversation (`#clear` + `#confirm`):** After modal confirmation, aborts any in-flight `AbortController` for `c.id`, resets `c.msgs = []` and `c.title = "New conversation"` in `localStorage` (no backend DELETE call needed).
8. **Simulated Failure (`#fail`):** Clicking `"Simulate a failed reply"` sets `failNext = true` in `app.js`; on the next send, the frontend simulates a failed reply after a brief delay so the error/retry UI can be demonstrated even when the backend is healthy.
