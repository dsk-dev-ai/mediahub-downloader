"""Flask application factory for the MediaHub backend."""

from __future__ import annotations

import atexit
import os
from collections.abc import Callable
from pathlib import Path

from flask import Flask, jsonify

from .config import ServerConfig
from .jobs import JobManager
from .selfdestruct import SelfDestructManager

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


def _make_expiry_handler(app: Flask) -> Callable[[], None]:
    def _expire() -> None:
        jobs: JobManager = app.extensions["mediahub_jobs"]
        try:
            jobs.cleanup()
        except Exception:
            pass
        os._exit(0)

    return _expire


def create_app(
    config: ServerConfig | None = None,
    start_timer: bool = True,
    on_expire: Callable[[], None] | None = None,
) -> Flask:
    config = config or ServerConfig()
    config.ensure_dirs()

    app = Flask(
        __name__,
        static_folder=str(WEB_DIR),
        static_url_path="",
        template_folder=str(WEB_DIR),
    )
    app.config["JSON_SORT_KEYS"] = False
    app.config["MEDIAHUB"] = config

    jobs = JobManager(
        max_concurrent=config.max_concurrent,
        download_dir=config.download_dir,
    )
    self_destruct = SelfDestructManager(
        lifetime_seconds=config.self_destruct_seconds,
        on_expire=on_expire or _make_expiry_handler(app),
        extendable=config.extendable,
    )

    app.extensions["mediahub_config"] = config
    app.extensions["mediahub_jobs"] = jobs
    app.extensions["mediahub_selfdestruct"] = self_destruct

    from .routes.api import api_bp
    from .routes.pages import pages_bp
    from .routes.system import system_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(system_bp, url_prefix="/api/system")

    @app.errorhandler(404)
    def _not_found(_err):
        if _wants_json():
            return jsonify({"error": "not found"}), 404
        return app.send_static_file("index.html")

    @app.errorhandler(500)
    def _server_error(err):
        if _wants_json():
            return jsonify({"error": str(err)}), 500
        return jsonify({"error": "internal server error"}), 500

    if start_timer:
        self_destruct.start()
    atexit.register(jobs.shutdown)

    return app


def _wants_json() -> bool:
    from flask import request

    return (
        request.path.startswith("/api")
        or request.accept_mimetypes.best == "application/json"
    )
