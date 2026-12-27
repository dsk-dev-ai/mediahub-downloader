from __future__ import annotations

import threading
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp

from ..utils.logger import MediaHubLogger
from ..utils.paths import sanitize_filename
from .models import DownloadItem, DownloadStatus, Format, MediaInfo, MediaType

logger = MediaHubLogger().get_logger(__name__)

#: Video quality presets -> yt-dlp format selector.
VIDEO_QUALITY_PRESETS: dict[str, str] = {
    "best": "bv*+ba/b",
    "2160": "bv*[height<=2160]+ba/b[height<=2160]/b",
    "1440": "bv*[height<=1440]+ba/b[height<=1440]/b",
    "1080": "bv*[height<=1080]+ba/b[height<=1080]/b",
    "720": "bv*[height<=720]+ba/b[height<=720]/b",
    "480": "bv*[height<=480]+ba/b[height<=480]/b",
    "360": "bv*[height<=360]+ba/b[height<=360]/b",
}

#: Audio bitrate presets for MP3 extraction.
AUDIO_QUALITY_PRESETS: dict[str, str] = {
    "320": "320",
    "192": "192",
    "128": "128",
}


def build_download_opts(
    media_type: str | MediaType = "mp4",
    quality: str = "best",
    output_template: str = "%(title)s.%(ext)s",
    ffmpeg_path: str | None = None,
    embed_metadata: bool = True,
    embed_thumbnail: bool = True,
) -> dict:
    """Build yt-dlp options for the requested MP3/MP4 output preset."""
    kind = MediaType.parse(media_type)
    opts = MediaDownloader._base_opts()
    opts["outtmpl"] = output_template
    if ffmpeg_path:
        opts["ffmpeg_location"] = ffmpeg_path

    postprocessors: list[dict] = []

    if kind is MediaType.MP3:
        opts["format"] = "bestaudio/best"
        bitrate = AUDIO_QUALITY_PRESETS.get(str(quality), "192")
        postprocessors.append(
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": bitrate,
            }
        )
        if embed_metadata:
            postprocessors.append({"key": "FFmpegMetadata", "add_metadata": True})
        if embed_thumbnail:
            opts["writethumbnail"] = True
            postprocessors.append({"key": "EmbedThumbnail"})
    else:
        opts["format"] = VIDEO_QUALITY_PRESETS.get(
            str(quality), VIDEO_QUALITY_PRESETS["best"]
        )
        opts["merge_output_format"] = "mp4"
        if embed_metadata:
            postprocessors.append(
                {"key": "FFmpegMetadata", "add_chapters": True, "add_metadata": True}
            )
        if embed_thumbnail:
            opts["writethumbnail"] = True
            postprocessors.append({"key": "EmbedThumbnail"})

    if postprocessors:
        opts["postprocessors"] = postprocessors
    return opts


_PROGRESS_FIELDS = {
    "downloaded_bytes": "downloaded_bytes",
    "total_bytes": "total_bytes",
    "total_bytes_estimate": "total_bytes",
    "speed": "speed",
    "eta": "eta",
    "status": "status",
}

_ProgressCallback = Callable[
    [int, str | None, str | None, str | None, str | None, str], None
]
_StatusCallback = Callable[[DownloadStatus, str | None], None]


class MediaDownloader:
    def __init__(self, ffmpeg_path: str | None = None):
        self._lock = threading.Lock()
        self._ffmpeg_path = ffmpeg_path
        self._active_downloads: dict[str, yt_dlp.YoutubeDL] = {}
        self._pause_events: dict[str, threading.Event] = {}
        self._cancelled: set[str] = set()

    def extract_info(self, url: str) -> MediaInfo:
        """Extract metadata for a single media URL."""
        if not self._validate_url(url):
            raise ValueError(f"Invalid URL: {url}")

        opts = self._base_opts()
        opts["playlist_items"] = "1-50"

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                raw = ydl.extract_info(url, download=False)
        except Exception as e:
            logger.error(f"Extraction failed for {url}: {e}")
            raise RuntimeError(f"Failed to extract info: {e}") from e

        if raw is None:
            raise RuntimeError(f"Failed to extract info: no data returned for {url}")

        return self._parse_media_info(url, raw)

    def extract_playlist(self, url: str) -> MediaInfo:
        """Extract metadata for a playlist URL."""
        if not self._validate_url(url):
            raise ValueError(f"Invalid URL: {url}")

        opts = self._base_opts()
        opts["extract_flat"] = "in_playlist"
        opts["skip_download"] = True

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                raw = ydl.extract_info(url, download=False)
                info = self._parse_media_info(url, raw)
                info.is_playlist = True
                if raw.get("entries"):
                    info.playlist_count = len(raw["entries"])
                    info.playlist_entries = []
                    for entry in raw["entries"]:
                        if entry:
                            entry_url = (
                                entry.get("url") or entry.get("webpage_url") or ""
                            )
                            if entry_url:
                                info.playlist_entries.append(
                                    self._parse_media_info(entry_url, entry)
                                )
                return info
        except yt_dlp.utils.DownloadError as e:
            logger.error(f"Playlist extraction failed for {url}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error extracting playlist {url}: {e}")
            raise RuntimeError(f"Failed to extract playlist: {e}") from e

    def download(
        self,
        item: DownloadItem,
        progress_callback: _ProgressCallback | None = None,
        status_callback: _StatusCallback | None = None,
    ) -> bool:
        """Download media for the given DownloadItem."""
        item_id = item.id
        output_dir = (
            Path(item.output_path).expanduser().resolve()
            if item.output_path
            else Path.cwd()
        )
        output_dir.mkdir(parents=True, exist_ok=True)
        safe_title = sanitize_filename(item.title or "video")
        output_template = str(output_dir / f"{safe_title}.%(ext)s")

        if item.format_id and item.format_id not in (
            "best",
            "bestvideo+bestaudio/best",
        ):
            opts = self._build_opts(item.format_id, output_template)
            opts["outtmpl"] = output_template
            if self._ffmpeg_path:
                opts["ffmpeg_location"] = self._ffmpeg_path
        else:
            opts = build_download_opts(
                media_type=item.media_type,
                quality=item.quality,
                output_template=output_template,
                ffmpeg_path=self._ffmpeg_path,
            )

        pause_event = threading.Event()
        pause_event.set()
        self._pause_events[item_id] = pause_event

        def progress_hook(d: dict):
            if item_id in self._cancelled:
                raise yt_dlp.utils.DownloadError("Download cancelled")

            pause_event.wait()

            status = d.get("status", "")
            if status == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                downloaded = d.get("downloaded_bytes", 0)
                pct = int(downloaded / total * 100) if total else 0
                speed = self._format_speed(d.get("speed"))
                eta = self._format_eta(d.get("eta"))
                downloaded_str = self._format_bytes(downloaded)
                total_str = self._format_bytes(total)

                item.progress = pct
                item.speed = speed
                item.eta = eta
                item.downloaded_bytes = downloaded
                item.total_bytes = total

                if progress_callback:
                    progress_callback(
                        pct, speed, eta, downloaded_str, total_str, "downloading"
                    )

            elif status == "finished":
                item.progress = 100
                if d.get("filename"):
                    item.file_path = d.get("filename")
                if progress_callback:
                    progress_callback(100, None, None, None, None, "finished")

            elif status == "error":
                if status_callback:
                    status_callback(DownloadStatus.FAILED, d.get("error"))

        opts["progress_hooks"] = [progress_hook]

        def postprocessor_hook(d: dict):
            info = d.get("info_dict") or {}
            if info.get("thumbnail"):
                item.thumbnail = info.get("thumbnail")
            filepath = d.get("filepath") or info.get("filepath")
            if filepath:
                item.file_path = filepath

        opts.setdefault("postprocessor_hooks", []).append(postprocessor_hook)

        with self._lock:
            if item_id in self._active_downloads:
                logger.warning(f"Download {item_id} already in progress")
                return False

        try:
            if item.status == DownloadStatus.PAUSED:
                pause_event.clear()

            self._set_status(item, DownloadStatus.DOWNLOADING, status_callback)

            with self._lock:
                ydl = yt_dlp.YoutubeDL(opts)
                self._active_downloads[item_id] = ydl

            ydl.download([item.url])

            with self._lock:
                self._active_downloads.pop(item_id, None)
                self._pause_events.pop(item_id, None)
                self._cancelled.discard(item_id)

            item.completed_at = datetime.now()
            self._set_status(item, DownloadStatus.COMPLETED, status_callback)
            return True

        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e)
            if "cancelled" in error_msg.lower():
                self._set_status(item, DownloadStatus.CANCELLED, status_callback)
            else:
                item.error = error_msg
                self._set_status(item, DownloadStatus.FAILED, status_callback)
            return False
        except Exception as e:
            logger.exception(f"Download {item_id} failed")
            item.error = str(e)
            self._set_status(item, DownloadStatus.FAILED, status_callback)
            return False
        finally:
            with self._lock:
                self._active_downloads.pop(item_id, None)
                self._pause_events.pop(item_id, None)
                self._cancelled.discard(item_id)

    def cancel_download(self, item_id: str):
        """Cancel an active download by item ID."""
        self._cancelled.add(item_id)
        pause_event = self._pause_events.get(item_id)
        if pause_event:
            pause_event.set()
        with self._lock:
            ydl = self._active_downloads.pop(item_id, None)
            if ydl:
                try:
                    ydl.params.get("quiet", True)
                except Exception:
                    pass

    def pause_download(self, item_id: str):
        """Pause an active download by item ID."""
        pause_event = self._pause_events.get(item_id)
        if pause_event:
            pause_event.clear()

    def resume_download(self, item_id: str):
        """Resume a paused download by item ID."""
        pause_event = self._pause_events.get(item_id)
        if pause_event:
            pause_event.set()

    @staticmethod
    def generate_opts(format_id: str, output_template: str) -> dict:
        return MediaDownloader._build_opts(format_id, output_template)

    @staticmethod
    def _validate_url(url: str) -> bool:
        if not url or not isinstance(url, str):
            return False
        try:
            result = urlparse(url.strip())
            return result.scheme in ("http", "https") and bool(result.netloc)
        except Exception:
            return False

    @staticmethod
    def _base_opts() -> dict:
        opts: dict = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": False,
            "ignoreerrors": True,
            "no_color": True,
            "user_agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        }
        return opts

    @staticmethod
    def _build_opts(format_id: str, output_template: str) -> dict:
        opts = MediaDownloader._base_opts()
        opts["format"] = format_id or "bestvideo+bestaudio/best"
        opts["outtmpl"] = output_template
        opts["merge_output_format"] = "mp4"
        opts["embedthumbnail"] = True
        opts["embedsubs"] = True
        opts["embedmetadata"] = True
        opts["writesubtitles"] = True
        opts["writeautomaticsub"] = True
        opts["subtitleslangs"] = ["en", "en.*", "-live_chat"]
        opts["postprocessors"] = [
            {
                "key": "FFmpegMetadata",
                "add_chapters": True,
                "add_metadata": True,
            },
            {
                "key": "FFmpegEmbedSubtitle",
            },
        ]
        return opts

    def _parse_media_info(self, url: str, raw: dict) -> MediaInfo:
        if raw is None:
            raise RuntimeError(f"Failed to extract info: no data returned for {url}")
        subtitles_raw = raw.get("subtitles") or {}
        if isinstance(subtitles_raw, dict):
            subtitles = list(subtitles_raw.keys())
        elif subtitles_raw is None:
            subtitles = (
                list((raw.get("requested_subtitles") or {}).keys())
                if raw.get("requested_subtitles")
                else []
            )
        else:
            subtitles = []
        formats = self._parse_formats(raw.get("formats", []))
        info = MediaInfo(
            url=url,
            title=raw.get("title") or raw.get("fulltitle") or "",
            thumbnail=raw.get("thumbnail")
            or next(iter(raw.get("thumbnails", []) or []), {}).get("url"),
            duration=raw.get("duration"),
            uploader=raw.get("uploader") or raw.get("channel") or raw.get("creator"),
            views=raw.get("view_count"),
            upload_date=raw.get("upload_date"),
            description=raw.get("description"),
            resolution=raw.get("resolution"),
            fps=raw.get("fps"),
            codec=raw.get("vcodec"),
            container=raw.get("ext"),
            hdr=bool(
                raw.get("dynamic_range", "")
                in ("HDR", "HDR10", "HDR10+", "Dolby Vision", "PQ")
            ),
            filesize=raw.get("filesize") or raw.get("filesize_approx"),
            subtitles=subtitles,
            chapters=raw.get("chapters", []),
            formats=formats,
            is_playlist=raw.get("_type") == "playlist",
            playlist_count=len(raw.get("entries", [])) if raw.get("entries") else None,
            extractor=raw.get("extractor"),
        )
        return info

    @staticmethod
    def _parse_formats(raw_formats: list[dict]) -> list[Format]:
        formats = []
        seen_ids = set()
        for f in raw_formats:
            fid = f.get("format_id", "") or ""
            if fid in seen_ids:
                continue
            seen_ids.add(fid)
            resolution = None
            if f.get("height"):
                resolution = (
                    f"{f.get('width', '?')}x{f['height']}"
                    if f.get("width")
                    else f"{f['height']}p"
                )
            formats.append(
                Format(
                    format_id=fid,
                    ext=f.get("ext", ""),
                    resolution=resolution,
                    filesize=f.get("filesize") or f.get("filesize_approx"),
                    fps=f.get("fps"),
                    codec=f.get("vcodec") or f.get("codec"),
                    vcodec=f.get("vcodec"),
                    acodec=f.get("acodec"),
                    audio_bitrate=f.get("abr"),
                    note=f.get("format_note"),
                )
            )
        return formats

    @staticmethod
    def _set_status(
        item: DownloadItem, status: DownloadStatus, callback: _StatusCallback | None
    ):
        item.status = status
        if callback:
            callback(status, item.error)

    @staticmethod
    def _format_speed(speed: float | None) -> str | None:
        if speed is None:
            return None
        return MediaDownloader._format_bytes(speed) + "/s"

    @staticmethod
    def _format_bytes(b: float | None) -> str:
        if b is None:
            return "N/A"
        b = float(b)
        for unit in ("B", "KiB", "MiB", "GiB"):
            if abs(b) < 1024:
                return f"{b:.1f} {unit}"
            b /= 1024
        return f"{b:.1f} TiB"

    @staticmethod
    def _format_eta(eta: int | None) -> str | None:
        if eta is None:
            return None
        eta = int(eta)
        if eta < 0:
            return None
        h, r = divmod(eta, 3600)
        m, s = divmod(r, 60)
        if h:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m}:{s:02d}"


def sanitize_url(url: str) -> str:
    return url.strip()


def is_valid_url(url: str) -> bool:
    try:
        result = urlparse(url.strip().lower())
        return result.scheme in ("http", "https") and bool(result.netloc)
    except Exception:
        return False
