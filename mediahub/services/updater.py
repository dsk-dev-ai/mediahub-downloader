import json
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

_GITHUB_API = (
    "https://api.github.com/repos/dsk-dev-ai/mediahub-downloader/releases/latest"
)
_REQUEST_TIMEOUT = 15


def _parse_semver(version: str) -> tuple[int, ...]:
    cleaned = version.lstrip("vV")
    parts = cleaned.split(".")
    result = []
    for p in parts:
        digits = ""
        for ch in p:
            if ch.isdigit():
                digits += ch
            else:
                break
        result.append(int(digits) if digits else 0)
    while len(result) < 3:
        result.append(0)
    return tuple(result[:3])


class UpdateService:
    def __init__(self, current_version: str = "2.0.0") -> None:
        self._current_version = current_version
        self._lock = threading.Lock()
        self._latest_version: str | None = None
        self._latest_url: str | None = None
        self._latest_notes: str | None = None
        self._last_check: float | None = None
        self._check_thread: threading.Thread | None = None

    def check(self) -> dict[str, Any] | None:
        try:
            req = urllib.request.Request(
                _GITHUB_API,
                headers={
                    "Accept": "application/vnd.github.v3+json",
                    "User-Agent": "MediaHub-Downloader/2.0",
                },
            )
            with urllib.request.urlopen(req, timeout=_REQUEST_TIMEOUT) as resp:
                data = json.loads(resp.read().decode())

            tag = data.get("tag_name", "")
            version = tag.lstrip("v")
            url = data.get("html_url", "")
            notes = data.get("body", "")

            with self._lock:
                self._latest_version = version
                self._latest_url = url
                self._latest_notes = notes
                self._last_check = time.time()

            current_parsed = _parse_semver(self._current_version)
            latest_parsed = _parse_semver(version)

            if latest_parsed > current_parsed:
                return {
                    "version": version,
                    "url": url,
                    "notes": notes,
                }
            return None

        except (
            urllib.error.HTTPError,
            urllib.error.URLError,
            json.JSONDecodeError,
            OSError,
        ):
            return None

    def is_update_available(self) -> bool:
        with self._lock:
            if self._latest_version is None:
                return False
            return _parse_semver(self._latest_version) > _parse_semver(
                self._current_version
            )

    def get_latest_version(self) -> str:
        with self._lock:
            return self._latest_version or self._current_version

    def _background_check(
        self, callback: Callable[[dict[str, Any] | None], None] | None
    ) -> None:
        result = self.check()
        if callback is not None:
            try:
                callback(result)
            except Exception:
                pass

    def check_async(
        self, callback: Callable[[dict[str, Any] | None], None] | None = None
    ) -> None:
        thread = threading.Thread(
            target=self._background_check, args=(callback,), daemon=True
        )
        thread.start()
        self._check_thread = thread

    def download_update(
        self, url: str, callback: Callable[[int, int], None] | None = None
    ) -> bool:
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "MediaHub-Downloader/2.0"}
            )
            with urllib.request.urlopen(req, timeout=_REQUEST_TIMEOUT) as resp:
                total = int(resp.headers.get("Content-Length", 0))
                downloaded = 0
                chunk_size = 8192

                dl_dir = Path.home() / ".mediahub" / "updates"
                dl_dir.mkdir(parents=True, exist_ok=True)
                dest = dl_dir / "mediahub_update.zip"

                with open(dest, "wb") as f:
                    while True:
                        chunk = resp.read(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                        if callback is not None:
                            try:
                                callback(downloaded, total)
                            except Exception:
                                pass
            return True
        except (urllib.error.URLError, OSError):
            return False

    def install_update(self, path: str) -> bool:
        p = Path(path)
        if not p.exists():
            return False
        try:
            extract_dir = Path.home() / ".mediahub" / "updates" / "extracted"
            if extract_dir.exists():
                shutil.rmtree(extract_dir)
            extract_dir.mkdir(parents=True, exist_ok=True)

            with zipfile.ZipFile(p, "r") as zf:
                zf.extractall(extract_dir)

            setup_script = extract_dir / "setup.py"
            if setup_script.exists():
                import subprocess

                subprocess.run(
                    [sys.executable, str(setup_script), "install"],
                    check=True,
                )
            return True
        except Exception:
            return False
