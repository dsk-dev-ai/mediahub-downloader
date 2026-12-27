from __future__ import annotations

from PyQt6.QtCore import (
    QPoint,
    Qt,
    QTimer,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QAction,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QProgressBar,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class AnimatedProgressBar(QProgressBar):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._target_value: int = 0
        self._current_value: int = 0
        self._animation_timer: QTimer = QTimer(self)
        self._animation_timer.timeout.connect(self._animate_step)
        self._animation_speed: int = 16
        self._step: float = 0.0

        self.setTextVisible(False)
        self.setRange(0, 100)
        self.setFixedHeight(6)
        self.setObjectName("tall")

    def set_value_animated(self, value: int) -> None:
        self._target_value = max(0, min(100, value))
        if not self._animation_timer.isActive():
            self._current_value = self.value()
            self._step = (self._target_value - self._current_value) / 20.0
            if abs(self._step) < 0.1:
                self._step = (
                    (self._target_value - self._current_value) / 5.0
                    if abs(self._target_value - self._current_value) > 0
                    else 0
                )
            if self._step != 0:
                self._animation_timer.start(self._animation_speed)
            else:
                self.setValue(self._target_value)

    def _animate_step(self) -> None:
        if abs(self._target_value - self._current_value) < 0.5:
            self._current_value = float(self._target_value)
            self.setValue(self._target_value)
            self._animation_timer.stop()
            return
        self._current_value += self._step
        self.setValue(int(round(self._current_value)))


class DownloadCard(QFrame):
    selected = pyqtSignal(object)
    paused = pyqtSignal(object)
    resumed = pyqtSignal(object)
    cancelled = pyqtSignal(object)
    retried = pyqtSignal(object)

    STATUS_DOWNLOADING = "downloading"
    STATUS_PAUSED = "paused"
    STATUS_COMPLETED = "completed"
    STATUS_ERROR = "error"
    STATUS_QUEUED = "queued"

    STATUS_COLORS = {
        STATUS_DOWNLOADING: "#6C5CE7",
        STATUS_PAUSED: "#FDCB6E",
        STATUS_COMPLETED: "#00B894",
        STATUS_ERROR: "#FF7675",
        STATUS_QUEUED: "rgba(255,255,255,0.5)",
    }

    STATUS_ICONS = {
        STATUS_DOWNLOADING: "\u25bc",
        STATUS_PAUSED: "\u23f8",
        STATUS_COMPLETED: "\u2713",
        STATUS_ERROR: "\u26a0",
        STATUS_QUEUED: "\u23f3",
    }

    def __init__(self, download_data: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._download_data: dict = download_data
        self._status: str = self.STATUS_QUEUED
        self._is_selected: bool = False

        self.setObjectName("card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(80)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self.setStyleSheet("""
            DownloadCard#card {
                background-color: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
                margin: 4px 0px;
            }
            DownloadCard#card:hover {
                background-color: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.12);
            }
            DownloadCard#card:selected {
                background-color: rgba(108, 92, 231, 0.12);
                border: 1px solid #6C5CE7;
            }
        """)

        self._setup_ui()
        self._populate_from_data()
        self._setup_context_menu()

    def _setup_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(12)

        self._thumbnail_label = QLabel(self)
        self._thumbnail_label.setFixedSize(80, 56)
        self._thumbnail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._thumbnail_label.setStyleSheet("""
            QLabel {
                background-color: rgba(255, 255, 255, 0.04);
                border-radius: 8px;
                border: 1px solid rgba(255, 255, 255, 0.06);
            }
        """)
        self._thumbnail_label.setText("\ud83c\udfac")
        layout.addWidget(self._thumbnail_label)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        info_layout.setContentsMargins(0, 0, 0, 0)

        title_row = QHBoxLayout()
        title_row.setSpacing(8)
        title_row.setContentsMargins(0, 0, 0, 0)

        self._title_label = QLabel(self)
        self._title_label.setObjectName("subheading")
        self._title_label.setStyleSheet(
            "font-size: 14px; font-weight: 600; color: #ffffff;"
        )
        title_row.addWidget(self._title_label, 1)

        self._format_badge = QLabel(self)
        self._format_badge.setFixedHeight(20)
        self._format_badge.setStyleSheet("""
            QLabel {
                background-color: rgba(108, 92, 231, 0.2);
                color: #a29bfe;
                border: 1px solid rgba(108, 92, 231, 0.3);
                border-radius: 4px;
                padding: 1px 8px;
                font-size: 10px;
                font-weight: 700;
            }
        """)
        self._format_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_row.addWidget(self._format_badge)

        self._file_size_label = QLabel(self)
        self._file_size_label.setStyleSheet(
            "color: rgba(255, 255, 255, 0.5); font-size: 11px; font-weight: 500;"
        )
        self._file_size_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        title_row.addWidget(self._file_size_label)

        info_layout.addLayout(title_row)

        progress_row = QHBoxLayout()
        progress_row.setSpacing(8)
        progress_row.setContentsMargins(0, 0, 0, 0)

        self._progress_bar = AnimatedProgressBar(self)
        progress_row.addWidget(self._progress_bar, 1)

        self._speed_label = QLabel(self)
        self._speed_label.setStyleSheet(
            "color: rgba(255, 255, 255, 0.6); font-size: 11px;"
        )
        self._speed_label.setFixedWidth(90)
        self._speed_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        progress_row.addWidget(self._speed_label)

        self._eta_label = QLabel(self)
        self._eta_label.setStyleSheet(
            "color: rgba(255, 255, 255, 0.4); font-size: 11px;"
        )
        self._eta_label.setFixedWidth(80)
        self._eta_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        progress_row.addWidget(self._eta_label)

        info_layout.addLayout(progress_row)

        status_row = QHBoxLayout()
        status_row.setSpacing(6)
        status_row.setContentsMargins(0, 0, 0, 0)

        self._status_icon = QLabel(self)
        self._status_icon.setFixedSize(16, 16)
        self._status_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_row.addWidget(self._status_icon)

        self._status_label = QLabel(self)
        self._status_label.setStyleSheet("font-size: 11px; font-weight: 600;")
        status_row.addWidget(self._status_label)

        self._progress_label = QLabel(self)
        self._progress_label.setStyleSheet(
            "color: rgba(255, 255, 255, 0.4); font-size: 11px;"
        )
        self._progress_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        status_row.addWidget(self._progress_label, 1)

        info_layout.addLayout(status_row)

        layout.addLayout(info_layout, 1)

    def _populate_from_data(self) -> None:
        title = self._download_data.get("title", "Unknown Video")
        self._title_label.setText(self._truncate_text(title, 55))

        fmt = self._download_data.get("format", "")
        self._format_badge.setText(fmt.upper() if fmt else "MP4")

        filesize = self._download_data.get("filesize", "")
        self._file_size_label.setText(filesize)

        thumbnail_path = self._download_data.get("thumbnail", "")
        if thumbnail_path:
            pixmap = QPixmap(thumbnail_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(
                    80,
                    56,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self._thumbnail_label.setPixmap(scaled)

    def _setup_context_menu(self) -> None:
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

    def _show_context_menu(self, pos: QPoint) -> None:
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1a1a24;
                color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 6px;
            }
            QMenu::item {
                padding: 8px 24px;
                border-radius: 4px;
                font-size: 13px;
            }
            QMenu::item:hover {
                background-color: rgba(108, 92, 231, 0.2);
            }
            QMenu::separator {
                height: 1px;
                background-color: rgba(255, 255, 255, 0.06);
                margin: 4px 8px;
            }
        """)

        if self._status in (self.STATUS_DOWNLOADING, self.STATUS_QUEUED):
            pause_action = QAction("\u23f8  Pause", self)
            pause_action.triggered.connect(self._on_pause)
            menu.addAction(pause_action)
        elif self._status == self.STATUS_PAUSED:
            resume_action = QAction("\u25b6  Resume", self)
            resume_action.triggered.connect(self._on_resume)
            menu.addAction(resume_action)

        cancel_action = QAction("\u2716  Cancel", self)
        cancel_action.triggered.connect(self._on_cancel)
        menu.addAction(cancel_action)

        if self._status == self.STATUS_ERROR:
            retry_action = QAction("\u21bb  Retry", self)
            retry_action.triggered.connect(self._on_retry)
            menu.addAction(retry_action)

        menu.addSeparator()

        open_folder_action = QAction("\ud83d\udcc2  Open Folder", self)
        open_folder_action.triggered.connect(self._on_open_folder)
        menu.addAction(open_folder_action)

        copy_url_action = QAction("\ud83d\udccb  Copy URL", self)
        copy_url_action.triggered.connect(self._on_copy_url)
        menu.addAction(copy_url_action)

        menu.exec(self.mapToGlobal(pos))

    def _on_pause(self) -> None:
        self.paused.emit(self._download_data)

    def _on_resume(self) -> None:
        self.resumed.emit(self._download_data)

    def _on_cancel(self) -> None:
        self.cancelled.emit(self._download_data)

    def _on_retry(self) -> None:
        self.retried.emit(self._download_data)

    def _on_open_folder(self) -> None:
        import os
        import subprocess

        path = self._download_data.get("output_path", "")
        if path and os.path.exists(path):
            subprocess.Popen(["xdg-open", os.path.dirname(path)])

    def _on_copy_url(self) -> None:
        url = self._download_data.get("url", "")
        if url:
            clipboard = QApplication.clipboard()
            if clipboard:
                clipboard.setText(url)

    def update_progress(
        self, percent: int, speed: str, eta: str, downloaded: str, total: str
    ) -> None:
        self._progress_bar.set_value_animated(percent)
        self._speed_label.setText(speed)
        self._eta_label.setText(eta)
        self._file_size_label.setText(f"{downloaded} / {total}")
        self._progress_label.setText(f"{percent}%")

    def update_status(self, status: str) -> None:
        self._status = status
        color = self.STATUS_COLORS.get(status, "rgba(255,255,255,0.5)")
        icon = self.STATUS_ICONS.get(status, "?")

        self._status_icon.setText(icon)
        self._status_icon.setStyleSheet(
            f"color: {color}; font-size: 13px; font-weight: 700;"
        )

        status_text = status.capitalize()
        self._status_label.setText(status_text)
        self._status_label.setStyleSheet(
            f"color: {color}; font-size: 11px; font-weight: 600;"
        )

        if status == self.STATUS_COMPLETED:
            self._progress_bar.set_value_animated(100)
            self._progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                        stop: 0 #00B894, stop: 0.5 #00cec9, stop: 1 #00B894);
                    border-radius: 3px;
                }
            """)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._is_selected = not self._is_selected
            if self._is_selected:
                self.setProperty("selected", True)
                self.style().unpolish(self)
                self.style().polish(self)
            else:
                self.setProperty("selected", False)
                self.style().unpolish(self)
                self.style().polish(self)
            self.selected.emit(self._download_data)
        super().mousePressEvent(event)

    def enterEvent(self, event) -> None:
        self.setStyleSheet("""
            DownloadCard#card {
                background-color: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 12px;
                margin: 4px 0px;
            }
        """)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        if not self._is_selected:
            self.setStyleSheet("""
                DownloadCard#card {
                    background-color: rgba(255, 255, 255, 0.04);
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    border-radius: 12px;
                    margin: 4px 0px;
                }
            """)
        super().leaveEvent(event)

    def _truncate_text(self, text: str, max_length: int) -> str:
        if len(text) <= max_length:
            return text
        return text[: max_length - 3] + "..."

    @property
    def download_data(self) -> dict:
        return self._download_data

    @property
    def status(self) -> str:
        return self._status
