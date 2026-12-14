"""Explicitly labelled Local Demonstration Mode responder for Chitti."""

from __future__ import annotations

import re
from typing import Sequence

DEMO_MODEL_NAME = "chitti-local-demo-v1"

_GREETING_RE = re.compile(
    r"^\s*(hi+|hello+|hey+|namaste|hola|good\s+(morning|afternoon|evening)|how\s+are\s+you)\b",
    re.IGNORECASE,
)
_THANKS_RE = re.compile(r"\b(thank(s|\s+you)?|thx|appreciate\s+it)\b", re.IGNORECASE)
_FAREWELL_RE = re.compile(r"\b(bye|goodbye|see\s+you|take\s+care|good\s+night)\b", re.IGNORECASE)
_JOKE_RE = re.compile(r"\b(joke|funny|laugh|humor)\b", re.IGNORECASE)
_IDENTITY_RE = re.compile(r"\b(who\s+are\s+you|what\s+is\s+chitti|about\s+chitti|mulearn|μlearn|ai\s+ig)\b", re.IGNORECASE)

_NEURAL_RE = re.compile(r"\b(neural|network|backprop|backpropagation|gradient|perceptron|deep\s+learning)\b", re.IGNORECASE)
_ROADMAP_RE = re.compile(r"\b(roadmap|study\s+plan|6[\s-]?week|syllabus|curriculum|learn\s+ai)\b", re.IGNORECASE)
_PROJECT_RE = re.compile(r"\b(project|ideas?|beginner\s+ai|build\s+something|portfolio|hackathon)\b", re.IGNORECASE)
_DEBUG_RE = re.compile(r"\b(debug|traceback|python\s+error|exception|syntaxerror|zerodivision|typeerror|valueerror|bug)\b", re.IGNORECASE)

_FOLLOWUP_MORE_RE = re.compile(
    r"\b(tell\s+me\s+more|more\s+detail|elaborate|go\s+deeper|continue|next\s+step|expand)\b",
    re.IGNORECASE,
)
_FOLLOWUP_SIMPLER_RE = re.compile(
    r"\b(simpler|eli5|plain\s+english|easier|for\s+a\s+beginner|dumb\s+it\s+down|short\s+version)\b",
    re.IGNORECASE,
)
_FOLLOWUP_EXAMPLE_RE = re.compile(
    r"\b(give\s+(me\s+)?an?\s+example|show\s+code|code\s+example|sample)\b",
    re.IGNORECASE,
)
_FOLLOWUP_RECALL_RE = re.compile(
    r"\b(what\s+did\s+i\s+(just\s+)?ask|my\s+last\s+(question|message)|previous\s+(question|topic)|recap|summarize)\b",
    re.IGNORECASE,
)


def _last_turn(history: Sequence[dict[str, str]], role: str) -> str | None:
    """Return the most recent message content for the given role, if any."""
    for item in reversed(history):
        if item.get("role") == role and item.get("content"):
            return item["content"]
    return None


def _detect_topic(text: str) -> str | None:
    """Infer one of the core study topics from a text snippet."""
    if _NEURAL_RE.search(text):
        return "neural"
    if _ROADMAP_RE.search(text):
        return "roadmap"
    if _PROJECT_RE.search(text):
        return "project"
    if _DEBUG_RE.search(text):
        return "debug"
    return None


def _topic_reply(topic: str) -> str:
    """Return the structured Markdown reply for a core starter topic."""
    if topic == "neural":
        return (
            "A neural network learns by guessing, measuring how wrong the guess was, and adjusting.\n\n"
            "1. **Forward pass:** input flows through layers of weighted sums to produce a prediction.\n"
            "2. **Loss:** a function scores the gap between the prediction and the correct answer.\n"
            "3. **Backpropagation:** the network works out how much each weight contributed to that error.\n"
            "4. **Update:** each weight moves slightly in the direction that reduces the loss.\n\n"
            "Repeat this over many examples and the weights settle into useful patterns."
        )
    if topic == "roadmap":
        return (
            "This plan assumes about 6 hours a week and basic Python.\n\n"
            "### Week 1: Data handling\n"
            "- Learn NumPy arrays and pandas tables.\n"
            "- Clean one small public dataset and write down what you fixed.\n\n"
            "### Week 2: Core ideas\n"
            "- Study features, labels, and train and test splits.\n"
            "- Fit a linear regression and explain its error in your own words.\n\n"
            "### Week 3: Classification\n"
            "- Try logistic regression and decision trees.\n"
            "- Compare accuracy, precision and recall on the same data.\n\n"
            "### Week 4: Neural networks\n"
            "- Build a tiny network for handwritten digits.\n"
            "- Plot training and validation loss to spot overfitting.\n\n"
            "### Week 5: Language models\n"
            "- Learn what tokens, embeddings and context windows are.\n"
            "- Test how changing a prompt changes the output.\n\n"
            "### Week 6: Ship something\n"
            "- Pick one narrow problem and build a small demo.\n"
            "- Write a README covering what works, what fails and why.\n\n"
            "**Checkpoint:** if you can explain your project's mistakes, you have learned more than a high accuracy score shows."
        )
    if topic == "project":
        return (
            "Three projects small enough to finish:\n\n"
            "- **Notes quiz maker:** turn your lecture notes into practice questions.\n"
            "- **Plant leaf checker:** classify healthy and damaged leaves with a pretrained model.\n"
            "- **Campus FAQ search:** find the closest answer using text embeddings.\n\n"
            "Start with the FAQ search. It is useful, easy to demo and needs no model training."
        )
    return (
        "Read the traceback from the bottom: the last line names the error, and the lines above show where it happened.\n\n"
        "```python\n"
        "scores = []\n"
        "average = sum(scores) / len(scores)  # ZeroDivisionError\n\n"
        "average = sum(scores) / len(scores) if scores else 0\n"
        "```\n\n"
        "Paste your traceback and the few lines around it to work through your own case."
    )


def _followup_reply(kind: str, history: Sequence[dict[str, str]]) -> str:
    """Build a context-aware follow-up using prior conversation turns."""
    last_user = _last_turn(history, "user")
    last_assistant = _last_turn(history, "assistant")
    combined_context = f"{last_user or ''} {last_assistant or ''}"
    topic = _detect_topic(combined_context)

    if kind == "recall":
        if last_user:
            preview = last_user if len(last_user) <= 140 else f"{last_user[:137]}..."
            return (
                f"Your previous message was:\n\n> {preview}\n\n"
                "Ask a follow-up on that topic, or say **\"explain simpler\"** or **\"give an example\"**."
            )
        return "This is the start of our conversation, so there is no earlier question yet. What would you like to explore?"

    if kind == "simpler":
        if topic == "neural":
            return (
                "Think of a neural network like practicing free throws:\n\n"
                "- **Guess:** you shoot the ball.\n"
                "- **Measure error:** you see how far left or right it missed.\n"
                "- **Adjust:** next shot, you aim slightly the other way.\n\n"
                "Doing that thousands of times tunes the weights automatically."
            )
        if topic == "roadmap":
            return (
                "In short: spend **Weeks 1-2** on Python + data, **Weeks 3-4** on basic ML models, "
                "**Week 5** on LLMs/prompts, and **Week 6** on shipping one tiny working demo."
            )
        if topic == "project":
            return (
                "Pick **one** small problem you face every week—like searching your class notes—and build a "
                "simple prototype that takes text in and gives a helpful answer out."
            )
        if topic == "debug":
            return (
                "Start at the **very last line** of the Python error—that tells you *what* broke. "
                "Then look one or two lines above it to see *which line* in your file caused it."
            )
        if last_user:
            return (
                f"To keep it simple on **{last_user[:80]}**: break the problem into input, processing, and output, "
                "test with one tiny example first, and verify each step before adding complexity."
            )

    if kind == "example":
        if topic == "neural":
            return (
                "Here is a single-neuron update step in plain Python:\n\n"
                "```python\n"
                "x, target = 2.0, 10.0\n"
                "weight = 1.5\n"
                "lr = 0.1\n\n"
                "pred = x * weight          # 3.0\n"
                "error = pred - target      # -7.0\n"
                "weight -= lr * error * x   # nudges weight closer to 5.0\n"
                "print(round(weight, 2))\n"
                "```"
            )
        if topic == "project":
            return (
                "A minimal **Campus FAQ Search** loop in Python:\n\n"
                "```python\n"
                "faqs = {\n"
                "    'library': 'The central library is open 8 AM to 8 PM on weekdays.',\n"
                "    'wifi': 'Connect to CampusNet with your student roll number.',\n"
                "}\n"
                "query = input('Ask a question: ').lower()\n"
                "match = next((ans for k, ans in faqs.items() if k in query), 'No match found.')\n"
                "print(match)\n"
                "```"
            )
        return (
            "Here is a quick defensive Python pattern you can reuse:\n\n"
            "```python\n"
            "def safe_divide(total: float, count: int) -> float:\n"
            "    if count == 0:\n"
            "        return 0.0\n"
            "    return total / count\n"
            "```"
        )

    # kind == "more"
    if topic == "neural":
        return (
            "### Going deeper on training\n"
            "- **Learning rate:** controls step size—too high overshoots, too low stalls.\n"
            "- **Epochs & batches:** one epoch is a full pass over the dataset, split into mini-batches.\n"
            "- **Validation split:** held-out data tells you whether the model generalizes or memorizes."
        )
    if topic == "roadmap":
        return (
            "### Tips to stick to the 6-week plan\n"
            "- Keep a short `notes.md` log of what broke and how you fixed it.\n"
            "- Pair with one study partner in the AI Interest Group for weekly check-ins.\n"
            "- Ship a small working demo by Week 6 rather than an unfinished big idea."
        )
    if topic == "project":
        return (
            "### Turning a small project into a strong demo\n"
            "1. Write a clear problem statement in 2 sentences.\n"
            "2. Include 3-5 realistic test inputs (including edge cases).\n"
            "3. Document one limitation honestly in your `README.md`."
        )
    if topic == "debug":
        return (
            "### Fast Python debugging checklist\n"
            "1. Read the exception type and message on the last line.\n"
            "2. Check the exact variable types right before the failing line.\n"
            "3. Reproduce with the smallest possible input."
        )
    if last_user:
        return (
            f"Building on your previous question (**{last_user[:80]}**): in **Local Demonstration Mode** "
            "I don't have a live LLM connected, so I can best help with structured study plans, neural network basics, "
            "beginner AI project ideas, or Python traceback debugging."
        )
    return (
        "Ask me about **neural networks**, a **6-week AI study roadmap**, **beginner AI projects**, "
        "or **Python debugging** to continue."
    )


def generate_demo_reply(message: str, history: Sequence[dict[str, str]] | None = None) -> str:
    """Generate a deterministic, helpful response for Local Demonstration Mode."""
    hist = list(history or [])
    text = message.strip()

    # 1. Explicit conversation recall / follow-ups when history exists
    if _FOLLOWUP_RECALL_RE.search(text):
        return _followup_reply("recall", hist)
    if hist and _FOLLOWUP_SIMPLER_RE.search(text):
        return _followup_reply("simpler", hist)
    if hist and _FOLLOWUP_EXAMPLE_RE.search(text):
        return _followup_reply("example", hist)
    if hist and _FOLLOWUP_MORE_RE.search(text):
        return _followup_reply("more", hist)

    # 2. Core starter topics
    topic = _detect_topic(text)
    if topic:
        return _topic_reply(topic)

    # 3. Identity / μLearn / Chitti
    if _IDENTITY_RE.search(text):
        return (
            "I'm **Chitti**, a study and project companion built for the **μLearn CHN AI Interest Group**.\n\n"
            "Right now I'm running in **Local Demonstration Mode** (no live AI API key is configured). "
            "I can still walk you through neural networks, a 6-week AI study roadmap, beginner AI project ideas, "
            "or Python debugging!"
        )

    # 4. Greetings, thanks, farewells, jokes
    if _GREETING_RE.search(text):
        return (
            "Hello! I'm **Chitti**, your study and project companion.\n\n"
            "I'm currently in **Local Demonstration Mode**. Try asking me to:\n"
            "- Explain how a neural network learns\n"
            "- Make a 6-week AI study roadmap\n"
            "- Suggest a beginner AI project\n"
            "- Help debug a Python error"
        )
    if _THANKS_RE.search(text):
        return "You're welcome! Let me know if you'd like to explore another topic or debug something together."
    if _FAREWELL_RE.search(text):
        return "Goodbye! Best of luck with your studies and projects."
    if _JOKE_RE.search(text):
        return (
            "Why did the neural network go to therapy?\n\n"
            "Because it had too many unresolved **weights** from its past epochs!"
        )

    # 5. Graceful fallback for unexpected/general inputs
    preview = text if len(text) <= 80 else f"{text[:77]}..."
    return (
        f"I received your message (**\"{preview}\"**), and I'm currently running in **Local Demonstration Mode** "
        "(no live AI API key is configured).\n\n"
        "For full open-ended answers, set `GEMINI_API_KEY` or `OPENAI_API_KEY` in the backend environment. "
        "In demo mode, try asking about:\n"
        "- **Neural networks** (how they learn)\n"
        "- **6-week AI study roadmap**\n"
        "- **Beginner AI project ideas**\n"
        "- **Debugging a Python error**"
    )
