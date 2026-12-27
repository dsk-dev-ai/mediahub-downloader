from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve,
    QPoint,
    QPropertyAnimation,
    Qt,
    QTimer,
)
from PyQt6.QtGui import (
    QColor,
    QPainter,
    QPainterPath,
    QPen,
)
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QWidget,
)


class ToastType:
    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


TOAST_STYLES: dict[str, dict] = {
    ToastType.SUCCESS: {
        "icon": "\u2713",
        "bg": "rgba(0, 184, 148, 0.15)",
        "border": "rgba(0, 184, 148, 0.4)",
        "accent": "#00B894",
        "text": "#00B894",
    },
    ToastType.ERROR: {
        "icon": "\u26a0",
        "bg": "rgba(255, 118, 117, 0.15)",
        "border": "rgba(255, 118, 117, 0.4)",
        "accent": "#FF7675",
        "text": "#FF7675",
    },
    ToastType.WARNING: {
        "icon": "\u26a0",
        "bg": "rgba(253, 203, 110, 0.15)",
        "border": "rgba(253, 203, 110, 0.4)",
        "accent": "#FDCB6E",
        "text": "#FDCB6E",
    },
    ToastType.INFO: {
        "icon": "\u2139",
        "bg": "rgba(108, 92, 231, 0.15)",
        "border": "rgba(108, 92, 231, 0.4)",
        "accent": "#6C5CE7",
        "text": "#a29bfe",
    },
}


class Toast(QFrame):
    _instances: list[Toast] = []
    _container: QWidget | None = None

    ANIMATION_DURATION = 300
    DISPLAY_DURATION = 3000
    TOAST_HEIGHT = 52
    TOAST_MARGIN = 8
    TOAST_RADIUS = 12

    def __init__(
        self,
        message: str,
        toast_type: str = ToastType.INFO,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._message: str = message
        self._toast_type: str = toast_type
        self._is_dismissing: bool = False
        self._offset: float = 0.0

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        style = TOAST_STYLES.get(toast_type, TOAST_STYLES[ToastType.INFO])

        self.setFixedHeight(self.TOAST_HEIGHT)
        self.setMinimumWidth(280)
        self.setMaximumWidth(420)

        self._setup_ui(style)

        # Slide animation
        self._slide_animation = QPropertyAnimation(self, b"pos")
        self._slide_animation.setDuration(self.ANIMATION_DURATION)
        self._slide_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        # Opacity effect
        self._opacity_effect = QGraphicsOpacityEffect(self)
        self._opacity_effect.setOpacity(1.0)
        self.setGraphicsEffect(self._opacity_effect)
        self._opacity_animation = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._opacity_animation.setDuration(self.ANIMATION_DURATION)

        # Auto dismiss timer
        self._dismiss_timer = QTimer(self)
        self._dismiss_timer.setSingleShot(True)
        self._dismiss_timer.timeout.connect(self._start_dismiss)
        self._dismiss_timer.start(self.DISPLAY_DURATION)

    def _setup_ui(self, style: dict) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(10)

        # Icon
        self._icon_label = QLabel(style["icon"], self)
        self._icon_label.setFixedSize(24, 24)
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon_label.setStyleSheet(f"""
            QLabel {{
                font-size: 16px;
                color: {style["text"]};
                background-color: {style["bg"]};
                border-radius: 12px;
            }}
        """)
        layout.addWidget(self._icon_label)

        # Message
        self._message_label = QLabel(self._message, self)
        self._message_label.setWordWrap(False)
        self._message_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.9);
                font-size: 13px;
                font-weight: 500;
            }
        """)
        layout.addWidget(self._message_label, 1)

        # Close button
        self._close_label = QLabel("\u2716", self)
        self._close_label.setFixedSize(20, 20)
        self._close_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._close_label.setCursor(Qt.CursorShape.PointingHandCursor)
        self._close_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.3);
                font-size: 12px;
            }
            QLabel:hover {
                color: rgba(255, 255, 255, 0.7);
            }
        """)
        self._close_label.mousePressEvent = lambda e: self._start_dismiss()
        layout.addWidget(self._close_label)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        radius = self.TOAST_RADIUS

        # Shadow
        painter.setPen(Qt.PenStyle.NoPen)
        shadow_color = QColor(0, 0, 0, 60)
        painter.setBrush(shadow_color)
        shadow_path = QPainterPath()
        shadow_path.addRoundedRect(2, 3, w - 4, h - 2, radius, radius)
        painter.drawPath(shadow_path)

        # Background
        bg_path = QPainterPath()
        bg_path.addRoundedRect(0, 0, w, h, radius, radius)

        bg_color = QColor(28, 28, 38, 240)
        painter.fillPath(bg_path, bg_color)

        # Left accent bar
        style = TOAST_STYLES.get(self._toast_type, TOAST_STYLES[ToastType.INFO])
        accent_color = QColor(style["accent"])
        accent_path = QPainterPath()
        accent_path.addRoundedRect(2, 8, 3, h - 16, 1.5, 1.5)
        painter.fillPath(accent_path, accent_color)

        # Border
        border_color = QColor(255, 255, 255, 12)
        painter.setPen(QPen(border_color, 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(0, 0, w - 1, h - 1, radius, radius)

        painter.end()

    def show_toast(self) -> None:
        self.adjustSize()

        parent_win = self.parent()
        if parent_win:
            parent_rect = parent_win.geometry()
            global_pos = parent_win.mapToGlobal(QPoint(0, 0))
            start_x = global_pos.x() + parent_rect.width() - self.width() - 20
        else:
            screen = QApplication.primaryScreen()
            if screen:
                screen_rect = screen.availableGeometry()
                start_x = screen_rect.width() - self.width() - 20
            else:
                start_x = 100

        if parent_win:
            global_pos = parent_win.mapToGlobal(QPoint(0, 0))
            base_y = global_pos.y() + 10
        else:
            base_y = 40

        # Stack
        stack_offset = 0
        for instance in Toast._instances:
            if (
                instance is not self
                and instance.isVisible()
                and not instance._is_dismissing
            ):
                stack_offset += self.TOAST_HEIGHT + self.TOAST_MARGIN

        start_y = base_y + stack_offset
        end_y = start_y

        self.move(int(start_x), int(start_y - 60))
        self.show()

        self._slide_animation.setStartValue(QPoint(int(start_x), int(start_y - 60)))
        self._slide_animation.setEndValue(QPoint(int(start_x), int(start_y)))
        self._slide_animation.start()

    def _start_dismiss(self) -> None:
        if self._is_dismissing:
            return
        self._is_dismissing = True

        self._dismiss_timer.stop()

        self._opacity_animation.setStartValue(1.0)
        self._opacity_animation.setEndValue(0.0)
        self._opacity_animation.finished.connect(self._on_dismissed)
        self._opacity_animation.start()

    def _on_dismissed(self) -> None:
        if self in Toast._instances:
            Toast._instances.remove(self)
        self._reposition_toasts()
        self.close()
        self.deleteLater()

    @classmethod
    def _reposition_toasts(cls) -> None:
        base_y = 40
        offset = 0
        for instance in cls._instances:
            if instance.isVisible() and not instance._is_dismissing:
                new_y = base_y + offset
                current_pos = instance.pos()
                if current_pos.y() != new_y:
                    anim = QPropertyAnimation(instance, b"pos")
                    anim.setDuration(cls.ANIMATION_DURATION)
                    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
                    anim.setStartValue(current_pos)
                    anim.setEndValue(QPoint(current_pos.x(), new_y))
                    anim.start()
                offset += cls.TOAST_HEIGHT + cls.TOAST_MARGIN

    @classmethod
    def show(
        cls,
        message: str,
        toast_type: str = ToastType.INFO,
        parent: QWidget | None = None,
    ) -> Toast:
        toast = cls(message, toast_type, parent)

        if parent:
            toast.setParent(parent)
            toast.setWindowFlags(
                Qt.WindowType.FramelessWindowHint
                | Qt.WindowType.WindowStaysOnTopHint
                | Qt.WindowType.Tool
            )

        cls._instances.append(toast)
        toast.show_toast()
        return toast

    @classmethod
    def show_success(cls, message: str, parent: QWidget | None = None) -> Toast:
        return cls.show(message, ToastType.SUCCESS, parent)

    @classmethod
    def show_error(cls, message: str, parent: QWidget | None = None) -> Toast:
        return cls.show(message, ToastType.ERROR, parent)

    @classmethod
    def show_warning(cls, message: str, parent: QWidget | None = None) -> Toast:
        return cls.show(message, ToastType.WARNING, parent)

    @classmethod
    def show_info(cls, message: str, parent: QWidget | None = None) -> Toast:
        return cls.show(message, ToastType.INFO, parent)

    @classmethod
    def dismiss_all(cls) -> None:
        for instance in list(cls._instances):
            instance._start_dismiss()

    def mousePressEvent(self, event) -> None:
        self._start_dismiss()
        super().mousePressEvent(event)

    def enterEvent(self, event) -> None:
        self._dismiss_timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._dismiss_timer.start(self.DISPLAY_DURATION // 2)
        super().leaveEvent(event)
