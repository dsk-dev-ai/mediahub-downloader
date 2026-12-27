"""System endpoints: timer control, folder browsing, ffmpeg status."""

from __future__ import annotations

from pathlib import Path

from flask import Blueprint, current_app, jsonify, request

from ..config import ServerConfig
from ..jobs import JobManager
from ..selfdestruct import SelfDestructManager

system_bp = Blueprint("system", __name__)


def _config() -> ServerConfig:
    return current_app.extensions["mediahub_config"]


def _jobs() -> JobManager:
    return current_app.extensions["mediahub_jobs"]


def _self_destruct() -> SelfDestructManager:
    return current_app.extensions["mediahub_selfdestruct"]


@system_bp.get("/ffmpeg")
def ffmpeg_status():
    jobs = _jobs()
    return jsonify(
        {
            "available": jobs.ffmpeg.is_available(),
            "path": jobs.ffmpeg_path,
            "version": jobs.ffmpeg.get_version() if jobs.ffmpeg_path else "Not Found",
        }
    )


@system_bp.post("/shutdown")
def shutdown():
    _self_destruct().trigger()
    return jsonify({"ok": True, "message": "Shutting down."})


@system_bp.post("/extend")
def extend():
    payload = request.get_json(silent=True) or {}
    seconds = payload.get("seconds")
    ok = _self_destruct().extend(seconds)
    return jsonify({"ok": ok, "self_destruct": _self_destruct().status()})


@system_bp.get("/folders")
def list_folders():
    config = _config()
    if config.hosted:
        return jsonify(
            {
                "hosted": True,
                "path": str(config.download_dir),
                "folders": [],
                "message": "Folder browsing is only available in local mode.",
            }
        )

    raw = request.args.get("path")
    target = Path(raw).expanduser() if raw else Path.home()
    try:
        target = target.resolve()
    except OSError:
        target = Path.home()

    if not target.is_dir():
        target = Path.home()

    folders = []
    try:
        for child in sorted(target.iterdir(), key=lambda p: p.name.lower()):
            if child.name.startswith("."):
                continue
            if child.is_dir():
                folders.append({"name": child.name, "path": str(child)})
    except PermissionError:
        pass

    return jsonify(
        {
            "hosted": False,
            "path": str(target),
            "parent": str(target.parent) if target != target.parent else None,
            "home": str(Path.home()),
            "folders": folders,
        }
    )


@system_bp.post("/select-folder")
def select_folder():
    config = _config()
    payload = request.get_json(silent=True) or {}
    raw = payload.get("path")
    if not raw:
        return jsonify({"error": "path is required"}), 400
    target = Path(raw).expanduser()
    if config.hosted:
        return jsonify({"error": "Folder selection is disabled in hosted mode."}), 403
    try:
        target.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return jsonify({"error": f"Cannot use folder: {exc}"}), 400
    if not target.is_dir():
        return jsonify({"error": "Not a directory"}), 400

    config.download_dir = target
    _jobs().download_dir = target
    return jsonify({"ok": True, "download_dir": str(target)})
