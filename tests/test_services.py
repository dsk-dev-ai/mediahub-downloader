import json
from unittest.mock import MagicMock, patch

from mediahub.services.history import HistoryService
from mediahub.services.settings import SettingsService
from mediahub.services.updater import UpdateService


class TestSettingsService:
    def test_default_values(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.settings.Path.home", lambda: temp_dir)
        service = SettingsService()
        settings = service.get_all()
        assert settings["theme"] == "system"
        assert settings["language"] == "en"
        assert settings["max_concurrent"] == 3

    def test_set_and_get(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.settings.Path.home", lambda: temp_dir)
        service = SettingsService()
        service.set("theme", "dark")
        assert service.get("theme") == "dark"

    def test_get_nonexistent(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.settings.Path.home", lambda: temp_dir)
        service = SettingsService()
        assert service.get("nonexistent") is None

    def test_get_with_default(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.settings.Path.home", lambda: temp_dir)
        service = SettingsService()
        assert service.get("nonexistent") is None

    def test_reset(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.settings.Path.home", lambda: temp_dir)
        service = SettingsService()
        service.set("theme", "light")
        service.reset()
        assert service.get("theme") == "system"

    def test_observe_and_unobserve(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.settings.Path.home", lambda: temp_dir)
        service = SettingsService()
        calls = []

        def callback(key, value):
            calls.append((key, value))

        service.observe("theme", callback)
        service.set("theme", "dark")
        assert len(calls) == 1
        assert calls[0] == ("theme", "dark")
        service.unobserve("theme", callback)
        service.set("theme", "light")
        assert len(calls) == 1


class TestHistoryService:
    def test_add_and_get_all(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        entry_id = service.add(
            {
                "url": "https://example.com/video",
                "title": "Test Video",
                "format": "mp4",
                "quality": "1080p",
                "file_path": "/tmp/test.mp4",
                "file_size": 50_000_000,
                "status": "completed",
            }
        )
        entries = service.get_all()
        assert len(entries) == 1
        assert entries[0]["title"] == "Test Video"
        assert entries[0]["url"] == "https://example.com/video"

    def test_search(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        service.add(
            {
                "url": "https://youtube.com/video1",
                "title": "Funny Cats",
                "format": "mp4",
                "quality": "1080p",
            }
        )
        service.add(
            {
                "url": "https://vimeo.com/video2",
                "title": "Nature Documentary",
                "format": "mp4",
                "quality": "720p",
            }
        )
        results = service.search("cats")
        assert len(results) == 1
        assert results[0]["title"] == "Funny Cats"

    def test_filter(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        service.add(
            {
                "url": "https://example.com/1",
                "title": "Video 1",
                "format": "mp4",
                "quality": "1080p",
                "status": "completed",
            }
        )
        service.add(
            {
                "url": "https://example.com/2",
                "title": "Video 2",
                "format": "mp4",
                "quality": "720p",
                "status": "failed",
            }
        )
        completed = service.filter("completed")
        assert len(completed) == 1
        assert completed[0]["title"] == "Video 1"
        failed = service.filter("failed")
        assert len(failed) == 1
        assert failed[0]["title"] == "Video 2"

    def test_delete(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        entry_id = service.add(
            {
                "url": "https://example.com/video",
                "title": "Test",
                "format": "mp4",
                "quality": "1080p",
            }
        )
        assert len(service.get_all()) == 1
        service.delete(entry_id)
        assert len(service.get_all()) == 0

    def test_clear(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        service.add(
            {
                "url": "https://example.com/1",
                "title": "V1",
                "format": "mp4",
                "quality": "1080p",
            }
        )
        service.add(
            {
                "url": "https://example.com/2",
                "title": "V2",
                "format": "mp4",
                "quality": "720p",
            }
        )
        service.clear()
        assert len(service.get_all()) == 0

    def test_update(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        entry_id = service.add(
            {
                "url": "https://example.com/video",
                "title": "Old Title",
                "format": "mp4",
                "quality": "1080p",
            }
        )
        service.update(entry_id, {"title": "New Title"})
        entry = service.get(entry_id)
        assert entry["title"] == "New Title"

    def test_get_stats(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        service.add(
            {
                "url": "https://youtube.com/video",
                "title": "V1",
                "format": "mp4",
                "quality": "1080p",
                "file_size": 50_000_000,
                "status": "completed",
            }
        )
        service.add(
            {
                "url": "https://vimeo.com/video",
                "title": "V2",
                "format": "mp4",
                "quality": "720p",
                "file_size": 20_000_000,
                "status": "completed",
            }
        )
        stats = service.get_stats()
        assert stats["total_downloads"] == 2
        assert stats["total_size_bytes"] == 70_000_000
        assert stats["unique_sites"] == 2

    def test_export_json(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        service.add(
            {
                "url": "https://example.com/video",
                "title": "Test",
                "format": "mp4",
                "quality": "1080p",
                "status": "completed",
            }
        )
        app_dir = temp_dir / ".mediahub"
        app_dir.mkdir(parents=True, exist_ok=True)
        export_path = app_dir / "history.json"
        service.export(str(export_path), fmt="json")
        assert export_path.exists()
        data = json.loads(export_path.read_text())
        assert len(data) == 1

    def test_export_csv(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService()
        service.add(
            {
                "url": "https://example.com/video",
                "title": "Test",
                "format": "mp4",
                "quality": "1080p",
                "status": "completed",
            }
        )
        app_dir = temp_dir / ".mediahub"
        app_dir.mkdir(parents=True, exist_ok=True)
        export_path = app_dir / "history.csv"
        service.export(str(export_path), fmt="csv")
        assert export_path.exists()
        content = export_path.read_text()
        assert "url" in content
        assert "Test" in content

    def test_max_entries_pruning(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.services.history.Path.home", lambda: temp_dir)
        service = HistoryService(max_entries=3)
        for i in range(5):
            service.add(
                {
                    "url": f"https://example.com/{i}",
                    "title": f"Video {i}",
                    "format": "mp4",
                    "quality": "1080p",
                }
            )
        entries = service.get_all()
        assert len(entries) == 3


class TestUpdateService:
    def test_init(self):
        service = UpdateService(current_version="2.0.0")
        assert service._current_version == "2.0.0"

    @patch("mediahub.services.updater.urllib.request.urlopen")
    def test_check_no_update(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {"tag_name": "v2.0.0", "body": "Same version"}
        ).encode()
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        service = UpdateService(current_version="2.0.0")
        result = service.check()
        assert result is None

    @patch("mediahub.services.updater.urllib.request.urlopen")
    def test_check_update_available(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {
                "tag_name": "v2.1.0",
                "html_url": "https://github.com/dsk-dev-ai/mediahub-downloader/releases/tag/v2.1.0",
                "body": "Bug fixes and improvements",
            }
        ).encode()
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        service = UpdateService(current_version="2.0.0")
        result = service.check()
        assert result is not None
        assert result["version"] == "2.1.0"
        assert (
            result["url"]
            == "https://github.com/dsk-dev-ai/mediahub-downloader/releases/tag/v2.1.0"
        )

    @patch("mediahub.services.updater.urllib.request.urlopen")
    def test_is_update_available(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {"tag_name": "v2.1.0", "body": "New version"}
        ).encode()
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        service = UpdateService(current_version="2.0.0")
        service.check()
        assert service.is_update_available()

    def test_is_update_available_no(self):
        service = UpdateService(current_version="2.0.0")
        assert not service.is_update_available()
