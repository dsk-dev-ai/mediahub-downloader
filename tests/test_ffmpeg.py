from unittest.mock import MagicMock, patch

from mediahub.ffmpeg.manager import FFmpegManager


class TestFFmpegManager:
    def test_init(self):
        manager = FFmpegManager()
        assert manager._path is None

    @patch("mediahub.ffmpeg.manager.FFmpegManager._get_bundled_path")
    @patch("mediahub.ffmpeg.manager.FFmpegManager._resolve_path")
    def test_find_bundled(self, mock_resolve, mock_bundled):
        mock_bundled.return_value = "/opt/app/assets/ffmpeg/ffmpeg"
        mock_resolve.return_value = "/opt/app/assets/ffmpeg/ffmpeg"
        with patch(
            "mediahub.ffmpeg.manager.FFmpegManager._verify_binary", return_value=True
        ):
            manager = FFmpegManager()
            path = manager.find()
            assert path is not None

    @patch("mediahub.ffmpeg.manager.shutil.which")
    @patch("mediahub.ffmpeg.manager.FFmpegManager._resolve_path")
    def test_find_system(self, mock_resolve, mock_which):
        mock_which.return_value = "/usr/bin/ffmpeg"
        mock_resolve.return_value = "/usr/bin/ffmpeg"
        with patch(
            "mediahub.ffmpeg.manager.FFmpegManager._verify_binary", return_value=True
        ):
            manager = FFmpegManager()
            path = manager.find()
            assert path == "/usr/bin/ffmpeg"

    @patch("mediahub.ffmpeg.manager.shutil.which", return_value=None)
    @patch("mediahub.ffmpeg.manager.FFmpegManager._get_bundled_path", return_value=None)
    @patch("mediahub.ffmpeg.manager.FFmpegManager._resolve_path", return_value=None)
    def test_find_not_found(self, mock_resolve, mock_bundled, mock_which):
        manager = FFmpegManager()
        path = manager.find()
        assert path is None

    def test_is_available_false(self):
        with patch.object(FFmpegManager, "find", return_value=None):
            manager = FFmpegManager()
            assert not manager.is_available()

    def test_get_path_none(self):
        with patch.object(FFmpegManager, "find", return_value=None):
            manager = FFmpegManager()
            assert manager.get_path() is None

    def test_get_path_found(self):
        manager = FFmpegManager()
        manager._path = "/usr/bin/ffmpeg"
        manager._searched = True
        assert manager.get_path() == "/usr/bin/ffmpeg"

    @patch("mediahub.ffmpeg.manager.subprocess.run")
    def test_verify_success(self, mock_run):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_run.return_value = mock_result
        manager = FFmpegManager()
        manager._path = "/usr/bin/ffmpeg"
        assert manager.verify()

    @patch("mediahub.ffmpeg.manager.subprocess.run")
    def test_verify_failure(self, mock_run):
        mock_run.side_effect = FileNotFoundError()
        manager = FFmpegManager()
        manager._path = "/usr/bin/ffmpeg"
        assert not manager.verify()

    @patch("mediahub.ffmpeg.manager.subprocess.run")
    def test_get_version(self, mock_run):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "ffmpeg version 6.0 Copyright (c) ..."
        mock_run.return_value = mock_result
        manager = FFmpegManager()
        manager._path = "/usr/bin/ffmpeg"
        version = manager.get_version()
        assert "6.0" in version

    @patch("mediahub.ffmpeg.manager.subprocess.run")
    def test_get_version_error(self, mock_run):
        mock_run.side_effect = FileNotFoundError()
        manager = FFmpegManager()
        manager._path = "/usr/bin/ffmpeg"
        assert manager.get_version() == "Unknown"

    def test_binary_name_linux(self):
        with patch("sys.platform", "linux"):
            name = FFmpegManager._binary_name()
            assert name == "ffmpeg"

    def test_binary_name_windows(self):
        with patch("platform.system", return_value="Windows"):
            name = FFmpegManager._binary_name()
            assert name == "ffmpeg.exe"

    def test_platform_tag_linux(self):
        with (
            patch("sys.platform", "linux"),
            patch("platform.machine", return_value="x86_64"),
        ):
            tag = FFmpegManager._platform_tag()
            assert "linux" in tag.lower()
            assert "x86_64" in tag.lower() or "64" in tag

    def test_platform_tag_windows(self):
        with (
            patch("platform.system", return_value="Windows"),
            patch("platform.machine", return_value="AMD64"),
        ):
            tag = FFmpegManager._platform_tag()
            assert "win" in tag.lower()
