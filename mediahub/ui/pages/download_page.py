from __future__ import annotations

from typing import Any

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from mediahub.core.models import Format, MediaInfo


def _format_to_dict(f: Format) -> dict:
    return {
        "format_id": f.format_id,
        "ext": f.ext,
        "resolution": f.resolution or "audio only",
        "filesize": f.filesize,
        "fps": f.fps,
        "codec": f.vcodec or f.acodec or "unknown",
        "format_note": f.note,
        "bitrate": f.audio_bitrate,
        "is_video": bool(f.vcodec and f.vcodec != "none"),
        "is_audio": bool(f.acodec and f.acodec != "none"),
        "format": f"{f.format_id} - {f.resolution or 'audio'}",
    }


def _format_duration(seconds: int) -> str:
    h, r = divmod(seconds, 3600)
    m, s = divmod(r, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def _format_number(n: int) -> str:
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.1f}B"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def _format_filesize(size: int) -> str:
    if size >= 1_073_741_824:
        return f"{size / 1_073_741_824:.1f} GiB"
    if size >= 1_048_576:
        return f"{size / 1_048_576:.1f} MiB"
    if size >= 1_024:
        return f"{size / 1_024:.1f} KiB"
    return f"{size} B"


class TagLabel(QLabel):
    def __init__(
        self,
        text: str,
        color: str = "rgba(99,102,241,0.3)",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(text, parent)
        self.setStyleSheet(
            f"""
            background: {color};
            color: white;
            padding: 4px 12px;
            border-radius: 8px;
            font-size: 11px;
            font-weight: bold;
        """
        )
        self.setFixedHeight(26)


class ThumbnailWidget(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("thumbnailWidget")
        self.setStyleSheet(
            """
            #thumbnailWidget {
                background: rgba(255,255,255,0.05);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 16px;
            }
        """
        )
        self.setFixedSize(420, 240)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._placeholder = QLabel("🎬", self)
        pf = self._placeholder.font()
        pf.setPointSize(48)
        self._placeholder.setFont(pf)
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._placeholder.setStyleSheet("color: rgba(255,255,255,0.2);")
        layout.addWidget(self._placeholder)

        self._thumbnail_label = QLabel(self)
        self._thumbnail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._thumbnail_label.setScaledContents(True)
        self._thumbnail_label.setVisible(False)
        layout.addWidget(self._thumbnail_label)

    def set_thumbnail(self, pixmap: QPixmap) -> None:
        self._placeholder.setVisible(False)
        self._thumbnail_label.setVisible(True)
        scaled = pixmap.scaled(
            420,
            240,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._thumbnail_label.setPixmap(scaled)

    def clear_thumbnail(self) -> None:
        self._placeholder.setVisible(True)
        self._thumbnail_label.setVisible(False)


class LoadingOverlay(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("loadingOverlay")
        self.setStyleSheet(
            """
            #loadingOverlay {
                background: rgba(10, 10, 20, 0.85);
                border-radius: 16px;
            }
        """
        )
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)

        spinner = QLabel("⏳", self)
        sf = spinner.font()
        sf.setPointSize(36)
        spinner.setFont(sf)
        spinner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(spinner)

        self._loading_text = QLabel("Analyzing media...", self)
        lf = self._loading_text.font()
        lf.setPointSize(14)
        lf.setBold(True)
        self._loading_text.setFont(lf)
        self._loading_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._loading_text.setStyleSheet("color: white;")
        layout.addWidget(self._loading_text)

        progress = QProgressBar(self)
        progress.setMaximumWidth(200)
        progress.setMinimum(0)
        progress.setMaximum(0)
        progress.setFixedHeight(4)
        progress.setTextVisible(False)
        progress.setStyleSheet(
            """
            QProgressBar {
                background: rgba(255,255,255,0.1);
                border: none;
                border-radius: 2px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #8b5cf6);
                border-radius: 2px;
            }
        """
        )
        layout.addWidget(progress, 0, Qt.AlignmentFlag.AlignCenter)

    def set_text(self, text: str) -> None:
        self._loading_text.setText(text)


class FormatSelector(QWidget):
    format_changed = pyqtSignal(dict)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._formats: list[dict[str, Any]] = []
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        header = QLabel("Format Selection", self)
        hf = header.font()
        hf.setPointSize(14)
        hf.setBold(True)
        header.setFont(hf)
        header.setStyleSheet("color: white;")
        layout.addWidget(header)

        self._format_combo = QComboBox(self)
        self._format_combo.setStyleSheet(
            """
            QComboBox {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 10px;
                padding: 10px 14px;
                color: white;
                font-size: 12px;
                min-height: 20px;
            }
            QComboBox:hover { background: rgba(255,255,255,0.12); }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                image: none;
                width: 0;
            }
            QComboBox QAbstractItemView {
                background: rgba(20,20,35,0.98);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                selection-background-color: rgba(99,102,241,0.3);
                color: white;
                padding: 4px;
            }
        """
        )
        self._format_combo.currentIndexChanged.connect(self._on_format_changed)
        layout.addWidget(self._format_combo)

        self._info_label = QLabel("", self)
        self._info_label.setWordWrap(True)
        self._info_label.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 11px;")
        layout.addWidget(self._info_label)

    def set_formats(self, formats: list[dict[str, Any]]) -> None:
        self._formats = formats
        self._format_combo.clear()
        for fmt in formats:
            label = fmt.get("label", fmt.get("format_id", "Unknown"))
            filesize = fmt.get("filesize", 0)
            ext = fmt.get("ext", "")
            resolution = fmt.get("resolution", "")
            parts = [label]
            if resolution:
                parts.append(resolution)
            if ext:
                parts.append(f"[{ext}]")
            if filesize:
                parts.append(_format_filesize(filesize))
            display = " • ".join(parts)
            self._format_combo.addItem(display, fmt.get("format_id", ""))

        if self._format_combo.count() > 0:
            self._format_combo.setCurrentIndex(0)
            self._on_format_changed(0)

    def _on_format_changed(self, index: int) -> None:
        if 0 <= index < len(self._formats):
            fmt = self._formats[index]
            self._info_label.setText(
                f"{fmt.get('ext', 'N/A').upper()} • "
                f"{fmt.get('resolution', 'N/A')} • "
                f"{_format_filesize(fmt.get('filesize', 0)) if fmt.get('filesize') else 'N/A'}"
            )
            self.format_changed.emit(fmt)

    def selected_format(self) -> dict[str, Any] | None:
        idx = self._format_combo.currentIndex()
        if 0 <= idx < len(self._formats):
            return self._formats[idx]
        return None


class DownloadPage(QWidget):
    download_requested = pyqtSignal(str, str, dict)
    add_to_queue = pyqtSignal(str, str, dict)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._url: str = ""
        self._media_info: MediaInfo | None = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setObjectName("downloadPage")
        self.setStyleSheet(
            """
            #downloadPage {
                background: rgba(10, 10, 20, 0.95);
            }
        """
        )

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(32, 24, 32, 24)
        main_layout.setSpacing(16)

        # URL input area
        url_frame = QFrame(self)
        url_frame.setStyleSheet(
            """
            QFrame {
                background: rgba(255,255,255,0.04);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 14px;
                padding: 12px;
            }
        """
        )
        url_layout = QHBoxLayout(url_frame)
        url_layout.setSpacing(8)
        url_layout.setContentsMargins(12, 8, 12, 8)

        self.url_input = QLineEdit(url_frame)
        self.url_input.setPlaceholderText("Enter media URL...")
        self.url_input.setStyleSheet(
            """
            QLineEdit {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 10px;
                padding: 10px 16px;
                font-size: 13px;
                color: white;
            }
            QLineEdit:focus {
                border: 1px solid rgba(99,102,241,0.5);
                background: rgba(255,255,255,0.1);
            }
        """
        )
        self.url_input.returnPressed.connect(self._on_analyze)
        url_layout.addWidget(self.url_input, 1)

        paste_btn = QPushButton("📋 Paste", url_frame)
        paste_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 10px;
                padding: 10px 16px;
                color: white;
                font-size: 12px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.12); }
        """
        )
        paste_btn.clicked.connect(self._on_paste)
        url_layout.addWidget(paste_btn)

        self.analyze_btn = QPushButton("🔍 Analyze", url_frame)
        self.analyze_btn.setStyleSheet(
            """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #8b5cf6);
                border: none;
                border-radius: 10px;
                padding: 10px 20px;
                color: white;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4f46e5, stop:1 #7c3aed);
            }
            QPushButton:disabled {
                background: rgba(255,255,255,0.1);
                color: rgba(255,255,255,0.3);
            }
        """
        )
        self.analyze_btn.clicked.connect(self._on_analyze)
        url_layout.addWidget(self.analyze_btn)

        main_layout.addWidget(url_frame)

        # Content area (stacked: loading / results / error)
        self._stack = QStackedWidget(self)

        # Page 0: loading overlay
        self._loading_widget = LoadingOverlay(self)
        self._stack.addWidget(self._loading_widget)

        # Page 1: results
        self._results_widget = self._build_results_widget()
        self._stack.addWidget(self._results_widget)

        # Page 2: error
        self._error_widget = self._build_error_widget()
        self._stack.addWidget(self._error_widget)

        self._stack.setCurrentIndex(0)
        main_layout.addWidget(self._stack, 1)

    def _build_results_widget(self) -> QWidget:
        widget = QWidget(self)
        widget.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea(widget)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(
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

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QHBoxLayout(content)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(0, 8, 0, 8)

        # LEFT COLUMN
        left = QWidget(content)
        left.setStyleSheet("background: transparent;")
        left.setMaximumWidth(480)
        left_layout = QVBoxLayout(left)
        left_layout.setSpacing(16)
        left_layout.setContentsMargins(0, 0, 0, 0)

        # Thumbnail
        self._thumbnail = ThumbnailWidget(left)
        left_layout.addWidget(self._thumbnail)

        # Title
        self._title_label = QLabel("", left)
        tf = self._title_label.font()
        tf.setPointSize(18)
        tf.setBold(True)
        self._title_label.setFont(tf)
        self._title_label.setWordWrap(True)
        self._title_label.setStyleSheet("color: white;")
        left_layout.addWidget(self._title_label)

        # Metadata row
        meta_widget = QWidget(left)
        meta_widget.setStyleSheet("background: transparent;")
        meta_layout = QHBoxLayout(meta_widget)
        meta_layout.setContentsMargins(0, 0, 0, 0)
        meta_layout.setSpacing(16)

        self._uploader_label = QLabel("", meta_widget)
        self._uploader_label.setStyleSheet(
            "color: rgba(255,255,255,0.6); font-size: 12px;"
        )
        meta_layout.addWidget(self._uploader_label)

        self._views_label = QLabel("", meta_widget)
        self._views_label.setStyleSheet(
            "color: rgba(255,255,255,0.5); font-size: 12px;"
        )
        meta_layout.addWidget(self._views_label)

        self._duration_label = QLabel("", meta_widget)
        self._duration_label.setStyleSheet(
            "color: rgba(255,255,255,0.5); font-size: 12px;"
        )
        meta_layout.addWidget(self._duration_label)

        self._date_label = QLabel("", meta_widget)
        self._date_label.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 12px;")
        meta_layout.addWidget(self._date_label)

        meta_layout.addStretch()
        left_layout.addWidget(meta_widget)

        # Description
        desc_frame = QFrame(left)
        desc_frame.setStyleSheet(
            """
            QFrame {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 10px;
                padding: 12px;
            }
        """
        )
        desc_layout = QVBoxLayout(desc_frame)
        desc_layout.setContentsMargins(12, 10, 12, 10)
        desc_layout.setSpacing(4)

        desc_header = QLabel("Description", desc_frame)
        dhf = desc_header.font()
        dhf.setPointSize(11)
        dhf.setBold(True)
        desc_header.setFont(dhf)
        desc_header.setStyleSheet("color: rgba(255,255,255,0.7);")
        desc_layout.addWidget(desc_header)

        self._description_label = QLabel("", desc_frame)
        self._description_label.setWordWrap(True)
        self._description_label.setStyleSheet(
            "color: rgba(255,255,255,0.5); font-size: 11px;"
        )
        self._description_label.setMaximumHeight(60)
        desc_layout.addWidget(self._description_label)

        left_layout.addWidget(desc_frame)

        # Tags
        self._tags_widget = QWidget(left)
        self._tags_widget.setStyleSheet("background: transparent;")
        self._tags_layout = QHBoxLayout(self._tags_widget)
        self._tags_layout.setContentsMargins(0, 0, 0, 0)
        self._tags_layout.setSpacing(6)
        self._tags_layout.addStretch()
        left_layout.addWidget(self._tags_widget)

        # Subtitles list
        self._subtitles_group = QGroupBox("Subtitles", left)
        self._subtitles_group.setStyleSheet(
            """
            QGroupBox {
                color: rgba(255,255,255,0.7);
                font-size: 11px;
                font-weight: bold;
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 10px;
                margin-top: 12px;
                padding: 12px;
                padding-top: 24px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }
        """
        )
        self._subtitles_layout = QVBoxLayout(self._subtitles_group)
        self._subtitles_layout.setSpacing(4)
        self._subtitles_group.setVisible(False)
        left_layout.addWidget(self._subtitles_group)

        # Chapters list
        self._chapters_group = QGroupBox("Chapters", left)
        self._chapters_group.setStyleSheet(
            """
            QGroupBox {
                color: rgba(255,255,255,0.7);
                font-size: 11px;
                font-weight: bold;
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 10px;
                margin-top: 12px;
                padding: 12px;
                padding-top: 24px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }
        """
        )
        self._chapters_layout = QVBoxLayout(self._chapters_group)
        self._chapters_layout.setSpacing(4)
        self._chapters_group.setVisible(False)
        left_layout.addWidget(self._chapters_group)

        # Playlist info
        self._playlist_group = QGroupBox("Playlist", left)
        self._playlist_group.setStyleSheet(
            """
            QGroupBox {
                color: rgba(255,255,255,0.7);
                font-size: 11px;
                font-weight: bold;
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 10px;
                margin-top: 12px;
                padding: 12px;
                padding-top: 24px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }
        """
        )
        self._playlist_layout = QVBoxLayout(self._playlist_group)
        self._playlist_group.setVisible(False)
        left_layout.addWidget(self._playlist_group)

        left_layout.addStretch()

        # RIGHT COLUMN
        right = QWidget(content)
        right.setStyleSheet("background: transparent;")
        right.setMaximumWidth(400)
        right_layout = QVBoxLayout(right)
        right_layout.setSpacing(16)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # Format selector
        self._format_selector = FormatSelector(right)
        right_layout.addWidget(self._format_selector)

        # Options section
        options_group = QGroupBox("Options", right)
        options_group.setStyleSheet(
            """
            QGroupBox {
                color: rgba(255,255,255,0.7);
                font-size: 12px;
                font-weight: bold;
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 10px;
                margin-top: 12px;
                padding: 16px;
                padding-top: 28px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }
        """
        )
        options_layout = QVBoxLayout(options_group)
        options_layout.setSpacing(10)

        # Download location
        loc_layout = QHBoxLayout()
        loc_label = QLabel("Location:", options_group)
        loc_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 11px;")
        loc_layout.addWidget(loc_label)

        self._location_input = QLineEdit(options_group)
        self._location_input.setText("~/Downloads/MediaHub")
        self._location_input.setStyleSheet(
            """
            QLineEdit {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 6px 10px;
                color: white;
                font-size: 11px;
            }
        """
        )
        loc_layout.addWidget(self._location_input, 1)

        browse_btn = QPushButton("Browse", options_group)
        browse_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                padding: 6px 12px;
                color: white;
                font-size: 11px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """
        )
        browse_btn.clicked.connect(self._on_browse)
        loc_layout.addWidget(browse_btn)
        options_layout.addLayout(loc_layout)

        # Custom filename
        fn_layout = QHBoxLayout()
        fn_label = QLabel("Filename:", options_group)
        fn_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 11px;")
        fn_layout.addWidget(fn_label)

        self._filename_input = QLineEdit(options_group)
        self._filename_input.setPlaceholderText("Optional custom filename")
        self._filename_input.setStyleSheet(
            """
            QLineEdit {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 6px 10px;
                color: white;
                font-size: 11px;
            }
        """
        )
        fn_layout.addWidget(self._filename_input, 1)
        options_layout.addLayout(fn_layout)

        # Checkboxes
        self._embed_thumb_cb = QCheckBox("Embed Thumbnail", options_group)
        self._embed_thumb_cb.setChecked(True)
        self._embed_thumb_cb.setStyleSheet(
            "color: rgba(255,255,255,0.6); font-size: 11px;spacing: 8px;"
        )
        options_layout.addWidget(self._embed_thumb_cb)

        self._embed_metadata_cb = QCheckBox("Embed Metadata", options_group)
        self._embed_metadata_cb.setChecked(True)
        self._embed_metadata_cb.setStyleSheet(
            "color: rgba(255,255,255,0.6); font-size: 11px; spacing: 8px;"
        )
        options_layout.addWidget(self._embed_metadata_cb)

        self._embed_chapters_cb = QCheckBox("Embed Chapters", options_group)
        self._embed_chapters_cb.setChecked(True)
        self._embed_chapters_cb.setStyleSheet(
            "color: rgba(255,255,255,0.6); font-size: 11px; spacing: 8px;"
        )
        options_layout.addWidget(self._embed_chapters_cb)

        self._download_subs_cb = QCheckBox("Download Subtitles", options_group)
        self._download_subs_cb.setChecked(False)
        self._download_subs_cb.setStyleSheet(
            "color: rgba(255,255,255,0.6); font-size: 11px; spacing: 8px;"
        )
        options_layout.addWidget(self._download_subs_cb)

        # Audio/Video toggle
        toggle_layout = QHBoxLayout()
        toggle_layout.setSpacing(12)
        self._video_only_cb = QCheckBox("Video Only", options_group)
        self._video_only_cb.setStyleSheet(
            "color: rgba(255,255,255,0.6); font-size: 11px; spacing: 8px;"
        )
        toggle_layout.addWidget(self._video_only_cb)

        self._audio_only_cb = QCheckBox("Audio Only", options_group)
        self._audio_only_cb.setStyleSheet(
            "color: rgba(255,255,255,0.6); font-size: 11px; spacing: 8px;"
        )
        toggle_layout.addWidget(self._audio_only_cb)

        toggle_layout.addStretch()
        options_layout.addLayout(toggle_layout)

        right_layout.addWidget(options_group)

        # Download buttons
        self._download_btn = QPushButton("⬇ Download", right)
        self._download_btn.setStyleSheet(
            """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #8b5cf6);
                border: none;
                border-radius: 12px;
                padding: 14px;
                color: white;
                font-size: 14px;
                font-weight: bold;
                min-height: 24px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4f46e5, stop:1 #7c3aed);
            }
        """
        )
        self._download_btn.clicked.connect(self._on_download)
        right_layout.addWidget(self._download_btn)

        self._queue_btn = QPushButton("📋 Add to Queue", right)
        self._queue_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 12px;
                padding: 12px;
                color: white;
                font-size: 13px;
                min-height: 20px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.12); }
        """
        )
        self._queue_btn.clicked.connect(self._on_add_to_queue)
        right_layout.addWidget(self._queue_btn)

        self._playlist_dl_btn = QPushButton("📦 Download All (Playlist)", right)
        self._playlist_dl_btn.setStyleSheet(
            """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #f59e0b, stop:1 #f97316);
                border: none;
                border-radius: 12px;
                padding: 14px;
                color: white;
                font-size: 14px;
                font-weight: bold;
                min-height: 24px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #d97706, stop:1 #ea580c);
            }
        """
        )
        self._playlist_dl_btn.clicked.connect(self._on_download_all)
        self._playlist_dl_btn.setVisible(False)
        right_layout.addWidget(self._playlist_dl_btn)

        right_layout.addStretch()

        content_layout.addWidget(left)
        content_layout.addWidget(right)
        content_layout.addStretch()

        scroll.setWidget(content)
        layout.addWidget(scroll)

        return widget

    def _build_error_widget(self) -> QWidget:
        widget = QWidget(self)
        widget.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)

        icon = QLabel("⚠️", widget)
        icf = icon.font()
        icf.setPointSize(48)
        icon.setFont(icf)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)

        self._error_title = QLabel("Failed to analyze URL", widget)
        etf = self._error_title.font()
        etf.setPointSize(16)
        etf.setBold(True)
        self._error_title.setFont(etf)
        self._error_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._error_title.setStyleSheet("color: #fca5a5;")
        layout.addWidget(self._error_title)

        self._error_message = QLabel("", widget)
        self._error_message.setWordWrap(True)
        self._error_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._error_message.setMaximumWidth(500)
        self._error_message.setStyleSheet(
            "color: rgba(255,255,255,0.5); font-size: 12px;"
        )
        layout.addWidget(self._error_message)

        retry_btn = QPushButton("Retry", widget)
        retry_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 10px;
                padding: 10px 24px;
                color: white;
                font-size: 12px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """
        )
        retry_btn.clicked.connect(self._on_retry)
        layout.addWidget(retry_btn)

        return widget

    def load_url(self, url: str) -> None:
        self._url = url
        self.url_input.setText(url)
        self.set_loading(True)
        self._stack.setCurrentIndex(0)

    def set_media_info(self, info: MediaInfo) -> None:
        self._media_info = info

        self._title_label.setText(info.title)
        self._uploader_label.setText(info.uploader)
        self._views_label.setText(
            f"{_format_number(info.views)} views" if info.views is not None else ""
        )
        self._duration_label.setText(
            _format_duration(info.duration) if info.duration else ""
        )
        self._date_label.setText(info.upload_date)
        self._description_label.setText(
            info.description[:300] if info.description else ""
        )

        # Tags
        for i in reversed(range(self._tags_layout.count())):
            item = self._tags_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()

        tags = []
        if info.resolution:
            tags.append(TagLabel(info.resolution, "rgba(99,102,241,0.3)"))
        if info.codec:
            tags.append(TagLabel(info.codec.upper(), "rgba(16,185,129,0.3)"))
        if info.fps:
            tags.append(TagLabel(f"{info.fps} FPS", "rgba(245,158,11,0.3)"))
        if info.hdr:
            tags.append(TagLabel("HDR", "rgba(239,68,68,0.3)"))
        if info.container:
            tags.append(TagLabel(info.container.upper(), "rgba(139,92,246,0.3)"))
        if info.filesize:
            tags.append(
                TagLabel(_format_filesize(info.filesize), "rgba(236,72,153,0.3)")
            )

        for tag in reversed(tags):
            self._tags_layout.insertWidget(0, tag)

        # Subtitles
        if info.subtitles:
            self._subtitles_group.setVisible(True)
            for i in reversed(range(self._subtitles_layout.count())):
                item = self._subtitles_layout.itemAt(i)
                if item and item.widget():
                    item.widget().deleteLater()
            for sub in info.subtitles:
                sub_label = QLabel(f"  • {sub}", self._subtitles_group)
                sub_label.setStyleSheet(
                    "color: rgba(255,255,255,0.5); font-size: 10px;"
                )
                self._subtitles_layout.addWidget(sub_label)
        else:
            self._subtitles_group.setVisible(False)

        # Chapters
        if info.chapters:
            self._chapters_group.setVisible(True)
            for i in reversed(range(self._chapters_layout.count())):
                item = self._chapters_layout.itemAt(i)
                if item and item.widget():
                    item.widget().deleteLater()
            for ch in info.chapters:
                title = ch.get("title", "Unknown")
                start = ch.get("start_time", 0)
                ch_label = QLabel(
                    f"  • {title} ({_format_duration(int(start))})",
                    self._chapters_group,
                )
                ch_label.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 10px;")
                self._chapters_layout.addWidget(ch_label)
        else:
            self._chapters_group.setVisible(False)

        # Playlist
        if info.is_playlist and info.playlist_entries:
            self._playlist_group.setVisible(True)
            for i in reversed(range(self._playlist_layout.count())):
                item = self._playlist_layout.itemAt(i)
                if item and item.widget():
                    item.widget().deleteLater()

            count_label = QLabel(
                f"  {info.playlist_count} tracks in playlist",
                self._playlist_group,
            )
            count_label.setStyleSheet(
                "color: rgba(255,255,255,0.6); font-size: 11px; font-weight: bold;"
            )
            self._playlist_layout.addWidget(count_label)

            for entry in info.playlist_entries[:50]:
                title = entry.title or "Unknown"
                duration = entry.duration or 0
                dur_str = _format_duration(int(duration)) if duration else ""
                e_label = QLabel(
                    f"  • {title}  {dur_str}",
                    self._playlist_group,
                )
                e_label.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 10px;")
                self._playlist_layout.addWidget(e_label)
        else:
            self._playlist_group.setVisible(False)

        # Format selector
        if info.formats:
            self._format_selector.set_formats(
                [_format_to_dict(f) for f in info.formats]
            )

        # Show playlist download button
        self._playlist_dl_btn.setVisible(info.is_playlist)

        self._stack.setCurrentIndex(1)

    def set_error(self, message: str) -> None:
        self._error_message.setText(message)
        self._stack.setCurrentIndex(2)

    def set_loading(self, loading: bool) -> None:
        if loading:
            self._loading_widget.set_text("Analyzing media...")
            self._stack.setCurrentIndex(0)
            self.analyze_btn.setEnabled(False)
        else:
            self.analyze_btn.setEnabled(True)

    def _get_options(self) -> dict:
        return {
            "location": self._location_input.text(),
            "filename": self._filename_input.text().strip(),
            "embed_thumbnail": self._embed_thumb_cb.isChecked(),
            "embed_metadata": self._embed_metadata_cb.isChecked(),
            "embed_chapters": self._embed_chapters_cb.isChecked(),
            "download_subtitles": self._download_subs_cb.isChecked(),
            "video_only": self._video_only_cb.isChecked(),
            "audio_only": self._audio_only_cb.isChecked(),
        }

    def _on_analyze(self) -> None:
        url = self.url_input.text().strip()
        if url:
            self._url = url
            self.set_loading(True)
            self.url_analyzed.emit(url)

    def _on_paste(self) -> None:
        clipboard = QApplication.clipboard()
        if clipboard:
            text = clipboard.text()
            if text:
                self.url_input.setText(text)

    def _on_browse(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Select Download Location")
        if path:
            self._location_input.setText(path)

    def _on_download(self) -> None:
        fmt = self._format_selector.selected_format()
        if fmt and self._url:
            self.download_requested.emit(
                self._url, fmt.get("format_id", ""), self._get_options()
            )

    def _on_add_to_queue(self) -> None:
        fmt = self._format_selector.selected_format()
        if fmt and self._url:
            self.add_to_queue.emit(
                self._url, fmt.get("format_id", ""), self._get_options()
            )

    def _on_download_all(self) -> None:
        if self._url and self._media_info and self._media_info.is_playlist:
            fmt = self._format_selector.selected_format()
            fmt_id = fmt.get("format_id", "") if fmt else ""
            self.download_requested.emit(
                self._url, fmt_id, {**self._get_options(), "download_all": True}
            )

    def _on_retry(self) -> None:
        if self._url:
            self._on_analyze()

    url_analyzed = pyqtSignal(str)
