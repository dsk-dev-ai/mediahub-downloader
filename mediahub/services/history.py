import csv
import json
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_MAX_ENTRIES = 500


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _ensure_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


class HistoryService:
    def __init__(self, max_entries: int = _MAX_ENTRIES) -> None:
        self._lock = threading.Lock()
        self._max_entries = max_entries
        self._path = Path.home() / ".mediahub" / "history.json"
        _ensure_dir(self._path)
        self._entries: dict[str, dict[str, Any]] = {}
        self._load()

    def add(self, entry: dict[str, Any]) -> str:
        entry_id = str(uuid.uuid4())
        record: dict[str, Any] = {
            "id": entry_id,
            "url": entry.get("url", ""),
            "title": entry.get("title", ""),
            "format": entry.get("format", ""),
            "quality": entry.get("quality", ""),
            "file_path": entry.get("file_path", ""),
            "file_size": entry.get("file_size", 0),
            "status": entry.get("status", "queued"),
            "created_at": entry.get("created_at", _now_iso()),
            "completed_at": entry.get("completed_at"),
            "duration": entry.get("duration"),
            "thumbnail": entry.get("thumbnail", ""),
        }
        with self._lock:
            self._entries[entry_id] = record
            self._prune()
            self._save()
        return entry_id

    def get(self, entry_id: str) -> dict[str, Any] | None:
        with self._lock:
            raw = self._entries.get(entry_id)
            return dict(raw) if raw is not None else None

    def get_all(self) -> list[dict[str, Any]]:
        with self._lock:
            sorted_entries = sorted(
                self._entries.values(),
                key=lambda e: e.get("created_at", ""),
                reverse=True,
            )
            return [dict(e) for e in sorted_entries]

    def search(self, query: str) -> list[dict[str, Any]]:
        q = query.lower()
        with self._lock:
            results = []
            for e in self._entries.values():
                if (
                    q in e.get("title", "").lower()
                    or q in e.get("url", "").lower()
                    or q in e.get("format", "").lower()
                ):
                    results.append(dict(e))
            return results

    def filter(self, status: str) -> list[dict[str, Any]]:
        with self._lock:
            return [
                dict(e) for e in self._entries.values() if e.get("status") == status
            ]

    def delete(self, entry_id: str) -> None:
        with self._lock:
            self._entries.pop(entry_id, None)
            self._save()

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()
            self._save()

    def update(self, entry_id: str, data: dict[str, Any]) -> None:
        with self._lock:
            entry = self._entries.get(entry_id)
            if entry is not None:
                entry.update(data)
                self._save()

    def export(self, path: str, fmt: str = "json") -> None:
        resolved = Path(path).resolve()
        app_dir = Path.home() / ".mediahub"
        try:
            resolved.relative_to(app_dir)
        except ValueError:
            raise ValueError(f"Export path must be within {app_dir}")
        entries = self.get_all()
        if fmt == "csv":
            with open(resolved, "w", newline="") as f:
                if entries:
                    writer = csv.DictWriter(f, fieldnames=list(entries[0].keys()))
                    writer.writeheader()
                    writer.writerows(entries)
        else:
            with open(resolved, "w") as f:
                json.dump(entries, f, indent=2)

    def get_stats(self) -> dict[str, Any]:
        with self._lock:
            total = len(self._entries)
            total_size = sum(e.get("file_size", 0) or 0 for e in self._entries.values())
            site_counts: dict[str, int] = {}
            for e in self._entries.values():
                url = e.get("url", "")
                if url:
                    try:
                        from urllib.parse import urlparse

                        domain = urlparse(url).netloc
                    except Exception:
                        domain = "unknown"
                    site_counts[domain] = site_counts.get(domain, 0) + 1
            most_downloaded = (
                max(site_counts, key=site_counts.get) if site_counts else None
            )
            completed = sum(
                1 for e in self._entries.values() if e.get("status") == "completed"
            )
            return {
                "total_downloads": total,
                "completed_downloads": completed,
                "total_size_bytes": total_size,
                "most_downloaded_site": most_downloaded,
                "unique_sites": len(site_counts),
            }

    def _prune(self) -> None:
        if len(self._entries) > self._max_entries:
            sorted_items = sorted(
                self._entries.items(),
                key=lambda item: item[1].get("created_at", ""),
            )
            to_remove = len(self._entries) - self._max_entries
            for key, _ in sorted_items[:to_remove]:
                del self._entries[key]

    def _save(self) -> None:
        try:
            tmp = self._path.with_suffix(".tmp")
            with open(tmp, "w") as f:
                json.dump(list(self._entries.values()), f, indent=2)
            tmp.replace(self._path)
        except OSError:
            pass

    def _load(self) -> None:
        try:
            with open(self._path) as f:
                data = json.load(f)
            if isinstance(data, list):
                self._entries = {e["id"]: e for e in data if "id" in e}
        except (FileNotFoundError, json.JSONDecodeError):
            self._entries = {}
