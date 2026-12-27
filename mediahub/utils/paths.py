from __future__ import annotations

import os
import re
import sys
import tempfile
from pathlib import Path

_INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED_NAMES = {
    "con",
    "prn",
    "aux",
    "nul",
    "com1",
    "com2",
    "com3",
    "com4",
    "com5",
    "com6",
    "com7",
    "com8",
    "com9",
    "lpt1",
    "lpt2",
    "lpt3",
    "lpt4",
    "lpt5",
    "lpt6",
    "lpt7",
    "lpt8",
    "lpt9",
}
_MAX_FILENAME_LENGTH = 200


def get_app_dir() -> Path:
    return Path.home() / ".mediahub"


def get_logs_dir() -> Path:
    return get_app_dir() / "logs"


def get_downloads_dir() -> Path:
    return Path.home() / "Downloads" / "MediaHub"


def get_config_path() -> Path:
    return get_app_dir() / "config.json"


def get_history_path() -> Path:
    return get_app_dir() / "history.json"


def get_ffmpeg_dir() -> Path:
    base = (
        Path(sys.argv[0]).parent
        if getattr(sys, "frozen", False)
        else Path(__file__).parent.parent.parent
    )
    return base / "assets" / "ffmpeg"


def get_temp_dir() -> Path:
    path = Path(tempfile.gettempdir()) / "mediahub"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_cache_dir() -> Path:
    path = get_app_dir() / "cache"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_thumbnails_dir() -> Path:
    path = get_cache_dir() / "thumbnails"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_plugins_dir() -> Path:
    path = get_app_dir() / "plugins"
    path.mkdir(parents=True, exist_ok=True)
    return path


def ensure_dirs():
    dirs = [
        get_app_dir(),
        get_logs_dir(),
        get_downloads_dir(),
        get_temp_dir(),
        get_cache_dir(),
        get_thumbnails_dir(),
        get_plugins_dir(),
        get_ffmpeg_dir(),
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)


def sanitize_filename(name: str, max_length: int = _MAX_FILENAME_LENGTH) -> str:
    if not name:
        return "unnamed"

    name = _INVALID_FILENAME_CHARS.sub("_", name)
    name = name.strip()
    name = name.replace("..", "_").replace("__", "_")

    if not name:
        return "unnamed"

    stem, ext = os.path.splitext(name)
    ext = ext[:20]

    stem = _sanitize_reserved(stem)

    if len(name) > max_length:
        available = max_length - len(ext)
        if available > 0:
            stem = stem[:available]
        else:
            stem = stem[:max_length]
            ext = ""

    stem = stem.rstrip(". ") or "unnamed"
    return f"{stem}{ext}"


def sanitize_path_component(component: str) -> str:
    if not component:
        return "unnamed"
    safe = _INVALID_FILENAME_CHARS.sub("_", component)
    safe = safe.strip()
    safe = _sanitize_reserved(safe)
    if not safe:
        safe = "unnamed"
    return safe


def safe_path_join(*args: str) -> Path:
    parts = []
    for arg in args:
        parts.append(sanitize_path_component(str(arg)))
    return Path(*parts)


def _sanitize_reserved(name: str) -> str:
    lower = name.lower()
    if lower in _RESERVED_NAMES:
        return f"_{name}"
    if lower.endswith(tuple(f".{r}" for r in _RESERVED_NAMES)):
        dot_idx = lower.rfind(".")
        return name[:dot_idx] + f"_.{name[dot_idx + 1 :]}"
    return name
