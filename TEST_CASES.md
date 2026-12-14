# Test Cases — Chitti AI Chatbot

**Scope:** Functional, Chatbot, API, Responsive, and Security verification of the Chitti AI Chatbot (`app.py`, `config.py`, `routes/*`, `services/*`, `templates/index.html`, `static/css/styles.css`, `static/js/app.js`).  
**Note:** Live external AI API calls (`API-LIVE`) are marked **BLOCKED** because no `GEMINI_API_KEY` or `OPENAI_API_KEY` is configured in the environment. Local Demonstration Mode (`mode: "demo"`) is tested separately and is **not** counted as live AI.

---

## 1. Functional Test Cases (Headless Chromium)

| Test ID | Description | Expected | Actual | Status | Evidence | Issue Ref |
|---|---|---|---|---|---|---|
| FUNC-01 | App startup, page load, title, boot `/api/health`, zero console/asset errors | Title is `Chitti: a study and project companion`, `#mode-note` shows Local Demonstration Mode, 0 console/404 errors | Title matched, `#mode-note` displayed `"Local Demonstration Mode: no AI API key configured. Replies are generated locally."`, 0 console/asset errors | **PASS** | `qa/screenshots/desktop-welcome-1440.png` | — |
| FUNC-02 | Empty input validation on `#send` click | `#warn` visible (`Type a message before sending.`), `#input` has `aria-invalid="true"` | `#warn` visible with exact text, `aria-invalid="true"` | **PASS** | Browser run (`qa_browser.py`) | — |
| FUNC-03 | Suggested prompt click (`data-prompt="3"`) sends message and renders user + assistant + code block | User bubble `.user` and `.bot` article with `<pre><code>` rendered | User message and Python debugging reply with fenced code block rendered | **PASS** | `qa/screenshots/desktop-conversation-1440.png` | — |
| FUNC-04 | Copy code (`[data-code]`) and Copy reply (`[data-copy]`) buttons | Both buttons update label to `Copied` and trigger clipboard copy | `code_copied=True`, `reply_copied=True` | **PASS** | `qa/screenshots/desktop-conversation-1440.png` | — |
| FUNC-05 | Multi-turn context follow-up (`"explain simpler"`) in browser | Assistant responds using prior debugging topic context | Assistant replied `"Start at the very last line of the Python error..."` | **PASS** | `qa/screenshots/desktop-conversation-1440.png` | — |
| FUNC-06 | New conversation (`#new`), simulated failure (`#fail`), error banner, and Retry | `#fail` triggers `.error` card (`No reply was received.`) with `Retry`; clicking `Retry` recovers with reply | Error card rendered; `Retry` fetched `200 OK` reply | **PASS** | `qa/screenshots/interactive-error-retry.png` | — |
| FUNC-07 | Loading state (`.writing .typing`) and Stop (`AbortController`) | Clicking `#send` while busy aborts request and renders `.error.stopped` (`You stopped this reply.`) | Loading indicator appeared; clicking `#send` aborted fetch and showed `.error.stopped` | **PASS** | Browser run (`qa_browser.py`) | — |
| FUNC-08 | Clear conversation (`#clear` + `#confirm` modal) | Confirming dialog clears messages and restores welcome screen | Welcome screen `.hello` restored | **PASS** | Browser run (`qa_browser.py`) | — |

---

## 2. Chatbot Test Cases (`POST /api/chat` in Local Demonstration Mode)

| Test ID | Description | Expected | Actual | Status | Evidence | Issue Ref |
|---|---|---|---|---|---|---|
| BOT-01 | Greeting (`"Hi Chitti!"`) | `200 OK` with Chitti greeting | `200 OK`, 253 chars | **PASS** | `qa_api_security.py` | — |
| BOT-02 | Intro/identity (`"Who are you and what is Chitti?"`) | `200 OK` explaining Chitti & μLearn CHN AI IG | `200 OK`, 305 chars | **PASS** | `qa_api_security.py` | — |
| BOT-03 | Basic AI (`"Explain how a neural network learns"`) | `200 OK` with structured explanation | `200 OK`, 516 chars | **PASS** | `qa_api_security.py` | — |
| BOT-04 | Technical debugging (`"Help me debug a Python error: ZeroDivisionError"`) | `200 OK` with debugging guidance & code | `200 OK`, 329 chars | **PASS** | `qa_api_security.py` | — |
| BOT-05 | Learning guidance (`"Make me a 6-week AI study roadmap"`) | `200 OK` with 6-week structured plan | `200 OK`, 985 chars | **PASS** | `qa_api_security.py` | — |
| BOT-06 | Project brainstorming (`"Suggest a beginner AI project"`) | `200 OK` with project ideas | `200 OK`, 355 chars | **PASS** | `qa_api_security.py` | — |
| BOT-07 | Follow-up (`"explain simpler"` with prior neural network history) | `200 OK` referencing prior topic simply | `200 OK`, 271 chars | **PASS** | `qa_api_security.py` | — |
| BOT-08 | Context-dependent recall (`"what did I just ask?"`) | `200 OK` quoting previous user message | `200 OK`, 146 chars | **PASS** | `qa_api_security.py` | — |
| BOT-09 | Unrelated input (`"What is the capital of France?"`) | `200 OK` graceful demo mode response | `200 OK`, 420 chars | **PASS** | `qa_api_security.py` | — |
| BOT-10 | Nonsensical input (`"asdfghjkl qwerty 12345 !@#"`) | `200 OK` graceful fallback without crash | `200 OK`, 416 chars | **PASS** | `qa_api_security.py` | — |
| BOT-11 | Very long valid message (`4000` chars) | `200 OK` handled safely | `200 OK`, 470 chars | **PASS** | `qa_api_security.py` | — |
| BOT-12 | Special chars & XSS payloads (`<script>`, `<img>`, `<svg>`) | `200 OK` without server error | `200 OK`, 469 chars | **PASS** | `qa_api_security.py` | — |
| BOT-13 | Repeated message (`"Hi Chitti!"` with prior identical turn) | `200 OK` consistent response | `200 OK`, 253 chars | **PASS** | `qa_api_security.py` | — |
| BOT-14 | Empty/whitespace message (`"   "`) | `400 Bad Request` (`EMPTY_MESSAGE`) | `400`, `code="EMPTY_MESSAGE"` | **PASS** | `qa_api_security.py` | — |

---

## 3. API Test Cases (`GET /api/health` & `POST /api/chat`)

| Test ID | Description | Expected | Actual | Status | Evidence | Issue Ref |
|---|---|---|---|---|---|---|
| API-01 | `GET /api/health` returns `200` and expected schema | `200 OK` with `status="ok"`, `app="Chitti"`, `mode`, `provider`, `limits` | `200 OK`, `mode="demo"`, `provider="local-demo"`, `ai_configured=false` | **PASS** | `qa_api_security.py` | — |
| API-LIVE | Live external AI API call (Gemini / OpenAI) | Live `200 OK` response from configured external AI provider | Not executed: no `GEMINI_API_KEY` or `OPENAI_API_KEY` configured | **BLOCKED** | `.env` absent; env keys empty | BLK-01 |
| API-02 | Missing `message` field | `400` (`EMPTY_MESSAGE`) | `400`, `EMPTY_MESSAGE` | **PASS** | `qa_api_security.py` | — |
| API-03 | `message` > `4000` chars (`4001`) | `400` (`MESSAGE_TOO_LONG`) | `400`, `MESSAGE_TOO_LONG` | **PASS** | `qa_api_security.py` | — |
| API-04 | Invalid JSON syntax (`"{bad"`) | `400` (`INVALID_JSON`) | `400`, `INVALID_JSON` | **PASS** | `qa_api_security.py` | — |
| API-05 | `Content-Type: text/plain` | `415` (`UNSUPPORTED_MEDIA_TYPE`) | `415`, `UNSUPPORTED_MEDIA_TYPE` | **PASS** | `qa_api_security.py` | — |
| API-06 | Request body > `128 KB` | `413` (`PAYLOAD_TOO_LARGE`) | `413`, `PAYLOAD_TOO_LARGE` | **PASS** | `qa_api_security.py` | — |
| API-07 | Wrong method (`GET /api/chat`) & unknown route (`GET /api/nonexistent`) | `405` (`METHOD_NOT_ALLOWED`) and `404` (`NOT_FOUND`) | `405` and `404` returned as JSON | **PASS** | `qa_api_security.py` | — |
| API-08 | Rate limit exceeded (`RATE_LIMIT_PER_MINUTE=2`, 3rd request) | `429` (`RATE_LIMITED`) with `Retry-After` header | `429`, `Retry-After: 60` | **PASS** | `qa_api_security.py` (test client) | — |
| API-09 | Invalid API key / upstream `401` from Gemini | `502` (`AI_PROVIDER_ERROR`), key not leaked | `502`, `leaked=False` | **PASS** | `qa_api_security.py` (mocked) | — |
| API-10 | Malformed AI response payload | `502` (`AI_PROVIDER_ERROR`) | `502`, `AI_PROVIDER_ERROR` | **PASS** | `qa_api_security.py` (mocked) | — |
| API-11 | Upstream AI timeout (`requests.Timeout`) | `504` (`GATEWAY_TIMEOUT`) | `504`, `GATEWAY_TIMEOUT` | **PASS** | `qa_api_security.py` (mocked) | — |
| API-12 | Unhandled server exception (`RuntimeError`) | `500` (`INTERNAL_ERROR`) without stack trace or secrets | `500`, `INTERNAL_ERROR`, no traceback/secret | **PASS** | `qa_api_security.py` (mocked) | — |

---

## 4. Responsive Test Cases (Headless Chromium)

| Test ID | Description | Expected | Actual | Status | Evidence | Issue Ref |
|---|---|---|---|---|---|---|
| RESP-1440 | Desktop `1440x900` layout & zero horizontal overflow | `scrollWidth <= 1440`, sidebar & composer visible | `scrollWidth=1440`, `sendH=42` | **PASS** | `qa/screenshots/desktop-welcome-1440.png` | — |
| RESP-1280 | Laptop `1280x800` layout & zero horizontal overflow | `scrollWidth <= 1280`, controls accessible | `scrollWidth=1280`, `sendH=42` | **PASS** | `qa/screenshots/laptop-1280.png` | — |
| RESP-768 | Tablet `768x1024` layout & zero horizontal overflow | `scrollWidth <= 768`, readable layout | `scrollWidth=768`, `sendH=42` | **PASS** | `qa/screenshots/tablet-768.png` | — |
| RESP-390 | Mobile `390x844` welcome & conversation layout | `scrollWidth <= 390`, `sendH >= 44`, clean wrapping | `scrollWidth=390`, `sendH=44` | **PASS** | `qa/screenshots/mobile-welcome-390.png`, `mobile-conversation-390.png` | — |
| RESP-390-MENU | Mobile hamburger `#menu` visible at `390px` | `#menu` visible | `menu_vis=True` | **PASS** | `qa/screenshots/mobile-welcome-390.png` | — |
| RESP-DRAWER | Mobile drawer `#side` opens (`#shade` visible) and closes | Opens and closes cleanly | `open=True`, `closed=True` | **PASS** | Browser run (`qa_browser.py`) | — |
| RESP-360 | Small mobile `360x740` layout & zero horizontal overflow | `scrollWidth <= 360`, `sendH >= 44`, readable | `scrollWidth=360`, `sendH=44` | **PASS** | `qa/screenshots/mobile-small-360.png` | — |

---

## 5. Security Test Cases

| Test ID | Description | Expected | Actual | Status | Evidence | Issue Ref |
|---|---|---|---|---|---|---|
| SEC-HDR | Security headers & absence of wildcard CORS on `GET /` | `nosniff`, `DENY`, `strict-origin-when-cross-origin`, CSP, no `Access-Control-Allow-Origin` | All security headers present; `Access-Control-Allow-Origin: None` | **PASS** | `qa_api_security.py` | — |
| SEC-01 | Root `.gitignore` exists to protect `.env` and caches | `.gitignore` present at repo root | Verified `.gitignore` at repo root excluding `.env`, `.env.*` (`!.env.example`), `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.venv/`, `venv/` | **PASS** *(Regression)* | `.gitignore` | SEC-ISSUE-01 (Fixed) |
| SEC-02 | No `.env` secret file committed/present in workspace | `.env` not present | `.env exists=False` | **PASS** | `qa_api_security.py` | — |
| SEC-03 | Static scan for hardcoded API keys/secrets | 0 matches across `.py`, `.html`, `.css`, `.js` | `hits=[]` | **PASS** | `qa_api_security.py` | — |
| SEC-XSS | XSS payload rendering in browser DOM (`<img>`, `<script>`) | Escaped in DOM, 0 `alert()` dialogs, CSP blocks `eval()` | `&lt;img...&gt; &lt;script&gt;...`, `dialogs=[]` | **PASS** | `qa/screenshots/desktop-conversation-1440.png` | — |
