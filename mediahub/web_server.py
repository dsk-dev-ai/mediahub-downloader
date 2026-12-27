"""Backwards-compatible shim for the old ``mediahub.web_server`` module.

Importing this returns the new Flask application factory output. Prefer
``from mediahub.server import create_app, run_server`` going forward.
"""

from __future__ import annotations

from .server import ServerConfig, create_app
from .server import run_server as _run_server

app = None  # created lazily on first import below


def get_app():
    global app
    if app is None:
        app = create_app(config=ServerConfig())
    return app


def run_server(host: str = "0.0.0.0", port: int = 5000, debug: bool = False) -> None:
    config = ServerConfig(host=host, port=port, debug=debug, hosted=False)
    _run_server(config)


if __name__ == "__main__":  # pragma: no cover
    run_server()
