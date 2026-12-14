# PROJECT_REQUIREMENTS.md

## Source of Truth
**Document:** `Selection for AI IG Lead — Task: Build a Simple Chatbot` (μLearn CHN, College of Engineering Chengannur, Alappuzha, Kerala - 689121)

---

## 1. Objective
As part of the selection process for the next AI Interest Group (IG) Lead of μLearn CHN, candidates are required to design and develop a simple chatbot capable of holding basic conversations with users. The chatbot must be presented through a web interface and hosted in a public GitHub repository. The task assesses technical aptitude, creativity, and the ability to document and present one's work.

---

## 2. Original Task Requirements & Steps

### Step 1: Plan the Chatbot
- **REQ-1.1:** Define the chatbot's purpose (e.g., casual conversation, answering questions on a specific topic, or telling jokes).
  - *Approved Product Identity (from `ui-reference.html`):* **Chitti** — "Chitti: a study and project companion" ("A study and project companion, built for an AI Interest Group selection." Helps students explore AI, learn technical ideas, and shape projects).
- **REQ-1.2:** Select a programming language and tools appropriate to skill level and idea (such as Python or JavaScript).
  - *Direction:* Python backend (Flask) + HTML/CSS/JavaScript frontend (`ui-reference.html`).
- **REQ-1.3:** Choose an approach: integrate a generative AI API, implement Retrieval-Augmented Generation (RAG) with a small dataset, fine-tune a model, or build a rule-based system with custom responses.
  - *Direction:* Configurable generative AI API integration (via environment variables), with a clearly separated local demonstration mode when live API credentials are unavailable (never representing demo responses as live AI).

### Step 2: Build the Chatbot
- **REQ-2.1:** Implement the conversation logic according to the approach selected.
- **REQ-2.2:** Store any API keys in environment variables and never commit them to the public repository.

### Step 3: Create a Web Interface
- **REQ-3.1:** Build a simple interface using a framework such as Streamlit, Gradio, or Flask, or any tool of your choice.
- **REQ-3.2:** Include a text input field for user queries and a display area for the chatbot's responses.
- **REQ-3.3 (UI Reference Preservation):** Preserve the approved visual design in `ui-reference.html` (Chitti) as closely as technically possible: product name, branding, typography, colors, spacing, layout, components, icons, visual hierarchy, desktop and mobile design, and all interactive controls (new conversation, clear conversation, history sidebar, suggested prompts, copy response, copy code, stop/retry, error states, mobile drawer).

### Step 4: Test the Chatbot
- **REQ-4.1:** Test with a variety of sample conversations, including unexpected inputs (empty input, long input, special characters, nonsensical input, API failures, etc.), and fix any issues found.

### Step 5: Document Your Work
- **REQ-5.1:** Create a `README.md` file in the GitHub repository that includes:
  - Instructions to set up and run the chatbot and web interface locally.
  - A brief description of the approach (API, RAG, fine-tuning, or rule-based) and what makes the chatbot unique.
  - The challenges faced and how they were overcome.

### Step 6: Prepare a Leadership Plan *(EXPLICITLY EXCLUDED)*
- **EXCLUDED:** The three-month AI Interest Group leadership plan (one-page or short video) is being prepared separately by the project owner and is **explicitly excluded** from this software development workflow.

---

## 3. Deliverables
1. **DEL-1:** A functional chatbot with a simple web interface, hosted in a public GitHub repository.
2. **DEL-2:** A `README.md` file explaining how to use the chatbot and web interface, along with the creative process, approach, setup instructions, and challenges/solutions.
3. **DEL-3:** A short demonstration — either a video of a sample conversation or a link to the deployed application.
4. *(Excluded)* DEL-4: Leadership plan for the AI Interest Group (handled separately by project owner).

---

## 4. Evaluation Criteria
Submissions will be assessed on:
- **EVAL-1 Functionality:** The chatbot works reliably and holds basic conversations.
- **EVAL-2 Interface:** The web interface is simple, clear, and easy to use.
- **EVAL-3 Documentation:** The `README.md` is clear, complete, and reproducible.
- **EVAL-4 Creativity:** The originality of the idea and the quality of the explanation.
- *(Excluded from software scope)* EVAL-5 Leadership: vision, practicality, and clarity of the leadership plan.

---

## 5. Non-Negotiable Engineering & Quality Rules
1. Preserve the supplied UI design (`ui-reference.html`) as closely as technically possible.
2. Do not replace it with a generic AI-generated dashboard.
3. Do not redesign the application without identifying a genuine technical or usability problem.
4. Do not create unnecessary features or introduce unnecessary dependencies.
5. Never hardcode API keys or secrets; never commit secrets to GitHub.
6. Maintain clean, modular, and understandable code.
7. Ensure desktop (1440px, 1280px) and mobile (768px, 390px, 360px) functionality.
8. All visible controls must work.
9. Do not use mock AI responses in production mode; if live API credentials are unavailable, provide an explicitly labelled local demonstration mode and mark live AI tests as `BLOCKED`.
10. Do not claim a test passed without executing it; do not claim deployment succeeded without verifying the public URL; do not fabricate test results or screenshots.

---

## 6. Verification Procedure for Each Requirement

| ID | Requirement | Verification Procedure |
|---|---|---|
| REQ-1.1 | Purpose & Branding (Chitti) | Inspect `README.md` and rendered UI title, brand header, welcome copy, and system prompt. |
| REQ-1.3 / 2.1 | Conversation logic & AI API integration | Run automated backend tests (`pytest`) + live/demo API requests checking context retention across turns. |
| REQ-2.2 | Secure API key handling | Inspect `.gitignore`, `.env.example`, `git status`/`git ls-files`, and source code for absence of hardcoded secrets; verify frontend never receives API keys. |
| REQ-3.1 / 3.2 / 3.3 | Web interface & UI preservation | Launch app in real browser; compare desktop & mobile screenshots against `ui-reference.html`; test every visible button/control. |
| REQ-4.1 | Testing varied & unexpected inputs | Execute QA test suite covering greetings, technical/study queries, follow-ups, empty input, 4000+ char input, special chars, invalid JSON, API timeout/error states. |
| REQ-5.1 / DEL-2 | Reproducible `README.md` | Follow `README.md` instructions in a clean check to verify commands, env vars, approach, uniqueness, and challenges match actual implementation. |
| DEL-1 | Public GitHub repository | Verify git repo structure, `.gitignore`, clean commit history without secrets, and remote public URL (or exact owner action if auth unavailable). |
| DEL-3 | Demonstration / Deployed URL | Verify live public deployment URL in browser (or document exact owner deployment/demo blocker). |
