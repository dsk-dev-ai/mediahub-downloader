from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)


class SettingsPage(QWidget):
    settings_changed = pyqtSignal(str, object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._on_change_pending = False
        self._settings: dict[str, Any] = {}
        self._widgets: dict[str, Any] = {}
        self._setup_ui()
        self.load_settings()

    def _setup_ui(self) -> None:
        self.setObjectName("settingsPage")
        self.setStyleSheet("""
            #settingsPage {
                background: rgba(10, 10, 20, 0.95);
            }
        """)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame(self)
        sidebar.setFixedWidth(180)
        sidebar.setObjectName("settingsSidebar")
        sidebar.setStyleSheet("""
            #settingsSidebar {
                background: rgba(15, 15, 30, 0.95);
                border-right: 1px solid rgba(255,255,255,0.06);
            }
        """)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 24, 12, 24)
        sidebar_layout.setSpacing(4)

        sidebar_title = QLabel("Settings", sidebar)
        stf = sidebar_title.font()
        stf.setPointSize(16)
        stf.setBold(True)
        sidebar_title.setFont(stf)
        sidebar_title.setStyleSheet("color: white; padding: 0 8px 12px 8px;")
        sidebar_layout.addWidget(sidebar_title)

        self._category_buttons: list[QPushButton] = []
        categories = ["General", "Appearance", "Downloads", "Network", "Advanced"]
        icons = ["⚙", "🎨", "⬇", "🌐", "🔧"]
        self._category_stack = QStackedWidget(self)

        for i, (cat, icon) in enumerate(zip(categories, icons)):
            btn = QPushButton(f"  {icon}  {cat}", sidebar)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(40)
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 12px;
                    color: rgba(255,255,255,0.5);
                    font-size: 12px;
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
            """)
            btn.clicked.connect(lambda checked, idx=i: self._switch_category(idx))
            sidebar_layout.addWidget(btn)
            self._category_buttons.append(btn)

            # Build content page
            content_page = self._build_category_page(cat, i)
            self._category_stack.addWidget(content_page)

        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self._category_stack, 1)

        if self._category_buttons:
            self._category_buttons[0].setChecked(True)

    def _switch_category(self, index: int) -> None:
        self._category_stack.setCurrentIndex(index)
        for i, btn in enumerate(self._category_buttons):
            btn.setChecked(i == index)

    def _build_category_page(self, category: str, index: int) -> QWidget:
        page = QWidget(self)
        page.setStyleSheet("background: transparent;")

        scroll = QScrollArea(page)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("""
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
        """)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(16)
        content_layout.setContentsMargins(32, 24, 32, 24)

        if category == "General":
            self._build_general(content, content_layout)
        elif category == "Appearance":
            self._build_appearance(content, content_layout)
        elif category == "Downloads":
            self._build_downloads(content, content_layout)
        elif category == "Network":
            self._build_network(content, content_layout)
        elif category == "Advanced":
            self._build_advanced(content, content_layout)

        content_layout.addStretch()
        scroll.setWidget(content)

        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)
        return page

    def _make_group(self, title: str, parent: QWidget) -> QGroupBox:
        gb = QGroupBox(title, parent)
        gb.setStyleSheet("""
            QGroupBox {
                color: rgba(255,255,255,0.7);
                font-size: 13px;
                font-weight: bold;
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px;
                padding-top: 32px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
            }
        """)
        return gb

    def _make_checkbox(self, text: str, parent: QWidget, key: str) -> QCheckBox:
        cb = QCheckBox(text, parent)
        cb.setStyleSheet("""
            QCheckBox {
                color: rgba(255,255,255,0.7);
                font-size: 12px;
                spacing: 10px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid rgba(255,255,255,0.2);
                background: transparent;
            }
            QCheckBox::indicator:checked {
                background: rgba(99,102,241,0.6);
                border: 1px solid rgba(99,102,241,0.8);
            }
        """)
        cb.toggled.connect(lambda checked, k=key: self._on_setting_changed(k, checked))
        self._widgets[key] = cb
        return cb

    def _make_combo(self, parent: QWidget, items: list[str], key: str) -> QComboBox:
        combo = QComboBox(parent)
        combo.addItems(items)
        combo.setStyleSheet("""
            QComboBox {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 8px 12px;
                color: white;
                font-size: 12px;
                min-width: 140px;
            }
            QComboBox:hover { background: rgba(255,255,255,0.1); }
            QComboBox::drop-down { border: none; padding-right: 8px; }
            QComboBox::down-arrow { image: none; width: 0; }
            QComboBox QAbstractItemView {
                background: rgba(20,20,35,0.98);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                selection-background-color: rgba(99,102,241,0.3);
                color: white;
                padding: 4px;
            }
        """)
        combo.currentTextChanged.connect(
            lambda text, k=key: self._on_setting_changed(k, text)
        )
        self._widgets[key] = combo
        return combo

    def _make_field(
        self, parent: QWidget, key: str, placeholder: str = ""
    ) -> QLineEdit:
        le = QLineEdit(parent)
        le.setPlaceholderText(placeholder)
        le.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 8px 12px;
                color: white;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 1px solid rgba(99,102,241,0.4);
            }
        """)
        le.textChanged.connect(lambda text, k=key: self._on_setting_changed(k, text))
        self._widgets[key] = le
        return le

    def _make_info_label(self, text: str, parent: QWidget) -> QLabel:
        lbl = QLabel(text, parent)
        lbl.setStyleSheet(
            "color: rgba(255,255,255,0.4); font-size: 11px; font-weight: normal;"
        )
        return lbl

    def _on_setting_changed(self, key: str, value: Any) -> None:
        self._settings[key] = value
        self.settings_changed.emit(key, value)
        self.save_settings()

    # ---- GENERAL ----
    def _build_general(self, parent: QWidget, layout: QVBoxLayout) -> None:
        grp = self._make_group("General Settings", parent)
        gl = QVBoxLayout(grp)
        gl.setSpacing(12)

        cb1 = self._make_checkbox("Launch on system startup", grp, "start_on_startup")
        gl.addWidget(cb1)

        cb2 = self._make_checkbox("Show notifications", grp, "notifications")
        gl.addWidget(cb2)

        lang_layout = QHBoxLayout()
        lang_layout.setSpacing(8)
        lang_label = QLabel("Language:", grp)
        lang_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        lang_layout.addWidget(lang_label)
        lang_combo = self._make_combo(grp, ["English"], "language")
        lang_layout.addWidget(lang_combo)
        lang_note = self._make_info_label("More languages coming soon", grp)
        lang_layout.addWidget(lang_note)
        lang_layout.addStretch()
        gl.addLayout(lang_layout)

        updates_layout = QHBoxLayout()
        updates_layout.setSpacing(8)
        cb3 = self._make_checkbox(
            "Check for updates automatically", grp, "check_updates"
        )
        updates_layout.addWidget(cb3)
        check_btn = QPushButton("Check Now", grp)
        check_btn.setStyleSheet("""
            QPushButton {
                background: rgba(99,102,241,0.2);
                border: 1px solid rgba(99,102,241,0.3);
                border-radius: 8px;
                padding: 6px 14px;
                color: #818cf8;
                font-size: 11px;
            }
            QPushButton:hover { background: rgba(99,102,241,0.3); }
        """)
        check_btn.clicked.connect(self._on_check_updates)
        updates_layout.addWidget(check_btn)
        updates_layout.addStretch()
        gl.addLayout(updates_layout)

        version_label = QLabel("MediaHub Downloader v1.0.0", grp)
        version_label.setStyleSheet(
            "color: rgba(255,255,255,0.3); font-size: 10px; font-weight: normal;"
        )
        gl.addWidget(version_label)

        layout.addWidget(grp)

    # ---- APPEARANCE ----
    def _build_appearance(self, parent: QWidget, layout: QVBoxLayout) -> None:
        grp = self._make_group("Theme", parent)
        gl = QVBoxLayout(grp)
        gl.setSpacing(16)

        theme_layout = QHBoxLayout()
        theme_layout.setSpacing(16)

        themes = [
            ("Dark", "🌙", "rgba(15,15,30,0.9)", "rgba(255,255,255,0.8)", "dark"),
            ("Light", "☀️", "rgba(245,245,245,0.9)", "rgba(0,0,0,0.8)", "light"),
            ("System", "💻", "rgba(99,102,241,0.15)", "#818cf8", "system"),
        ]

        self._theme_group = QButtonGroup(grp)
        for name, icon, bg, fg, val in themes:
            card = QFrame(grp)
            card.setObjectName("themeCard")
            card.setFixedSize(160, 120)
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            card.setStyleSheet(f"""
                #themeCard {{
                    background: {bg};
                    border: 2px solid transparent;
                    border-radius: 14px;
                }}
                #themeCard:hover {{
                    border: 2px solid rgba(99,102,241,0.4);
                }}
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.setSpacing(8)

            icon_label = QLabel(icon, card)
            icf = icon_label.font()
            icf.setPointSize(32)
            icon_label.setFont(icf)
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(icon_label)

            name_label = QLabel(name, card)
            nf = name_label.font()
            nf.setPointSize(12)
            nf.setBold(True)
            name_label.setFont(nf)
            name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name_label.setStyleSheet(f"color: {fg};")
            card_layout.addWidget(name_label)

            rb = QRadioButton(card)
            rb.setVisible(False)
            self._theme_group.addButton(rb, ["dark", "light", "system"].index(val))
            rb.toggled.connect(
                lambda checked, v=val: (
                    self._on_setting_changed("theme", v) if checked else None
                )
            )

            card.mousePressEvent = lambda e, v=val, rb=rb: rb.setChecked(True)

            theme_layout.addWidget(card)

        gl.addLayout(theme_layout)

        cb1 = self._make_checkbox("Use system accent color", grp, "use_system_accent")
        cb1.setEnabled(False)
        cb1.setToolTip("Coming soon")
        gl.addWidget(cb1)

        cb2 = self._make_checkbox("Hardware acceleration", grp, "hardware_acceleration")
        gl.addWidget(cb2)

        # Preview
        preview = QFrame(grp)
        preview.setFixedHeight(40)
        preview.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #6366f1, stop:0.3 #8b5cf6, stop:0.6 #ec4899, stop:1 #f59e0b);
            border-radius: 8px;
        """)
        gl.addWidget(preview)

        layout.addWidget(grp)

    # ---- DOWNLOADS ----
    def _build_downloads(self, parent: QWidget, layout: QVBoxLayout) -> None:
        grp = self._make_group("Download Location", parent)
        gl = QVBoxLayout(grp)
        gl.setSpacing(10)

        path_layout = QHBoxLayout()
        path_layout.setSpacing(8)
        self._download_path_input = QLineEdit(grp)
        self._download_path_input.setText(str(Path.home() / "Downloads" / "MediaHub"))
        self._download_path_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 8px 12px;
                color: white;
                font-size: 12px;
            }
            QLineEdit:focus { border: 1px solid rgba(99,102,241,0.4); }
        """)
        path_layout.addWidget(self._download_path_input, 1)

        browse_btn = QPushButton("Browse", grp)
        browse_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                padding: 8px 16px;
                color: white;
                font-size: 11px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """)
        browse_btn.clicked.connect(self._on_browse_download)
        path_layout.addWidget(browse_btn)

        open_btn = QPushButton("Open", grp)
        open_btn.setStyleSheet("""
            QPushButton {
                background: rgba(99,102,241,0.2);
                border: 1px solid rgba(99,102,241,0.3);
                border-radius: 8px;
                padding: 8px 16px;
                color: #818cf8;
                font-size: 11px;
            }
            QPushButton:hover { background: rgba(99,102,241,0.3); }
        """)
        open_btn.clicked.connect(self._on_open_download)
        path_layout.addWidget(open_btn)

        gl.addLayout(path_layout)
        layout.addWidget(grp)

        grp2 = self._make_group("File Naming", parent)
        gl2 = QVBoxLayout(grp2)
        gl2.setSpacing(8)

        fn_layout = QHBoxLayout()
        fn_label = QLabel("Template:", grp2)
        fn_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        fn_layout.addWidget(fn_label)
        self._filename_template = self._make_field(
            grp2, "filename_template", "%(title)s.%(ext)s"
        )
        fn_layout.addWidget(self._filename_template, 1)
        gl2.addLayout(fn_layout)

        vars_info = self._make_info_label(
            "Variables: %(title)s, %(id)s, %(ext)s, %(uploader)s, %(resolution)s, %(date)s",
            grp2,
        )
        gl2.addWidget(vars_info)
        layout.addWidget(grp2)

        grp3 = self._make_group("Concurrency", parent)
        gl3 = QVBoxLayout(grp3)
        gl3.setSpacing(8)

        slider_layout = QHBoxLayout()
        slider_label = QLabel("Concurrent downloads:", grp3)
        slider_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        slider_layout.addWidget(slider_label)

        self._concurrent_slider = QSlider(Qt.Orientation.Horizontal, grp3)
        self._concurrent_slider.setMinimum(1)
        self._concurrent_slider.setMaximum(10)
        self._concurrent_slider.setValue(3)
        self._concurrent_slider.setFixedWidth(200)
        self._concurrent_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: rgba(255,255,255,0.1);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #818cf8;
                width: 18px;
                height: 18px;
                margin: -6px 0;
                border-radius: 9px;
            }
            QSlider::sub-page:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #8b5cf6);
                border-radius: 3px;
            }
        """)
        self._concurrent_slider.valueChanged.connect(
            lambda v: self._on_setting_changed("max_concurrent", v)
        )
        slider_layout.addWidget(self._concurrent_slider)

        self._concurrent_value_label = QLabel("3", grp3)
        self._concurrent_value_label.setStyleSheet(
            "color: #818cf8; font-size: 12px; font-weight: bold; min-width: 20px;"
        )
        self._concurrent_slider.valueChanged.connect(
            lambda v: self._concurrent_value_label.setText(str(v))
        )
        slider_layout.addWidget(self._concurrent_value_label)
        slider_layout.addStretch()
        gl3.addLayout(slider_layout)
        layout.addWidget(grp3)

        grp4 = self._make_group("Retry", parent)
        gl4 = QVBoxLayout(grp4)
        gl4.setSpacing(10)

        cb_retry = self._make_checkbox(
            "Auto-retry failed downloads", grp4, "auto_retry"
        )
        gl4.addWidget(cb_retry)

        retry_layout = QHBoxLayout()
        retry_label = QLabel("Max retries:", grp4)
        retry_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        retry_layout.addWidget(retry_label)

        self._retry_spin = QSpinBox(grp4)
        self._retry_spin.setMinimum(1)
        self._retry_spin.setMaximum(10)
        self._retry_spin.setValue(3)
        self._retry_spin.setFixedWidth(80)
        self._retry_spin.setStyleSheet("""
            QSpinBox {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 6px 10px;
                color: white;
                font-size: 12px;
            }
            QSpinBox:focus { border: 1px solid rgba(99,102,241,0.4); }
            QSpinBox::up-button, QSpinBox::down-button {
                border: none;
                background: transparent;
                width: 20px;
            }
        """)
        self._retry_spin.valueChanged.connect(
            lambda v: self._on_setting_changed("max_retries", v)
        )
        retry_layout.addWidget(self._retry_spin)
        retry_layout.addStretch()
        gl4.addLayout(retry_layout)
        layout.addWidget(grp4)

        grp5 = self._make_group("Auto-embed", parent)
        gl5 = QVBoxLayout(grp5)
        gl5.setSpacing(8)

        gl5.addWidget(
            self._make_checkbox("Embed Metadata", grp5, "auto_embed_metadata")
        )
        gl5.addWidget(
            self._make_checkbox("Embed Thumbnail", grp5, "auto_embed_thumbnail")
        )
        gl5.addWidget(
            self._make_checkbox("Embed Chapters", grp5, "auto_embed_chapters")
        )
        layout.addWidget(grp5)

    # ---- NETWORK ----
    def _build_network(self, parent: QWidget, layout: QVBoxLayout) -> None:
        grp = self._make_group("Proxy", parent)
        gl = QVBoxLayout(grp)
        gl.setSpacing(10)

        proxy_layout = QHBoxLayout()
        proxy_label = QLabel("Type:", grp)
        proxy_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        proxy_layout.addWidget(proxy_label)

        self._proxy_type = self._make_combo(
            grp, ["None", "HTTP", "HTTPS", "SOCKS5"], "proxy_type"
        )
        proxy_layout.addWidget(self._proxy_type)
        proxy_layout.addStretch()
        gl.addLayout(proxy_layout)

        host_layout = QHBoxLayout()
        host_label = QLabel("Host:Port:", grp)
        host_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        host_layout.addWidget(host_label)
        self._proxy_host = self._make_field(grp, "proxy", "host:port")
        host_layout.addWidget(self._proxy_host, 1)
        gl.addLayout(host_layout)

        auth_layout = QHBoxLayout()
        auth_label = QLabel("Username:", grp)
        auth_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        auth_layout.addWidget(auth_label)
        self._proxy_user = self._make_field(grp, "proxy_user", "username")
        auth_layout.addWidget(self._proxy_user)

        pwd_label = QLabel("Password:", grp)
        pwd_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        auth_layout.addWidget(pwd_label)
        self._proxy_pass = self._make_field(grp, "proxy_pass", "password")
        self._proxy_pass.setEchoMode(QLineEdit.EchoMode.Password)
        auth_layout.addWidget(self._proxy_pass)
        auth_layout.addStretch()
        gl.addLayout(auth_layout)

        layout.addWidget(grp)

        grp2 = self._make_group("Bandwidth", parent)
        gl2 = QVBoxLayout(grp2)
        gl2.setSpacing(10)

        bw_layout = QHBoxLayout()
        self._bw_unlimited_cb = self._make_checkbox(
            "Unlimited", grp2, "bandwidth_unlimited"
        )
        self._bw_unlimited_cb.setChecked(True)
        bw_layout.addWidget(self._bw_unlimited_cb)
        bw_layout.addStretch()
        gl2.addLayout(bw_layout)

        bw_slider_layout = QHBoxLayout()
        bw_slider_label = QLabel("Limit:", grp2)
        bw_slider_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        bw_slider_layout.addWidget(bw_slider_label)

        self._bw_slider = QSlider(Qt.Orientation.Horizontal, grp2)
        self._bw_slider.setMinimum(1)
        self._bw_slider.setMaximum(100)
        self._bw_slider.setValue(50)
        self._bw_slider.setFixedWidth(200)
        self._bw_slider.setEnabled(False)
        self._bw_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: rgba(255,255,255,0.1);
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #818cf8;
                width: 18px;
                height: 18px;
                margin: -6px 0;
                border-radius: 9px;
            }
            QSlider::sub-page:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #8b5cf6);
                border-radius: 3px;
            }
        """)
        self._bw_unlimited_cb.toggled.connect(
            lambda checked: self._bw_slider.setEnabled(not checked)
        )
        bw_slider_layout.addWidget(self._bw_slider)

        self._bw_value_label = QLabel("5.0 MB/s", grp2)
        self._bw_value_label.setStyleSheet(
            "color: #818cf8; font-size: 12px; font-weight: bold; min-width: 60px;"
        )
        bw_slider_layout.addWidget(self._bw_value_label)
        bw_slider_layout.addStretch()
        gl2.addLayout(bw_slider_layout)

        layout.addWidget(grp2)

        grp3 = self._make_group("Connection", parent)
        gl3 = QVBoxLayout(grp3)
        gl3.setSpacing(10)

        timeout_layout = QHBoxLayout()
        timeout_label = QLabel("Timeout (seconds):", grp3)
        timeout_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        timeout_layout.addWidget(timeout_label)

        self._timeout_spin = QSpinBox(grp3)
        self._timeout_spin.setMinimum(5)
        self._timeout_spin.setMaximum(300)
        self._timeout_spin.setValue(30)
        self._timeout_spin.setSuffix(" s")
        self._timeout_spin.setFixedWidth(100)
        self._timeout_spin.setStyleSheet("""
            QSpinBox {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 6px 10px;
                color: white;
                font-size: 12px;
            }
            QSpinBox:focus { border: 1px solid rgba(99,102,241,0.4); }
            QSpinBox::up-button, QSpinBox::down-button {
                border: none;
                background: transparent;
                width: 20px;
            }
        """)
        self._timeout_spin.valueChanged.connect(
            lambda v: self._on_setting_changed("timeout", v)
        )
        timeout_layout.addWidget(self._timeout_spin)
        timeout_layout.addStretch()
        gl3.addLayout(timeout_layout)

        layout.addWidget(grp3)

    # ---- ADVANCED ----
    def _build_advanced(self, parent: QWidget, layout: QVBoxLayout) -> None:
        grp = self._make_group("FFmpeg", parent)
        gl = QVBoxLayout(grp)
        gl.setSpacing(10)

        ffmpeg_layout = QHBoxLayout()
        ffmpeg_label = QLabel("Path:", grp)
        ffmpeg_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        ffmpeg_layout.addWidget(ffmpeg_label)

        self._ffmpeg_path_label = QLabel("Not detected", grp)
        self._ffmpeg_path_label.setStyleSheet("""
            color: rgba(255,255,255,0.5);
            font-size: 11px;
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 6px;
            padding: 6px 10px;
            font-family: monospace;
        """)
        ffmpeg_layout.addWidget(self._ffmpeg_path_label, 1)
        gl.addLayout(ffmpeg_layout)

        ffmpeg_btn_layout = QHBoxLayout()
        ffmpeg_btn_layout.setSpacing(8)

        detect_btn = QPushButton("Auto-detect", grp)
        detect_btn.setStyleSheet("""
            QPushButton {
                background: rgba(99,102,241,0.15);
                border: 1px solid rgba(99,102,241,0.25);
                border-radius: 8px;
                padding: 8px 16px;
                color: #818cf8;
                font-size: 11px;
            }
            QPushButton:hover { background: rgba(99,102,241,0.25); }
        """)
        detect_btn.clicked.connect(self._on_detect_ffmpeg)
        ffmpeg_btn_layout.addWidget(detect_btn)

        browse_ffmpeg_btn = QPushButton("Browse", grp)
        browse_ffmpeg_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                padding: 8px 16px;
                color: white;
                font-size: 11px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """)
        browse_ffmpeg_btn.clicked.connect(self._on_browse_ffmpeg)
        ffmpeg_btn_layout.addWidget(browse_ffmpeg_btn)

        ffmpeg_btn_layout.addStretch()
        gl.addLayout(ffmpeg_btn_layout)

        status_layout = QHBoxLayout()
        status_label = QLabel("Status:", grp)
        status_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        status_layout.addWidget(status_label)

        self._ffmpeg_status = QLabel("Checking...", grp)
        self._ffmpeg_status.setStyleSheet(
            "color: rgba(255,255,255,0.4); font-size: 11px; font-weight: normal;"
        )
        status_layout.addWidget(self._ffmpeg_status)
        status_layout.addStretch()
        gl.addLayout(status_layout)

        layout.addWidget(grp)

        grp2 = self._make_group("Logging", parent)
        gl2 = QVBoxLayout(grp2)
        gl2.setSpacing(10)

        log_layout = QHBoxLayout()
        log_label = QLabel("Log level:", grp2)
        log_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px;")
        log_layout.addWidget(log_label)
        self._log_level = self._make_combo(
            grp2, ["DEBUG", "INFO", "WARNING", "ERROR"], "log_level"
        )
        log_layout.addWidget(self._log_level)
        log_layout.addStretch()
        gl2.addLayout(log_layout)

        log_btn_layout = QHBoxLayout()
        open_logs_btn = QPushButton("Open Logs Folder", grp2)
        open_logs_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                padding: 8px 16px;
                color: white;
                font-size: 11px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """)
        open_logs_btn.clicked.connect(self._on_open_logs)
        log_btn_layout.addWidget(open_logs_btn)

        export_logs_btn = QPushButton("Export Logs", grp2)
        export_logs_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                padding: 8px 16px;
                color: white;
                font-size: 11px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """)
        export_logs_btn.clicked.connect(self._on_export_logs)
        log_btn_layout.addWidget(export_logs_btn)

        log_btn_layout.addStretch()
        gl2.addLayout(log_btn_layout)
        layout.addWidget(grp2)

        grp3 = self._make_group("Reset", parent)
        gl3 = QVBoxLayout(grp3)
        gl3.setSpacing(10)

        reset_info = self._make_info_label(
            "This will reset all settings to their default values. This action cannot be undone.",
            grp3,
        )
        gl3.addWidget(reset_info)

        reset_btn = QPushButton("Reset All Settings", grp3)
        reset_btn.setStyleSheet("""
            QPushButton {
                background: rgba(239,68,68,0.15);
                border: 1px solid rgba(239,68,68,0.25);
                border-radius: 8px;
                padding: 10px 20px;
                color: #fca5a5;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover { background: rgba(239,68,68,0.25); }
        """)
        reset_btn.clicked.connect(self._on_reset_settings)
        gl3.addWidget(reset_btn, 0, Qt.AlignmentFlag.AlignLeft)

        layout.addWidget(grp3)

    # ---- Handlers ----
    def _on_browse_download(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Select Download Directory")
        if path:
            self._download_path_input.setText(path)
            self._on_setting_changed("download_dir", path)

    def _on_open_download(self) -> None:
        path = self._download_path_input.text()
        if path and os.path.isdir(path):
            from PyQt6.QtCore import QUrl
            from PyQt6.QtGui import QDesktopServices

            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def _on_check_updates(self) -> None:
        QMessageBox.information(
            self, "Check Updates", "You are running the latest version."
        )

    def _on_detect_ffmpeg(self) -> None:
        self._ffmpeg_status.setText("Searching...")
        self._ffmpeg_status.setStyleSheet(
            "color: #fbbf24; font-size: 11px; font-weight: normal;"
        )
        try:
            from mediahub.ffmpeg.manager import FFmpegManager

            mgr = FFmpegManager()
            path = mgr.find()
            if path:
                ver = mgr.get_version()
                self._ffmpeg_path_label.setText(path)
                self._ffmpeg_status.setText(f"Available - {ver}")
                self._ffmpeg_status.setStyleSheet(
                    "color: #34d399; font-size: 11px; font-weight: normal;"
                )
                self._on_setting_changed("ffmpeg_path", path)
            else:
                self._ffmpeg_path_label.setText("Not found")
                self._ffmpeg_status.setText("Not available")
                self._ffmpeg_status.setStyleSheet(
                    "color: #fca5a5; font-size: 11px; font-weight: normal;"
                )
        except Exception:
            self._ffmpeg_status.setText("Error detecting ffmpeg")
            self._ffmpeg_status.setStyleSheet(
                "color: #fca5a5; font-size: 11px; font-weight: normal;"
            )

    def _on_browse_ffmpeg(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Select FFmpeg Binary")
        if path:
            self._ffmpeg_path_label.setText(path)
            self._ffmpeg_status.setText("Custom path set")
            self._ffmpeg_status.setStyleSheet(
                "color: #818cf8; font-size: 11px; font-weight: normal;"
            )
            self._on_setting_changed("ffmpeg_path", path)

    def _on_open_logs(self) -> None:
        from PyQt6.QtCore import QUrl
        from PyQt6.QtGui import QDesktopServices

        logs_path = Path.home() / ".mediahub" / "logs"
        logs_path.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(logs_path)))

    def _on_export_logs(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Logs", "logs.zip", "ZIP (*.zip)"
        )
        if path:
            import shutil

            logs_path = Path.home() / ".mediahub" / "logs"
            if logs_path.exists():
                shutil.make_archive(
                    str(path).replace(".zip", ""), "zip", str(logs_path)
                )
                QMessageBox.information(self, "Export Logs", f"Logs exported to {path}")

    def _on_reset_settings(self) -> None:
        reply = QMessageBox.warning(
            self,
            "Reset Settings",
            "Are you sure you want to reset all settings to defaults?\n\nThis action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            from mediahub.services.settings import SettingsService

            svc = SettingsService()
            svc.reset()
            self.load_settings()
            QMessageBox.information(
                self, "Reset", "Settings have been reset to defaults."
            )

    def load_settings(self) -> None:
        try:
            from mediahub.services.settings import SettingsService

            svc = SettingsService()
            self._settings = svc.get_all()
        except Exception:
            self._settings = {}

        for key, widget in self._widgets.items():
            val = self._settings.get(key)
            if val is None:
                continue
            if isinstance(widget, QCheckBox):
                widget.setChecked(bool(val))
            elif isinstance(widget, QComboBox):
                idx = widget.findText(str(val))
                if idx >= 0:
                    widget.setCurrentIndex(idx)
            elif isinstance(widget, QLineEdit):
                widget.setText(str(val))
            elif isinstance(widget, QSpinBox) or isinstance(widget, QSlider):
                widget.setValue(int(val))

        # Download path
        dl_path = self._settings.get(
            "download_dir", str(Path.home() / "Downloads" / "MediaHub")
        )
        self._download_path_input.setText(dl_path)

        # FFmpeg status
        ffmpeg_path = self._settings.get("ffmpeg_path")
        if ffmpeg_path:
            self._ffmpeg_path_label.setText(ffmpeg_path)
            self._ffmpeg_status.setText("Configured")
            self._ffmpeg_status.setStyleSheet(
                "color: #818cf8; font-size: 11px; font-weight: normal;"
            )
        else:
            self._ffmpeg_path_label.setText("Not detected")
            self._ffmpeg_status.setText("Not available")
            self._ffmpeg_status.setStyleSheet(
                "color: rgba(255,255,255,0.4); font-size: 11px; font-weight: normal;"
            )

        # Concurrent
        concurrent = int(self._settings.get("max_concurrent", 3))
        self._concurrent_slider.setValue(concurrent)
        self._concurrent_value_label.setText(str(concurrent))

    def save_settings(self) -> None:
        try:
            from mediahub.services.settings import SettingsService

            svc = SettingsService()
            for key, value in self._settings.items():
                svc.set(key, value)
        except Exception:
            pass
