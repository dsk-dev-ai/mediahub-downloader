from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtGui import (
    QAction,
    QCloseEvent,
    QDesktopServices,
    QIcon,
    QKeySequence,
    QShortcut,
)
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QStyle,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from mediahub import __version__
from mediahub.core.downloader import MediaDownloader
from mediahub.core.models import DownloadItem
from mediahub.core.queue import DownloadQueue
from mediahub.ffmpeg.manager import FFmpegManager
from mediahub.services.history import HistoryService
from mediahub.services.settings import SettingsService

from .pages.download_page import DownloadPage
from .pages.history_page import HistoryPage
from .pages.home_page import HomePage
from .pages.manager_page import ManagerPage
from .pages.settings_page import SettingsPage
from .pages.support_page import SupportPage

PAGE_HOME = 0
PAGE_DOWNLOAD = 1
PAGE_MANAGER = 2
PAGE_HISTORY = 3
PAGE_SETTINGS = 4
PAGE_SUPPORT = 5


class SidebarButton(QPushButton):
    def __init__(
        self, text: str, icon_text: str, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._active = False
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setText(f"  {icon_text}  {text}")
        self.setFixedHeight(44)
        self.setStyleSheet(
            """
            QPushButton {
                background: transparent;
                border: none;
                border-radius: 10px;
                padding: 10px 14px;
                color: rgba(255,255,255,0.5);
                font-size: 13px;
                font-weight: 500;
                text-align: left;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.06);
                color: rgba(255,255,255,0.7);
            }
            QPushButton:checked {
                background: rgba(99,102,241,0.15);
                color: #818cf8;
                font-weight: bold;
                border: 1px solid rgba(99,102,241,0.2);
            }
        """
        )


class ThemeToggleButton(QPushButton):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._is_dark = True
        self.setFixedSize(36, 36)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._update_icon()
        self.setStyleSheet(
            """
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.12);
            }
        """
        )

    def _update_icon(self) -> None:
        self.setText("🌙" if self._is_dark else "☀️")

    def toggle(self) -> str:
        self._is_dark = not self._is_dark
        self._update_icon()
        return "dark" if self._is_dark else "light"

    def set_theme(self, theme: str) -> None:
        self._is_dark = theme == "dark"
        self._update_icon()


class MainWindow(QMainWindow):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._current_theme: str = "dark"
        self._setup_window()
        self._setup_ui()
        self._setup_menu()
        self._setup_tray()
        self._setup_shortcuts()
        self._setup_timers()
        self._connect_signals()

        # Initialize backend services
        self.ffmpeg = FFmpegManager()
        ffmpeg_path = self.ffmpeg.find()
        self.downloader = MediaDownloader(ffmpeg_path=ffmpeg_path)
        self.queue = DownloadQueue(max_concurrent=3)
        self.history = HistoryService()
        self.settings = SettingsService()

        # Connect queue to UI
        self._connect_queue_signals()

    def _setup_window(self) -> None:
        self.setWindowTitle("MediaHub Downloader")
        self.setMinimumSize(1200, 780)
        self.setObjectName("mainWindow")
        self.setStyleSheet(
            """
            #mainWindow {
                background: rgba(10, 10, 20, 0.95);
            }
        """
        )

    def _setup_ui(self) -> None:
        central = QWidget(self)
        central.setStyleSheet("background: transparent;")
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame(central)
        sidebar.setFixedWidth(220)
        sidebar.setObjectName("sidebar")
        sidebar.setStyleSheet(
            """
            #sidebar {
                background: rgba(15, 15, 30, 0.95);
                border-right: 1px solid rgba(255,255,255,0.06);
            }
        """
        )
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 20, 12, 16)
        sidebar_layout.setSpacing(4)

        # Logo area
        logo_container = QWidget(sidebar)
        logo_layout = QHBoxLayout(logo_container)
        logo_layout.setContentsMargins(10, 0, 10, 12)

        logo_icon = QLabel("📥", logo_container)
        lif = logo_icon.font()
        lif.setPointSize(22)
        logo_icon.setFont(lif)
        logo_layout.addWidget(logo_icon)

        logo_text = QLabel("MediaHub", logo_container)
        ltf = logo_text.font()
        ltf.setPointSize(16)
        ltf.setBold(True)
        logo_text.setFont(ltf)
        logo_text.setStyleSheet("color: white;")
        logo_layout.addWidget(logo_text)
        logo_layout.addStretch()

        sidebar_layout.addWidget(logo_container)

        # Separator
        sep = QFrame(sidebar)
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: rgba(255,255,255,0.06); max-height: 1px;")
        sep.setFixedHeight(1)
        sidebar_layout.addWidget(sep)
        sidebar_layout.addSpacing(8)

        # Nav buttons
        self._nav_buttons: list[SidebarButton] = []
        nav_items = [
            (PAGE_HOME, "🏠", "Home"),
            (PAGE_DOWNLOAD, "⬇", "Download"),
            (PAGE_MANAGER, "📋", "Manager"),
            (PAGE_HISTORY, "🕐", "History"),
            (PAGE_SETTINGS, "⚙", "Settings"),
            (PAGE_SUPPORT, "💬", "Support"),
        ]

        self._nav_button_group: list[SidebarButton] = []
        for idx, icon_text, label in nav_items:
            btn = SidebarButton(label, icon_text, sidebar)
            btn.clicked.connect(lambda checked, i=idx: self.switch_page(i))
            sidebar_layout.addWidget(btn)
            self._nav_buttons.append(btn)

        sidebar_layout.addStretch()

        # Bottom section: version + theme toggle
        bottom_widget = QWidget(sidebar)
        bottom_widget.setStyleSheet("background: transparent;")
        bottom_layout = QHBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(10, 8, 10, 0)
        bottom_layout.setSpacing(8)

        version_label = QLabel(f"v{__version__}", bottom_widget)
        version_label.setStyleSheet("color: rgba(255,255,255,0.25); font-size: 10px;")
        bottom_layout.addWidget(version_label)

        bottom_layout.addStretch()

        self._theme_toggle = ThemeToggleButton(bottom_widget)
        self._theme_toggle.clicked.connect(self._on_theme_toggle)
        bottom_layout.addWidget(self._theme_toggle)

        sidebar_layout.addWidget(bottom_widget)

        main_layout.addWidget(sidebar)

        # Main content area
        content = QWidget(central)
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self._stack = QStackedWidget(content)
        self._stack.setStyleSheet("background: transparent;")

        # Create pages
        self.home_page = HomePage(self._stack)
        self.download_page = DownloadPage(self._stack)
        self.manager_page = ManagerPage(self._stack)

        self.history_page = HistoryPage(self._stack)
        self.settings_page = SettingsPage(self._stack)
        self.support_page = SupportPage(self._stack)

        self._stack.addWidget(self.home_page)
        self._stack.addWidget(self.download_page)
        self._stack.addWidget(self.manager_page)
        self._stack.addWidget(self.history_page)
        self._stack.addWidget(self.settings_page)
        self._stack.addWidget(self.support_page)

        content_layout.addWidget(self._stack)
        main_layout.addWidget(content, 1)

        self.setCentralWidget(central)

    def _setup_menu(self) -> None:
        menubar = self.menuBar()
        menubar.setStyleSheet(
            """
            QMenuBar {
                background: rgba(15,15,30,0.95);
                border-bottom: 1px solid rgba(255,255,255,0.06);
                padding: 2px 8px;
                color: rgba(255,255,255,0.6);
                font-size: 12px;
            }
            QMenuBar::item:selected {
                background: rgba(255,255,255,0.08);
                border-radius: 6px;
            }
            QMenu {
                background: rgba(20,20,35,0.98);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 4px;
                color: white;
            }
            QMenu::item {
                padding: 6px 24px;
                border-radius: 6px;
            }
            QMenu::item:selected {
                background: rgba(99,102,241,0.3);
            }
            QMenu::separator {
                background: rgba(255,255,255,0.08);
                height: 1px;
                margin: 4px 8px;
            }
        """
        )

        # File menu
        file_menu = menubar.addMenu("&File")
        new_dl_act = QAction("New Download", self)
        new_dl_act.setShortcut(QKeySequence("Ctrl+N"))
        new_dl_act.triggered.connect(lambda: self.switch_page(PAGE_DOWNLOAD))
        file_menu.addAction(new_dl_act)

        file_menu.addSeparator()

        quit_act = QAction("Quit", self)
        quit_act.setShortcut(QKeySequence("Ctrl+Q"))
        quit_act.triggered.connect(self.close)
        file_menu.addAction(quit_act)

        # Edit menu
        edit_menu = menubar.addMenu("&Edit")
        prefs_act = QAction("Preferences", self)
        prefs_act.setShortcut(QKeySequence("Ctrl+,"))
        prefs_act.triggered.connect(lambda: self.switch_page(PAGE_SETTINGS))
        edit_menu.addAction(prefs_act)

        # View menu
        view_menu = menubar.addMenu("&View")
        for idx, name in [
            (PAGE_HOME, "Home"),
            (PAGE_DOWNLOAD, "Download"),
            (PAGE_MANAGER, "Manager"),
            (PAGE_HISTORY, "History"),
            (PAGE_SETTINGS, "Settings"),
            (PAGE_SUPPORT, "Support"),
        ]:
            act = QAction(name, self)
            act.triggered.connect(lambda checked, i=idx: self.switch_page(i))
            view_menu.addAction(act)

        view_menu.addSeparator()
        toggle_theme_act = QAction("Toggle Theme", self)
        toggle_theme_act.setShortcut(QKeySequence("Ctrl+T"))
        toggle_theme_act.triggered.connect(self._on_theme_toggle)
        view_menu.addAction(toggle_theme_act)

        # Help menu
        help_menu = menubar.addMenu("&Help")
        about_act = QAction("About MediaHub", self)
        about_act.triggered.connect(self._show_about)
        help_menu.addAction(about_act)

    def _setup_tray(self) -> None:
        self._tray_icon = QSystemTrayIcon(self)
        self._tray_icon.setToolTip("MediaHub Downloader")

        tray_menu = QMenu(self)
        tray_menu.setStyleSheet(
            """
            QMenu {
                background: rgba(20,20,35,0.98);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 4px;
                color: white;
            }
            QMenu::item { padding: 6px 24px; border-radius: 6px; }
            QMenu::item:selected { background: rgba(99,102,241,0.3); }
        """
        )

        show_act = QAction("Show/Hide", self)
        show_act.triggered.connect(self._toggle_visibility)
        tray_menu.addAction(show_act)

        tray_menu.addSeparator()

        quit_act = QAction("Quit", self)
        quit_act.triggered.connect(QApplication.instance().quit)
        tray_menu.addAction(quit_act)

        self._tray_icon.setContextMenu(tray_menu)
        self._tray_icon.activated.connect(self._on_tray_activated)
        tray_icon = self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon)
        self._tray_icon.setIcon(tray_icon)
        self._tray_icon.show()

    def _setup_shortcuts(self) -> None:
        shortcuts = {
            "Ctrl+H": (PAGE_HOME, "Home"),
            "Ctrl+D": (PAGE_DOWNLOAD, "Download"),
            "Ctrl+M": (PAGE_MANAGER, "Manager"),
            "Ctrl+R": (PAGE_HISTORY, "History"),
            "Ctrl+,": (PAGE_SETTINGS, "Settings"),
        }
        for keyseq, (page_idx, _) in shortcuts.items():
            sc = QShortcut(QKeySequence(keyseq), self)
            sc.activated.connect(lambda i=page_idx: self.switch_page(i))

    def _setup_timers(self) -> None:
        self._update_timer = QTimer(self)
        self._update_timer.setInterval(30000)
        self._update_timer.timeout.connect(self._on_update_check)
        self._update_timer.start()

    def _connect_signals(self) -> None:
        # HomePage -> DownloadPage
        self.home_page.url_analyzed.connect(self._on_url_analyzed)
        self.home_page.quick_download.connect(self._on_quick_download)

        # DownloadPage -> self
        self.download_page.url_analyzed.connect(self._on_download_page_analyzed)
        self.download_page.download_requested.connect(self.on_download_requested)
        self.download_page.add_to_queue.connect(self._on_add_to_queue)

        # ManagerPage -> self
        self.manager_page.pause_clicked.connect(self._on_pause)
        self.manager_page.resume_clicked.connect(self._on_resume)
        self.manager_page.cancel_clicked.connect(self._on_cancel)
        self.manager_page.retry_clicked.connect(self._on_retry)
        self.manager_page.open_folder_clicked.connect(self._on_open_folder)

    def _connect_queue_signals(self) -> None:
        self.queue.on_status_change(self._on_queue_status_change)

    def _on_queue_status_change(self, item: DownloadItem) -> None:
        data = {
            "status": item.status,
            "progress": item.progress,
            "speed": item.speed,
            "eta": item.eta,
            "file_path": item.file_path,
        }
        self.manager_page.update_item(item.id, data)

    def _on_url_analyzed(self, url: str) -> None:
        self.download_page.load_url(url)
        self.switch_page(PAGE_DOWNLOAD)
        QTimer.singleShot(100, lambda: self._do_extract(url))

    def _on_download_page_analyzed(self, url: str) -> None:
        self._do_extract(url)

    def _do_extract(self, url: str) -> None:
        try:
            info = self.downloader.extract_info(url)
            self.download_page.set_media_info(info)
        except Exception as e:
            self.download_page.set_error(f"{e}")

    def _on_quick_download(self, platform: str) -> None:
        self.download_page.url_input.setText(platform)
        self.switch_page(PAGE_DOWNLOAD)

    def _on_add_to_queue(self, url: str, format_id: str, options: dict) -> None:
        item = DownloadItem(
            url=url,
            format_id=format_id,
            output_path=options.get(
                "output_path", str(Path.home() / "Downloads" / "MediaHub")
            ),
        )
        self.queue.add(item)
        self.manager_page.add_item(item)
        self._connect_queue_signals()

    def _on_pause(self, item_id: str) -> None:
        self.queue.pause(item_id)

    def _on_resume(self, item_id: str) -> None:
        self.queue.resume(item_id)

    def _on_cancel(self, item_id: str) -> None:
        self.queue.cancel(item_id)
        self.manager_page.remove_item(item_id)

    def _on_retry(self, item_id: str) -> None:
        self.queue.retry(item_id)

    def _on_open_folder(self, item_id: str) -> None:
        item = self.queue.get(item_id)
        if item and item.file_path:
            path = Path(item.file_path).parent
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def _on_update_check(self) -> None:
        from mediahub.services.updater import UpdateService

        updater = UpdateService(current_version="2.0.0")
        result = updater.check()
        if result:
            self.show_notification(
                "Update Available",
                f"Version {result['version']} is available!",
            )

    def _on_theme_toggle(self) -> None:
        theme = self._theme_toggle.toggle()
        self.apply_theme(theme)

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._toggle_visibility()

    def _toggle_visibility(self) -> None:
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()
            self.activateWindow()

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "About MediaHub Downloader",
            f"MediaHub Downloader v{__version__}\n\n"
            "A modern, open-source media downloader.\n"
            "Free • Fast • Open Source\n\n"
            "Built with PyQt6",
        )

    def switch_page(self, index: int) -> None:
        if 0 <= index < self._stack.count():
            self._stack.setCurrentIndex(index)
            for i, btn in enumerate(self._nav_buttons):
                btn.setChecked(i == index)

    def apply_theme(self, theme: str) -> None:
        self._current_theme = theme
        self._theme_toggle.set_theme(theme)
        if theme == "dark":
            from mediahub.ui.themes.dark import get_dark_theme

            css = get_dark_theme()
        else:
            from mediahub.ui.themes.light import get_light_theme

            css = get_light_theme()
        self.setStyleSheet(css)

    def show_notification(self, title: str, message: str) -> None:
        if self._tray_icon and self._tray_icon.supportsMessages():
            self._tray_icon.showMessage(title, message, QIcon(), 5000)

    def on_download_requested(self, url: str, format_id: str, options: dict) -> None:
        item = DownloadItem(
            url=url,
            format_id=format_id,
            output_path=options.get(
                "output_path", str(Path.home() / "Downloads" / "MediaHub")
            ),
        )
        self.queue.add(item)
        self.manager_page.add_item(item)
        self._connect_queue_signals()
        self.switch_page(PAGE_MANAGER)

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._tray_icon and self._tray_icon.isVisible():
            self.hide()
            self.show_notification(
                "MediaHub Downloader",
                "Application minimized to tray. Click the tray icon to show.",
            )
            event.ignore()
        else:
            event.accept()
