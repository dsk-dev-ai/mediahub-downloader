from __future__ import annotations

import signal
import sys

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QPalette
from PyQt6.QtWidgets import QApplication

from .main_window import MainWindow


class MediaHubApp(QApplication):
    _instance: MediaHubApp | None = None

    def __init__(self, argv: list[str]) -> None:
        super().__init__(argv)

        MediaHubApp._instance = self

        self._setup_high_dpi()
        self._setup_app_metadata()
        self._setup_font()
        self._setup_sigint()

        self._main_window: MainWindow | None = None

    @classmethod
    def instance(cls) -> MediaHubApp | None:
        return cls._instance

    def _setup_high_dpi(self) -> None:
        pass

    def _setup_app_metadata(self) -> None:
        self.setApplicationName("MediaHub Downloader")
        self.setApplicationDisplayName("MediaHub Downloader")
        self.setApplicationVersion("2.0.0")
        self.setOrganizationName("MediaHub")
        self.setOrganizationDomain("mediahub.app")

    def _setup_font(self) -> None:
        font = self.font()
        font.setPointSize(10)
        self.setFont(font)

    def _setup_sigint(self) -> None:
        signal.signal(signal.SIGINT, self._handle_sigint)
        self._sigint_timer = QTimer(self)
        self._sigint_timer.timeout.connect(lambda: None)
        self._sigint_timer.start(200)

    def _handle_sigint(self, signum: int, frame: object) -> None:
        self.quit()

    def set_theme(self, theme: str) -> None:
        if self._main_window:
            self._main_window.apply_theme(theme)

    def run(self) -> int:
        theme = self._detect_system_theme()
        self._main_window = MainWindow()
        self._main_window.apply_theme(theme)

        self._main_window.show()
        return self.exec()

    def _detect_system_theme(self) -> str:
        try:
            palette = self.palette()
            window_color = palette.color(QPalette.ColorRole.Window)
            if window_color:
                lightness = window_color.lightness()
                if lightness < 128:
                    return "dark"
                return "light"
        except Exception:
            pass
        return "dark"


def main() -> None:
    app = MediaHubApp(sys.argv)
    sys.exit(app.run())


if __name__ == "__main__":
    main()
