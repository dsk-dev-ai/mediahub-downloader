from __future__ import annotations

from typing import Any

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QTabBar,
    QVBoxLayout,
    QWidget,
)

from mediahub.core.models import DownloadItem, DownloadStatus


class DownloadCard(QFrame):
    pause_clicked = pyqtSignal(str)
    resume_clicked = pyqtSignal(str)
    cancel_clicked = pyqtSignal(str)
    retry_clicked = pyqtSignal(str)
    open_folder_clicked = pyqtSignal(str)

    def __init__(self, item: DownloadItem, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._item = item
        self.setObjectName("downloadCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            """
            #downloadCard {
                background: rgba(255,255,255,0.04);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 14px;
                padding: 14px;
            }
            #downloadCard:hover {
                background: rgba(255,255,255,0.07);
                border: 1px solid rgba(255,255,255,0.14);
            }
        """
        )
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setSpacing(14)

        # Thumbnail
        self._thumb_label = QLabel("🎬", self)
        self._thumb_label.setFixedSize(64, 64)
        self._thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._thumb_label.setStyleSheet(
            "background: rgba(255,255,255,0.06); border-radius: 8px; font-size: 24px;"
        )
        layout.addWidget(self._thumb_label)

        # Info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)

        title_row = QHBoxLayout()
        self._title_label = QLabel(self._item.title, self)
        tf = self._title_label.font()
        tf.setPointSize(12)
        tf.setBold(True)
        self._title_label.setFont(tf)
        self._title_label.setStyleSheet("color: white;")
        self._title_label.setWordWrap(True)
        title_row.addWidget(self._title_label, 1)

        self._format_badge = QLabel(self._item.format_id, self)
        self._format_badge.setStyleSheet(
            "background: rgba(99,102,241,0.2); color: #818cf8; "
            "padding: 2px 8px; border-radius: 6px; font-size: 9px; font-weight: bold;"
        )
        self._format_badge.setFixedHeight(20)
        title_row.addWidget(self._format_badge)
        info_layout.addLayout(title_row)

        # Progress bar
        self._progress_bar = QProgressBar(self)
        self._progress_bar.setMinimum(0)
        self._progress_bar.setMaximum(100)
        self._progress_bar.setValue(int(self._item.progress))
        self._progress_bar.setFixedHeight(6)
        self._progress_bar.setTextVisible(False)
        self._progress_bar.setStyleSheet(
            """
            QProgressBar {
                background: rgba(255,255,255,0.08);
                border: none;
                border-radius: 3px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #8b5cf6);
                border-radius: 3px;
            }
        """
        )
        info_layout.addWidget(self._progress_bar)

        # Meta row
        meta_layout = QHBoxLayout()
        meta_layout.setSpacing(12)

        self._status_label = QLabel(self._status_text(), self)
        self._status_label.setStyleSheet(
            f"color: {self._status_color()}; font-size: 10px;"
        )
        meta_layout.addWidget(self._status_label)

        self._speed_label = QLabel(self._item.speed or "", self)
        self._speed_label.setStyleSheet(
            "color: rgba(255,255,255,0.4); font-size: 10px;"
        )
        meta_layout.addWidget(self._speed_label)

        self._eta_label = QLabel(self._item.eta or "", self)
        self._eta_label.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 10px;")
        meta_layout.addWidget(self._eta_label)

        self._size_label = QLabel(
            self._format_size(self._item.downloaded_bytes, self._item.total_bytes), self
        )
        self._size_label.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 10px;")
        meta_layout.addWidget(self._size_label)

        meta_layout.addStretch()
        info_layout.addLayout(meta_layout)

        layout.addLayout(info_layout, 1)

        # Controls
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(6)

        self._pause_resume_btn = QPushButton("⏸", self)
        self._pause_resume_btn.setFixedSize(34, 34)
        self._pause_resume_btn.setToolTip("Pause/Resume")
        self._pause_resume_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """
        )
        self._pause_resume_btn.clicked.connect(self._on_pause_resume)
        controls_layout.addWidget(self._pause_resume_btn)

        self._cancel_btn = QPushButton("✕", self)
        self._cancel_btn.setFixedSize(34, 34)
        self._cancel_btn.setToolTip("Cancel")
        self._cancel_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(239,68,68,0.15);
                border: 1px solid rgba(239,68,68,0.25);
                border-radius: 8px;
                font-size: 14px;
                color: #fca5a5;
            }
            QPushButton:hover { background: rgba(239,68,68,0.25); }
        """
        )
        self._cancel_btn.clicked.connect(
            lambda: self.cancel_clicked.emit(self._item.id)
        )
        controls_layout.addWidget(self._cancel_btn)

        self._retry_btn = QPushButton("↻", self)
        self._retry_btn.setFixedSize(34, 34)
        self._retry_btn.setToolTip("Retry")
        self._retry_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(251,146,60,0.15);
                border: 1px solid rgba(251,146,60,0.25);
                border-radius: 8px;
                font-size: 14px;
                color: #fdba74;
            }
            QPushButton:hover { background: rgba(251,146,60,0.25); }
        """
        )
        self._retry_btn.clicked.connect(lambda: self.retry_clicked.emit(self._item.id))
        controls_layout.addWidget(self._retry_btn)

        self._folder_btn = QPushButton("📂", self)
        self._folder_btn.setFixedSize(34, 34)
        self._folder_btn.setToolTip("Open Folder")
        self._folder_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """
        )
        self._folder_btn.clicked.connect(
            lambda: self.open_folder_clicked.emit(self._item.id)
        )
        controls_layout.addWidget(self._folder_btn)

        layout.addLayout(controls_layout)

        self._update_button_visibility()

    def _status_text(self) -> str:
        mapping = {
            DownloadStatus.QUEUED: "Queued",
            DownloadStatus.DOWNLOADING: "Downloading",
            DownloadStatus.COMPLETED: "Completed",
            DownloadStatus.FAILED: "Failed",
            DownloadStatus.PAUSED: "Paused",
            DownloadStatus.CANCELLED: "Cancelled",
        }
        return mapping.get(self._item.status, "Unknown")

    def _status_color(self) -> str:
        mapping = {
            DownloadStatus.QUEUED: "rgba(255,255,255,0.5)",
            DownloadStatus.DOWNLOADING: "#818cf8",
            DownloadStatus.COMPLETED: "#34d399",
            DownloadStatus.FAILED: "#fca5a5",
            DownloadStatus.PAUSED: "#fbbf24",
            DownloadStatus.CANCELLED: "rgba(255,255,255,0.4)",
        }
        return mapping.get(self._item.status, "rgba(255,255,255,0.5)")

    @staticmethod
    def _format_size(downloaded_bytes: int, total_bytes: int | None) -> str:
        def fmt(b: int) -> str:
            for unit in ("B", "KB", "MB", "GB"):
                if b < 1024:
                    return f"{b:.1f}{unit}"
                b //= 1024
            return f"{b:.1f}TB"

        if total_bytes is not None:
            return f"{fmt(downloaded_bytes)} / {fmt(total_bytes)}"
        return fmt(downloaded_bytes) if downloaded_bytes else ""

    def update_item(self, data: dict[str, Any]) -> None:
        if "title" in data:
            self._item.title = data["title"]
            self._title_label.setText(self._item.title)
        if "status" in data:
            self._item.status = data["status"]
            self._status_label.setText(self._status_text())
            self._status_label.setStyleSheet(
                f"color: {self._status_color()}; font-size: 10px;"
            )
            self._update_button_visibility()
        if "progress" in data:
            self._item.progress = data["progress"]
            self._progress_bar.setValue(int(self._item.progress))
        if "speed" in data:
            self._item.speed = data["speed"]
            self._speed_label.setText(self._item.speed or "")
        if "eta" in data:
            self._item.eta = data["eta"]
            self._eta_label.setText(self._item.eta or "")
        if "downloaded_bytes" in data:
            self._item.downloaded_bytes = data["downloaded_bytes"]
            self._size_label.setText(
                self._format_size(self._item.downloaded_bytes, self._item.total_bytes)
            )
        if "total_bytes" in data:
            self._item.total_bytes = data["total_bytes"]
            self._size_label.setText(
                self._format_size(self._item.downloaded_bytes, self._item.total_bytes)
            )
        if "format_id" in data:
            self._item.format_id = data["format_id"]
            self._format_badge.setText(self._item.format_id)

    def _update_button_visibility(self) -> None:
        status = self._item.status
        self._pause_resume_btn.setVisible(
            status
            in (
                DownloadStatus.DOWNLOADING,
                DownloadStatus.PAUSED,
                DownloadStatus.QUEUED,
            )
        )
        self._cancel_btn.setVisible(
            status
            in (
                DownloadStatus.QUEUED,
                DownloadStatus.DOWNLOADING,
                DownloadStatus.PAUSED,
            )
        )
        self._retry_btn.setVisible(status in (DownloadStatus.FAILED,))
        self._folder_btn.setVisible(status in (DownloadStatus.COMPLETED,))

        if status == DownloadStatus.PAUSED:
            self._pause_resume_btn.setText("▶")
            self._pause_resume_btn.setToolTip("Resume")
        else:
            self._pause_resume_btn.setText("⏸")
            self._pause_resume_btn.setToolTip("Pause")

    def _on_pause_resume(self) -> None:
        if self._item.status == DownloadStatus.PAUSED:
            self.resume_clicked.emit(self._item.id)
        else:
            self.pause_clicked.emit(self._item.id)

    def contextMenuEvent(self, event) -> None:  # type: ignore[override]
        menu = QMenu(self)
        menu.setStyleSheet(
            """
            QMenu {
                background: rgba(20,20,35,0.98);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 4px;
                color: white;
            }
            QMenu::item {
                padding: 8px 16px;
                border-radius: 6px;
            }
            QMenu::item:selected {
                background: rgba(99,102,241,0.3);
            }
        """
        )

        status = self._item.status
        if status == DownloadStatus.PAUSED:
            resume_act = menu.addAction("▶ Resume")
            resume_act.triggered.connect(
                lambda: self.resume_clicked.emit(self._item.id)
            )
        elif status == DownloadStatus.DOWNLOADING:
            pause_act = menu.addAction("⏸ Pause")
            pause_act.triggered.connect(lambda: self.pause_clicked.emit(self._item.id))

        if status in (
            DownloadStatus.QUEUED,
            DownloadStatus.DOWNLOADING,
            DownloadStatus.PAUSED,
        ):
            cancel_act = menu.addAction("✕ Cancel")
            cancel_act.triggered.connect(
                lambda: self.cancel_clicked.emit(self._item.id)
            )

        if status == DownloadStatus.FAILED:
            retry_act = menu.addAction("↻ Retry")
            retry_act.triggered.connect(lambda: self.retry_clicked.emit(self._item.id))

        if status == DownloadStatus.COMPLETED:
            folder_act = menu.addAction("📂 Open Folder")
            folder_act.triggered.connect(
                lambda: self.open_folder_clicked.emit(self._item.id)
            )

        menu.exec(event.globalPosition().toPoint())


class EmptyStateWidget(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)

        icon = QLabel("📥", self)
        icf = icon.font()
        icf.setPointSize(64)
        icon.setFont(icf)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)

        title = QLabel("No downloads yet", self)
        tf = title.font()
        tf.setPointSize(16)
        tf.setBold(True)
        title.setFont(tf)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: rgba(255,255,255,0.5);")
        layout.addWidget(title)

        subtitle = QLabel("Start a download from the Home or Download page", self)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: rgba(255,255,255,0.3); font-size: 12px;")
        layout.addWidget(subtitle)


class ManagerPage(QWidget):
    pause_clicked = pyqtSignal(str)
    resume_clicked = pyqtSignal(str)
    cancel_clicked = pyqtSignal(str)
    retry_clicked = pyqtSignal(str)
    open_folder_clicked = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._items: dict[str, tuple[DownloadItem, DownloadCard]] = {}
        self._active_filter: str = "all"
        self._search_text: str = ""
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setObjectName("managerPage")
        self.setStyleSheet(
            """
            #managerPage {
                background: rgba(10, 10, 20, 0.95);
            }
        """
        )

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(12)

        # Top toolbar
        toolbar = QFrame(self)
        toolbar.setStyleSheet(
            """
            QFrame {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 12px;
                padding: 8px;
            }
        """
        )
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setSpacing(8)
        toolbar_layout.setContentsMargins(12, 6, 12, 6)

        # Search bar
        self._search_input = QLineEdit(toolbar)
        self._search_input.setPlaceholderText("🔍 Search downloads...")
        self._search_input.setStyleSheet(
            """
            QLineEdit {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 8px 12px;
                color: white;
                font-size: 12px;
                min-width: 200px;
            }
            QLineEdit:focus {
                border: 1px solid rgba(99,102,241,0.4);
            }
        """
        )
        self._search_input.textChanged.connect(self._on_search)
        toolbar_layout.addWidget(self._search_input)

        # Action buttons
        toolbar_layout.addStretch()

        self._clear_completed_btn = self._make_tool_button(
            "Clear Completed", "rgba(239,68,68,0.15)", "#fca5a5"
        )
        self._clear_completed_btn.clicked.connect(self._on_clear_completed)
        toolbar_layout.addWidget(self._clear_completed_btn)

        self._retry_failed_btn = self._make_tool_button(
            "Retry All Failed", "rgba(251,146,60,0.15)", "#fdba74"
        )
        self._retry_failed_btn.clicked.connect(self._on_retry_failed)
        toolbar_layout.addWidget(self._retry_failed_btn)

        self._pause_all_btn = self._make_tool_button(
            "Pause All", "rgba(255,255,255,0.06)", "rgba(255,255,255,0.7)"
        )
        self._pause_all_btn.clicked.connect(self._on_pause_all)
        toolbar_layout.addWidget(self._pause_all_btn)

        self._resume_all_btn = self._make_tool_button(
            "Resume All", "rgba(255,255,255,0.06)", "rgba(255,255,255,0.7)"
        )
        self._resume_all_btn.clicked.connect(self._on_resume_all)
        toolbar_layout.addWidget(self._resume_all_btn)

        main_layout.addWidget(toolbar)

        # Tab bar
        self._tab_bar = QTabBar(self)
        self._tab_bar.setExpanding(False)
        self._tab_bar.setStyleSheet(
            """
            QTabBar {
                background: transparent;
                border: none;
            }
            QTabBar::tab {
                background: rgba(255,255,255,0.04);
                color: rgba(255,255,255,0.5);
                border: 1px solid transparent;
                border-radius: 8px;
                padding: 8px 18px;
                margin-right: 6px;
                font-size: 12px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background: rgba(99,102,241,0.2);
                color: #818cf8;
                border: 1px solid rgba(99,102,241,0.3);
            }
            QTabBar::tab:hover:!selected {
                background: rgba(255,255,255,0.08);
                color: rgba(255,255,255,0.7);
            }
        """
        )
        for tab_name in ["All", "Downloading", "Queued", "Completed", "Failed"]:
            self._tab_bar.addTab(tab_name)
        self._tab_bar.currentChanged.connect(self._on_tab_changed)
        main_layout.addWidget(self._tab_bar)

        # Content area
        self._scroll = QScrollArea(self)
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet(
            """
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical {
                background: rgba(255,255,255,0.05);
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255,255,255,0.15);
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """
        )

        self._scroll_content = QWidget()
        self._scroll_content.setStyleSheet("background: transparent;")
        self._card_layout = QVBoxLayout(self._scroll_content)
        self._card_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._card_layout.setSpacing(8)
        self._card_layout.setContentsMargins(0, 0, 0, 0)

        self._empty_state = EmptyStateWidget(self._scroll_content)
        self._empty_state.setVisible(False)
        self._card_layout.addWidget(self._empty_state)

        self._scroll.setWidget(self._scroll_content)
        main_layout.addWidget(self._scroll, 1)

    def _make_tool_button(self, text: str, bg: str, color: str) -> QPushButton:
        btn = QPushButton(text, self)
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background: {bg};
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 8px;
                padding: 8px 14px;
                color: {color};
                font-size: 11px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: rgba(255,255,255,0.1);
            }}
        """
        )
        return btn

    def add_item(self, item: DownloadItem) -> None:
        card = DownloadCard(item, self._scroll_content)
        card.pause_clicked.connect(self.pause_clicked.emit)
        card.resume_clicked.connect(self.resume_clicked.emit)
        card.cancel_clicked.connect(self.cancel_clicked.emit)
        card.retry_clicked.connect(self.retry_clicked.emit)
        card.open_folder_clicked.connect(self.open_folder_clicked.emit)

        self._items[item.id] = (item, card)
        self._rebuild_visible()

    def update_item(self, item_id: str, data: dict[str, Any]) -> None:
        if item_id in self._items:
            item, card = self._items[item_id]
            for key, value in data.items():
                setattr(item, key, value)
            card.update_item(data)
            self._rebuild_visible()

    def remove_item(self, item_id: str) -> None:
        if item_id in self._items:
            _, card = self._items.pop(item_id)
            self._card_layout.removeWidget(card)
            card.deleteLater()
            self._rebuild_visible()

    def _on_search(self, text: str) -> None:
        self._search_text = text.lower().strip()
        self._rebuild_visible()

    def _on_tab_changed(self, index: int) -> None:
        tab_map = {0: "all", 1: "downloading", 2: "queued", 3: "completed", 4: "failed"}
        self._active_filter = tab_map.get(index, "all")
        self._rebuild_visible()

    def _rebuild_visible(self) -> None:
        for _, card in self._items.values():
            self._card_layout.removeWidget(card)
            card.setParent(self._scroll_content)
            card.setVisible(False)

        visible_items: list[tuple[DownloadItem, DownloadCard]] = []
        for item_id, (item, card) in self._items.items():
            if self._search_text and self._search_text not in item.title.lower():
                continue

            if (
                self._active_filter == "downloading"
                and item.status != DownloadStatus.DOWNLOADING
                or self._active_filter == "queued"
                and item.status != DownloadStatus.QUEUED
                or self._active_filter == "completed"
                and item.status != DownloadStatus.COMPLETED
                or self._active_filter == "failed"
                and item.status != DownloadStatus.FAILED
            ):
                continue

            visible_items.append((item, card))

        for item, card in visible_items:
            self._card_layout.addWidget(card)
            card.setVisible(True)

        # Sort: downloading first, then queued, then rest
        status_order = {
            DownloadStatus.DOWNLOADING: 0,
            DownloadStatus.QUEUED: 1,
            DownloadStatus.PAUSED: 2,
            DownloadStatus.COMPLETED: 3,
            DownloadStatus.FAILED: 4,
        }
        visible_items.sort(key=lambda t: status_order.get(t[0].status, 99))

        for i, (item, card) in enumerate(visible_items):
            self._card_layout.insertWidget(i, card)
            card.setVisible(True)

        has_visible = len(visible_items) > 0
        self._empty_state.setVisible(not has_visible)

    def _on_clear_completed(self) -> None:
        to_remove = [
            item_id
            for item_id, (item, card) in self._items.items()
            if item.status == DownloadStatus.COMPLETED
        ]
        for item_id in to_remove:
            self.remove_item(item_id)

    def _on_retry_failed(self) -> None:
        for item_id, (item, card) in self._items.items():
            if item.status == DownloadStatus.FAILED:
                self.retry_clicked.emit(item_id)

    def _on_pause_all(self) -> None:
        for item_id, (item, card) in self._items.items():
            if item.status == DownloadStatus.DOWNLOADING:
                self.pause_clicked.emit(item_id)

    def _on_resume_all(self) -> None:
        for item_id, (item, card) in self._items.items():
            if item.status == DownloadStatus.PAUSED:
                self.resume_clicked.emit(item_id)
