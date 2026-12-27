import sys

import pytest

# Only test non-PyQt6 UI code if PyQt6 is not available
try:
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QApplication, QPushButton, QStackedWidget, QWidget

    HAS_PYQT6 = True
except ImportError:
    HAS_PYQT6 = False

pytestmark = pytest.mark.skipif(not HAS_PYQT6, reason="PyQt6 not available")


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    return app


class TestMainWindow:
    def test_create(self, qapp):
        from mediahub.ui.main_window import MainWindow

        window = MainWindow()
        assert window.windowTitle() == "MediaHub Downloader"
        assert window.minimumWidth() > 800
        assert window.minimumHeight() > 600

    def test_sidebar_buttons(self, qapp):
        from mediahub.ui.main_window import MainWindow

        window = MainWindow()
        sidebar = window.findChild(QWidget, "sidebar")
        assert sidebar is not None
        buttons = sidebar.findChildren(QPushButton)
        button_labels = [b.text() for b in buttons if b.text()]
        assert any("Home" in b for b in button_labels)
        assert any("Download" in b for b in button_labels)

    def test_stacked_widget(self, qapp):
        from mediahub.ui.main_window import MainWindow

        window = MainWindow()
        stack = window.findChild(QStackedWidget)
        assert stack is not None
        assert stack.count() >= 6  # Home, Download, Manager, History, Settings, Support

    def test_page_switch(self, qapp):
        from mediahub.ui.main_window import MainWindow

        window = MainWindow()
        stack = window.findChild(QStackedWidget)
        window.switch_page(1)
        assert stack.currentIndex() == 1
        window.switch_page(0)
        assert stack.currentIndex() == 0


class TestPages:
    def test_home_page(self, qapp):
        from mediahub.ui.pages.home_page import HomePage

        page = HomePage()
        assert page is not None

    def test_download_page(self, qapp):
        from mediahub.ui.pages.download_page import DownloadPage

        page = DownloadPage()
        assert page is not None

    def test_manager_page(self, qapp):
        from mediahub.ui.pages.manager_page import ManagerPage

        page = ManagerPage()
        assert page is not None

    def test_history_page(self, qapp):
        from mediahub.ui.pages.history_page import HistoryPage

        page = HistoryPage()
        assert page is not None

    def test_settings_page(self, qapp):
        from mediahub.ui.pages.settings_page import SettingsPage

        page = SettingsPage()
        assert page is not None

    def test_support_page(self, qapp):
        from mediahub.ui.pages.support_page import SupportPage

        page = SupportPage()
        assert page is not None


class TestTheme:
    def test_dark_theme_available(self, qapp):
        from mediahub.ui.themes.dark import get_dark_theme

        css = get_dark_theme()
        assert len(css) > 100
        assert "#0a0a0f" in css or "#0b0f19" in css

    def test_light_theme_available(self, qapp):
        from mediahub.ui.themes.light import get_light_theme

        css = get_light_theme()
        assert len(css) > 100
        assert "#f5f6fa" in css or "#ffffff" in css
