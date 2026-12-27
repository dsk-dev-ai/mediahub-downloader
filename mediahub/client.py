"""Tiny HTTP client for the MediaHub web API.

Used by the CLI when talking to a remote/local server (``--api URL``). Kept
dependency-free (urllib only) so it works anywhere Python runs.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any


class MediaHubClientError(RuntimeError):
    pass


class MediaHubClient:
    def __init__(self, base_url: str, timeout: float = 30.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, payload: dict | None = None) -> Any:
        url = f"{self.base_url}{path}"
        data = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            data = json.dumps(payload).encode()
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = resp.read()
                if not body:
                    return {}
                return json.loads(body.decode())
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")
            try:
                detail = json.loads(detail).get("error", detail)
            except Exception:
                pass
            raise MediaHubClientError(f"{exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise MediaHubClientError(f"Cannot reach {url}: {exc.reason}") from exc

    def config(self) -> dict:
        return self._request("GET", "/api/config")

    def health(self) -> dict:
        return self._request("GET", "/api/health")

    def analyze(self, url: str) -> dict:
        return self._request("POST", "/api/analyze", {"url": url})

    def create_job(
        self,
        url: str,
        media_type: str = "mp4",
        quality: str = "best",
        output_path: str | None = None,
        title: str = "",
    ) -> dict:
        payload = {
            "url": url,
            "media_type": media_type,
            "quality": quality,
            "title": title,
        }
        if output_path:
            payload["output_path"] = output_path
        return self._request("POST", "/api/jobs", payload)

    def get_job(self, job_id: str) -> dict:
        return self._request("GET", f"/api/jobs/{job_id}")

    def list_jobs(self, status: str = "all") -> list[dict]:
        return self._request(
            "GET", f"/api/jobs?status={urllib.parse.quote(status)}"
        ).get("jobs", [])

    def action(self, job_id: str, action: str) -> dict:
        return self._request("POST", f"/api/jobs/{job_id}/{action}", {})

    def history(self) -> list[dict]:
        return self._request("GET", "/api/history").get("history", [])

    def wait(
        self,
        job_id: str,
        on_progress: Callable[[dict], None] | None = None,
        poll_interval: float = 1.0,
        timeout: float = 3600.0,
    ) -> dict:
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            job = self.get_job(job_id)
            if on_progress:
                on_progress(job)
            status = job.get("status")
            if status in ("completed", "failed", "cancelled"):
                return job
            last = job
            time.sleep(poll_interval)
        return last or {}

    def download_file(self, job_id: str, dest: str | None = None) -> Path:
        url = f"{self.base_url}/api/jobs/{job_id}/file"
        target = Path(dest) if dest else Path.cwd()
        if target.is_dir():
            filename = self.get_job(job_id).get("file_path") or f"{job_id}.bin"
            target = target / Path(filename).name
        with (
            urllib.request.urlopen(url, timeout=self.timeout) as resp,
            open(target, "wb") as fh,
        ):
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                fh.write(chunk)
        return target
