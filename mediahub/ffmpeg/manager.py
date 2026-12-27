from __future__ import annotations

import json
import os
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path
from urllib.request import urlopen, urlretrieve

from ..utils.logger import MediaHubLogger

logger = MediaHubLogger().get_logger(__name__)

_FFMPEG_RELEASES_URL = "https://api.github.com/repos/BtbN/FFmpeg-Builds/releases/latest"


class FFmpegManager:
    def __init__(self):
        self._path: str | None = None
        self._version: str | None = None
        self._searched = False

    def find(self) -> str | None:
        if self._path and self._verify_binary(self._path):
            return self._path

        search_paths = self._get_search_paths()
        for path in search_paths:
            resolved = self._resolve_path(path)
            if resolved and self._verify_binary(resolved):
                self._path = resolved
                logger.info(f"Found ffmpeg at {resolved}")
                return resolved

        self._path = None
        self._searched = True
        logger.warning("ffmpeg not found on system")
        return None

    def get_path(self) -> str | None:
        if not self._path and not self._searched:
            self.find()
        return self._path

    def download(self, progress_callback=None) -> bool:
        try:
            logger.info("Fetching latest ffmpeg release info...")
            release_data = self._fetch_release_info()
            download_url = self._find_asset_url(release_data)
            if not download_url:
                logger.error("Could not find suitable ffmpeg build asset")
                return False

            install_dir = self._get_install_dir()
            install_dir.mkdir(parents=True, exist_ok=True)

            archive_path = install_dir / "ffmpeg_archive"
            logger.info(f"Downloading ffmpeg from {download_url}...")
            urlretrieve(download_url, archive_path)

            extracted = self._extract_ffmpeg(archive_path, install_dir)
            archive_path.unlink(missing_ok=True)

            if extracted:
                self._path = extracted
                self._searched = True
                logger.info(f"ffmpeg downloaded to {extracted}")
                return True

            logger.error("Failed to extract ffmpeg archive")
            return False

        except Exception as e:
            logger.error(f"Failed to download ffmpeg: {e}")
            return False

    def verify(self) -> bool:
        path = self.get_path()
        if not path:
            return False
        return self._verify_binary(path)

    def get_version(self) -> str:
        if self._version:
            return self._version

        path = self.get_path()
        if not path:
            return "Not Found"

        try:
            result = subprocess.run(
                [path, "-version"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            first_line = result.stdout.split("\n")[0] if result.stdout else ""
            if first_line:
                self._version = first_line.strip()
                return self._version
            return "Unknown"
        except Exception as e:
            logger.debug(f"Failed to get ffmpeg version: {e}")
            return "Unknown"

    def is_available(self) -> bool:
        return self.get_path() is not None and self.verify()

    def _resolve_path(self, path: Path) -> str | None:
        if not path:
            return None
        try:
            resolved = path.expanduser().resolve()
            if resolved.is_file() and os.access(str(resolved), os.X_OK):
                return str(resolved)
            return None
        except Exception:
            return None

    @staticmethod
    def _verify_binary(path: str) -> bool:
        if not path:
            return False
        try:
            result = subprocess.run(
                [path, "-version"],
                capture_output=True,
                timeout=10,
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired, PermissionError):
            return False
        except Exception:
            return False

    def _get_search_paths(self) -> list[Path]:
        paths: list[Path] = []

        bundled = self._get_bundled_path()
        if bundled:
            paths.append(bundled)

        system_cmds = shutil.which("ffmpeg")
        if system_cmds:
            paths.append(Path(system_cmds))

        user_dir = self._get_install_dir() / self._binary_name()
        paths.append(user_dir)

        extra = [
            "/usr/bin/ffmpeg",
            "/usr/local/bin/ffmpeg",
            "/opt/homebrew/bin/ffmpeg",
            "C:\\ffmpeg\\bin\\ffmpeg.exe",
            "C:\\Program Files\\ffmpeg\\bin\\ffmpeg.exe",
        ]
        for p in extra:
            paths.append(Path(p))

        return paths

    @staticmethod
    def _get_bundled_path() -> Path | None:
        base = (
            Path(sys.argv[0]).parent
            if getattr(sys, "frozen", False)
            else Path(__file__).parent.parent.parent
        )
        candidate = base / "assets" / "ffmpeg" / FFmpegManager._binary_name()
        return candidate if candidate.exists() else None

    @staticmethod
    def _get_install_dir() -> Path:
        return Path.home() / ".mediahub" / "ffmpeg"

    @staticmethod
    def _binary_name() -> str:
        return "ffmpeg.exe" if platform.system() == "Windows" else "ffmpeg"

    @staticmethod
    def _platform_tag() -> str:
        system = platform.system().lower()
        arch = platform.machine().lower()

        if system == "windows":
            return "win64" if "64" in arch or arch.startswith("amd") else "win32"
        elif system == "darwin":
            if arch in ("arm64", "aarch64"):
                return "macos-arm64"
            return "macos-x64"
        else:
            if arch in ("arm64", "aarch64"):
                return "linux-arm64"
            elif arch in ("armv7l", "armv6l"):
                return "linux-armv7l"
            return "linux64"

    def _fetch_release_info(self) -> dict:
        try:
            req = urlopen(_FFMPEG_RELEASES_URL, timeout=30)
            data = json.loads(req.read().decode())
            return data
        except Exception as e:
            logger.error(f"Failed to fetch ffmpeg release info: {e}")
            raise RuntimeError(f"Cannot fetch ffmpeg release: {e}") from e

    def _find_asset_url(self, release_data: dict) -> str | None:
        tag = release_data.get("tag_name", "")
        target = self._platform_tag()
        assets = release_data.get("assets", [])

        for asset in assets:
            name = asset.get("name", "")
            if target in name and name.endswith((".tar.xz", ".tar.bz2", ".zip")):
                if "full" in name and "shared" not in name:
                    return asset.get("browser_download_url")

        for asset in assets:
            name = asset.get("name", "")
            if target in name and name.endswith((".tar.xz", ".tar.bz2", ".zip")):
                return asset.get("browser_download_url")

        return None

    def _extract_ffmpeg(self, archive_path: Path, dest: Path) -> str | None:
        try:
            target_name = self._binary_name()

            if str(archive_path).endswith(".zip"):
                with zipfile.ZipFile(archive_path, "r") as zf:
                    for member in zf.namelist():
                        if member.endswith(target_name) or member.endswith(
                            f"/{target_name}"
                        ):
                            zf.extract(member, dest)
                            extracted = dest / member
                            break
                    else:
                        zf.extractall(dest)
                        bin_path = self._find_binary_in_dir(dest)
                        if bin_path:
                            return bin_path
                        return None
            else:
                mode = "r:xz" if str(archive_path).endswith(".xz") else "r:bz2"
                with tarfile.open(archive_path, mode) as tf:
                    for member in tf.getmembers():
                        if member.name.endswith(target_name) or member.name.endswith(
                            f"/{target_name}"
                        ):
                            tf.extract(member, dest)
                            extracted = dest / member.name
                            break
                    else:
                        tf.extractall(dest)
                        bin_path = self._find_binary_in_dir(dest)
                        if bin_path:
                            return bin_path
                        return None

            if extracted and extracted.exists():
                st = extracted.stat()
                os.chmod(
                    extracted, st.st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH
                )
                return str(extracted)

            return None
        except Exception as e:
            logger.error(f"Failed to extract ffmpeg archive: {e}")
            return None

    @staticmethod
    def _find_binary_in_dir(directory: Path) -> str | None:
        target = FFmpegManager._binary_name()
        for path in directory.rglob(target):
            if path.is_file():
                return str(path)
        for path in directory.rglob("*"):
            if path.is_file() and path.name == target:
                return str(path)
        return None
