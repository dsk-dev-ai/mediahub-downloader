"""Static frontend routes."""

from __future__ import annotations

from flask import Blueprint, current_app

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def index():
    return current_app.send_static_file("index.html")


@pages_bp.route("/favicon.ico")
def favicon():
    try:
        return current_app.send_static_file("favicon.svg")
    except Exception:  # pragma: no cover
        return "", 204
