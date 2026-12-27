from __future__ import annotations

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class SupportCard(QFrame):
    def __init__(
        self,
        icon: str,
        title: str,
        description: str,
        gradient: str,
        url: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._url = url
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setObjectName("supportCard")
        self.setStyleSheet(f"""
            #supportCard {{
                background: {gradient};
                border-radius: 16px;
                padding: 24px;
                border: 1px solid rgba(255,255,255,0.2);
            }}
            #supportCard:hover {{
                background: {gradient};
                border: 1px solid rgba(255,255,255,0.3);
            }}
        """)
        self.mousePressEvent = lambda _: self._open()

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        icon_label = QLabel(icon)
        fnt = icon_label.font()
        fnt.setPointSize(36)
        icon_label.setFont(fnt)
        layout.addWidget(icon_label, alignment=Qt.AlignmentFlag.AlignLeft)

        title_label = QLabel(title)
        tf = title_label.font()
        tf.setPointSize(16)
        tf.setBold(True)
        title_label.setFont(tf)
        title_label.setStyleSheet("color: white;")
        layout.addWidget(title_label)

        desc_label = QLabel(description)
        df = desc_label.font()
        df.setPointSize(11)
        desc_label.setFont(df)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: rgba(255,255,255,0.85);")
        layout.addWidget(desc_label)

    def _open(self) -> None:
        QDesktopServices.openUrl(QUrl(self._url))


class SupportPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("supportPage")
        self.setStyleSheet("""
            #supportPage {
                background: qlineargradient(x1:0 y1:0, x2:0 y2:1, stop:0 #0f1026, stop:1 #161735);
            }
        """)

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(40, 40, 40, 40)
        container_layout.setSpacing(32)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Support MediaHub Downloader", container)
        tf = title.font()
        tf.setPointSize(24)
        tf.setBold(True)
        title.setFont(tf)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: white;")
        container_layout.addWidget(title)

        desc = QLabel("Free, open source. No ads, no tracking.", container)
        desc.setWordWrap(True)
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        df = desc.font()
        df.setPointSize(12)
        desc.setFont(df)
        desc.setStyleSheet("color: rgba(255,255,255,0.55);")
        container_layout.addWidget(desc)

        cards_grid = QGridLayout()
        cards_grid.setSpacing(16)
        cards_grid.setAlignment(Qt.AlignmentFlag.AlignCenter)

        cards = [
            (
                "⭐",
                "Star on GitHub",
                "Show your support",
                "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f59e0b, stop:1 #f97316)",
                "https://github.com/dsk-dev-ai/mediahub-downloader",
            ),
            (
                "❤️",
                "Sponsor on GitHub",
                "Support development",
                "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ec4899, stop:1 #db2777)",
                "https://github.com/sponsors/dsk-dev-ai",
            ),
            (
                "☕",
                "Ko-fi",
                "Buy us a coffee",
                "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #14b8a6, stop:1 #0d9488)",
                "https://ko-fi.com/dskdev",
            ),
        ]

        for i, card_data in enumerate(cards):
            icon, title_c, desc_c, grad, url = card_data
            card = SupportCard(icon, title_c, desc_c, grad, url)
            cards_grid.addWidget(card, i // 3, i % 3)

        container_layout.addLayout(cards_grid)

        scroll.setWidget(container)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
