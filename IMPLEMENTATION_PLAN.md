# IMPLEMENTATION_PLAN.md

## Project: Chitti — Study & Project Companion Chatbot
**Scope:** Complete autonomous software delivery for the μLearn CHN AI IG Lead selection task (excluding the 3-month leadership plan).

## Execution Stages (Sequential & Gated)

### Stage 1: Requirement Extraction & Architecture
- **Owner:** Coordinator + Software Architect (`architect`)
- **Inputs:** Assignment PDF, `ui-reference.html`, `PROJECT_REQUIREMENTS.md`
- **Outputs:** `PROJECT_REQUIREMENTS.md`, `IMPLEMENTATION_PLAN.md`, `TASK_TRACKER.md`, `ARCHITECTURE.md`, `PROJECT_STRUCTURE.md`, `API_SPECIFICATION.md`
- **Gate:** Architecture clearly defines directory layout, dependencies, API contract, session/history model, AI provider config, demo mode separation, and external credential needs.

### Stage 2: Backend & Frontend Development
- **Owners:** Backend Engineer (`backend`), Frontend Engineer (`frontend`) — parallelized with strict file ownership after Stage 1.
- **Backend Outputs:** Python Flask backend (`app.py` / modular package), `requirements.txt`, `.env.example`, unit/API tests, `BACKEND_DOCUMENTATION.md`.
- **Frontend Outputs:** Integrated `ui-reference.html` preserving exact design/branding ("Chitti") wired to the documented API contract (replacing prototype-only mock replies in production mode, supporting live/demo indicator, error/retry, stop, copy, history, new/clear chat, mobile drawer).
- **Gate:** Backend passes unit tests; frontend preserves `ui-reference.html` design and implements all interactive controls.

### Stage 3: Integration
- **Owner:** Integration Engineer (`integrator`)
- **Tasks:** Connect frontend and backend end-to-end, verify request/response schemas, session/context retention, loading/stop/retry/error states, duplicate-submission prevention, and run the integrated app locally.
- **Outputs:** `INTEGRATION_REPORT.md` (or section in tracker/changelog), verified running local application.

### Stage 4: Independent QA & Security Testing
- **Owner:** QA & Security Engineer (`qa`)
- **Tasks:** Launch integrated app, run functional, chatbot, API failure, responsive (1440, 1280, 768, 390, 360px), and security checks; capture individual full-resolution screenshots + 1 labelled contact sheet in `qa/screenshots/`.
- **Outputs:** `TEST_CASES.md`, `QA_REPORT.md`, `SECURITY_REPORT.md`, screenshots.
- **Gate:** Zero unresolved critical/high defects; honest `BLOCKED` marking for any live AI test if no API key is configured.

### Stage 5: Bug Fixing & Regression Testing
- **Owners:** Coordinator assigns defects to `backend` / `frontend` / `integrator`; `qa` performs regression testing.
- **Gate:** All critical and high-priority defects resolved and re-verified.

### Stage 6: Documentation
- **Owner:** Documentation Engineer (`docs`)
- **Outputs:** `README.md` (complete, accurate, reproducible, referencing actual screenshots and challenges).
- **Gate:** Commands and paths verified against actual codebase.

### Stage 7: GitHub & Deployment
- **Owner:** DevOps & Deployment Engineer (`devops`)
- **Tasks:** Verify `.gitignore`, repo cleanliness, deployment config (e.g., Render/Railway/Fly/Vercel/PythonAnywhere as appropriate), push to public GitHub repo and deploy if credentials/auth available, verify public URL live, else document exact remaining manual owner actions.
- **Outputs:** `.gitignore`, deployment config, `DEPLOYMENT_REPORT.md`.

### Stage 8: Independent Final Requirements Audit
- **Owner:** Independent Requirements Auditor (`auditor`)
- **Tasks:** Independently inspect source code, running app, reports, screenshots, and repo against `PROJECT_REQUIREMENTS.md`.
- **Outputs:** `FINAL_AUDIT_REPORT.md` with `PASS` / `CONDITIONAL` / `FAIL`.
- **Gate:** If `FAIL`, loop back to fix defects and re-audit.
