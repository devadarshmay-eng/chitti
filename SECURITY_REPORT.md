# Security Report — Chitti AI Chatbot

**Role:** Independent Application Security Tester (Agent 5)  
**Date:** 2026-12-14  
**Scope:** Source code (`app.py`, `config.py`, `routes/*`, `services/*`, `templates/*`, `static/*`), dependency manifest (`requirements.txt`), environment/secret hygiene, HTTP security headers, CORS, XSS, and error disclosure.

---

## 1. Security Assessment Summary

| Check ID | Area | Result | Severity | Notes |
|---|---|---|---|---|
| SEC-01 | `.gitignore` presence | **PASS** *(Regression)* | — | Root `.gitignore` created and verified excluding `.env`, `.env.*` (`!.env.example`), `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.venv/`, `venv/`. |
| SEC-02 | Secret files in workspace | **PASS** | — | `.env` does not exist; only `.env.example` with empty keys is present. |
| SEC-03 | Hardcoded API keys / credentials | **PASS** | — | Regex scan across `.py`, `.html`, `.css`, `.js`, `.example` found 0 secrets. |
| SEC-HDR | HTTP security headers & CORS | **PASS** | — | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Content-Security-Policy` present; no wildcard `Access-Control-Allow-Origin`. |
| SEC-XSS | XSS & HTML escaping | **PASS** | — | `esc(s)` escapes `& < > "` before DOM insertion; `<img onerror>` and `<script>` rendered literally with 0 `alert()` executions; CSP `script-src 'self'` actively blocks `eval()`. |
| API-09 / API-12 | Error & secret disclosure | **PASS** | — | Upstream `401` (`502 AI_PROVIDER_ERROR`) and unhandled `RuntimeError` (`500 INTERNAL_ERROR`) do not leak API keys or Python tracebacks. |
| SEC-04 | Rate-limit IP extraction | **INFO** | Low | `routes/api.py:_client_ip()` trusts `X-Forwarded-For` directly; if exposed without a trusted reverse proxy, a client can spoof `X-Forwarded-For` to bypass per-IP rate limiting. |
| SEC-05 | Debug configuration | **PASS** | — | `FLASK_ENV` defaults to `production`, so `app.run(..., debug=False)` by default. |
| SEC-06 | Dependencies (`requirements.txt`) | **PASS** | — | Minimal 5-package list (`Flask`, `python-dotenv`, `requests`, `gunicorn`, `pytest`) with upper-bound major pins and no unnecessary packages. |

---

## 2. Detailed Findings

### [RESOLVED] `SEC-ISSUE-01`: Missing Root `.gitignore`
- **Status:** **PASS** *(Fixed in regression)* (`SEC-01`)
- **Evidence:** Root `.gitignore` now exists and excludes `.env`, `.env.*` (`!.env.example`), `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.venv/`, `venv/`, `env/`, `*.log`, `.DS_Store`, and `Thumbs.db`.

### [LOW / INFO] `SEC-04`: `X-Forwarded-For` Trust in Rate Limiter
- **Location:** `routes/api.py` (`_client_ip()`)
- **Detail:** `_client_ip()` reads the first IP from `X-Forwarded-For` whenever present. Behind Render/Gunicorn this is standard, but if deployed directly on a VM without a proxy stripping/overwriting `X-Forwarded-For`, an attacker can rotate the header to bypass `SlidingWindowRateLimiter`.
- **Recommendation:** Document that production deployments should sit behind a reverse proxy (e.g., Render/Nginx) that sets `X-Forwarded-For`, or use Werkzeug `ProxyFix` with explicit `x_for=1`.

---

## 3. Verified Security Controls
- **No Frontend Secret Exposure:** `GET /api/health` returns only `mode`, `provider`, `model`, and boolean `ai_configured`—never key values.
- **Payload & Input Bounds:** `MAX_CONTENT_LENGTH = 131072` (128 KB), `message` trimmed and bounded to `4000` chars, control characters stripped (preserving `\n`, `\r`, `\t`), `history` capped at `20` turns.
- **Content Security Policy:** `default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; connect-src 'self'` enforced by Chromium during browser testing.
