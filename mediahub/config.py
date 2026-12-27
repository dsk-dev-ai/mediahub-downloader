import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class Settings:
    download_dir: Path
    theme: str
    language: str
    max_concurrent_downloads: int
    proxy: str | None
    bandwidth_limit: str | None
    ffmpeg_path: str | None
    check_updates: bool
    notifications: bool
    startup: bool
    hardware_acceleration: bool

    def __init__(self):
        self.download_dir = Path(
            os.getenv(
                "MEDIAHUB_DOWNLOAD_DIR",
                str(Path.home() / "Downloads" / "MediaHub"),
            )
        )
        self.theme = os.getenv("MEDIAHUB_THEME", "system").lower()
        self.language = os.getenv("MEDIAHUB_LANGUAGE", "en")
        self.max_concurrent_downloads = int(os.getenv("MEDIAHUB_MAX_CONCURRENT", "3"))
        self.proxy = os.getenv("MEDIAHUB_PROXY") or None
        self.bandwidth_limit = os.getenv("MEDIAHUB_BANDWIDTH_LIMIT") or None
        self.ffmpeg_path = os.getenv("MEDIAHUB_FFMPEG_PATH") or None
        self.check_updates = os.getenv("MEDIAHUB_CHECK_UPDATES", "true").lower() in (
            "1",
            "true",
            "yes",
        )
        self.notifications = os.getenv("MEDIAHUB_NOTIFICATIONS", "true").lower() in (
            "1",
            "true",
            "yes",
        )
        self.startup = os.getenv("MEDIAHUB_STARTUP", "false").lower() in (
            "1",
            "true",
            "yes",
        )
        self.hardware_acceleration = os.getenv(
            "MEDIAHUB_HW_ACCEL", "false"
        ).lower() in ("1", "true", "yes")

    def model_dump(self) -> dict:
        return {
            "download_dir": str(self.download_dir),
            "theme": self.theme,
            "language": self.language,
            "max_concurrent_downloads": self.max_concurrent_downloads,
            "proxy": self.proxy,
            "bandwidth_limit": self.bandwidth_limit,
            "ffmpeg_path": self.ffmpeg_path,
            "check_updates": self.check_updates,
            "notifications": self.notifications,
            "startup": self.startup,
            "hardware_acceleration": self.hardware_acceleration,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Settings":
        self = cls.__new__(cls)
        self.download_dir = Path(
            data.get(
                "download_dir",
                str(Path.home() / "Downloads" / "MediaHub"),
            )
        )
        self.theme = data.get("theme", "system")
        self.language = data.get("language", "en")
        self.max_concurrent_downloads = int(data.get("max_concurrent_downloads", 3))
        self.proxy = data.get("proxy") or None
        self.bandwidth_limit = data.get("bandwidth_limit") or None
        self.ffmpeg_path = data.get("ffmpeg_path") or None
        self.check_updates = bool(data.get("check_updates", True))
        self.notifications = bool(data.get("notifications", True))
        self.startup = bool(data.get("startup", False))
        self.hardware_acceleration = bool(data.get("hardware_acceleration", False))
        return self

    def __repr__(self) -> str:
        return f"Settings(download_dir={self.download_dir}, theme={self.theme})"
