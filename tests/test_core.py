from unittest.mock import MagicMock, patch

import pytest
from mediahub.core.downloader import MediaDownloader, is_valid_url, sanitize_url
from mediahub.core.models import (
    DownloadItem,
    DownloadStatus,
    Format,
    MediaInfo,
)
from mediahub.core.queue import DownloadQueue


class TestModels:
    def test_download_status_values(self):
        assert DownloadStatus.QUEUED.value == "queued"
        assert DownloadStatus.DOWNLOADING.value == "downloading"
        assert DownloadStatus.PAUSED.value == "paused"
        assert DownloadStatus.COMPLETED.value == "completed"
        assert DownloadStatus.FAILED.value == "failed"
        assert DownloadStatus.CANCELLED.value == "cancelled"

    def test_format_creation(self):
        fmt = Format(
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
        assert fmt.format_id == "137"
        assert fmt.ext == "mp4"
        assert fmt.resolution == "1920x1080"
        assert fmt.filesize == 50_000_000
        assert fmt.vcodec == "avc1.640028"

    def test_format_filesize_none(self):
        fmt = Format(format_id="0", ext="mp4")
        assert fmt.filesize is None

    def test_media_info_defaults(self):
        info = MediaInfo(url="https://example.com/video", title="Test")
        assert info.duration is None
        assert info.views is None
        assert info.formats == []

    def test_download_item_defaults(self):
        item = DownloadItem(
            id="test-id",
            url="https://example.com/video",
            title="Test",
            format_id="best",
            output_path="/tmp",
        )
        assert item.status == DownloadStatus.QUEUED
        assert item.progress == 0
        assert item.retry_count == 0
        assert item.file_path is None
        assert item.error is None

    def test_download_item_is_terminal(self):
        item = DownloadItem(
            id="test-id",
            url="https://example.com/video",
            title="Test",
            format_id="best",
            output_path="/tmp",
        )
        assert not item.is_terminal
        item.status = DownloadStatus.COMPLETED
        assert item.is_terminal
        item.status = DownloadStatus.FAILED
        assert item.is_terminal
        item.status = DownloadStatus.CANCELLED
        assert item.is_terminal


class TestDownloadQueue:
    def _run_test(self, func):
        with patch("mediahub.core.queue.MediaDownloader") as mock:
            mock.return_value.download.return_value = True
            queue = DownloadQueue(max_concurrent=3)
            try:
                func(queue)
            finally:
                queue.shutdown()

    def test_add_and_get(self):
        def _test(queue):
            item = DownloadItem(
                id="test-id",
                url="https://example.com/video",
                title="Test",
                format_id="best",
                output_path="/tmp",
            )
            queue.add(item)
            assert queue.get("test-id") is item
            assert len(queue.get_all()) == 1

        self._run_test(_test)

    def test_add_duplicate_id(self):
        def _test(queue):
            item1 = DownloadItem(
                id="same-id",
                url="https://example.com/1",
                title="Test 1",
                format_id="best",
                output_path="/tmp",
            )
            item2 = DownloadItem(
                id="same-id",
                url="https://example.com/2",
                title="Test 2",
                format_id="best",
                output_path="/tmp",
            )
            queue.add(item1)
            queue.add(item2)
            assert len(queue.get_all()) == 1
            assert queue.get("same-id").title == "Test 2"

        self._run_test(_test)

    def test_remove(self):
        def _test(queue):
            item = DownloadItem(
                id="test-id",
                url="https://example.com/video",
                title="Test",
                format_id="best",
                output_path="/tmp",
            )
            queue.add(item)
            queue.remove("test-id")
            assert queue.get("test-id") is None

        self._run_test(_test)

    def test_pause_and_resume(self):
        def _test(queue):
            item = DownloadItem(
                id="test-id",
                url="https://example.com/video",
                title="Test",
                format_id="best",
                output_path="/tmp",
            )
            queue.add(item)
            queue.pause("test-id")
            assert item.status == DownloadStatus.PAUSED
            queue.resume("test-id")
            assert item.status != DownloadStatus.PAUSED

        self._run_test(_test)

    def test_cancel(self):
        def _test(queue):
            item = DownloadItem(
                id="test-id",
                url="https://example.com/video",
                title="Test",
                format_id="best",
                output_path="/tmp",
            )
            queue.add(item)
            queue.cancel("test-id")
            assert item.status == DownloadStatus.CANCELLED

        self._run_test(_test)

    def test_retry(self):
        def _test(queue):
            item = DownloadItem(
                id="test-id",
                url="https://example.com/video",
                title="Test",
                format_id="best",
                output_path="/tmp",
            )
            queue.add(item)
            item.status = DownloadStatus.FAILED
            queue.retry("test-id")
            assert item.status == DownloadStatus.QUEUED

        self._run_test(_test)

    def test_get_active(self):
        def _test(queue):
            item1 = DownloadItem(
                id="id1",
                url="https://example.com/1",
                title="Test 1",
                format_id="best",
                output_path="/tmp",
                status=DownloadStatus.DOWNLOADING,
            )
            item2 = DownloadItem(
                id="id2",
                url="https://example.com/2",
                title="Test 2",
                format_id="best",
                output_path="/tmp",
                status=DownloadStatus.QUEUED,
            )
            queue.add(item1)
            queue.add(item2)
            active = queue.get_active()
            assert isinstance(active, list)

        self._run_test(_test)

    def test_clear_completed(self):
        def _test(queue):
            item1 = DownloadItem(
                id="id1",
                url="https://example.com/1",
                title="Test 1",
                format_id="best",
                output_path="/tmp",
            )
            item2 = DownloadItem(
                id="id2",
                url="https://example.com/2",
                title="Test 2",
                format_id="best",
                output_path="/tmp",
            )
            item3 = DownloadItem(
                id="id3",
                url="https://example.com/3",
                title="Test 3",
                format_id="best",
                output_path="/tmp",
            )
            queue.add(item1)
            queue.add(item2)
            queue.add(item3)
            item1.status = DownloadStatus.COMPLETED
            queue.clear_completed()
            remaining = queue.get_all()
            assert len(remaining) == 2
            assert all(i.id in ("id2", "id3") for i in remaining)

        self._run_test(_test)

    def test_pause_all_resume_all(self):
        def _test(queue):
            for i in range(5):
                item = DownloadItem(
                    id=f"id{i}",
                    url=f"https://example.com/{i}",
                    title=f"Test {i}",
                    format_id="best",
                    output_path="/tmp",
                )
                queue.add(item)
            queue.pause_all()
            paused = queue.get_paused()
            assert len(paused) == 5
            queue.resume_all()
            import time

            time.sleep(0.05)
            after_pause = queue.get_paused()
            assert len(after_pause) == 0

        self._run_test(_test)


class TestDownloader:
    def test_init_with_ffmpeg(self):
        downloader = MediaDownloader(ffmpeg_path="/usr/bin/ffmpeg")
        assert downloader._ffmpeg_path == "/usr/bin/ffmpeg"

    def test_init_without_ffmpeg(self):
        downloader = MediaDownloader()
        assert downloader._ffmpeg_path is None

    @patch("mediahub.core.downloader.yt_dlp.YoutubeDL")
    def test_extract_info_success(self, mock_ydl):
        mock_instance = MagicMock()
        mock_instance.__enter__.return_value.extract_info.return_value = {
            "id": "test123",
            "title": "Test Video",
            "thumbnail": "https://example.com/thumb.jpg",
            "duration": 300,
            "uploader": "Test Uploader",
            "view_count": 1000,
            "upload_date": "20240115",
            "description": "A test video",
            "width": 1920,
            "height": 1080,
            "fps": 30.0,
            "vcodec": "avc1",
            "acodec": "mp4a",
            "ext": "mp4",
            "filesize": 50_000_000,
            "subtitles": {"en": []},
            "chapters": [],
            "formats": [
                {
                    "format_id": "137",
                    "ext": "mp4",
                    "width": 1920,
                    "height": 1080,
                    "filesize": 50_000_000,
                    "fps": 30.0,
                    "vcodec": "avc1",
                    "acodec": "mp4a",
                    "tbr": 2000.0,
                    "format_note": "1080p",
                }
            ],
        }
        mock_ydl.return_value = mock_instance

        downloader = MediaDownloader()
        info = downloader.extract_info("https://www.youtube.com/watch?v=test123")
        assert info is not None
        assert info.title == "Test Video"
        assert info.duration == 300

    @patch("mediahub.core.downloader.yt_dlp.YoutubeDL")
    def test_extract_info_failure(self, mock_ydl):
        mock_instance = MagicMock()
        mock_instance.__enter__.return_value.extract_info.side_effect = Exception(
            "Network error"
        )
        mock_ydl.return_value = mock_instance

        downloader = MediaDownloader()
        with pytest.raises(RuntimeError):
            downloader.extract_info("https://www.youtube.com/watch?v=bad")

    def test_is_valid_url(self):
        assert is_valid_url("https://www.youtube.com/watch?v=test123")
        assert is_valid_url("http://example.com/video")
        assert not is_valid_url("")
        assert not is_valid_url("not-a-url")
        assert not is_valid_url("ftp://example.com")

    def test_sanitize_url(self):
        assert sanitize_url(" https://example.com ") == "https://example.com"
        assert sanitize_url("") == ""
