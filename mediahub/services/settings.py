import json
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

DEFAULT_SETTINGS: dict[str, Any] = {
    "theme": "system",
    "language": "en",
    "download_dir": str(Path.home() / "Downloads" / "MediaHub"),
    "max_concurrent": 3,
    "max_retries": 3,
    "proxy": "",
    "bandwidth_limit": 0,
    "check_updates": True,
    "notifications": True,
    "start_on_startup": False,
    "hardware_acceleration": True,
    "auto_embed_metadata": True,
    "auto_embed_thumbnail": True,
    "auto_embed_chapters": True,
    "download_subtitles": False,
    "save_history": True,
    "recent_urls": [],
}


def _ensure_config_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


class SettingsService:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._observers: dict[str, list[Callable[[str, Any], None]]] = {}
        self._config_path = Path.home() / ".mediahub" / "config.json"
        _ensure_config_dir(self._config_path)
        self._settings: dict[str, Any] = dict(DEFAULT_SETTINGS)
        self._load()

    def get(self, key: str) -> Any:
        with self._lock:
            return self._settings.get(key)

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            old = self._settings.get(key)
            self._settings[key] = value
            self._save()
        if old != value and key in self._observers:
            for cb in self._observers[key]:
                try:
                    cb(key, value)
                except Exception:
                    pass

    def get_all(self) -> dict[str, Any]:
        with self._lock:
            return dict(self._settings)

    def reset(self) -> None:
        with self._lock:
            self._settings = dict(DEFAULT_SETTINGS)
            self._save()

    def save(self) -> None:
        with self._lock:
            self._save()

    def _save(self) -> None:
        tmp = self._config_path.with_suffix(".tmp")
        try:
            with open(tmp, "w") as f:
                json.dump(self._settings, f, indent=2)
            tmp.replace(self._config_path)
        except OSError:
            raise

    def _load(self) -> None:
        try:
            with open(self._config_path) as f:
                data = json.load(f)
            if isinstance(data, dict):
                merged = dict(DEFAULT_SETTINGS)
                merged.update(data)
                self._settings = merged
        except (FileNotFoundError, json.JSONDecodeError):
            self._settings = dict(DEFAULT_SETTINGS)

    def observe(self, key: str, callback: Callable[[str, Any], None]) -> None:
        with self._lock:
            self._observers.setdefault(key, []).append(callback)

    def unobserve(self, key: str, callback: Callable[[str, Any], None]) -> None:
        with self._lock:
            observers = self._observers.get(key)
            if observers and callback in observers:
                observers.remove(callback)
