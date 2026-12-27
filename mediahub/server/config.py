"""Runtime configuration for the MediaHub web backend."""

from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _default_download_dir() -> Path:
    explicit = os.getenv("MEDIAHUB_DOWNLOAD_DIR") or os.getenv("DOWNLOAD_DIR")
    if explicit:
        return Path(explicit).expanduser()

    # Hosted deployments (Render, Docker) get an ephemeral scratch directory.
    if os.getenv("RENDER") or os.getenv("MEDIAHUB_HOSTED"):
        return Path(tempfile.gettempdir()) / "mediahub-downloads"
    return Path.home() / "Downloads" / "MediaHub"


@dataclass
class ServerConfig:
    """All tuneable knobs for the web backend.

    ``self_destruct_seconds`` controls the auto-shutdown timer. When greater
    than zero the process starts a countdown and terminates once it elapses.
    On Render this is set to 120 seconds (2 minutes).
    """

    host: str = field(default_factory=lambda: os.getenv("MEDIAHUB_HOST", "0.0.0.0"))
    port: int = field(default_factory=lambda: _env_int("MEDIAHUB_PORT", 8000))
    debug: bool = field(default_factory=lambda: _env_bool("MEDIAHUB_DEBUG", False))
    max_concurrent: int = field(
        default_factory=lambda: _env_int("MEDIAHUB_MAX_CONCURRENT", 3)
    )
    download_dir: Path = field(default_factory=_default_download_dir)
    self_destruct_seconds: int = field(
        default_factory=lambda: _env_int("MEDIAHUB_SELF_DESTRUCT_SECONDS", 0)
    )
    extendable: bool = field(
        default_factory=lambda: _env_bool("MEDIAHUB_SELF_DESTRUCT_EXTENDABLE", False)
    )
    serve_files: bool = field(
        default_factory=lambda: _env_bool("MEDIAHUB_SERVE_FILES", True)
    )
    hosted: bool = field(
        default_factory=lambda: bool(
            os.getenv("RENDER") or os.getenv("MEDIAHUB_HOSTED")
        )
    )
    version: str = "3.0.0"

    def ensure_dirs(self) -> None:
        self.download_dir.mkdir(parents=True, exist_ok=True)

    def to_public_dict(self) -> dict:
        return {
            "version": self.version,
            "max_concurrent": self.max_concurrent,
            "download_dir": str(self.download_dir),
            "self_destruct_seconds": self.self_destruct_seconds,
            "extendable": self.extendable,
            "serve_files": self.serve_files,
            "hosted": self.hosted,
            "media_types": ["mp4", "mp3"],
            "video_qualities": ["best", "2160", "1440", "1080", "720", "480", "360"],
            "audio_qualities": ["320", "192", "128"],
        }
