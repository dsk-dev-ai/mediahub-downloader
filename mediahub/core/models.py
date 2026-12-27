from __future__ import annotations

import enum
import uuid
from dataclasses import dataclass, field
from datetime import datetime


class DownloadStatus(enum.Enum):
    QUEUED = "queued"
    DOWNLOADING = "downloading"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class MediaType(enum.Enum):
    """User-facing output type. Only MP3 and MP4 are exposed by design."""

    MP3 = "mp3"
    MP4 = "mp4"

    @classmethod
    def parse(cls, value: str | MediaType | None) -> MediaType:
        if isinstance(value, MediaType):
            return value
        raw = (value or "mp4").strip().lower().lstrip(".")
        aliases = {
            "mp4": cls.MP4,
            "video": cls.MP4,
            "video/mp4": cls.MP4,
            "mp3": cls.MP3,
            "audio": cls.MP3,
            "audio/mpeg": cls.MP3,
        }
        return aliases.get(raw, cls.MP4)


@dataclass
class Format:
    format_id: str
    ext: str
    resolution: str | None = None
    filesize: int | None = None
    fps: float | None = None
    codec: str | None = None
    vcodec: str | None = None
    acodec: str | None = None
    audio_bitrate: int | None = None
    note: str | None = None

    def display_name(self) -> str:
        parts = [self.format_id]
        if self.resolution:
            parts.append(self.resolution)
        if self.ext:
            parts.append(f".{self.ext}")
        if self.filesize:
            parts.append(self._format_size(self.filesize))
        if self.note:
            parts.append(f"({self.note})")
        return " ".join(parts)

    @property
    def is_audio(self) -> bool:
        return (self.vcodec or "none") in ("none", "") and (
            self.acodec or "none"
        ) != "none"

    @property
    def is_video(self) -> bool:
        return (self.vcodec or "none") not in ("none", "")

    @staticmethod
    def _format_size(bytes_val: int) -> str:
        for unit in ("B", "KB", "MB", "GB"):
            if bytes_val < 1024:
                return f"{bytes_val:.1f}{unit}"
            bytes_val /= 1024
        return f"{bytes_val:.1f}TB"

    def __str__(self) -> str:
        return self.display_name()


@dataclass
class MediaInfo:
    url: str
    title: str = ""
    thumbnail: str | None = None
    duration: int | None = None
    uploader: str | None = None
    views: int | None = None
    upload_date: str | None = None
    description: str | None = None
    resolution: str | None = None
    fps: float | None = None
    codec: str | None = None
    container: str | None = None
    hdr: bool = False
    filesize: int | None = None
    subtitles: list[str] = field(default_factory=list)
    chapters: list[dict] = field(default_factory=list)
    formats: list[Format] = field(default_factory=list)
    is_playlist: bool = False
    playlist_count: int | None = None
    playlist_entries: list[MediaInfo] = field(default_factory=list)
    extractor: str | None = None

    @property
    def duration_str(self) -> str:
        if self.duration is None:
            return "N/A"
        h, r = divmod(self.duration, 3600)
        m, s = divmod(r, 60)
        if h:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m}:{s:02d}"

    @property
    def filesize_str(self) -> str:
        if self.filesize is None:
            return "N/A"
        return Format._format_size(self.filesize)

    def best_format(self) -> Format | None:
        if not self.formats:
            return None
        scored = sorted(
            (f for f in self.formats if f.vcodec and f.vcodec != "none"),
            key=lambda x: (
                int(x.resolution.rstrip("p").split("x")[1])
                if x.resolution and "x" in x.resolution
                else (
                    int(x.resolution.rstrip("p"))
                    if x.resolution and x.resolution.rstrip("p").isdigit()
                    else 0
                )
            ),
            reverse=True,
        )
        return scored[0] if scored else None


@dataclass
class DownloadItem:
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    url: str = ""
    title: str = ""
    format_id: str = "bestvideo+bestaudio/best"
    media_type: str = "mp4"
    quality: str = "best"
    output_path: str | None = None
    status: DownloadStatus = DownloadStatus.QUEUED
    progress: int = 0
    speed: str | None = None
    eta: str | None = None
    downloaded_bytes: int = 0
    total_bytes: int | None = None
    error: str | None = None
    thumbnail: str | None = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: datetime | None = None
    priority: int = 0
    retry_count: int = 0
    file_path: str | None = None

    def to_dict(self) -> dict:
        """Serializable representation used by the web API and CLI."""
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "media_type": self.media_type,
            "quality": self.quality,
            "status": self.status.value,
            "progress": self.progress,
            "speed": self.speed,
            "eta": self.eta,
            "downloaded_bytes": self.downloaded_bytes,
            "total_bytes": self.total_bytes,
            "error": self.error,
            "thumbnail": self.thumbnail,
            "file_path": self.file_path,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "completed_at": self.completed_at.isoformat()
            if self.completed_at
            else None,
        }

    @property
    def is_active(self) -> bool:
        return self.status in (
            DownloadStatus.QUEUED,
            DownloadStatus.DOWNLOADING,
            DownloadStatus.PAUSED,
        )

    @property
    def is_terminal(self) -> bool:
        return self.status in (
            DownloadStatus.COMPLETED,
            DownloadStatus.FAILED,
            DownloadStatus.CANCELLED,
        )

    @property
    def progress_str(self) -> str:
        return f"{self.progress}%"

    @property
    def speed_str(self) -> str:
        if self.speed is None:
            return "N/A"
        return self.speed

    @property
    def eta_str(self) -> str:
        if self.eta is None:
            return "N/A"
        return self.eta
