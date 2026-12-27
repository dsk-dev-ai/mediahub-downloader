from __future__ import annotations

from enum import Enum

from PyQt6.QtCore import (
    QRect,
    Qt,
    QTimer,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontMetrics,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QFrame,
    QSizePolicy,
    QWidget,
)


class ThumbnailState(Enum):
    LOADING = "loading"
    READY = "ready"
    ERROR = "error"


class ThumbnailWidget(QFrame):
    clicked = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._pixmap: QPixmap | None = None
        self._state: ThumbnailState = ThumbnailState.LOADING
        self._duration: str = ""
        self._aspect_ratio: float = 16.0 / 9.0
        self._shimmer_offset: float = -1.0
        self._shimmer_timer: QTimer | None = None

        self.setObjectName("thumbnail")
        self.setFixedHeight(180)
        self.setMinimumWidth(320)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.setStyleSheet("""
            ThumbnailWidget#thumbnail {
                background-color: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
            }
        """)

    def set_pixmap(self, pixmap: QPixmap) -> None:
        self._pixmap = pixmap
        self._state = ThumbnailState.READY
        self._stop_shimmer()
        self.update()

    def set_image_from_url(self, url: str) -> None:
        self._state = ThumbnailState.LOADING
        self._start_shimmer()
        self.update()

        import threading
        from urllib.request import Request, urlopen

        def load_image() -> None:
            try:
                req = Request(url, headers={"User-Agent": "MediaHub/1.0"})
                data = urlopen(req, timeout=10).read()
                image = QImage()
                if image.loadFromData(data):
                    pixmap = QPixmap.fromImage(image)
                    if not pixmap.isNull():
                        from PyQt6.QtCore import Q_ARG, QMetaObject, Qt

                        QMetaObject.invokeMethod(
                            self,
                            "set_pixmap",
                            Qt.ConnectionType.QueuedConnection,
                            Q_ARG(QPixmap, pixmap),
                        )
                        return
            except Exception:
                pass
            from PyQt6.QtCore import QMetaObject, Qt

            QMetaObject.invokeMethod(
                self, "_on_load_error", Qt.ConnectionType.QueuedConnection
            )

        thread = threading.Thread(target=load_image, daemon=True)
        thread.start()

    def _on_load_error(self) -> None:
        self._state = ThumbnailState.ERROR
        self._stop_shimmer()
        self.update()

    def set_duration(self, duration: str) -> None:
        self._duration = duration
        self.update()

    def _start_shimmer(self) -> None:
        if self._shimmer_timer is None:
            self._shimmer_offset = -1.0
            self._shimmer_timer = QTimer(self)
            self._shimmer_timer.timeout.connect(self._animate_shimmer)
            self._shimmer_timer.start(30)

    def _stop_shimmer(self) -> None:
        if self._shimmer_timer:
            self._shimmer_timer.stop()
            self._shimmer_timer = None
        self._shimmer_offset = -1.0

    def _animate_shimmer(self) -> None:
        self._shimmer_offset += 0.04
        if self._shimmer_offset > 2.0:
            self._shimmer_offset = -1.0
        self.update()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w = self.width()
        h = self.height()
        radius = 12

        # Clip to rounded rect
        path = QPainterPath()
        path.addRoundedRect(0, 0, w, h, radius, radius)
        painter.setClipPath(path)

        if (
            self._state == ThumbnailState.READY
            and self._pixmap
            and not self._pixmap.isNull()
        ):
            scaled = self._pixmap.scaled(
                w,
                h,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            x = (scaled.width() - w) / 2
            y = (scaled.height() - h) / 2
            painter.drawPixmap(0, 0, scaled, int(x), int(y), w, h)

            # Shadow overlay at bottom for duration badge
            gradient = QLinearGradient(0, h - 40, 0, h)
            gradient.setColorAt(0.0, QColor(0, 0, 0, 0))
            gradient.setColorAt(1.0, QColor(0, 0, 0, 140))
            painter.fillRect(0, h - 40, w, 40, QBrush(gradient))

        elif self._state == ThumbnailState.LOADING:
            self._draw_shimmer(painter, w, h)
        else:
            self._draw_error_state(painter, w, h)

        # Play button overlay
        self._draw_play_overlay(painter, w, h)

        # Duration badge
        if self._duration:
            self._draw_duration_badge(painter, w, h)

        # Border
        painter.setPen(QPen(QColor(255, 255, 255, 15), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(1, 1, w - 2, h - 2, radius - 1, radius - 1)

        painter.end()

    def _draw_shimmer(self, painter: QPainter, w: int, h: int) -> None:
        base_color = QColor(255, 255, 255, 8)
        painter.fillRect(0, 0, w, h, base_color)

        if self._shimmer_offset >= 0:
            shimmer_width = w * 0.4
            x = self._shimmer_offset * w - shimmer_width / 2
            gradient = QLinearGradient(x, 0, x + shimmer_width, 0)
            gradient.setColorAt(0.0, QColor(255, 255, 255, 0))
            gradient.setColorAt(0.5, QColor(255, 255, 255, 15))
            gradient.setColorAt(1.0, QColor(255, 255, 255, 0))
            painter.fillRect(int(x), 0, int(shimmer_width), h, QBrush(gradient))

        # Placeholder icon
        painter.setPen(QColor(255, 255, 255, 40))
        font = QFont("system-ui", 28)
        painter.setFont(font)
        painter.drawText(
            QRect(0, 0, w, h), Qt.AlignmentFlag.AlignCenter, "\ud83d\udcf9"
        )

    def _draw_error_state(self, painter: QPainter, w: int, h: int) -> None:
        bg_color = QColor(255, 255, 255, 5)
        painter.fillRect(0, 0, w, h, bg_color)

        painter.setPen(QColor(255, 118, 117, 80))
        font = QFont("system-ui", 32)
        painter.setFont(font)
        painter.drawText(
            QRect(0, 0, w, h), Qt.AlignmentFlag.AlignCenter, "\ud83d\uddd1"
        )

        painter.setPen(QColor(255, 118, 117, 120))
        font = QFont("system-ui", 11)
        painter.setFont(font)
        painter.drawText(
            QRect(0, int(h * 0.65), w, 20),
            Qt.AlignmentFlag.AlignCenter,
            "Failed to load thumbnail",
        )

    def _draw_play_overlay(self, painter: QPainter, w: int, h: int) -> None:
        center_x = w / 2
        center_y = h / 2
        size = 48
        half = size / 2

        # Circle background
        circle_path = QPainterPath()
        circle_path.addEllipse(center_x - half, center_y - half, size, size)
        painter.fillPath(circle_path, QColor(0, 0, 0, 100))

        # Play triangle
        painter.setPen(QPen(QColor(255, 255, 255, 200), 2))
        painter.setBrush(QColor(255, 255, 255, 200))

        triangle_path = QPainterPath()
        tri_size = 16
        triangle_path.moveTo(center_x - tri_size * 0.4, center_y - tri_size * 0.5)
        triangle_path.lineTo(center_x + tri_size * 0.6, center_y)
        triangle_path.lineTo(center_x - tri_size * 0.4, center_y + tri_size * 0.5)
        triangle_path.closeSubpath()
        painter.drawPath(triangle_path)

    def _draw_duration_badge(self, painter: QPainter, w: int, h: int) -> None:
        font = QFont("system-ui", 11, QFont.Weight.Bold)
        painter.setFont(font)
        fm = QFontMetrics(font)

        badge_text = self._duration
        text_w = fm.horizontalAdvance(badge_text) + 16
        text_h = 24
        margin = 10

        badge_x = w - text_w - margin
        badge_y = h - text_h - margin

        badge_path = QPainterPath()
        badge_path.addRoundedRect(badge_x, badge_y, text_w, text_h, 6, 6)
        painter.fillPath(badge_path, QColor(0, 0, 0, 160))

        painter.setPen(QColor(255, 255, 255, 220))
        painter.drawText(
            QRect(int(badge_x), int(badge_y), int(text_w), int(text_h)),
            Qt.AlignmentFlag.AlignCenter,
            badge_text,
        )
