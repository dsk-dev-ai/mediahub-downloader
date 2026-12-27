from __future__ import annotations

import threading
from collections.abc import Callable
from datetime import datetime

from ..utils.logger import MediaHubLogger
from .downloader import MediaDownloader
from .models import DownloadItem, DownloadStatus

logger = MediaHubLogger().get_logger(__name__)

_SignalCallback = Callable[[DownloadItem], None]


class DownloadQueue:
    def __init__(
        self,
        max_concurrent: int = 3,
        max_retries: int = 3,
        downloader: MediaDownloader | None = None,
    ):
        self._max_concurrent = max_concurrent
        self._max_retries = max_retries
        self._items: dict[str, DownloadItem] = {}
        self._active: set[str] = set()
        self._paused: set[str] = set()
        self._lock = threading.RLock()
        self._semaphore = threading.Semaphore(max_concurrent)
        self._stop_event = threading.Event()
        self._worker_thread: threading.Thread | None = None
        self._item_added = threading.Event()
        self._signals: list[_SignalCallback] = []
        self._downloader = downloader or MediaDownloader()

    def add(self, item: DownloadItem) -> str:
        with self._lock:
            self._items[item.id] = item
            item.status = DownloadStatus.QUEUED
            self._notify(item)
        self._item_added.set()
        self._ensure_worker()
        logger.info(f"Added download {item.id}: {item.title or item.url}")
        return item.id

    def remove(self, item_id: str) -> bool:
        with self._lock:
            if item_id not in self._items:
                return False
            item = self._items[item_id]
            if item_id in self._active:
                self._cancel_download(item_id)
            del self._items[item_id]
            self._active.discard(item_id)
            self._paused.discard(item_id)
            logger.info(f"Removed download {item_id}")
            return True

    def pause(self, item_id: str) -> bool:
        with self._lock:
            item = self._items.get(item_id)
            if not item or item.status not in (
                DownloadStatus.QUEUED,
                DownloadStatus.DOWNLOADING,
            ):
                return False
            if item_id in self._active:
                self._paused.add(item_id)
                self._downloader.pause_download(item_id)
                item.status = DownloadStatus.PAUSED
            else:
                self._paused.add(item_id)
                item.status = DownloadStatus.PAUSED
            self._notify(item)
            logger.info(f"Paused download {item_id}")
            return True

    def resume(self, item_id: str) -> bool:
        with self._lock:
            item = self._items.get(item_id)
            if not item or item.status != DownloadStatus.PAUSED:
                return False
            self._paused.discard(item_id)
            if item_id in self._active:
                self._downloader.resume_download(item_id)
                item.status = DownloadStatus.DOWNLOADING
            else:
                item.status = DownloadStatus.QUEUED
                self._item_added.set()
            self._notify(item)
            logger.info(f"Resumed download {item_id}")
            return True

    def retry(self, item_id: str) -> bool:
        with self._lock:
            item = self._items.get(item_id)
            if not item or item.status != DownloadStatus.FAILED:
                return False
            item.status = DownloadStatus.QUEUED
            item.error = None
            item.progress = 0
            item.retry_count += 1
            self._item_added.set()
            self._notify(item)
            logger.info(f"Retrying download {item_id} (attempt {item.retry_count})")
            return True

    def cancel(self, item_id: str) -> bool:
        with self._lock:
            item = self._items.get(item_id)
            if not item:
                return False
            if item_id in self._active:
                self._cancel_download(item_id)
            item.status = DownloadStatus.CANCELLED
            self._active.discard(item_id)
            self._paused.discard(item_id)
            self._notify(item)
            logger.info(f"Cancelled download {item_id}")
            return True

    def get(self, item_id: str) -> DownloadItem | None:
        with self._lock:
            return self._items.get(item_id)

    def get_all(self) -> list[DownloadItem]:
        with self._lock:
            return list(self._items.values())

    def get_active(self) -> list[DownloadItem]:
        with self._lock:
            return [self._items[i] for i in self._active if i in self._items]

    def get_queued(self) -> list[DownloadItem]:
        with self._lock:
            return [
                item
                for item in self._items.values()
                if item.status == DownloadStatus.QUEUED
            ]

    def get_completed(self) -> list[DownloadItem]:
        with self._lock:
            return [
                item
                for item in self._items.values()
                if item.status == DownloadStatus.COMPLETED
            ]

    def get_failed(self) -> list[DownloadItem]:
        with self._lock:
            return [
                item
                for item in self._items.values()
                if item.status == DownloadStatus.FAILED
            ]

    def get_paused(self) -> list[DownloadItem]:
        with self._lock:
            return [
                item
                for item in self._items.values()
                if item.status == DownloadStatus.PAUSED
            ]

    def clear_completed(self) -> int:
        count = 0
        with self._lock:
            to_remove = [
                item.id
                for item in self._items.values()
                if item.status == DownloadStatus.COMPLETED
            ]
            for item_id in to_remove:
                del self._items[item_id]
                count += 1
        if count:
            logger.info(f"Cleared {count} completed downloads")
        return count

    def on_status_change(self, callback: _SignalCallback):
        self._signals.append(callback)

    def disconnect(self, callback: _SignalCallback):
        if callback in self._signals:
            self._signals.remove(callback)

    def pause_all(self) -> None:
        with self._lock:
            for item_id in list(self._items):
                self.pause(item_id)

    def resume_all(self) -> None:
        with self._lock:
            for item_id in list(self._items):
                self.resume(item_id)

    def shutdown(self):
        self._stop_event.set()
        self._item_added.set()
        if self._worker_thread and self._worker_thread.is_alive():
            self._worker_thread.join(timeout=5)
        with self._lock:
            active = list(self._active)
            for item_id in active:
                self._cancel_download(item_id)
            self._items.clear()
            self._active.clear()
            self._paused.clear()
        logger.info("Download queue shut down")

    @property
    def has_active(self) -> bool:
        with self._lock:
            return len(self._active) > 0

    @property
    def queue_size(self) -> int:
        with self._lock:
            return len(self._items)

    def _process_queue(self):
        while not self._stop_event.is_set():
            self._item_added.wait(timeout=1)
            if self._stop_event.is_set():
                break

            while True:
                if self._stop_event.is_set():
                    return
                item = self._next_item()
                if item is None:
                    self._item_added.clear()
                    break

                with self._lock:
                    if item.id in self._active:
                        continue
                    self._active.add(item.id)
                    self._paused.discard(item.id)

                self._semaphore.acquire()
                if self._stop_event.is_set():
                    self._semaphore.release()
                    return

                t = threading.Thread(
                    target=self._download_worker,
                    args=(item,),
                    daemon=True,
                )
                t.start()

    def _download_worker(self, item: DownloadItem):
        try:
            retries = item.retry_count
            success = self._downloader.download(
                item,
                progress_callback=lambda p, s, e, d, t, st: self._on_progress(
                    item.id, p, s, e, d, t, st
                ),
                status_callback=lambda st, err: self._on_status(item.id, st, err),
            )

            if not success and item.status == DownloadStatus.FAILED:
                if retries < self._max_retries:
                    logger.info(
                        f"Retrying {item.id} ({retries + 1}/{self._max_retries})"
                    )
                    with self._lock:
                        item.status = DownloadStatus.QUEUED
                        item.retry_count = retries + 1
                        item.error = None
                        self._item_added.set()
        except Exception as e:
            logger.exception(f"Download worker error for {item.id}: {e}")
            with self._lock:
                item.error = str(e)
                item.status = DownloadStatus.FAILED
                self._notify(item)
        finally:
            self._semaphore.release()
            with self._lock:
                self._active.discard(item.id)

    def _on_progress(
        self,
        item_id: str,
        progress: int,
        speed: str | None,
        eta: str | None,
        downloaded: str | None,
        total: str | None,
        status: str,
    ):
        with self._lock:
            item = self._items.get(item_id)
            if item:
                item.progress = progress
                item.speed = speed
                item.eta = eta
                if status == "finished":
                    item.progress = 100

    def _on_status(self, item_id: str, status: DownloadStatus, error: str | None):
        with self._lock:
            item = self._items.get(item_id)
            if item:
                item.status = status
                item.error = error
                if status == DownloadStatus.COMPLETED:
                    item.completed_at = datetime.now()
                self._notify(item)

    def _cancel_download(self, item_id: str):
        self._downloader.cancel_download(item_id)
        self._active.discard(item_id)

    def _next_item(self) -> DownloadItem | None:
        with self._lock:
            candidates = [
                item
                for item in self._items.values()
                if item.status == DownloadStatus.QUEUED
                and item.id not in self._active
                and item.id not in self._paused
            ]
            if not candidates:
                return None
            candidates.sort(key=lambda x: x.priority, reverse=True)
            return candidates[0]

    def _ensure_worker(self):
        if self._worker_thread is None or not self._worker_thread.is_alive():
            self._worker_thread = threading.Thread(
                target=self._process_queue,
                daemon=True,
                name="queue-worker",
            )
            self._worker_thread.start()

    def _notify(self, item: DownloadItem):
        with self._lock:
            signals = list(self._signals)
        for signal in signals:
            try:
                signal(item)
            except Exception as e:
                logger.error(f"Signal handler error: {e}")
