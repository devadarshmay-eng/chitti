# Project Structure — Chitti AI Chatbot

## 1. Repository Layout

```text
chitti/
├── app.py                      # Flask application factory (create_app) & WSGI entry point (app)
├── config.py                   # Environment-backed configuration & validation
├── requirements.txt            # Production & test Python dependencies
├── Procfile                    # Gunicorn start command for PaaS deployment (Render/Heroku/Railway)
├── render.yaml                 # Render.com Infrastructure-as-Code blueprint
├── .env.example                # Safe template of all supported environment variables
├── .gitignore                  # Excludes .env, __pycache__, .venv, pytest cache, etc.
│
├── routes/
│   ├── __init__.py             # Blueprint registration helper
│   ├── web.py                  # GET / serving templates/index.html
│   └── api.py                  # GET /api/health and POST /api/chat
│
├── services/
│   ├── __init__.py
│   ├── ai_service.py           # Provider router + Gemini REST & OpenAI-compatible REST clients
│   ├── demo_responder.py       # Explicitly labelled Local Demonstration Mode responder
│   ├── rate_limiter.py         # Lightweight thread-safe in-memory per-IP sliding window limiter
│   └── validation.py           # Request JSON, message length (4000), and history validation
│
├── templates/
│   └── index.html              # Exact HTML structure from ui-reference.html (wired to static assets)
│
├── static/
│   ├── css/
│   │   └── styles.css          # Exact CSS from ui-reference.html
│   └── js/
│       └── app.js              # UI controller from ui-reference.html wired to /api/health & /api/chat
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Pytest fixtures (Flask test client, isolated rate limiter/env)
│   ├── test_health.py          # Tests for GET / and GET /api/health (live & demo modes)
│   ├── test_chat_validation.py # Tests for input validation, edge cases, 400/413/415/429 errors
│   ├── test_ai_providers.py    # Mocked Gemini & OpenAI provider tests + timeout/error handling
│   └── test_demo_mode.py       # Tests for Local Demonstration Mode & multi-turn context
│
├── qa/
│   └── screenshots/            # Desktop & mobile verification screenshots + contact sheet (QA)
│
└── docs / engineering artifacts:
    ├── README.md               # User & developer setup, approach, creative process, challenges
    ├── CHANGELOG.md            # Versioned change history
    ├── PROJECT_REQUIREMENTS.md # Source-of-truth requirements
    ├── IMPLEMENTATION_PLAN.md  # Multi-stage execution plan
    ├── TASK_TRACKER.md         # Live task tracker
    ├── ARCHITECTURE.md         # System architecture (this design)
    ├── PROJECT_STRUCTURE.md    # File layout, ownership, and dependencies
    ├── API_SPECIFICATION.md    # HTTP endpoints, schemas, error codes, and limits
    ├── BACKEND_DOCUMENTATION.md# Backend module & service reference
    ├── QA_REPORT.md            # Functional, responsive, and edge-case test results
    ├── SECURITY_REPORT.md      # Security audit & verification results
    ├── TEST_CASES.md           # Detailed test case matrix
    ├── DEPLOYMENT_REPORT.md    # GitHub & deployment verification report
    └── FINAL_AUDIT_REPORT.md   # Independent final audit against requirements
```

---

## 2. File Ownership by Agent Role

| Role | Owned Files |
|---|---|
| **Software Architect** | `ARCHITECTURE.md`, `PROJECT_STRUCTURE.md`, `API_SPECIFICATION.md` |
| **Backend Engineer** | `app.py`, `config.py`, `requirements.txt`, `.env.example`, `routes/*`, `services/*`, `tests/*`, `BACKEND_DOCUMENTATION.md` |
| **Frontend Engineer** | `templates/index.html`, `static/css/styles.css`, `static/js/app.js` |
| **Integration Engineer** | End-to-end verification across `templates/`, `static/`, `routes/`, and `services/` (fixes integration mismatches if any) |
| **QA & Security Engineer** | `qa/screenshots/*`, `QA_REPORT.md`, `SECURITY_REPORT.md`, `TEST_CASES.md` |
| **Documentation Engineer** | `README.md`, `CHANGELOG.md` |
| **DevOps & Deployment Engineer** | `.gitignore`, `Procfile`, `render.yaml`, `DEPLOYMENT_REPORT.md` |
| **Independent Auditor** | `FINAL_AUDIT_REPORT.md` |

---

## 3. Dependencies (`requirements.txt`)

Keep dependencies minimal, pinned to compatible major/minor ranges, and Python 3.13-compatible:

```text
Flask>=3.0.0,<4.0.0
python-dotenv>=1.0.0,<2.0.0
requests>=2.31.0,<3.0.0
gunicorn>=22.0.0,<24.0.0
pytest>=8.0.0,<9.0.0
```

> **Rationale:**
> - `Flask`: Web server, routing, templates, and JSON responses.
> - `python-dotenv`: Loads `.env` in local development without affecting production env vars.
> - `requests`: Clean, reliable HTTPS client for both Google Gemini REST API and OpenAI-compatible REST APIs.
> - `gunicorn`: Production WSGI server for Linux/PaaS deployments (`Procfile` / `render.yaml`).
> - `pytest`: Unit and API integration test runner.
