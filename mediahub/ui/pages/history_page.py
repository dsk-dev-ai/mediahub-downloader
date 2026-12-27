from __future__ import annotations

import csv
import json
from datetime import UTC, datetime
from typing import Any

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import (
    QColor,
)
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from mediahub.services.history import HistoryService


def _format_size(size: int) -> str:
    if size >= 1_073_741_824:
        return f"{size / 1_073_741_824:.1f} GiB"
    if size >= 1_048_576:
        return f"{size / 1_048_576:.1f} MiB"
    if size >= 1_024:
        return f"{size / 1_024:.1f} KiB"
    return f"{size} B"


def _format_date(iso_str: str) -> str:
    if not iso_str:
        return ""
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return iso_str[:10] if iso_str else ""


_STATUS_COLORS = {
    "completed": "#34d399",
    "failed": "#fca5a5",
    "cancelled": "#fbbf24",
    "downloading": "#818cf8",
    "queued": "rgba(255,255,255,0.5)",
    "paused": "#fbbf24",
}

_STATUS_ICONS = {
    "completed": "✅",
    "failed": "❌",
    "cancelled": "⚠️",
    "downloading": "⬇",
    "queued": "⏳",
    "paused": "⏸",
}


class HistoryPage(QWidget):
    re_download = pyqtSignal(str, str, dict)
    open_folder = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._history_service = HistoryService()
        self._entries: list[dict[str, Any]] = []
        self._filtered_entries: list[dict[str, Any]] = []
        self._page_size = 25
        self._current_page = 0
        self._search_text = ""
        self._filter_mode = "All"
        self._sort_mode = "Date (newest)"
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setObjectName("historyPage")
        self.setStyleSheet("""
            #historyPage {
                background: rgba(10, 10, 20, 0.95);
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(12)

        # Stats bar
        self._stats_label = QLabel("Total: 0 downloads \u2022 0 B \u2022 0 sites", self)
        sf = self._stats_label.font()
        sf.setPointSize(11)
        sf.setBold(True)
        self._stats_label.setFont(sf)
        self._stats_label.setStyleSheet("color: rgba(255,255,255,0.6); padding: 4px 0;")
        main_layout.addWidget(self._stats_label)

        # Toolbar
        toolbar = QFrame(self)
        toolbar.setStyleSheet("""
            QFrame {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 12px;
                padding: 8px;
            }
        """)
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setSpacing(8)
        toolbar_layout.setContentsMargins(12, 6, 12, 6)

        # Search bar
        self._search_input = QLineEdit(toolbar)
        self._search_input.setPlaceholderText("\U0001f50d Search history...")
        self._search_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 8px 12px;
                color: white;
                font-size: 12px;
                min-width: 200px;
            }
            QLineEdit:focus {
                border: 1px solid rgba(99,102,241,0.4);
            }
        """)
        self._search_input.textChanged.connect(self._on_search)
        toolbar_layout.addWidget(self._search_input)

        # Filter dropdown
        self._filter_combo = QComboBox(toolbar)
        self._filter_combo.addItems(
            [
                "All",
                "Today",
                "This Week",
                "This Month",
                "Completed",
                "Failed",
                "Cancelled",
            ]
        )
        self._filter_combo.setStyleSheet("""
            QComboBox {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 8px 12px;
                color: white;
                font-size: 11px;
                min-width: 120px;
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
        self._filter_combo.currentTextChanged.connect(self._on_filter_changed)
        toolbar_layout.addWidget(self._filter_combo)

        # Sort selector
        self._sort_combo = QComboBox(toolbar)
        self._sort_combo.addItems(["Date (newest)", "Date (oldest)", "Title", "Size"])
        self._sort_combo.setStyleSheet("""
            QComboBox {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 8px 12px;
                color: white;
                font-size: 11px;
                min-width: 130px;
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
        self._sort_combo.currentTextChanged.connect(self._on_sort_changed)
        toolbar_layout.addWidget(self._sort_combo)

        toolbar_layout.addStretch()

        # Toolbar buttons
        self._clear_all_btn = self._make_tool_btn(
            "Clear All", "rgba(239,68,68,0.15)", "#fca5a5"
        )
        self._clear_all_btn.clicked.connect(self._on_clear_all)
        toolbar_layout.addWidget(self._clear_all_btn)

        self._export_csv_btn = self._make_tool_btn(
            "Export CSV", "rgba(255,255,255,0.06)", "rgba(255,255,255,0.7)"
        )
        self._export_csv_btn.clicked.connect(lambda: self._on_export("csv"))
        toolbar_layout.addWidget(self._export_csv_btn)

        self._export_json_btn = self._make_tool_btn(
            "Export JSON", "rgba(255,255,255,0.06)", "rgba(255,255,255,0.7)"
        )
        self._export_json_btn.clicked.connect(lambda: self._on_export("json"))
        toolbar_layout.addWidget(self._export_json_btn)

        self._delete_selected_btn = self._make_tool_btn(
            "Delete Selected", "rgba(239,68,68,0.15)", "#fca5a5"
        )
        self._delete_selected_btn.clicked.connect(self._on_delete_selected)
        toolbar_layout.addWidget(self._delete_selected_btn)

        main_layout.addWidget(toolbar)

        # Table
        self._table = QTableWidget(self)
        self._table.setColumnCount(9)
        self._table.setHorizontalHeaderLabels(
            [
                "",
                "Title",
                "URL",
                "Format",
                "Quality",
                "Size",
                "Date",
                "Status",
                "Actions",
            ]
        )
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setAlternatingRowColors(True)
        self._table.setShowGrid(False)
        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._on_context_menu)
        self._table.itemDoubleClicked.connect(self._on_item_double_clicked)
        self._table.verticalHeader().setDefaultSectionSize(48)
        self._table.verticalHeader().setVisible(False)

        self._table.setStyleSheet("""
            QTableWidget {
                background: rgba(15,15,30,0.6);
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 12px;
                gridline-color: transparent;
                selection-background-color: rgba(99,102,241,0.2);
                selection-color: white;
                font-size: 12px;
            }
            QTableWidget::item {
                padding: 8px 12px;
                border-bottom: 1px solid rgba(255,255,255,0.04);
                color: rgba(255,255,255,0.8);
            }
            QTableWidget::item:selected {
                background: rgba(99,102,241,0.2);
                color: white;
            }
            QTableWidget::item:hover {
                background: rgba(255,255,255,0.04);
            }
            QHeaderView::section {
                background: rgba(20,20,35,0.95);
                color: rgba(255,255,255,0.5);
                border: none;
                border-bottom: 1px solid rgba(255,255,255,0.06);
                padding: 10px 12px;
                font-size: 11px;
                font-weight: bold;
            }
            QTableWidget::indicator {
                width: 16px;
                height: 16px;
                border-radius: 4px;
                border: 1px solid rgba(255,255,255,0.2);
                background: transparent;
            }
            QTableWidget::indicator:checked {
                background: rgba(99,102,241,0.6);
                border: 1px solid rgba(99,102,241,0.8);
            }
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

        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.Fixed)
        header.resizeSection(0, 48)
        header.resizeSection(8, 100)

        main_layout.addWidget(self._table, 1)

        # Bottom bar with pagination
        bottom_bar = QFrame(self)
        bottom_bar.setStyleSheet("""
            QFrame {
                background: rgba(255,255,255,0.03);
                border: 1px solid rgba(255,255,255,0.06);
                border-radius: 10px;
                padding: 6px 8px;
            }
        """)
        bottom_layout = QHBoxLayout(bottom_bar)
        bottom_layout.setContentsMargins(12, 6, 12, 6)
        bottom_layout.setSpacing(8)

        self._page_label = QLabel("Showing 0 of 0", bottom_bar)
        self._page_label.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 11px;")
        bottom_layout.addWidget(self._page_label)

        bottom_layout.addStretch()

        self._load_more_btn = QPushButton("Load More", bottom_bar)
        self._load_more_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 8px 16px;
                color: rgba(255,255,255,0.7);
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover { background: rgba(255,255,255,0.1); }
            QPushButton:disabled { opacity: 0.4; }
        """)
        self._load_more_btn.clicked.connect(self._on_load_more)
        bottom_layout.addWidget(self._load_more_btn)

        main_layout.addWidget(bottom_bar)

    def _make_tool_btn(self, text: str, bg: str, color: str) -> QPushButton:
        btn = QPushButton(text, self)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {bg};
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 8px;
                padding: 8px 14px;
                color: {color};
                font-size: 11px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: rgba(255,255,255,0.1);
            }}
        """)
        return btn

    def refresh(self) -> None:
        self._entries = self._history_service.get_all()
        self._apply_filters_and_sort()
        self._update_table()
        self._update_stats()

    def add_entry(self, entry: dict[str, Any]) -> None:
        self._entries.insert(0, entry)
        self.refresh()

    def clear(self) -> None:
        self._entries.clear()
        self.refresh()

    def export_data(self, path: str, fmt: str) -> None:
        entries = self._history_service.get_all()
        if not entries:
            return
        if fmt == "csv":
            with open(path, "w", newline="") as f:
                if entries:
                    writer = csv.DictWriter(f, fieldnames=list(entries[0].keys()))
                    writer.writeheader()
                    writer.writerows(entries)
        else:
            with open(path, "w") as f:
                json.dump(entries, f, indent=2)

    def load_entries(self, entries: list[dict[str, Any]]) -> None:
        self._entries = list(entries)
        self.refresh()

    def _on_search(self, text: str) -> None:
        self._search_text = text.lower().strip()
        self._current_page = 0
        self.refresh()

    def _on_filter_changed(self, mode: str) -> None:
        self._filter_mode = mode
        self._current_page = 0
        self.refresh()

    def _on_sort_changed(self, mode: str) -> None:
        self._sort_mode = mode
        self.refresh()

    def _on_load_more(self) -> None:
        self._current_page += 1
        self._update_table()

    def _on_clear_all(self) -> None:
        reply = QMessageBox.question(
            self,
            "Clear History",
            "Are you sure you want to clear all download history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._history_service.clear()
            self.clear()

    def _on_export(self, fmt: str) -> None:
        ext = f".{fmt}"
        path, _ = QFileDialog.getSaveFileName(
            self, f"Export as {fmt.upper()}", f"history{ext}", f"{fmt.upper()} (*{ext})"
        )
        if path:
            self.export_data(path, fmt)

    def _on_delete_selected(self) -> None:
        rows = set()
        for item in self._table.selectedItems():
            rows.add(item.row())
        if not rows:
            return
        reply = QMessageBox.question(
            self,
            "Delete Entries",
            f"Delete {len(rows)} selected entr{'y' if len(rows) == 1 else 'ies'}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            for row in sorted(rows, reverse=True):
                if row < len(self._filtered_entries):
                    entry = self._filtered_entries[row]
                    entry_id = entry.get("id", "")
                    if entry_id:
                        self._history_service.delete(entry_id)
                    self._entries = [
                        e for e in self._entries if e.get("id") != entry_id
                    ]
            self.refresh()

    def _on_context_menu(self, pos) -> None:
        item = self._table.itemAt(pos)
        if not item:
            return
        row = item.row()
        if row >= len(self._filtered_entries):
            return
        entry = self._filtered_entries[row]

        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background: rgba(20,20,35,0.98);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 4px;
                color: white;
            }
            QMenu::item {
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 12px;
            }
            QMenu::item:selected {
                background: rgba(99,102,241,0.3);
            }
            QMenu::separator {
                background: rgba(255,255,255,0.08);
                height: 1px;
                margin: 4px 8px;
            }
        """)

        re_dl = menu.addAction("\U0001f504 Re-download")
        re_dl.triggered.connect(lambda: self._on_re_download(entry))

        open_f = menu.addAction("\U0001f4c2 Open Folder")
        open_f.triggered.connect(lambda: self._on_open_folder(entry))

        copy_url = menu.addAction("\U0001f4cb Copy URL")
        copy_url.triggered.connect(lambda: self._on_copy_url(entry))

        menu.addSeparator()

        delete_act = menu.addAction("\u2716 Delete")
        delete_act.triggered.connect(lambda: self._on_delete_entry(entry))

        menu.exec(self._table.viewport().mapToGlobal(pos))

    def _on_item_double_clicked(self, item: QTableWidgetItem) -> None:
        row = item.row()
        if row < len(self._filtered_entries):
            self._show_detail_dialog(self._filtered_entries[row])

    def _on_re_download(self, entry: dict[str, Any]) -> None:
        self.re_download.emit(
            entry.get("url", ""),
            entry.get("format", ""),
            {},
        )

    def _on_open_folder(self, entry: dict[str, Any]) -> None:
        file_path = entry.get("file_path", "")
        if file_path:
            self.open_folder.emit(file_path)

    def _on_copy_url(self, entry: dict[str, Any]) -> None:
        clipboard = QApplication.clipboard()
        if clipboard:
            clipboard.setText(entry.get("url", ""))

    def _on_delete_entry(self, entry: dict[str, Any]) -> None:
        entry_id = entry.get("id", "")
        if entry_id:
            self._history_service.delete(entry_id)
        self._entries = [e for e in self._entries if e.get("id") != entry_id]
        self.refresh()

    def _show_detail_dialog(self, entry: dict[str, Any]) -> None:
        from PyQt6.QtWidgets import QDialog, QFormLayout

        dialog = QDialog(self)
        dialog.setWindowTitle("Download Details")
        dialog.setMinimumSize(500, 400)
        dialog.setStyleSheet("""
            QDialog {
                background: rgba(15,15,30,0.98);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout(dialog)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)

        title_label = QLabel(entry.get("title", "Unknown"), dialog)
        tf = title_label.font()
        tf.setPointSize(16)
        tf.setBold(True)
        title_label.setFont(tf)
        title_label.setStyleSheet("color: white;")
        title_label.setWordWrap(True)
        layout.addWidget(title_label)

        form = QFormLayout()
        form.setSpacing(8)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        fields = [
            ("URL", "url"),
            ("Format", "format"),
            ("Quality", "quality"),
            ("Size", "file_size"),
            ("Date", "created_at"),
            ("Status", "status"),
            ("File Path", "file_path"),
        ]

        for label, key in fields:
            val = entry.get(key, "")
            if key == "file_size" and isinstance(val, (int, float)):
                val = _format_size(int(val))
            elif key == "created_at":
                val = _format_date(str(val)) if val else ""
            elif key == "status":
                icon = _STATUS_ICONS.get(str(val), "")
                val = f"{icon} {str(val).title()}" if val else ""

            lbl = QLabel(f"{label}:", dialog)
            lbl.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 12px;")
            vl = QLabel(str(val) if val else "N/A", dialog)
            vl.setStyleSheet("color: white; font-size: 12px;")
            vl.setWordWrap(True)
            vl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            form.addRow(lbl, vl)

        layout.addLayout(form)
        layout.addStretch()

        close_btn = QPushButton("Close", dialog)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.08);
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                padding: 10px 20px;
                color: white;
                font-size: 12px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """)
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn, 0, Qt.AlignmentFlag.AlignRight)

        dialog.exec()

    def _apply_filters_and_sort(self) -> None:
        filtered = list(self._entries)

        # Apply search
        if self._search_text:
            filtered = [
                e
                for e in filtered
                if self._search_text in e.get("title", "").lower()
                or self._search_text in e.get("url", "").lower()
            ]

        # Apply filter
        mode = self._filter_mode
        if mode != "All":
            if mode == "Today":
                today = datetime.now(UTC).date()
                filtered = [
                    e
                    for e in filtered
                    if self._parse_date(e.get("created_at", "")).date() == today
                ]
            elif mode == "This Week":
                today = datetime.now(UTC).date()
                start = today.isocalendar()
                filtered = [
                    e
                    for e in filtered
                    if self._parse_date(e.get("created_at", "")).isocalendar()[1]
                    == start[1]
                    and self._parse_date(e.get("created_at", "")).year == start[0]
                ]
            elif mode == "This Month":
                today = datetime.now(UTC).date()
                filtered = [
                    e
                    for e in filtered
                    if self._parse_date(e.get("created_at", "")).month == today.month
                    and self._parse_date(e.get("created_at", "")).year == today.year
                ]
            else:
                status = mode.lower()
                filtered = [
                    e for e in filtered if e.get("status", "").lower() == status
                ]

        # Apply sort
        sort = self._sort_mode
        if sort == "Date (newest)":
            filtered.sort(key=lambda e: e.get("created_at", ""), reverse=True)
        elif sort == "Date (oldest)":
            filtered.sort(key=lambda e: e.get("created_at", ""))
        elif sort == "Title":
            filtered.sort(key=lambda e: e.get("title", "").lower())
        elif sort == "Size":
            filtered.sort(key=lambda e: e.get("file_size", 0) or 0, reverse=True)

        self._filtered_entries = filtered

    def _parse_date(self, iso_str: str) -> datetime:
        try:
            return datetime.fromisoformat(iso_str)
        except Exception:
            return datetime.min.replace(tzinfo=UTC)

    def _update_table(self) -> None:
        self._table.setRowCount(0)
        start = 0
        end = min(
            (self._current_page + 1) * self._page_size, len(self._filtered_entries)
        )
        page_entries = self._filtered_entries[start:end]

        self._table.setRowCount(len(page_entries))

        for row, entry in enumerate(page_entries):
            # Thumbnail
            thumb_item = QTableWidgetItem("🎬")
            thumb_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table.setItem(row, 0, thumb_item)

            # Title
            title = entry.get("title", "Unknown")
            title_item = QTableWidgetItem(title)
            title_item.setToolTip(title)
            self._table.setItem(row, 1, title_item)

            # URL
            url = entry.get("url", "")
            url_item = QTableWidgetItem(url)
            url_item.setToolTip(url)
            self._table.setItem(row, 2, url_item)

            # Format
            fmt_item = QTableWidgetItem(entry.get("format", ""))
            self._table.setItem(row, 3, fmt_item)

            # Quality
            qual_item = QTableWidgetItem(entry.get("quality", ""))
            self._table.setItem(row, 4, qual_item)

            # Size
            size = entry.get("file_size", 0)
            size_str = (
                _format_size(int(size))
                if isinstance(size, (int, float)) and size
                else ""
            )
            size_item = QTableWidgetItem(size_str)
            self._table.setItem(row, 5, size_item)

            # Date
            date_item = QTableWidgetItem(_format_date(entry.get("created_at", "")))
            self._table.setItem(row, 6, date_item)

            # Status
            status = str(entry.get("status", "")).lower()
            icon = _STATUS_ICONS.get(status, "")
            status_text = f"{icon} {status.title()}" if icon else status.title()
            status_item = QTableWidgetItem(status_text)

            color = _STATUS_COLORS.get(status, "rgba(255,255,255,0.5)")
            status_item.setForeground(QColor(color))
            self._table.setItem(row, 7, status_item)

            # Actions
            actions_widget = self._make_actions_widget(entry, row)
            self._table.setCellWidget(row, 8, actions_widget)

        # Update pagination
        total = len(self._filtered_entries)
        shown = end
        self._page_label.setText(f"Showing {shown} of {total}")
        self._load_more_btn.setEnabled(shown < total)

    def _make_actions_widget(self, entry: dict[str, Any], row: int) -> QWidget:
        widget = QWidget(self._table)
        widget.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(4)

        re_btn = QPushButton("↻", widget)
        re_btn.setFixedSize(28, 28)
        re_btn.setToolTip("Re-download")
        re_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 6px;
                font-size: 12px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """)
        re_btn.clicked.connect(lambda: self._on_re_download(entry))
        layout.addWidget(re_btn)

        folder_btn = QPushButton("📂", widget)
        folder_btn.setFixedSize(28, 28)
        folder_btn.setToolTip("Open Folder")
        folder_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 6px;
                font-size: 12px;
            }
            QPushButton:hover { background: rgba(255,255,255,0.14); }
        """)
        folder_btn.clicked.connect(lambda: self._on_open_folder(entry))
        layout.addWidget(folder_btn)

        return widget

    def _update_stats(self) -> None:
        total = len(self._entries)
        total_size = sum(e.get("file_size", 0) or 0 for e in self._entries)
        sites: set[str] = set()
        for e in self._entries:
            url = e.get("url", "")
            if url:
                from urllib.parse import urlparse

                try:
                    domain = urlparse(url).netloc
                    if domain:
                        sites.add(domain)
                except Exception:
                    pass
        self._stats_label.setText(
            f"Total: {total} downloads \u2022 {_format_size(total_size)} \u2022 {len(sites)} sites"
        )
