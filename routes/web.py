"""Web interface routes for Chitti AI Chatbot."""

from __future__ import annotations

from flask import Blueprint, render_template

web_bp = Blueprint("web", __name__)


@web_bp.get("/")
def index() -> str:
    """Render the Chitti web interface."""
    return render_template("index.html")
