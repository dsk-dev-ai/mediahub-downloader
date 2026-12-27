"""Self-destruct timer.

When enabled, the backend terminates itself after a fixed lifetime. This keeps
free hosting tiers (Render, Railway, Fly) from burning quota on abandoned
sessions. The countdown is exposed over the API so the frontend can render a
live timer.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable


class SelfDestructManager:
    def __init__(
        self,
        lifetime_seconds: int,
        on_expire: Callable[[], None],
        extendable: bool = False,
    ) -> None:
        self._lifetime = max(0, int(lifetime_seconds))
        self._on_expire = on_expire
        self._extendable = extendable
        self._lock = threading.Lock()
        self._start_time = time.monotonic()
        self._deadline = self._start_time + self._lifetime
        self._timer: threading.Timer | None = None
        self._expired = False

    @property
    def enabled(self) -> bool:
        return self._lifetime > 0

    @property
    def extendable(self) -> bool:
        return self._extendable

    def start(self) -> None:
        if not self.enabled:
            return
        with self._lock:
            self._schedule_locked()

    def _schedule_locked(self) -> None:
        if self._timer is not None:
            self._timer.cancel()
        delay = max(0.0, self._deadline - time.monotonic())
        self._timer = threading.Timer(delay, self._expire)
        self._timer.daemon = True
        self._timer.start()

    def remaining(self) -> int:
        if not self.enabled:
            return -1
        remaining = self._deadline - time.monotonic()
        return max(0, int(round(remaining)))

    def elapsed(self) -> int:
        return int(round(time.monotonic() - self._start_time))

    def extend(self, seconds: int | None = None) -> bool:
        """Push the deadline back. Returns False when not extendable."""
        if not self.enabled or not self._extendable:
            return False
        delta = self._lifetime if seconds is None else max(0, int(seconds))
        with self._lock:
            now = time.monotonic()
            self._deadline = max(self._deadline, now) + delta
            self._schedule_locked()
        return True

    def cancel(self) -> None:
        with self._lock:
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None

    def status(self) -> dict:
        return {
            "enabled": self.enabled,
            "extendable": self._extendable,
            "lifetime_seconds": self._lifetime,
            "remaining_seconds": self.remaining(),
            "elapsed_seconds": self.elapsed(),
            "expired": self._expired,
        }

    def _expire(self) -> None:
        with self._lock:
            if self._expired:
                return
            self._expired = True
            self._timer = None
        try:
            self._on_expire()
        except Exception:
            pass

    def trigger(self) -> None:
        """Force immediate expiration (manual shutdown endpoint)."""
        self._expire()
