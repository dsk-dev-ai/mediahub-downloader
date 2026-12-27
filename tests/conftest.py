import sys
import uuid
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from mediahub.core.models import (
    DownloadItem,
    DownloadStatus,
    Format,
    MediaInfo,
)


@pytest.fixture
def temp_dir(tmp_path):
    return tmp_path


@pytest.fixture
def sample_formats():
    return [
        Format(
            format_id="137",
            ext="mp4",
            resolution="1920x1080",
            filesize=50_000_000,
            fps=30.0,
            codec="avc1.640028",
            vcodec="avc1.640028",
            acodec="mp4a.40.2",
            audio_bitrate=192,
            note="1080p",
        ),
        Format(
            format_id="136",
            ext="mp4",
            resolution="1280x720",
            filesize=20_000_000,
            fps=30.0,
            codec="avc1.4d401f",
            vcodec="avc1.4d401f",
            acodec="mp4a.40.2",
            audio_bitrate=192,
            note="720p",
        ),
        Format(
            format_id="140",
            ext="m4a",
            resolution="audio only",
            filesize=5_000_000,
            fps=None,
            codec="mp4a.40.2",
            vcodec="none",
            acodec="mp4a.40.2",
            audio_bitrate=128,
            note="medium",
        ),
    ]


@pytest.fixture
def sample_media_info(sample_formats):
    return MediaInfo(
        url="https://www.youtube.com/watch?v=test123",
        title="Test Video",
        thumbnail="https://img.youtube.com/vi/test123/maxresdefault.jpg",
        duration=300,
        uploader="Test Uploader",
        views=1000000,
        upload_date="2024-01-15",
        description="A test video description",
        resolution="1920x1080",
        fps=30.0,
        codec="avc1.640028",
        container="mp4",
        hdr=False,
        filesize=50_000_000,
        subtitles=["en", "es"],
        chapters=[{"title": "Intro", "start_time": 0, "end_time": 30}],
        formats=sample_formats,
        is_playlist=False,
        playlist_count=0,
    )


@pytest.fixture
def sample_download_item():
    return DownloadItem(
        id=str(uuid.uuid4()),
        url="https://www.youtube.com/watch?v=test123",
        title="Test Video",
        format_id="best",
        output_path=str(Path.home() / "Downloads" / "MediaHub"),
        status=DownloadStatus.QUEUED,
        progress=0,
        speed="0 B/s",
        eta="Unknown",
        downloaded_bytes=0,
        total_bytes=50_000_000,
        error=None,
        created_at=datetime.now().isoformat(),
        completed_at=None,
        priority=0,
        retry_count=0,
        file_path=None,
    )


@pytest.fixture
def mock_ffmpeg_manager():
    with patch("mediahub.ffmpeg.manager.FFmpegManager") as mock:
        instance = mock.return_value
        instance.find.return_value = "/usr/bin/ffmpeg"
        instance.get_path.return_value = "/usr/bin/ffmpeg"
        instance.verify.return_value = True
        instance.is_available.return_value = True
        instance.get_version.return_value = "6.0"
        yield instance


@pytest.fixture
def mock_media_downloader():
    with patch("mediahub.core.downloader.MediaDownloader") as mock:
        instance = mock.return_value
        instance.extract_info.return_value = MagicMock(
            url="https://www.youtube.com/watch?v=test123",
            title="Test Video",
            thumbnail="https://img.youtube.com/vi/test123/maxresdefault.jpg",
            duration=300,
            uploader="Test Uploader",
            views=1000000,
            upload_date="2024-01-15",
            resolution="1920x1080",
            fps=30.0,
            codec="avc1.640028",
            container="mp4",
            hdr=False,
            filesize=50_000_000,
            subtitles=["en"],
            chapters=[],
            formats=[
                MagicMock(
                    format_id="137",
                    ext="mp4",
                    resolution="1920x1080",
                    filesize=50_000_000,
                    fps=30.0,
                    codec="avc1.640028",
                    vcodec="avc1.640028",
                    acodec="mp4a.40.2",
                    audio_bitrate=192,
                    note="1080p",
                )
            ],
            is_playlist=False,
            playlist_count=0,
        )
        instance.download.return_value = True
        yield instance


@pytest.fixture
def mock_history_service():
    with patch("mediahub.services.history.HistoryService") as mock:
        instance = mock.return_value
        instance.get_all.return_value = []
        instance.add.return_value = str(uuid.uuid4())
        instance.search.return_value = []
        instance.get_stats.return_value = {
            "total_downloads": 0,
            "total_size_bytes": 0,
            "unique_sites": 0,
        }
        yield instance


@pytest.fixture
def mock_settings_service():
    with patch("mediahub.services.settings.SettingsService") as mock:
        instance = mock.return_value
        instance.get.return_value = None
        instance.get_all.return_value = {}
        instance.set.return_value = None
        yield instance
