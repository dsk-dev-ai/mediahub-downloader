def get_light_theme() -> str:
    return """
    /* ===== MEDIAHUB LIGHT THEME ===== */
    /* Modern Clean Design */

    QMainWindow, QWidget#mainWindow {
        background-color: #f5f6fa;
        color: #2d3436;
        font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
    }

    QWidget {
        background-color: transparent;
        color: #2d3436;
        font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
        font-size: 13px;
    }

    QWidget#card {
        background-color: rgba(255, 255, 255, 0.9);
        border: 1px solid rgba(0, 0, 0, 0.08);
        border-radius: 12px;
    }

    QWidget#card:hover {
        background-color: rgba(255, 255, 255, 1);
        border: 1px solid rgba(0, 0, 0, 0.12);
    }

    QWidget#elevated {
        background-color: #ffffff;
        border: 1px solid rgba(0, 0, 0, 0.08);
        border-radius: 12px;
    }

    /* ===== LABELS ===== */
    QLabel {
        background-color: transparent;
        color: #2d3436;
        border: none;
        padding: 2px;
    }

    QLabel#heading {
        font-size: 20px;
        font-weight: 700;
        color: #2d3436;
    }

    QLabel#subheading {
        font-size: 15px;
        font-weight: 600;
        color: rgba(0, 0, 0, 0.8);
    }

    QLabel#body {
        font-size: 13px;
        color: rgba(0, 0, 0, 0.6);
    }

    QLabel#caption {
        font-size: 11px;
        color: rgba(0, 0, 0, 0.35);
    }

    QLabel#error {
        color: #FF7675;
        font-size: 13px;
    }

    QLabel#success {
        color: #00B894;
        font-size: 13px;
    }

    /* ===== PUSH BUTTONS ===== */
    QPushButton {
        background-color: rgba(0, 0, 0, 0.04);
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.08);
        border-radius: 20px;
        padding: 8px 20px;
        font-size: 13px;
        font-weight: 600;
        min-height: 20px;
    }

    QPushButton:hover {
        background-color: rgba(0, 0, 0, 0.06);
        border: 1px solid rgba(0, 0, 0, 0.12);
    }

    QPushButton:pressed {
        background-color: rgba(0, 0, 0, 0.02);
        border: 1px solid rgba(0, 0, 0, 0.06);
        padding-top: 9px;
        padding-bottom: 7px;
    }

    QPushButton:disabled {
        background-color: rgba(0, 0, 0, 0.02);
        color: rgba(0, 0, 0, 0.25);
        border: 1px solid rgba(0, 0, 0, 0.04);
    }

    QPushButton#primary {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #6C5CE7, stop: 1 #a29bfe);
        color: #ffffff;
        border: none;
        border-radius: 20px;
        padding: 10px 24px;
        font-size: 14px;
        font-weight: 700;
        min-height: 20px;
    }

    QPushButton#primary:hover {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #5A4BD1, stop: 1 #8c7ff5);
    }

    QPushButton#primary:pressed {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #4A3BBF, stop: 1 #7b6ee3);
        padding-top: 11px;
        padding-bottom: 9px;
    }

    QPushButton#primary:disabled {
        background: rgba(108, 92, 231, 0.3);
        color: rgba(255, 255, 255, 0.4);
    }

    QPushButton#success {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #00B894, stop: 1 #00cec9);
        color: #ffffff;
        border: none;
        border-radius: 20px;
        padding: 10px 24px;
        font-size: 14px;
        font-weight: 700;
    }

    QPushButton#success:hover {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #00a381, stop: 1 #00b3b0);
    }

    QPushButton#danger {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #FF7675, stop: 1 #fd9a9a);
        color: #ffffff;
        border: none;
        border-radius: 20px;
        padding: 10px 24px;
        font-size: 14px;
        font-weight: 700;
    }

    QPushButton#danger:hover {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #e05a5a, stop: 1 #fc7e7e);
    }

    QPushButton#ghost {
        background-color: transparent;
        color: rgba(0, 0, 0, 0.6);
        border: 1px solid rgba(0, 0, 0, 0.12);
        border-radius: 20px;
        padding: 8px 20px;
    }

    QPushButton#ghost:hover {
        background-color: rgba(0, 0, 0, 0.03);
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.2);
    }

    QPushButton#ghost:pressed {
        background-color: rgba(0, 0, 0, 0.01);
    }

    /* ===== LINE EDIT ===== */
    QLineEdit {
        background-color: rgba(255, 255, 255, 0.9);
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.1);
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 13px;
        selection-background-color: #6C5CE7;
        selection-color: #ffffff;
    }

    QLineEdit:hover {
        background-color: #ffffff;
        border: 1px solid rgba(0, 0, 0, 0.15);
    }

    QLineEdit:focus {
        background-color: #ffffff;
        border: 2px solid #6C5CE7;
        padding: 9px 13px;
    }

    QLineEdit:disabled {
        background-color: rgba(0, 0, 0, 0.02);
        color: rgba(0, 0, 0, 0.25);
        border: 1px solid rgba(0, 0, 0, 0.04);
    }

    QLineEdit#search {
        background-color: rgba(255, 255, 255, 0.9);
        border: 1px solid rgba(0, 0, 0, 0.06);
        border-radius: 20px;
        padding: 10px 16px 10px 40px;
        font-size: 13px;
    }

    QLineEdit#search:focus {
        border: 2px solid #6C5CE7;
        padding: 9px 15px 9px 39px;
    }

    /* ===== TEXT EDIT ===== */
    QTextEdit {
        background-color: rgba(255, 255, 255, 0.9);
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.1);
        border-radius: 8px;
        padding: 10px;
        font-size: 13px;
        selection-background-color: #6C5CE7;
        selection-color: #ffffff;
    }

    QTextEdit:hover {
        border: 1px solid rgba(0, 0, 0, 0.15);
    }

    QTextEdit:focus {
        border: 2px solid #6C5CE7;
    }

    /* ===== COMBO BOX ===== */
    QComboBox {
        background-color: rgba(255, 255, 255, 0.9);
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.1);
        border-radius: 8px;
        padding: 8px 32px 8px 14px;
        font-size: 13px;
        min-height: 20px;
    }

    QComboBox:hover {
        background-color: #ffffff;
        border: 1px solid rgba(0, 0, 0, 0.15);
    }

    QComboBox:focus, QComboBox:on {
        border: 2px solid #6C5CE7;
        padding: 7px 31px 7px 13px;
    }

    QComboBox::drop-down {
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 28px;
        border: none;
        border-left: 1px solid rgba(0, 0, 0, 0.06);
        border-top-right-radius: 8px;
        border-bottom-right-radius: 8px;
    }

    QComboBox::down-arrow {
        width: 10px;
        height: 10px;
        border-left: 2px solid rgba(0, 0, 0, 0.35);
        border-bottom: 2px solid rgba(0, 0, 0, 0.35);
        margin: 2px;
    }

    QComboBox QAbstractItemView {
        background-color: #ffffff;
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.1);
        border-radius: 8px;
        padding: 4px;
        selection-background-color: rgba(108, 92, 231, 0.1);
        selection-color: #2d3436;
        outline: none;
    }

    QComboBox QAbstractItemView::item {
        padding: 8px 12px;
        border-radius: 4px;
        min-height: 20px;
    }

    QComboBox QAbstractItemView::item:hover {
        background-color: rgba(108, 92, 231, 0.08);
    }

    /* ===== SPIN BOX ===== */
    QSpinBox {
        background-color: rgba(255, 255, 255, 0.9);
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.1);
        border-radius: 8px;
        padding: 8px 32px 8px 14px;
        font-size: 13px;
        min-height: 20px;
    }

    QSpinBox:hover {
        border: 1px solid rgba(0, 0, 0, 0.15);
    }

    QSpinBox:focus {
        border: 2px solid #6C5CE7;
    }

    QSpinBox::up-button {
        subcontrol-origin: border;
        subcontrol-position: top right;
        width: 24px;
        border: none;
        border-left: 1px solid rgba(0, 0, 0, 0.06);
        border-top-right-radius: 8px;
    }

    QSpinBox::down-button {
        subcontrol-origin: border;
        subcontrol-position: bottom right;
        width: 24px;
        border: none;
        border-left: 1px solid rgba(0, 0, 0, 0.06);
        border-bottom-right-radius: 8px;
    }

    QSpinBox::up-arrow {
        width: 8px;
        height: 8px;
        border-left: 2px solid rgba(0, 0, 0, 0.35);
        border-top: 2px solid rgba(0, 0, 0, 0.35);
        margin: 2px;
    }

    QSpinBox::down-arrow {
        width: 8px;
        height: 8px;
        border-right: 2px solid rgba(0, 0, 0, 0.35);
        border-bottom: 2px solid rgba(0, 0, 0, 0.35);
        margin: 2px;
    }

    /* ===== CHECK BOX ===== */
    QCheckBox {
        background-color: transparent;
        color: rgba(0, 0, 0, 0.7);
        font-size: 13px;
        spacing: 10px;
    }

    QCheckBox:hover {
        color: #2d3436;
    }

    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border: 2px solid rgba(0, 0, 0, 0.2);
        border-radius: 4px;
        background-color: rgba(255, 255, 255, 0.9);
    }

    QCheckBox::indicator:hover {
        border: 2px solid rgba(0, 0, 0, 0.3);
    }

    QCheckBox::indicator:checked {
        background-color: #6C5CE7;
        border: 2px solid #6C5CE7;
        image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath fill='%23ffffff' d='M13.78 4.22a.75.75 0 010 1.06l-7.25 7.25a.75.75 0 01-1.06 0L2.22 9.28a.75.75 0 011.06-1.06L6 10.94l6.72-6.72a.75.75 0 011.06 0z'/%3E%3C/svg%3E");
    }

    QCheckBox::indicator:checked:hover {
        background-color: #5A4BD1;
        border: 2px solid #5A4BD1;
    }

    QCheckBox:disabled {
        color: rgba(0, 0, 0, 0.25);
    }

    QCheckBox::indicator:disabled {
        border: 2px solid rgba(0, 0, 0, 0.06);
        background-color: rgba(0, 0, 0, 0.02);
    }

    /* ===== RADIO BUTTON ===== */
    QRadioButton {
        background-color: transparent;
        color: rgba(0, 0, 0, 0.7);
        font-size: 13px;
        spacing: 10px;
    }

    QRadioButton:hover {
        color: #2d3436;
    }

    QRadioButton::indicator {
        width: 18px;
        height: 18px;
        border: 2px solid rgba(0, 0, 0, 0.2);
        border-radius: 10px;
        background-color: rgba(255, 255, 255, 0.9);
    }

    QRadioButton::indicator:hover {
        border: 2px solid rgba(0, 0, 0, 0.3);
    }

    QRadioButton::indicator:checked {
        background-color: #6C5CE7;
        border: 2px solid #6C5CE7;
    }

    QRadioButton::indicator:checked:hover {
        background-color: #5A4BD1;
        border: 2px solid #5A4BD1;
    }

    QRadioButton:disabled {
        color: rgba(0, 0, 0, 0.25);
    }

    QRadioButton::indicator:disabled {
        border: 2px solid rgba(0, 0, 0, 0.06);
        background-color: rgba(0, 0, 0, 0.02);
    }

    /* ===== PROGRESS BAR ===== */
    QProgressBar {
        background-color: rgba(0, 0, 0, 0.04);
        border: none;
        border-radius: 4px;
        text-align: center;
        font-size: 11px;
        font-weight: 600;
        color: #2d3436;
        min-height: 8px;
        max-height: 8px;
    }

    QProgressBar::chunk {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #6C5CE7, stop: 0.5 #a29bfe, stop: 1 #6C5CE7);
        border-radius: 4px;
    }

    QProgressBar#tall {
        min-height: 20px;
        max-height: 20px;
        border-radius: 10px;
    }

    QProgressBar#tall::chunk {
        border-radius: 10px;
    }

    QProgressBar#success::chunk {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #00B894, stop: 0.5 #00cec9, stop: 1 #00B894);
    }

    /* ===== TABLE WIDGET ===== */
    QTableWidget {
        background-color: rgba(255, 255, 255, 0.8);
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.06);
        border-radius: 8px;
        gridline-color: rgba(0, 0, 0, 0.03);
        selection-background-color: rgba(108, 92, 231, 0.1);
        selection-color: #2d3436;
        font-size: 13px;
    }

    QTableWidget::item {
        padding: 8px 12px;
        border-bottom: 1px solid rgba(0, 0, 0, 0.03);
    }

    QTableWidget::item:hover {
        background-color: rgba(108, 92, 231, 0.03);
    }

    QTableWidget::item:selected {
        background-color: rgba(108, 92, 231, 0.1);
    }

    QHeaderView::section {
        background-color: rgba(0, 0, 0, 0.02);
        color: rgba(0, 0, 0, 0.45);
        font-size: 11px;
        font-weight: 700;
        padding: 10px 12px;
        border: none;
        border-bottom: 1px solid rgba(0, 0, 0, 0.04);
        border-right: 1px solid rgba(0, 0, 0, 0.03);
    }

    QHeaderView::section:hover {
        background-color: rgba(0, 0, 0, 0.04);
        color: rgba(0, 0, 0, 0.6);
    }

    /* ===== LIST WIDGET ===== */
    QListWidget {
        background-color: rgba(255, 255, 255, 0.7);
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.06);
        border-radius: 8px;
        padding: 4px;
        outline: none;
        font-size: 13px;
    }

    QListWidget::item {
        padding: 8px 12px;
        border-radius: 6px;
        margin: 2px 4px;
    }

    QListWidget::item:hover {
        background-color: rgba(0, 0, 0, 0.03);
    }

    QListWidget::item:selected {
        background-color: rgba(108, 92, 231, 0.12);
        color: #2d3436;
    }

    /* ===== SCROLL BARS ===== */
    QScrollBar:vertical {
        background-color: transparent;
        width: 8px;
        margin: 0;
        border: none;
    }

    QScrollBar::handle:vertical {
        background-color: rgba(0, 0, 0, 0.12);
        border-radius: 4px;
        min-height: 40px;
        margin: 2px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: rgba(0, 0, 0, 0.2);
    }

    QScrollBar::handle:vertical:pressed {
        background-color: rgba(0, 0, 0, 0.3);
    }

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {
        height: 0;
        border: none;
    }

    QScrollBar::add-page:vertical,
    QScrollBar::sub-page:vertical {
        background: transparent;
    }

    QScrollBar:horizontal {
        background-color: transparent;
        height: 8px;
        margin: 0;
        border: none;
    }

    QScrollBar::handle:horizontal {
        background-color: rgba(0, 0, 0, 0.12);
        border-radius: 4px;
        min-width: 40px;
        margin: 2px;
    }

    QScrollBar::handle:horizontal:hover {
        background-color: rgba(0, 0, 0, 0.2);
    }

    QScrollBar::handle:horizontal:pressed {
        background-color: rgba(0, 0, 0, 0.3);
    }

    QScrollBar::add-line:horizontal,
    QScrollBar::sub-line:horizontal {
        width: 0;
        border: none;
    }

    QScrollBar::add-page:horizontal,
    QScrollBar::sub-page:horizontal {
        background: transparent;
    }

    /* ===== TAB WIDGET ===== */
    QTabWidget::pane {
        background-color: rgba(255, 255, 255, 0.7);
        border: 1px solid rgba(0, 0, 0, 0.06);
        border-radius: 8px;
        border-top-left-radius: 0;
        top: -1px;
        padding: 12px;
    }

    QTabBar::tab {
        background-color: transparent;
        color: rgba(0, 0, 0, 0.4);
        font-size: 13px;
        font-weight: 600;
        padding: 10px 20px;
        border: none;
        border-bottom: 2px solid transparent;
        margin-right: 4px;
    }

    QTabBar::tab:hover {
        color: rgba(0, 0, 0, 0.7);
        background-color: rgba(0, 0, 0, 0.02);
        border-bottom: 2px solid rgba(0, 0, 0, 0.1);
    }

    QTabBar::tab:selected {
        color: #6C5CE7;
        border-bottom: 2px solid #6C5CE7;
        background-color: transparent;
    }

    QTabBar::tab:disabled {
        color: rgba(0, 0, 0, 0.15);
    }

    /* ===== GROUP BOX ===== */
    QGroupBox {
        background-color: rgba(255, 255, 255, 0.7);
        border: 1px solid rgba(0, 0, 0, 0.06);
        border-radius: 12px;
        margin-top: 20px;
        padding: 16px 12px 12px 12px;
        font-size: 13px;
        font-weight: 600;
        color: rgba(0, 0, 0, 0.8);
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top left;
        padding: 4px 12px;
        background-color: #f5f6fa;
        border-radius: 6px;
        color: rgba(0, 0, 0, 0.8);
        font-weight: 700;
        font-size: 13px;
        left: 8px;
    }

    /* ===== SLIDER ===== */
    QSlider::groove:horizontal {
        background-color: rgba(0, 0, 0, 0.08);
        border: none;
        border-radius: 3px;
        height: 6px;
    }

    QSlider::groove:horizontal:hover {
        background-color: rgba(0, 0, 0, 0.1);
    }

    QSlider::sub-page:horizontal {
        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
            stop: 0 #6C5CE7, stop: 1 #a29bfe);
        border: none;
        border-radius: 3px;
    }

    QSlider::handle:horizontal {
        background-color: #ffffff;
        border: 2px solid #6C5CE7;
        border-radius: 10px;
        width: 18px;
        height: 18px;
        margin: -7px 0;
    }

    QSlider::handle:horizontal:hover {
        background-color: #6C5CE7;
    }

    QSlider::handle:horizontal:pressed {
        background-color: #5A4BD1;
    }

    QSlider::groove:vertical {
        background-color: rgba(0, 0, 0, 0.08);
        border: none;
        border-radius: 3px;
        width: 6px;
    }

    QSlider::sub-page:vertical {
        background: qlineargradient(x1: 0, y1: 1, x2: 0, y2: 0,
            stop: 0 #6C5CE7, stop: 1 #a29bfe);
        border: none;
        border-radius: 3px;
    }

    QSlider::handle:vertical {
        background-color: #ffffff;
        border: 2px solid #6C5CE7;
        border-radius: 10px;
        width: 18px;
        height: 18px;
        margin: 0 -7px;
    }

    QSlider::handle:vertical:hover {
        background-color: #6C5CE7;
    }

    /* ===== FRAME ===== */
    QFrame {
        background-color: transparent;
        border: none;
        border-radius: 0;
    }

    QFrame#card {
        background-color: rgba(255, 255, 255, 0.85);
        border: 1px solid rgba(0, 0, 0, 0.06);
        border-radius: 12px;
    }

    QFrame#card:hover {
        background-color: rgba(255, 255, 255, 0.95);
        border: 1px solid rgba(0, 0, 0, 0.1);
    }

    QFrame#separator {
        background-color: rgba(0, 0, 0, 0.06);
        border: none;
        max-height: 1px;
        min-height: 1px;
    }

    QFrame#separator-vertical {
        background-color: rgba(0, 0, 0, 0.06);
        border: none;
        max-width: 1px;
        min-width: 1px;
    }

    /* ===== TOOLTIP ===== */
    QToolTip {
        background-color: #ffffff;
        color: #2d3436;
        border: 1px solid rgba(0, 0, 0, 0.1);
        border-radius: 8px;
        padding: 8px 12px;
        font-size: 12px;
        font-weight: 500;
    }

    /* ===== STATUS INDICATORS ===== */
    QLabel#status-downloading {
        color: #6C5CE7;
        font-weight: 600;
    }

    QLabel#status-completed {
        color: #00B894;
        font-weight: 600;
    }

    QLabel#status-error {
        color: #FF7675;
        font-weight: 600;
    }

    QLabel#status-paused {
        color: #FDCB6E;
        font-weight: 600;
    }

    QLabel#status-queued {
        color: rgba(0, 0, 0, 0.4);
        font-weight: 600;
    }

    /* ===== MISC ===== */
    QWidget#toolbar {
        background-color: rgba(255, 255, 255, 0.8);
        border-bottom: 1px solid rgba(0, 0, 0, 0.04);
        min-height: 48px;
    }

    QWidget#sidebar {
        background-color: rgba(255, 255, 255, 0.5);
        border-right: 1px solid rgba(0, 0, 0, 0.04);
    }

    QWidget#footer {
        background-color: rgba(255, 255, 255, 0.5);
        border-top: 1px solid rgba(0, 0, 0, 0.04);
        min-height: 40px;
    }

    QWidget#badge {
        background-color: #6C5CE7;
        color: #ffffff;
        border-radius: 10px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
        min-width: 16px;
        min-height: 16px;
    }

    QWidget#badge-success {
        background-color: #00B894;
        color: #ffffff;
        border-radius: 10px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
    }

    QWidget#badge-error {
        background-color: #FF7675;
        color: #ffffff;
        border-radius: 10px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
    }

    QWidget#badge-warning {
        background-color: #FDCB6E;
        color: #2d3436;
        border-radius: 10px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
    }

    QLineEdit::placeholder,
    QTextEdit::placeholder {
        color: rgba(0, 0, 0, 0.25);
    }
    """
