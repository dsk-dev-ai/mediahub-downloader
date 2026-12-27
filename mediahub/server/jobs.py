"""Job manager: ties together the download engine, queue and history."""

from __future__ import annotations

import threading
import uuid
from pathlib import Path

from ..core.downloader import MediaDownloader
from ..core.models import DownloadItem, DownloadStatus, MediaInfo, MediaType
from ..core.queue import DownloadQueue
from ..ffmpeg.manager import FFmpegManager
from ..services.history import HistoryService
from ..utils.logger import MediaHubLogger

logger = MediaHubLogger().get_logger(__name__)


class JobManager:
    def __init__(
        self,
        max_concurrent: int = 3,
        download_dir: Path | None = None,
        history: HistoryService | None = None,
    ) -> None:
        self.download_dir = (download_dir or Path.cwd()).expanduser()
        self.download_dir.mkdir(parents=True, exist_ok=True)

        self.ffmpeg = FFmpegManager()
        self.ffmpeg_path = self.ffmpeg.find()

        self.downloader = MediaDownloader(ffmpeg_path=self.ffmpeg_path)
        self.queue = DownloadQueue(
            max_concurrent=max_concurrent,
            downloader=self.downloader,
        )
        self.history = history or HistoryService()
        self._lock = threading.Lock()
        self.queue.on_status_change(self._on_status_change)

    def analyze(self, url: str) -> MediaInfo:
        return self.downloader.extract_info(url)

    def create(
        self,
        url: str,
        media_type: str | MediaType = "mp4",
        quality: str = "best",
        output_path: str | None = None,
        title: str = "",
        format_id: str | None = None,
        thumbnail: str | None = None,
    ) -> DownloadItem:
        kind = MediaType.parse(media_type)
        default_quality = "192" if kind is MediaType.MP3 else "best"
        item = DownloadItem(
            id=uuid.uuid4().hex[:12],
            url=url,
            title=title or "",
            media_type=kind.value,
            quality=str(quality or default_quality),
            output_path=str(output_path or self.download_dir),
            thumbnail=thumbnail,
            status=DownloadStatus.QUEUED,
        )
        if format_id:
            item.format_id = format_id
        self.queue.add(item)
        return item

    def list_jobs(self) -> list[DownloadItem]:
        return self.queue.get_all()

    def get(self, job_id: str) -> DownloadItem | None:
        return self.queue.get(job_id)

    def pause(self, job_id: str) -> bool:
        return self.queue.pause(job_id)

    def resume(self, job_id: str) -> bool:
        return self.queue.resume(job_id)

    def cancel(self, job_id: str) -> bool:
        return self.queue.cancel(job_id)

    def retry(self, job_id: str) -> bool:
        return self.queue.retry(job_id)

    def remove(self, job_id: str) -> bool:
        return self.queue.remove(job_id)

    def clear_completed(self) -> int:
        return self.queue.clear_completed()

    def resolve_file(self, job_id: str) -> Path | None:
        """Return the on-disk path for a completed job, if it exists."""
        item = self.queue.get(job_id)
        if not item or not item.file_path:
            return None
        path = Path(item.file_path)
        if path.is_file():
            return path
        return None

    def cleanup(self) -> None:
        """Delete every file produced by this session (used on shutdown)."""
        for item in self.queue.get_all():
            if item.file_path:
                try:
                    Path(item.file_path).unlink(missing_ok=True)
                except OSError:
                    pass

    def shutdown(self) -> None:
        try:
            self.queue.shutdown()
        except Exception:
            pass

    def _on_status_change(self, item: DownloadItem) -> None:
        if item.status not in (DownloadStatus.COMPLETED, DownloadStatus.FAILED):
            return
        try:
            self.history.add(
                {
                    "url": item.url,
                    "title": item.title,
                    "format": item.media_type,
                    "quality": item.quality,
                    "file_path": item.file_path or "",
                    "status": item.status.value,
                    "created_at": item.created_at.isoformat()
                    if item.created_at
                    else None,
                    "completed_at": item.completed_at.isoformat()
                    if item.completed_at
                    else None,
                    "thumbnail": item.thumbnail or "",
                }
            )
        except Exception as exc:  # pragma: no cover - history is best effort
            logger.debug(f"Failed to record history: {exc}")
