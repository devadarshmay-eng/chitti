# Changelog — Chitti AI Chatbot

All notable milestones and changes in the **Chitti** (`Chitti: a study and project companion`) project are documented in this file.

---

## [1.0.0] - 2026-12-14

### Added
- **Architecture & Specifications:**
  - Defined system architecture, API contract, and repository layout in `ARCHITECTURE.md`, `API_SPECIFICATION.md`, and `PROJECT_STRUCTURE.md`.
- **Flask Backend (`app.py`, `config.py`, `routes/*`, `services/*`):**
  - Implemented `create_app()` factory and WSGI entry point (`app`) with `python-dotenv` environment loading and security headers (`CSP`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).
  - Added `GET /` (`routes/web.py`), `GET /api/health`, and `POST /api/chat` (`routes/api.py`) with standardized JSON error envelopes (`400`, `404`, `405`, `413`, `415`, `429`, `500`, `502`, `504`).
  - Implemented `services/validation.py` (control-character sanitization, `4000`-char message limit, `20`-turn history limit) and `services/rate_limiter.py` (per-IP sliding window).
  - Implemented `services/ai_service.py` with provider routing (`auto`, `gemini`, `openai`, `local`) using direct `requests` REST calls for Google Gemini (`generateContent`) and OpenAI-compatible (`/chat/completions`) APIs.
  - Implemented `services/demo_responder.py` for explicitly labelled **Local Demonstration Mode** (`mode: "demo"`, `provider: "local-demo"`) supporting starter prompts, study queries, and multi-turn `history` follow-ups.
- **Frontend Interface (`templates/index.html`, `static/css/styles.css`, `static/js/app.js`):**
  - Preserved 100% of `ui-reference.html` visual design, typography, responsive mobile drawer (`<=760px`), Markdown parser, code/reply copy buttons, and `localStorage` (`"chitti-v1"`) history.
  - Wired `GET /api/health` boot mode detection (`#mode-note`), `POST /api/chat` multi-turn payload, and per-conversation `AbortController` **Stop** / **Retry** controls.
- **Testing, QA & Security Verification:**
  - Added 23 automated `pytest` unit and integration tests across `tests/test_health.py`, `tests/test_chat_validation.py`, `tests/test_ai_providers.py`, and `tests/test_demo_mode.py` (`23 passed`).
  - Completed browser, API, responsive (`1440px` to `360px`), and security verification in `QA_REPORT.md`, `SECURITY_REPORT.md`, `TEST_CASES.md`, `INTEGRATION_REPORT.md`, and `qa/screenshots/`.
- **Deployment & Documentation:**
  - Added `.gitignore` (resolving `SEC-ISSUE-01`), `Procfile`, `render.yaml`, `README.md`, and `CHANGELOG.md`.
