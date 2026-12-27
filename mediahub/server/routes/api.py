"""JSON API for downloads, analysis, history and progress streaming."""

from __future__ import annotations

import json
import time

from flask import (
    Blueprint,
    Response,
    current_app,
    jsonify,
    request,
    send_file,
    stream_with_context,
)
from werkzeug.utils import secure_filename

from ...core.models import DownloadStatus, MediaType
from ..config import ServerConfig
from ..jobs import JobManager
from ..selfdestruct import SelfDestructManager

api_bp = Blueprint("api", __name__)


def _jobs() -> JobManager:
    return current_app.extensions["mediahub_jobs"]


def _config() -> ServerConfig:
    return current_app.extensions["mediahub_config"]


def _self_destruct() -> SelfDestructManager:
    return current_app.extensions["mediahub_selfdestruct"]


def _media_info_payload(info) -> dict:
    return {
        "url": info.url,
        "title": info.title,
        "thumbnail": info.thumbnail,
        "uploader": info.uploader,
        "duration": info.duration,
        "duration_str": info.duration_str,
        "views": info.views,
        "extractor": info.extractor,
        "is_playlist": info.is_playlist,
        "playlist_count": info.playlist_count,
        "formats": [
            {
                "format_id": f.format_id,
                "ext": f.ext,
                "resolution": f.resolution or ("audio" if f.is_audio else "video"),
                "filesize": f.filesize,
                "note": f.note,
            }
            for f in info.formats[:60]
        ],
    }


@api_bp.get("/config")
def api_config():
    return jsonify(_config().to_public_dict())


@api_bp.get("/health")
def api_health():
    sd = _self_destruct()
    return jsonify(
        {
            "status": "ok",
            "version": _config().version,
            "self_destruct": sd.status(),
        }
    )


@api_bp.post("/analyze")
def api_analyze():
    payload = request.get_json(silent=True) or {}
    url = (payload.get("url") or "").strip()
    if not url:
        return jsonify({"error": "A URL is required."}), 400
    try:
        info = _jobs().analyze(url)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": f"Could not analyze URL: {exc}"}), 502
    return jsonify(_media_info_payload(info))


@api_bp.post("/jobs")
def api_create_job():
    payload = request.get_json(silent=True) or {}
    url = (payload.get("url") or "").strip()
    if not url:
        return jsonify({"error": "A URL is required."}), 400
    media_type = MediaType.parse(payload.get("media_type"))
    quality = str(
        payload.get("quality") or ("192" if media_type is MediaType.MP3 else "best")
    )
    output_path = payload.get("output_path") or str(_config().download_dir)
    try:
        item = _jobs().create(
            url=url,
            media_type=media_type,
            quality=quality,
            output_path=output_path,
            title=payload.get("title") or "",
            format_id=payload.get("format_id"),
            thumbnail=payload.get("thumbnail"),
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(item.to_dict()), 201


@api_bp.get("/jobs")
def api_list_jobs():
    status = request.args.get("status", "all")
    items = _jobs().list_jobs()
    if status == "active":
        items = [i for i in items if i.is_active]
    elif status == "completed":
        items = [i for i in items if i.status is DownloadStatus.COMPLETED]
    elif status == "failed":
        items = [i for i in items if i.status is DownloadStatus.FAILED]
    items.sort(key=lambda i: i.created_at, reverse=True)
    return jsonify({"jobs": [i.to_dict() for i in items]})


@api_bp.get("/jobs/<job_id>")
def api_get_job(job_id: str):
    item = _jobs().get(job_id)
    if item is None:
        return jsonify({"error": "job not found"}), 404
    return jsonify(item.to_dict())


@api_bp.post("/jobs/clear-completed")
def api_clear_completed():
    removed = _jobs().clear_completed()
    return jsonify({"ok": True, "removed": removed})


@api_bp.post("/jobs/<job_id>/pause")
def api_pause_job(job_id: str):
    return _action(_jobs().pause, job_id)


@api_bp.post("/jobs/<job_id>/resume")
def api_resume_job(job_id: str):
    return _action(_jobs().resume, job_id)


@api_bp.post("/jobs/<job_id>/cancel")
def api_cancel_job(job_id: str):
    return _action(_jobs().cancel, job_id)


@api_bp.post("/jobs/<job_id>/retry")
def api_retry_job(job_id: str):
    return _action(_jobs().retry, job_id)


@api_bp.delete("/jobs/<job_id>")
def api_delete_job(job_id: str):
    return _action(_jobs().remove, job_id)


def _action(fn, job_id: str):
    if _jobs().get(job_id) is None:
        return jsonify({"error": "job not found"}), 404
    ok = fn(job_id)
    return jsonify(
        {
            "ok": bool(ok),
            "job": _jobs().get(job_id).to_dict() if _jobs().get(job_id) else None,
        }
    )


@api_bp.get("/jobs/<job_id>/file")
def api_job_file(job_id: str):
    if not _config().serve_files:
        return jsonify({"error": "file serving disabled"}), 403
    path = _jobs().resolve_file(job_id)
    if path is None:
        return jsonify({"error": "file not ready"}), 404
    item = _jobs().get(job_id)
    download_name = secure_filename(path.name) or path.name
    return send_file(
        str(path),
        as_attachment=True,
        download_name=download_name,
        conditional=True,
    )


@api_bp.get("/events")
def api_events():
    """Server-Sent Events stream pushing job + timer state every second."""

    @stream_with_context
    def generate():
        while True:
            jobs = [i.to_dict() for i in _jobs().list_jobs()]
            payload = {
                "jobs": jobs,
                "self_destruct": _self_destruct().status(),
                "time": time.time(),
            }
            yield f"data: {json.dumps(payload)}\n\n"
            time.sleep(1)

    headers = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    return Response(generate(), mimetype="text/event-stream", headers=headers)


@api_bp.get("/history")
def api_history():
    return jsonify({"history": _jobs().history.get_all()})


@api_bp.delete("/history")
def api_history_clear():
    _jobs().history.clear()
    return jsonify({"ok": True})


@api_bp.get("/history/stats")
def api_history_stats():
    return jsonify(_jobs().history.get_stats())
