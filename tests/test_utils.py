from mediahub.utils.paths import (
    ensure_dirs,
    get_app_dir,
    get_cache_dir,
    get_config_path,
    get_downloads_dir,
    get_history_path,
    get_logs_dir,
    get_temp_dir,
    safe_path_join,
    sanitize_filename,
    sanitize_path_component,
)


class TestSanitizeFilename:
    def test_simple(self):
        assert sanitize_filename("hello.txt") == "hello.txt"

    def test_special_chars(self):
        result = sanitize_filename('test<>:"/\\|?*.mp4')
        assert result == "test_____.mp4"

    def test_path_traversal(self):
        result = sanitize_filename("../../etc/passwd")
        assert ".." not in result

    def test_windows_reserved(self):
        result = sanitize_filename("CON.txt")
        assert result != "CON.txt"
        assert "con" in result.lower() or "_" in result

    def test_empty(self):
        result = sanitize_filename("")
        assert result == "unnamed"

    def test_only_special(self):
        result = sanitize_filename('<>:"/\\|?*')
        assert result == "_____"

    def test_long_name(self):
        long_name = "a" * 300 + ".txt"
        result = sanitize_filename(long_name)
        assert len(result) <= 200


class TestSanitizePathComponent:
    def test_simple(self):
        assert sanitize_path_component("hello") == "hello"

    def test_with_dots(self):
        assert sanitize_path_component("hello.txt") == "hello.txt"

    def test_path_traversal(self):
        result = sanitize_path_component("..")
        assert result == ".."
        result2 = sanitize_path_component("../../etc")
        assert "/" not in result2


class TestSafePathJoin:
    def test_simple(self):
        result = safe_path_join("base", "file.txt")
        assert str(result) == "base/file.txt"

    def test_path_traversal(self):
        result = safe_path_join("base", "../../etc/passwd")
        assert ".._.._" in str(result)
        assert "passwd" in str(result)


class TestPaths:
    def test_get_app_dir(self):
        path = get_app_dir()
        assert ".mediahub" in str(path)

    def test_get_logs_dir(self):
        path = get_logs_dir()
        assert "logs" in str(path)

    def test_get_downloads_dir(self):
        path = get_downloads_dir()
        assert "MediaHub" in str(path)

    def test_get_config_path(self):
        path = get_config_path()
        assert path.name == "config.json"

    def test_get_history_path(self):
        path = get_history_path()
        assert path.name == "history.json"

    def test_get_temp_dir(self):
        path = get_temp_dir()
        assert "mediahub" in str(path)

    def test_ensure_dirs(self, temp_dir, monkeypatch):
        monkeypatch.setattr("mediahub.utils.paths.Path.home", lambda: temp_dir)
        ensure_dirs()
        assert get_app_dir().exists()
        assert get_logs_dir().exists()

    def test_get_cache_dir(self):
        path = get_cache_dir()
        assert "cache" in str(path)
