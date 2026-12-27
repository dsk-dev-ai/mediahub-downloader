from __future__ import annotations

from typing import Any, Protocol

from PyQt6.QtCore import (
    Qt,
    pyqtSignal,
)
from PyQt6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class Format(Protocol):
    format_id: str
    resolution: str
    codec: str
    fps: float
    filesize: int
    format_note: str
    bitrate: int
    ext: str
    is_audio: bool
    is_video: bool


class FormatItem(QFrame):
    selected = pyqtSignal(object)

    def __init__(self, fmt: dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._format: dict[str, Any] = fmt
        self._is_selected: bool = False

        self.setObjectName("card")
        self.setFixedHeight(52)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            FormatItem#card {
                background-color: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 8px;
                margin: 2px 0px;
            }
            FormatItem#card:hover {
                background-color: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.1);
            }
            FormatItem#card:selected {
                background-color: rgba(108, 92, 231, 0.12);
                border: 1px solid #6C5CE7;
            }
        """)

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(12)

        self._radio = QRadioButton(self)
        self._radio.setStyleSheet("""
            QRadioButton::indicator {
                width: 16px;
                height: 16px;
                border: 2px solid rgba(255, 255, 255, 0.2);
                border-radius: 8px;
            }
            QRadioButton::indicator:checked {
                background-color: #6C5CE7;
                border: 2px solid #6C5CE7;
            }
        """)
        layout.addWidget(self._radio)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        info_layout.setContentsMargins(0, 0, 0, 0)

        primary_text = ""
        fmt = self._format
        if fmt.get("is_video"):
            res = fmt.get("resolution", "")
            codec = fmt.get("codec", "").upper() if fmt.get("codec") else ""
            fps = fmt.get("fps", 0)
            primary_text = f"{res}  \u00b7  {codec}"
            if fps:
                primary_text += f"  \u00b7  {int(fps)} fps"
        else:
            br = fmt.get("bitrate", 0)
            codec = fmt.get("codec", "").upper() if fmt.get("codec") else ""
            primary_text = f"{br // 1000}kbps  \u00b7  {codec}" if br else codec

        self._primary_label = QLabel(primary_text)
        self._primary_label.setStyleSheet(
            "color: #ffffff; font-size: 13px; font-weight: 600;"
        )
        info_layout.addWidget(self._primary_label)

        secondary_text = ""
        fmt_note = fmt.get("format_note", "")
        ext = fmt.get("ext", "").upper()
        filesize = fmt.get("filesize", 0)
        parts = []
        if fmt_note:
            parts.append(fmt_note)
        if ext:
            parts.append(ext)
        if filesize:
            parts.append(self._format_size(filesize))
        secondary_text = "  \u00b7  ".join(parts)

        self._secondary_label = QLabel(secondary_text)
        self._secondary_label.setStyleSheet(
            "color: rgba(255, 255, 255, 0.5); font-size: 11px;"
        )
        info_layout.addWidget(self._secondary_label)

        layout.addLayout(info_layout, 1)

        self._size_label = QLabel("")
        if filesize:
            self._size_label.setText(self._format_size(filesize))
        self._size_label.setStyleSheet(
            "color: rgba(255, 255, 255, 0.4); font-size: 11px;"
        )
        self._size_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        layout.addWidget(self._size_label)

    def _format_size(self, size: int) -> str:
        if size < 0:
            return "Unknown"
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        elif size < 1024 * 1024 * 1024:
            return f"{size / (1024 * 1024):.1f} MB"
        else:
            return f"{size / (1024 * 1024 * 1024):.2f} GB"

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.set_selected(True)
            self.selected.emit(self._format)
        super().mousePressEvent(event)

    def set_selected(self, selected: bool) -> None:
        self._is_selected = selected
        self._radio.setChecked(selected)
        if selected:
            self.setProperty("selected", True)
        else:
            self.setProperty("selected", False)
        self.style().unpolish(self)
        self.style().polish(self)

    @property
    def format_data(self) -> dict[str, Any]:
        return self._format


class FilterChip(QPushButton):
    clicked_filter = pyqtSignal(str)

    def __init__(
        self, label: str, filter_key: str, parent: QWidget | None = None
    ) -> None:
        super().__init__(label, parent)
        self._filter_key: str = filter_key
        self._is_active: bool = False

        self.setCheckable(True)
        self.setFixedHeight(28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.04);
                color: rgba(255, 255, 255, 0.6);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 14px;
                padding: 4px 14px;
                font-size: 11px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.08);
                color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }
            QPushButton:checked {
                background-color: rgba(108, 92, 231, 0.2);
                color: #a29bfe;
                border: 1px solid #6C5CE7;
            }
        """)

        self.toggled.connect(self._on_toggled)

    def _on_toggled(self, checked: bool) -> None:
        self._is_active = checked
        if checked:
            self.clicked_filter.emit(self._filter_key)

    @property
    def filter_key(self) -> str:
        return self._filter_key

    @property
    def is_active(self) -> bool:
        return self._is_active


class FormatSelector(QWidget):
    format_selected = pyqtSignal(object)

    FILTER_ALL = "all"
    FILTER_4K = "2160p"
    FILTER_1080P = "1080p"
    FILTER_720P = "720p"
    FILTER_480P = "480p"
    FILTER_AUDIO = "audio"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._formats: list[dict[str, Any]] = []
        self._filtered_formats: list[dict[str, Any]] = []
        self._format_items: list[FormatItem] = []
        self._current_filter: str = self.FILTER_ALL
        self._video_only: bool = False
        self._audio_only: bool = False
        self._best_quality: bool = True
        self._selected_format: dict[str, Any] | None = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Best quality toggle
        self._best_quality_check = QCheckBox("Auto-select best quality")
        self._best_quality_check.setChecked(True)
        self._best_quality_check.setStyleSheet("""
            QCheckBox {
                color: rgba(255, 255, 255, 0.8);
                font-size: 13px;
                font-weight: 600;
                spacing: 8px;
            }
            QCheckBox:hover { color: #ffffff; }
        """)
        self._best_quality_check.toggled.connect(self._on_best_quality_toggled)
        layout.addWidget(self._best_quality_check)

        # Media type toggles
        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(8)
        mode_layout.setContentsMargins(0, 0, 0, 0)

        self._mode_group = QButtonGroup(self)
        self._mode_group.setExclusive(True)

        self._video_radio = QRadioButton("Video Only")
        self._video_radio.setStyleSheet("""
            QRadioButton { color: rgba(255,255,255,0.7); font-size: 12px; font-weight: 600; spacing: 6px; }
            QRadioButton:hover { color: #ffffff; }
            QRadioButton::indicator { width: 14px; height: 14px; }
        """)
        self._mode_group.addButton(self._video_radio)
        mode_layout.addWidget(self._video_radio)

        self._audio_radio = QRadioButton("Audio Only")
        self._audio_radio.setStyleSheet("""
            QRadioButton { color: rgba(255,255,255,0.7); font-size: 12px; font-weight: 600; spacing: 6px; }
            QRadioButton:hover { color: #ffffff; }
            QRadioButton::indicator { width: 14px; height: 14px; }
        """)
        self._mode_group.addButton(self._audio_radio)
        mode_layout.addWidget(self._audio_radio)

        self._both_radio = QRadioButton("Video + Audio")
        self._both_radio.setChecked(True)
        self._both_radio.setStyleSheet("""
            QRadioButton { color: rgba(255,255,255,0.7); font-size: 12px; font-weight: 600; spacing: 6px; }
            QRadioButton:hover { color: #ffffff; }
            QRadioButton::indicator { width: 14px; height: 14px; }
        """)
        self._mode_group.addButton(self._both_radio)
        mode_layout.addWidget(self._both_radio)

        mode_layout.addStretch()
        layout.addLayout(mode_layout)

        self._mode_group.buttonToggled.connect(self._on_mode_changed)

        # Filter chips
        chip_layout = QHBoxLayout()
        chip_layout.setSpacing(6)
        chip_layout.setContentsMargins(0, 0, 0, 0)

        self._chips: list[FilterChip] = []
        chip_labels = [
            (self.FILTER_ALL, "All"),
            (self.FILTER_4K, "4K"),
            (self.FILTER_1080P, "1080p"),
            (self.FILTER_720P, "720p"),
            (self.FILTER_480P, "480p"),
            (self.FILTER_AUDIO, "Audio only"),
        ]
        for key, label in chip_labels:
            chip = FilterChip(label, key, self)
            chip.clicked_filter.connect(self._on_filter_changed)
            self._chips.append(chip)
            chip_layout.addWidget(chip)

        chip_layout.addStretch()
        layout.addLayout(chip_layout)

        # Formats list in a scroll area
        self._scroll_area = QScrollArea(self)
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
        """)

        self._formats_container = QWidget()
        self._formats_container.setStyleSheet("background-color: transparent;")
        self._formats_layout = QVBoxLayout(self._formats_container)
        self._formats_layout.setContentsMargins(0, 0, 0, 0)
        self._formats_layout.setSpacing(2)
        self._formats_layout.addStretch()

        self._scroll_area.setWidget(self._formats_container)
        layout.addWidget(self._scroll_area, 1)

        # Tab-like toggle for Video/Audio
        tab_layout = QHBoxLayout()
        tab_layout.setSpacing(0)
        tab_layout.setContentsMargins(0, 0, 0, 0)

        self._video_tab_btn = QPushButton("Video")
        self._audio_tab_btn = QPushButton("Audio")

        for btn in (self._video_tab_btn, self._audio_tab_btn):
            btn.setCheckable(True)
            btn.setFixedHeight(32)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.03);
                    color: rgba(255, 255, 255, 0.5);
                    border: 1px solid rgba(255, 255, 255, 0.06);
                    border-radius: 0;
                    padding: 6px 20px;
                    font-size: 12px;
                    font-weight: 700;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.06);
                    color: rgba(255, 255, 255, 0.8);
                }
                QPushButton:checked {
                    background-color: rgba(108, 92, 231, 0.15);
                    color: #a29bfe;
                    border: 1px solid rgba(108, 92, 231, 0.3);
                }
            """)
            tab_layout.addWidget(btn)

        self._video_tab_btn.setChecked(True)
        self._video_tab_btn.toggled.connect(self._on_tab_changed)
        self._audio_tab_btn.toggled.connect(self._on_tab_changed)

        layout.addLayout(tab_layout)

        self._no_formats_label = QLabel("No formats available")
        self._no_formats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._no_formats_label.setStyleSheet(
            "color: rgba(255, 255, 255, 0.3); font-size: 13px; padding: 20px;"
        )
        self._no_formats_label.hide()
        layout.addWidget(self._no_formats_label)

    def _on_best_quality_toggled(self, checked: bool) -> None:
        self._best_quality = checked
        self._update_format_display()

    def _on_mode_changed(self, button: QRadioButton, checked: bool) -> None:
        if not checked:
            return
        if button == self._video_radio:
            self._video_only = True
            self._audio_only = False
        elif button == self._audio_radio:
            self._video_only = False
            self._audio_only = True
        else:
            self._video_only = False
            self._audio_only = False
        self._update_format_display()

    def _on_tab_changed(self, checked: bool) -> None:
        if not checked:
            return
        self._update_format_display()

    def _on_filter_changed(self, filter_key: str) -> None:
        for chip in self._chips:
            if chip.filter_key != filter_key and chip.is_active:
                chip.setChecked(False)
        self._current_filter = filter_key
        self._chips[0].setChecked(filter_key == self.FILTER_ALL)
        self._update_format_display()

    def set_formats(self, formats: list[dict[str, Any]]) -> None:
        self._formats = formats
        self._update_format_display()

        if self._best_quality and formats:
            best = self._select_best_format()
            if best:
                self._select_format(best)

    def _update_format_display(self) -> None:
        for item in self._format_items:
            self._formats_layout.removeWidget(item)
            item.deleteLater()
        self._format_items.clear()

        show_video = self._video_tab_btn.isChecked() or self._both_radio.isChecked()
        show_audio = self._audio_tab_btn.isChecked() or self._both_radio.isChecked()

        filtered = []
        for fmt in self._formats:
            is_vid = fmt.get("is_video", True)
            is_aud = fmt.get("is_audio", False)

            if self._video_only and not is_vid:
                continue
            if self._audio_only and not is_aud:
                continue

            if show_video and is_vid or show_audio and is_aud:
                pass
            elif not self._video_only and not self._audio_only:
                if not is_vid and not is_aud:
                    continue
            else:
                continue

            if self._current_filter != self.FILTER_ALL:
                if self._current_filter == self.FILTER_AUDIO:
                    if not is_aud:
                        continue
                else:
                    res = fmt.get("resolution", "")
                    if self._current_filter not in res:
                        continue

            filtered.append(fmt)

        self._filtered_formats = filtered

        if not filtered:
            self._no_formats_label.show()
            self._scroll_area.hide()
        else:
            self._no_formats_label.hide()
            self._scroll_area.show()
            for fmt in filtered:
                item = FormatItem(fmt, self._formats_container)
                item.selected.connect(self._on_format_item_selected)
                self._format_items.append(item)
                self._formats_layout.insertWidget(
                    self._formats_layout.count() - 1, item
                )

        if self._best_quality and filtered:
            best = self._select_best_format(filtered)
            if best:
                self._select_format(best)

    def _on_format_item_selected(self, fmt: dict[str, Any]) -> None:
        self._select_format(fmt)
        self.format_selected.emit(fmt)

    def _select_format(self, fmt: dict[str, Any]) -> None:
        self._selected_format = fmt
        for item in self._format_items:
            item.set_selected(item.format_data.get("format_id") == fmt.get("format_id"))

    def _select_best_format(
        self, formats: list[dict[str, Any]] | None = None
    ) -> dict[str, Any] | None:
        targets = formats or self._filtered_formats
        if not targets:
            return None

        def sort_key(fmt: dict[str, Any]) -> tuple:
            res_str = fmt.get("resolution", "0x0")
            if "x" in res_str:
                parts = res_str.split("x")
                height = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
            else:
                height = 0
            return (-height, -(fmt.get("fps", 0) or 0), -(fmt.get("bitrate", 0) or 0))

        targets.sort(key=sort_key)
        return targets[0]

    def get_selected_format(self) -> dict[str, Any] | None:
        return self._selected_format

    def is_best_quality(self) -> bool:
        return self._best_quality
