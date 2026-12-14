# QA Report — Chitti AI Chatbot

**Role:** Independent Senior QA Engineer & Application Security Tester (Agent 5)  
**Date:** 2026-12-14  
**Target:** Chitti AI Chatbot (`app.py`, `config.py`, `routes/*`, `services/*`, `templates/index.html`, `static/css/styles.css`, `static/js/app.js`, `tests/*`)

---

## 1. Executive Summary

| Suite / Category | Total | PASS | FAIL | BLOCKED |
|---|---:|---:|---:|---:|
| Backend Unit & Integration (`pytest -v`) | 23 | 23 | 0 | 0 |
| Functional (Headless Chromium) | 8 | 8 | 0 | 0 |
| Chatbot Behavior (Local Demo Mode) | 14 | 14 | 0 | 0 |
| API Contract & Error Handling | 13 | 12 | 0 | 1 |
| Responsive UI (`1440`, `1280`, `768`, `390`, `360`) | 7 | 7 | 0 | 0 |
| Security Checks | 5 | 5 | 0 | 0 |
| **Total (excluding `pytest` overlap)** | **47** | **46** | **0** | **1** |

- **Overall Assessment:** The Chitti web application, UI preservation (`ui-reference.html`), client-side Markdown/XSS escaping, `AbortController` Stop/Retry flow, API validation, rate limiting, and responsive layouts (`1440px` down to `360px`) are solid and pass verification.
- **Defect Resolved (Regression):** `SEC-ISSUE-01` (`SEC-01`) — Initially failed because root `.gitignore` was missing; DevOps created `.gitignore` excluding `.env`, `.env.*` (`!.env.example`), `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, and virtual environments. Regression check **PASS**.
- **Blocked Test:** `API-LIVE` (`BLK-01` **BLOCKED**) — No `GEMINI_API_KEY` or `OPENAI_API_KEY` is configured in the environment. Live external AI API calls could not be executed; Local Demonstration Mode (`mode: "demo"`) is explicitly labelled and does **not** count as live AI.

---

## 2. Environment & Test Execution Details

- **OS / Runtime:** Windows, Python `3.13.7`, `pytest 8.4.1`, Playwright Chromium (headless).
- **Automated Backend Suite:** `python -m pytest -v` -> **23 passed in 0.15s**.
- **Live Server Verification:** Launched `python app.py` on local ports (`5055` for HTTP API/chatbot tests, `5056` for Playwright browser tests) and terminated cleanly after each run.
- **Mocked Server Tests:** Flask `create_app(...).test_client()` with `unittest.mock.patch` for `429 RATE_LIMITED`, `502 AI_PROVIDER_ERROR` (upstream 401 & malformed JSON), `504 GATEWAY_TIMEOUT`, and `500 INTERNAL_ERROR`.

---

## 3. Defects & Blockers

### `SEC-ISSUE-01` (High — Resolved) — Missing Root `.gitignore`
- **Test ID:** `SEC-01` (**PASS** after regression)
- **Description:** Initially no `.gitignore` existed at `c:\Users\Devadarsh\Desktop\Hackathon\chitti\.gitignore`.
- **Resolution:** Root `.gitignore` was created by DevOps excluding `.env`, `.env.*` (`!.env.example`), `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.venv/`, `venv/`, `env/`, `*.log`, `.DS_Store`, `Thumbs.db`. Verified by QA regression check + `pytest -v` (23 passed).

### `BLK-01` (Blocked) — Live External AI API Verification
- **Test ID:** `API-LIVE` (**BLOCKED**)
- **Description:** Neither `GEMINI_API_KEY` nor `OPENAI_API_KEY` is set in the environment.
- **Recommendation:** Supply a valid `GEMINI_API_KEY` or `OPENAI_API_KEY` in `.env` (never committed) and run an end-to-end live `POST /api/chat` check before final submission.

---

## 4. Visual Evidence (`qa/screenshots/`)

All 8 full-resolution screenshots and the combined labelled contact sheet were captured from the live Flask app in headless Chromium and visually inspected:

- `qa/screenshots/desktop-welcome-1440.png` (1440×900 welcome view)
- `qa/screenshots/desktop-conversation-1440.png` (1440×900 multi-turn + escaped XSS payload)
- `qa/screenshots/laptop-1280.png` (1280×800 laptop view)
- `qa/screenshots/tablet-768.png` (768×1024 tablet view)
- `qa/screenshots/mobile-welcome-390.png` (390×844 mobile welcome + hamburger menu)
- `qa/screenshots/mobile-conversation-390.png` (390×844 mobile conversation)
- `qa/screenshots/mobile-small-360.png` (360×740 small mobile conversation)
- `qa/screenshots/interactive-error-retry.png` (1440×900 simulated error banner + Retry button)
- `qa/screenshots/contact-sheet.png` (1192×1928 combined labelled contact sheet)

Full test matrix is recorded in [TEST_CASES.md](file:///c:/Users/Devadarsh/Desktop/Hackathon/chitti/TEST_CASES.md) and security findings in [SECURITY_REPORT.md](file:///c:/Users/Devadarsh/Desktop/Hackathon/chitti/SECURITY_REPORT.md).
