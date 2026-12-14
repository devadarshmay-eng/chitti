"""Route blueprints registration for Chitti AI Chatbot."""

from __future__ import annotations

from flask import Flask

from routes.api import api_bp
from routes.web import web_bp


def register_blueprints(app: Flask) -> None:
    """Register web and API blueprints on the Flask app."""
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)
