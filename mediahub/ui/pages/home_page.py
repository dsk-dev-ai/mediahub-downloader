from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QMouseEvent,
    QPainter,
    QPaintEvent,
    QPen,
)
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from mediahub.services.history import HistoryService


class GradientLabel(QLabel):
    def __init__(
        self, text: str, colors: list[QColor], parent: QWidget | None = None
    ) -> None:
        super().__init__(text, parent)
        self._colors = colors

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        gradient = QLinearGradient(rect.left(), rect.top(), rect.right(), rect.bottom())
        total = len(self._colors) - 1
        for i, color in enumerate(self._colors):
            gradient.setColorAt(i / total if total else 0, color)
        brush = QBrush(gradient)
        painter.setBrush(brush)
        painter.setPen(QPen(brush, 0))
        font = self.font()
        painter.setFont(font)
        painter.drawText(rect, self.alignment(), self.text())


class GlassCard(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("glassCard")
        self.setStyleSheet(
            """
            #glassCard {
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 16px;
                padding: 20px;
            }
            #glassCard:hover {
                background: rgba(255, 255, 255, 0.12);
                border: 1px solid rgba(255, 255, 255, 0.25);
            }
        """
        )


class QuickDownloadCard(QFrame):
    clicked = pyqtSignal(str)

    def __init__(
        self, name: str, platform: str, color: str, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._platform = platform
        self.setObjectName("quickCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            f"""
            #quickCard {{
                background: rgba({color}, 0.15);
                border: 1px solid rgba({color}, 0.3);
                border-radius: 14px;
                padding: 18px 14px;
                min-width: 110px;
            }}
            #quickCard:hover {{
                background: rgba({color}, 0.25);
                border: 1px solid rgba({color}, 0.5);
            }}
        """
        )
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(8)

        icon_label = QLabel(self)
        icon_map = {
            "YouTube": "🎬",
            "TikTok": "🎵",
            "Instagram": "📸",
            "Facebook": "📘",
            "Twitter/X": "🐦",
            "SoundCloud": "🎧",
        }
        icon_label.setText(icon_map.get(name, "📁"))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_font = icon_label.font()
        icon_font.setPointSize(28)
        icon_label.setFont(icon_font)
        layout.addWidget(icon_label)

        name_label = QLabel(name, self)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nf = name_label.font()
        nf.setPointSize(11)
        nf.setBold(True)
        name_label.setFont(nf)
        name_label.setStyleSheet("color: white;")
        layout.addWidget(name_label)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        self.clicked.emit(self._platform)


class FormatCard(QFrame):
    def __init__(
        self, name: str, ext: str, stats: str, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setObjectName("formatCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            """
            #formatCard {
                background: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 12px;
                padding: 16px;
            }
            #formatCard:hover {
                background: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
        """
        )
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(4)

        ext_label = QLabel(ext, self)
        ext_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ef = ext_label.font()
        ef.setPointSize(20)
        ef.setBold(True)
        ext_label.setFont(ef)
        ext_label.setStyleSheet("color: rgba(255,255,255,0.9);")
        layout.addWidget(ext_label)

        name_label = QLabel(name, self)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nf = name_label.font()
        nf.setPointSize(10)
        name_label.setFont(nf)
        name_label.setStyleSheet("color: rgba(255,255,255,0.6);")
        layout.addWidget(name_label)

        stats_label = QLabel(stats, self)
        stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sf = stats_label.font()
        sf.setPointSize(9)
        stats_label.setFont(sf)
        stats_label.setStyleSheet("color: rgba(255,255,255,0.4);")
        layout.addWidget(stats_label)


class RecentDownloadItem(QFrame):
    def __init__(
        self,
        thumbnail: str,
        title: str,
        date: str,
        fmt: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("recentItem")
        self.setStyleSheet(
            """
            #recentItem {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 10px;
                padding: 10px;
            }
            #recentItem:hover {
                background: rgba(255, 255, 255, 0.08);
            }
        """
        )
        layout = QHBoxLayout(self)
        layout.setSpacing(12)

        thumb = QLabel(thumbnail, self)
        thumb.setFixedSize(48, 48)
        thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thumb.setStyleSheet(
            "background: rgba(255,255,255,0.1); border-radius: 8px; font-size: 22px;"
        )
        layout.addWidget(thumb)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        title_label = QLabel(title, self)
        tf = title_label.font()
        tf.setPointSize(11)
        tf.setBold(True)
        title_label.setFont(tf)
        title_label.setStyleSheet("color: white;")
        title_label.setWordWrap(True)
        text_layout.addWidget(title_label)

        meta_layout = QHBoxLayout()
        date_label = QLabel(date, self)
        date_label.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 10px;")
        meta_layout.addWidget(date_label)

        badge = QLabel(fmt, self)
        badge.setStyleSheet(
            "background: rgba(99,102,241,0.3); color: #818cf8; padding: 2px 8px; "
            "border-radius: 6px; font-size: 9px; font-weight: bold;"
        )
        badge.setFixedHeight(20)
        meta_layout.addWidget(badge)
        meta_layout.addStretch()
        text_layout.addLayout(meta_layout)

        layout.addLayout(text_layout, 1)


class HomePage(QWidget):
    url_analyzed = pyqtSignal(str)
    quick_download = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._history_service = HistoryService()
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setObjectName("homePage")
        self.setStyleSheet(
            """
            #homePage {
                background: rgba(10, 10, 20, 0.95);
            }
        """
        )

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")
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

        container = QWidget()
        container.setStyleSheet("background: transparent;")
        container_layout = QVBoxLayout(container)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        container_layout.setSpacing(28)
        container_layout.setContentsMargins(40, 40, 40, 40)

        # Hero section
        hero = GlassCard(container)
        hero_layout = QVBoxLayout(hero)
        hero_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_layout.setSpacing(8)

        title_label = GradientLabel(
            "MediaHub Downloader",
            [QColor(99, 102, 241), QColor(139, 92, 246), QColor(236, 72, 153)],
            hero,
        )
        title_font = title_label.font()
        title_font.setPointSize(36)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFixedHeight(60)
        hero_layout.addWidget(title_label)

        subtitle = QLabel("Free • Fast • Open Source", hero)
        sf = subtitle.font()
        sf.setPointSize(14)
        subtitle.setFont(sf)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: rgba(255,255,255,0.5);")
        hero_layout.addWidget(subtitle)

        # URL input
        url_container = QWidget(hero)
        url_container.setFixedHeight(56)
        url_container.setMaximumWidth(700)
        url_layout = QHBoxLayout(url_container)
        url_layout.setContentsMargins(4, 4, 4, 4)
        url_layout.setSpacing(8)

        self.url_input = QLineEdit(url_container)
        self.url_input.setPlaceholderText("Paste a video or audio URL here...")
        self.url_input.setStyleSheet(
            """
            QLineEdit {
                background: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
                padding: 12px 18px;
                font-size: 14px;
                color: white;
            }
            QLineEdit:focus {
                border: 1px solid rgba(99, 102, 241, 0.6);
                background: rgba(255, 255, 255, 0.12);
            }
        """
        )
        self.url_input.returnPressed.connect(self._on_analyze)
        url_layout.addWidget(self.url_input, 1)

        paste_btn = QPushButton("📋 Paste", url_container)
        paste_btn.setStyleSheet(
            """
            QPushButton {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 10px;
                padding: 10px 16px;
                color: white;
                font-size: 12px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.15); }
        """
        )
        paste_btn.clicked.connect(self._on_paste)
        url_layout.addWidget(paste_btn)

        analyze_btn = QPushButton("🔍 Analyze", url_container)
        analyze_btn.setStyleSheet(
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
        """
        )
        analyze_btn.clicked.connect(self._on_analyze)
        url_layout.addWidget(analyze_btn)

        hero_layout.addWidget(url_container, 0, Qt.AlignmentFlag.AlignCenter)

        container_layout.addWidget(hero)

        # Quick Download cards
        quick_section = GlassCard(container)
        quick_section.setMaximumWidth(900)
        quick_layout = QVBoxLayout(quick_section)
        quick_layout.setSpacing(16)

        quick_title = QLabel("Quick Download", quick_section)
        qtf = quick_title.font()
        qtf.setPointSize(16)
        qtf.setBold(True)
        quick_title.setFont(qtf)
        quick_title.setStyleSheet("color: white;")
        quick_layout.addWidget(quick_title)

        cards_platforms = [
            ("YouTube", "youtube.com/watch?v=", "99,102,241"),
            ("TikTok", "tiktok.com/@/video/", "239,68,68"),
            ("Instagram", "instagram.com/p/", "236,72,153"),
            ("Facebook", "facebook.com/watch/", "59,130,246"),
            ("Twitter/X", "twitter.com/i/status/", "34,211,238"),
            ("SoundCloud", "soundcloud.com/", "251,146,60"),
        ]

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(12)
        cards_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._quick_cards: list[QuickDownloadCard] = []
        for name, url_prefix, color in cards_platforms:
            card = QuickDownloadCard(name, url_prefix, color, quick_section)
            card.clicked.connect(self._on_quick_download)
            cards_layout.addWidget(card)
            self._quick_cards.append(card)

        quick_layout.addLayout(cards_layout)
        container_layout.addWidget(quick_section, 0, Qt.AlignmentFlag.AlignCenter)

        # Recent Downloads
        recent_section = GlassCard(container)
        recent_section.setMaximumWidth(900)
        recent_layout = QVBoxLayout(recent_section)
        recent_layout.setSpacing(12)

        recent_header = QLabel("Recent Downloads", recent_section)
        rhf = recent_header.font()
        rhf.setPointSize(16)
        rhf.setBold(True)
        recent_header.setFont(rhf)
        recent_header.setStyleSheet("color: white;")
        recent_layout.addWidget(recent_header)

        self._recent_list = QVBoxLayout()
        self._recent_list.setSpacing(6)
        recent_layout.addLayout(self._recent_list)

        self._populate_recent()
        container_layout.addWidget(recent_section, 0, Qt.AlignmentFlag.AlignCenter)

        # Popular Formats
        format_section = GlassCard(container)
        format_section.setMaximumWidth(900)
        format_layout = QVBoxLayout(format_section)
        format_layout.setSpacing(16)

        format_header = QLabel("Popular Formats", format_section)
        fhf = format_header.font()
        fhf.setPointSize(16)
        fhf.setBold(True)
        format_header.setFont(fhf)
        format_header.setStyleSheet("color: white;")
        format_layout.addWidget(format_header)

        formats_grid = QHBoxLayout()
        formats_grid.setSpacing(12)
        formats = [
            ("Video", "MP4", "12.5M downloads"),
            ("Audio", "MP3", "8.2M downloads"),
            ("Video", "WEBM", "4.1M downloads"),
            ("Audio", "FLAC", "2.7M downloads"),
        ]
        for name, ext, stats in formats:
            card = FormatCard(name, ext, stats, format_section)
            formats_grid.addWidget(card)

        format_layout.addLayout(formats_grid)
        container_layout.addWidget(format_section, 0, Qt.AlignmentFlag.AlignCenter)

        # Footer
        footer = QLabel("Made with ❤️ for the open source community", container)
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ff = footer.font()
        ff.setPointSize(11)
        footer.setFont(ff)
        footer.setStyleSheet("color: rgba(255,255,255,0.35); padding: 20px 0;")
        container_layout.addWidget(footer)

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def _populate_recent(self) -> None:
        entries = self._history_service.get_all()[:10]
        if entries:
            for entry in entries:
                thumb = entry.get("thumbnail", "🎬") or "🎬"
                title = entry.get("title", "Unknown")
                date = entry.get("created_at", "")[:10]
                fmt = entry.get("format", "N/A").upper()
                item = RecentDownloadItem(thumb, title, date, fmt, self)
                self._recent_list.addWidget(item)
        else:
            samples = [
                ("🎬", "Big Buck Bunny", "2024-12-15", "MP4"),
                ("🎵", "Lo-Fi Study Beats", "2024-12-14", "MP3"),
                ("🎬", "Nature Documentary 4K", "2024-12-12", "WEBM"),
                ("🎵", "Jazz Night Playlist", "2024-12-10", "FLAC"),
                ("🎬", "Tech Review: Latest Gadgets", "2024-12-08", "MP4"),
            ]
            for thumb, title, date, fmt in samples:
                item = RecentDownloadItem(thumb, title, date, fmt, self)
                self._recent_list.addWidget(item)

    def _on_analyze(self) -> None:
        url = self.url_input.text().strip()
        if url:
            self.url_analyzed.emit(url)

    def _on_paste(self) -> None:
        clipboard = QApplication.clipboard()
        if clipboard:
            text = clipboard.text()
            if text:
                self.url_input.setText(text)

    def _on_quick_download(self, platform: str) -> None:
        self.quick_download.emit(platform)
