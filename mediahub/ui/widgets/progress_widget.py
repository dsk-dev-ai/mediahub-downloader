from __future__ import annotations

from PyQt6.QtCore import (
    QPointF,
    QRectF,
    Qt,
    QTimer,
)
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QConicalGradient,
    QFont,
    QFontMetrics,
    QPainter,
    QPaintEvent,
    QPen,
)
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class CircularProgress(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._value: float = 0.0
        self._animated_value: float = 0.0
        self._start_angle: float = 90.0
        self._animating: bool = False
        self._animation_timer: QTimer = QTimer(self)
        self._animation_timer.timeout.connect(self._animate_step)
        self._step: float = 0.0

        self.setFixedSize(160, 160)
        self.setMinimumSize(120, 120)

    def set_value(self, value: int) -> None:
        target = max(0.0, min(100.0, float(value)))
        if not self._animating:
            self._animated_value = self._value
            self._step = (target - self._animated_value) / 20.0
            if abs(self._step) < 0.1:
                self._step = (
                    (target - self._animated_value) / 5.0
                    if abs(target - self._animated_value) > 0.5
                    else 0
                )
            if self._step != 0:
                self._animating = True
                self._animation_timer.start(16)
            else:
                self._value = target
                self._animated_value = target
                self.update()
        self._value = target

    def _animate_step(self) -> None:
        if abs(self._value - self._animated_value) < 0.3:
            self._animated_value = self._value
            self._animating = False
            self._animation_timer.stop()
            self.update()
            return
        self._animated_value += self._step
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        pen_width = 10
        margin = 6
        rect = QRectF(margin, margin, w - 2 * margin, h - 2 * margin)

        # Background track
        track_pen = QPen(QColor(255, 255, 255, 20), pen_width)
        track_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(track_pen)
        painter.drawArc(rect, 0, 360 * 16)

        # Gradient arc
        gradient = QConicalGradient(QPointF(w / 2, h / 2), self._start_angle)
        gradient.setColorAt(0.0, QColor(108, 92, 231))
        gradient.setColorAt(0.5, QColor(162, 155, 254))
        gradient.setColorAt(1.0, QColor(108, 92, 231))

        arc_pen = QPen(QBrush(gradient), pen_width)
        arc_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(arc_pen)

        span_angle = int(-(self._animated_value / 100.0) * 360 * 16)
        start_angle_int = int(self._start_angle * 16)
        painter.drawArc(rect, start_angle_int, span_angle)

        # Percentage text
        painter.setPen(QColor(255, 255, 255))
        font = QFont("system-ui, -apple-system, 'Segoe UI', sans-serif")
        font.setPixelSize(32)
        font.setBold(True)
        painter.setFont(font)

        percent_text = f"{int(round(self._animated_value))}%"
        fm = QFontMetrics(font)
        text_rect = fm.boundingRect(percent_text)
        text_x = (w - text_rect.width()) / 2
        text_y = (h + text_rect.height()) / 2 - 4
        painter.drawText(int(text_x), int(text_y), percent_text)

        painter.end()

    @property
    def value(self) -> float:
        return self._value


class ProgressWidget(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self.setStyleSheet("""
            ProgressWidget#card {
                background-color: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 16px;
                padding: 20px;
            }
        """)

        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Circular progress
        self._circular_progress = CircularProgress(self)
        layout.addWidget(self._circular_progress, 0, Qt.AlignmentFlag.AlignCenter)

        # Status text with icon
        status_layout = QHBoxLayout()
        status_layout.setSpacing(6)
        status_layout.setContentsMargins(0, 0, 0, 0)
        status_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._status_icon = QLabel(self)
        self._status_icon.setFixedSize(18, 18)
        self._status_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status_icon.setStyleSheet("font-size: 16px;")
        status_layout.addWidget(self._status_icon)

        self._status_label = QLabel("Pending", self)
        self._status_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.7);
                font-size: 14px;
                font-weight: 600;
            }
        """)
        status_layout.addWidget(self._status_label)

        layout.addLayout(status_layout)

        # Speed
        self._speed_label = QLabel("--", self)
        self._speed_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._speed_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.5);
                font-size: 12px;
                font-weight: 500;
            }
        """)
        layout.addWidget(self._speed_label)

        # ETA
        self._eta_label = QLabel("--", self)
        self._eta_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._eta_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.4);
                font-size: 11px;
                font-weight: 500;
            }
        """)
        layout.addWidget(self._eta_label)

        # Downloaded / Total size
        self._size_label = QLabel("-- / --", self)
        self._size_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._size_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.35);
                font-size: 11px;
                font-weight: 500;
            }
        """)
        layout.addWidget(self._size_label)

        layout.addStretch()

    def set_value(self, percent: int) -> None:
        self._circular_progress.set_value(percent)

    def set_speed(self, speed: str) -> None:
        self._speed_label.setText(speed if speed else "--")

    def set_eta(self, eta: str) -> None:
        self._eta_label.setText(eta if eta else "--")

    def set_size(self, downloaded: str, total: str) -> None:
        self._size_label.setText(f"{downloaded} / {total}")

    def set_status(self, status: str, is_error: bool = False) -> None:
        status_icons = {
            "downloading": "\u25bc",
            "paused": "\u23f8",
            "completed": "\u2713",
            "error": "\u26a0",
            "queued": "\u23f3",
            "processing": "\u2699",
        }
        status_colors = {
            "downloading": "#6C5CE7",
            "paused": "#FDCB6E",
            "completed": "#00B894",
            "error": "#FF7675",
            "queued": "rgba(255,255,255,0.5)",
            "processing": "#6C5CE7",
        }

        icon = status_icons.get(status, "?")
        color = (
            "#FF7675"
            if is_error
            else status_colors.get(status, "rgba(255,255,255,0.5)")
        )

        self._status_icon.setText(icon)
        self._status_icon.setStyleSheet(f"font-size: 16px; color: {color};")

        display_text = status.capitalize()
        self._status_label.setText(display_text)
        self._status_label.setStyleSheet(
            f"color: {color}; font-size: 14px; font-weight: 600;"
        )
