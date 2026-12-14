# Chitti — A Study and Project Companion

**Chitti** (`Chitti: a study and project companion`) is a lightweight, full-stack AI chatbot web application built for the **μLearn CHN AI Interest Group (IG) Lead** selection task (College of Engineering Chengannur). It pairs a clean, distraction-free study interface with a stateless Flask backend, configurable generative AI provider routing (Google Gemini or OpenAI-compatible APIs), and an explicitly labelled **Local Demonstration Mode** when no API key is configured.

---

## 1. Project Purpose & Problem Addressed

Students learning AI and software development often bounce between cluttered, heavy dashboards or generic chat tools that either obscure how the system works or require complex setup just to test locally.

**Chitti** addresses this by providing:
- A focused **study and project companion** tailored to explaining AI concepts, planning structured study roadmaps, brainstorming beginner-friendly demo projects, and debugging Python tracebacks step by step.
- A **transparent, reproducible architecture** with zero database overhead, zero frontend build tools, and clear separation between live generative AI responses and local fallback demonstrations.

---

## 2. Main Features

- **Multi-Turn Conversation Context:** Sends up to the last `20` prior turns per conversation to `/api/chat` so follow-up questions (*"explain simpler"*, *"give an example"*, *"what did I just ask?"*) retain context.
- **4 Curated Starter Prompts:** One-click welcome prompts for neural networks, a 6-week AI study roadmap, beginner AI project ideas, and Python traceback debugging.
- **Formatted Code Blocks & Copy Controls:** Parses Markdown headings (`###`), bullet/numbered lists, bold emphasis, and fenced code blocks (` ```lang `) with one-click **Copy code** and **Copy** reply buttons (with clipboard fallback and toast feedback).
- **Client-Synced History Sidebar (`localStorage`):** Persists multiple conversations locally under `"chitti-v1"`, allowing instant switching between past threads.
- **New & Clear Conversation:** Start a fresh thread (`New conversation`) or reset the active thread (`Clear`) behind a native confirmation dialog (`<dialog>`).
- **Stop & Retry Controls:** In-flight requests use `AbortController` so users can click **Stop** mid-request or **Retry** after a network/provider failure without losing their typed message. Includes a *"Simulate a failed reply"* toggle in the sidebar for testing error recovery.
- **Responsive Mobile Drawer:** Adapts cleanly from desktop (`1440px` / `1280px`) and tablet (`768px`) down to mobile (`390px` / `360px`) with a slide-over navigation drawer, `Escape`-key dismissal, and `visualViewport` keyboard handling.
- **Configurable AI Providers + Local Demonstration Mode:** Supports Google Gemini (`GEMINI_API_KEY`) and OpenAI-compatible APIs (`OPENAI_API_KEY`, `OPENAI_BASE_URL`), or falls back automatically to an explicitly labelled **Local Demonstration Mode** (`mode: "demo"`, `provider: "local-demo"`) when no key is set.

---

## 3. Technology Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.11+ (verified on Python 3.13.7), Flask 3.x (`Flask>=3.0.0,<4.0.0`) |
| **HTTP Client** | `requests>=2.31.0,<3.0.0` (direct HTTPS REST calls to Gemini & OpenAI-compatible APIs) |
| **Configuration** | `python-dotenv>=1.0.0,<2.0.0` (loads `.env` in local development) |
| **WSGI Server** | `gunicorn>=22.0.0,<24.0.0` (production Linux/PaaS server) |
| **Frontend** | Vanilla HTML5, CSS3, ES6+ JavaScript (`templates/index.html`, `static/css/styles.css`, `static/js/app.js`) |
| **Testing** | `pytest>=8.0.0,<9.0.0` (unit & API integration suite), Playwright Chromium (UI/responsive verification) |

---

## 4. Architecture Overview & How It Works

Chitti is a **stateless, single-service Flask application** with **client-synced conversation history**:

```text
Browser (templates/index.html + static/css/styles.css + static/js/app.js)
  ├── Stores conversations & active ID in localStorage ("chitti-v1")
  ├── GET  /api/health  ──► Checks mode ("live" vs "demo") and limits
  └── POST /api/chat    ──► Sends { message, conversation_id, history (<=20 turns) }
                                  │
                                  ▼
Flask Backend (app.py -> routes/api.py)
  ├── SlidingWindowRateLimiter (30 req/min per IP default)
  ├── validate_chat_payload() (128 KB body limit, 4000-char message, control-char strip)
  └── services/ai_service.py (Provider Router + CHITTI_SYSTEM_PROMPT)
        ├── "gemini"     -> Google Gemini REST (generateContent)
        ├── "openai"     -> OpenAI-compatible REST (/chat/completions)
        └── "local-demo" -> services/demo_responder.py (explicitly labelled demo mode)
```

### Provider Routing (`AI_PROVIDER`)
- `auto` *(default)*: Uses `gemini` if `GEMINI_API_KEY` is set; else `openai` if `OPENAI_API_KEY` is set; else `local-demo`.
- `gemini`: Forces Google Gemini REST API (`GEMINI_API_KEY` required; returns `502 AI_PROVIDER_ERROR` if missing).
- `openai`: Forces OpenAI-compatible Chat Completions API (`OPENAI_API_KEY` required).
- `local`: Forces **Local Demonstration Mode** even if API keys are present.

---

## 5. Local Installation & Setup

### Prerequisites
- **Python 3.11+** (tested on Python 3.13.7)
- `pip` and `git`

### 1. Clone the Repository & Create a Virtual Environment
```bash
git clone <your-repository-url>
cd chitti
python -m venv .venv
```

Activate the virtual environment:
- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables (`.env`)
Copy `.env.example` to `.env`:
- **Windows (PowerShell):** `Copy-Item .env.example .env`
- **macOS / Linux:** `cp .env.example .env`

#### Option A: Run Immediately in Local Demonstration Mode (No API Key Required)
Leave `GEMINI_API_KEY` and `OPENAI_API_KEY` blank (or set `AI_PROVIDER=local`). Chitti will start in **Local Demonstration Mode** and clearly display this status below the message box.

#### Option B: Configure Live Generative AI
- **Google Gemini:**
  1. Obtain an API key from [Google AI Studio](https://aistudio.google.com/).
  2. Set `GEMINI_API_KEY=your_key_here` in `.env` (default model: `gemini-2.5-flash`).
- **OpenAI-Compatible API (OpenAI, Groq, OpenRouter, Ollama, etc.):**
  1. Obtain an API key from your provider.
  2. Set `OPENAI_API_KEY=your_key_here` in `.env` (defaults: `OPENAI_BASE_URL=https://api.openai.com/v1`, `OPENAI_MODEL=gpt-4o-mini`).

> **Security Note:** Never commit `.env` or paste API keys into source files or public repositories. `.gitignore` excludes `.env` and `.env.*` (while keeping `.env.example`).

### 4. Start the Application
- **Local Development Server (Windows, macOS, Linux):**
  ```bash
  python app.py
  ```
  Open `http://127.0.0.1:5000` in your browser.

- **Production WSGI Server (Linux / macOS):**
  ```bash
  gunicorn app:app --bind 0.0.0.0:5000 --workers 2 --threads 4 --timeout 60
  ```

### 5. Run the Automated Test Suite
```bash
pytest -v
```
*(Verified: `23 passed` covering health/mode routing, request validation, rate limiting, mocked Gemini/OpenAI providers, error handling, and Local Demonstration Mode.)*

---

## 6. How to Use the Chatbot & Example Conversations

1. Open `http://127.0.0.1:5000`. Check the status line beneath the input box to confirm whether **Local Demonstration Mode** or live AI mode is active.
2. Click any of the **4 starter prompts** on the welcome screen, or type your own question (`Enter` to send, `Shift+Enter` for a newline).
3. Use **Copy** on any reply or **Copy code** on fenced code blocks.
4. Use **New conversation** in the sidebar to start a separate topic, switch threads under **History**, or click **Clear** to reset the active conversation.
5. Click the **Stop** icon while Chitti is replying to abort the request, or click **Retry** if an error occurs.

### Example Conversations

**Example 1 — Concept Explanation + Follow-Up (Multi-Turn Context)**
- **User:** `Explain how a neural network learns`
- **Chitti:** Breaks down the forward pass, loss calculation, backpropagation, and weight updates in plain language.
- **User:** `Explain it simpler`
- **Chitti:** Refines the explanation using a free-throw practice analogy based on the prior turn in `history`.

**Example 2 — Python Debugging**
- **User:** `Help me debug a Python error: ZeroDivisionError: division by zero`
- **Chitti:** Explains why the error happens and provides a guarded Python code snippet with a **Copy code** button.

---

## 7. Screenshots

All screenshots below were captured from the live Flask application in headless Chromium during QA verification (`qa/screenshots/`):

| Desktop Welcome (`1440×900`) | Desktop Conversation (`1440×900`) |
|---|---|
| ![Desktop Welcome](qa/screenshots/desktop-welcome-1440.png) | ![Desktop Conversation](qa/screenshots/desktop-conversation-1440.png) |

| Mobile Welcome (`390×844`) | Error & Retry State (`1440×900`) |
|---|---|
| ![Mobile Welcome](qa/screenshots/mobile-welcome-390.png) | ![Interactive Error Retry](qa/screenshots/interactive-error-retry.png) |

For the full multi-viewport overview (`1440px`, `1280px`, `768px`, `390px`, `360px`), see the combined QA contact sheet:

![Chitti Multi-Viewport Contact Sheet](qa/screenshots/contact-sheet.png)

### Live Walkthrough Video
A full screen-recorded walkthrough of Chitti running live (`gemini-3.5-flash-lite`)—covering starter prompts, multi-turn conversation, Python code copying, history switching, error/retry recovery, clear dialog, and mobile drawer responsiveness—is embedded below (click the preview to open the full-resolution MP4):

[![Chitti Live Walkthrough Preview](demo/chitti-preview.gif)](https://github.com/devadarshmay-eng/chitti/blob/main/demo/chitti-demo.mp4)

- **Full-Resolution Video (GitHub):** [demo/chitti-demo.mp4](https://github.com/devadarshmay-eng/chitti/blob/main/demo/chitti-demo.mp4) ([Direct Raw Link](https://github.com/devadarshmay-eng/chitti/raw/main/demo/chitti-demo.mp4))

---

## 8. Deployment Information

- **Live Deployed Application (Vercel):** https://chitti-gules.vercel.app
- **Health Endpoint:** https://chitti-gules.vercel.app/api/health (`mode: "live"`, `provider: "gemini"`, `model: "gemini-3.5-flash-lite"`)
- **Demo Walkthrough Video:** [demo/chitti-demo.mp4](https://github.com/devadarshmay-eng/chitti/blob/main/demo/chitti-demo.mp4)

Chitti is deployed on **Vercel** (Python/Flask runtime via `vercel.json`) with encrypted production environment variables (`GEMINI_API_KEY`, `GEMINI_MODEL`, `FLASK_ENV=production`) and built-in anti-abuse protections (`10` req/min/IP, `40` req/hr/IP, `250` req/day cap, `600` max output tokens, same-origin enforcement on `POST /api/chat`). Render/Gunicorn configs (`Procfile`, `render.yaml`) are also included for alternative PaaS hosting.

---

## 9. Project Folder Structure

```text
chitti/
├── app.py                      # Flask application factory (create_app) & WSGI entry point (app)
├── config.py                   # Environment-backed configuration & payload/rate limits
├── requirements.txt            # Minimal Python dependencies (Flask, dotenv, requests, gunicorn, pytest)
├── Procfile                    # Gunicorn start command for PaaS deployment
├── render.yaml                 # Render.com Blueprint configuration
├── .env.example                # Safe template of supported environment variables
├── .gitignore                  # Excludes .env, __pycache__, .pytest_cache, .venv, etc.
├── routes/
│   ├── __init__.py             # Blueprint registration
│   ├── web.py                  # GET / serving templates/index.html
│   └── api.py                  # GET /api/health and POST /api/chat
├── services/
│   ├── __init__.py
│   ├── ai_service.py           # Provider router + Gemini REST & OpenAI-compatible REST clients
│   ├── demo_responder.py       # Explicitly labelled Local Demonstration Mode responder
│   ├── rate_limiter.py         # Thread-safe in-memory per-IP sliding window rate limiter
│   └── validation.py           # Input sanitization, length limits (4000), and history validation
├── templates/
│   └── index.html              # Web UI template preserving ui-reference.html
├── static/
│   ├── css/styles.css          # Design tokens, layout, responsive drawer, and component styles
│   └── js/app.js               # Client state (localStorage), AbortController Stop/Retry, Markdown parser
├── tests/
│   ├── conftest.py             # Pytest fixtures
│   ├── test_health.py          # Route, health mode, and security header tests
│   ├── test_chat_validation.py # Validation, sanitization, payload limit, and rate-limit tests
│   ├── test_ai_providers.py    # Mocked Gemini/OpenAI REST, timeout (504), and error (502) tests
│   └── test_demo_mode.py       # Local Demonstration Mode & multi-turn context tests
├── qa/
│   └── screenshots/            # Desktop, tablet, mobile, and interactive state screenshots
├── demo/
│   └── chitti-demo.mp4         # Recorded live walkthrough video (desktop + mobile UI)
├── README.md                   # Project documentation (this file)
├── CHANGELOG.md                # Versioned project milestones
├── PROJECT_REQUIREMENTS.md     # Source-of-truth task requirements
├── ARCHITECTURE.md             # System & security architecture
├── API_SPECIFICATION.md        # HTTP endpoints, schemas, and error codes
├── BACKEND_DOCUMENTATION.md    # Backend module reference
├── QA_REPORT.md                # Functional, responsive, and edge-case QA results
├── SECURITY_REPORT.md          # Security audit findings & controls
└── INTEGRATION_REPORT.md       # Full-stack integration verification report
```

---

## 10. Challenges Faced & How They Were Overcome

1. **Preserving `ui-reference.html` Fidelity Without Framework Bloat:**
   Instead of rewriting the interface in React or adding CSS frameworks, `ui-reference.html` was cleanly decomposed into `templates/index.html`, `static/css/styles.css`, and `static/js/app.js`. All design tokens, SVG marks, keyboard shortcuts, and mobile drawer behaviors (`<=760px`) remained intact while wiring `/api/health` and `/api/chat`.
2. **Stateless Multi-Worker History Without a Database:**
   Flask signed cookies have a 4 KB limit, and in-memory server sessions break across multiple Gunicorn workers. Storing conversation threads in browser `localStorage` (`"chitti-v1"`) and sending a bounded `history` array (up to `20` prior turns) to `POST /api/chat` keeps the backend completely stateless and multi-worker safe.
3. **Python 3.13 Minimal REST Integration & Clean Request Cancellation:**
   Heavy vendor SDKs can introduce dependency conflicts on Python 3.13. Using `requests` directly against the Gemini `generateContent` and OpenAI `/chat/completions` REST endpoints keeps `requirements.txt` to 5 packages and makes timeout/error mapping deterministic. On the client, per-conversation `AbortController` instances allow instant **Stop** cancellation and **Retry** recovery.
4. **Honest Separation of Local Demonstration Mode vs. Live AI:**
   To avoid misleading users when no API key is configured, `GET /api/health` and `POST /api/chat` explicitly report `mode: "demo"` and `provider: "local-demo"`, and the UI updates `#mode-note` beneath the composer so demo replies are never presented as live AI.
5. **Catching Missing `.gitignore` Before Public Repository Push:**
   Independent QA/Security testing (`SEC-01` / `SEC-ISSUE-01`) flagged that the workspace initially lacked a root `.gitignore`, which risked accidentally committing a local `.env` file or `__pycache__/`. A root `.gitignore` was immediately added and verified before repository publication.

---

## 11. Security Considerations, Limitations & Future Improvements

### Security Considerations
- **Secret Hygiene:** API keys are read strictly from environment variables, never committed (`.gitignore`), never logged, and never exposed to the browser or error responses.
- **XSS & Content Security Policy:** Client-side `esc(s)` escapes `&`, `<`, `>`, and `"` before DOM insertion; Flask attaches `Content-Security-Policy` (`script-src 'self'`), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy`.
- **Input & Rate Bounds:** Request bodies are capped at `128 KB` (`413`), messages at `4000` characters (`400`), history at `20` turns, and `/api/chat` enforces a per-IP sliding window (`30 req/min`, returning `429` with `Retry-After`).

### Current Limitations
- **Per-Worker In-Memory Rate Limiter:** `SlidingWindowRateLimiter` is process-local; behind multiple Gunicorn workers, limits apply per worker rather than globally.
- **Reverse Proxy `X-Forwarded-For`:** `_client_ip()` reads `X-Forwarded-For`, which is standard behind Render/Nginx but requires a trusted reverse proxy in production to prevent header spoofing.
- **Browser-Local History:** Conversations stored in `localStorage` do not sync across different browsers or devices.
- **Non-Streaming Responses:** Replies arrive as complete JSON responses rather than Server-Sent Events (SSE) token streaming.

### Future Improvements
- Add optional SSE token streaming for live AI responses while preserving `AbortController` cancellation.
- Add optional Redis-backed rate limiting for multi-worker deployments and Werkzeug `ProxyFix` configuration.
- Support exporting conversations as Markdown or JSON files.
- Add optional RAG document upload for student study notes and PDFs.
