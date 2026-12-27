"""Desktop launcher.

Used by the packaged .deb / .exe builds. On start it asks the user whether to
run the native desktop app or to open the local web platform in a browser.
The choice can be forced with ``MEDIAHUB_LAUNCH_MODE=native|web``.
"""

from __future__ import annotations

import os
import sys
import threading
import webbrowser


def _terminal_prompt() -> str:
    print("\nMediaHub Downloader\n")
    print("  1) Open desktop app")
    print("  2) Open web platform (browser at localhost)")
    print("  q) Quit")
    try:
        choice = input("Choose [1/2/q]: ").strip().lower()
    except EOFError:
        return "native"
    if choice in ("2", "w", "web"):
        return "web"
    if choice in ("q", "quit"):
        return "quit"
    return "native"


def _qt_prompt() -> str:
    from PyQt6.QtWidgets import (
        QApplication,
        QCheckBox,
        QDialog,
        QHBoxLayout,
        QLabel,
        QPushButton,
        QVBoxLayout,
    )

    app = QApplication.instance() or QApplication(sys.argv)
    dialog = QDialog()
    dialog.setWindowTitle("MediaHub Downloader")
    dialog.setMinimumWidth(420)

    layout = QVBoxLayout(dialog)
    title = QLabel("How do you want to use MediaHub?")
    title.setStyleSheet("font-size: 16px; font-weight: 600;")
    subtitle = QLabel("Native app or the local web platform in your browser.")
    subtitle.setStyleSheet("color: #888;")
    layout.addWidget(title)
    layout.addWidget(subtitle)
    layout.addSpacing(10)

    remember = QCheckBox("Remember my choice")

    row = QHBoxLayout()

    def _remember(kind: str) -> None:
        if remember.isChecked():
            os.environ["MEDIAHUB_LAUNCH_MODE"] = kind

    native_btn = QPushButton("Desktop App")
    web_btn = QPushButton("Web (localhost)")
    web_btn.setDefault(True)
    for btn in (native_btn, web_btn):
        btn.setMinimumHeight(40)
        row.addWidget(btn)
    layout.addLayout(row)
    layout.addWidget(remember)

    result = {"mode": "web"}

    def pick(mode):
        result["mode"] = mode
        _remember(mode)
        dialog.accept()

    native_btn.clicked.connect(lambda: pick("native"))
    web_btn.clicked.connect(lambda: pick("web"))
    dialog.reject = lambda: pick("quit")  # type: ignore[assignment]

    dialog.exec()
    return result["mode"]


def choose_mode() -> str:
    forced = os.getenv("MEDIAHUB_LAUNCH_MODE", "").strip().lower()
    if forced in ("native", "web"):
        return forced
    if os.getenv("MEDIAHUB_FORCE_TERMINAL"):
        return _terminal_prompt()
    try:
        return _qt_prompt()
    except Exception:
        return _terminal_prompt()


def run_web(host: str = "127.0.0.1", port: int = 8000) -> int:
    from mediahub.server import ServerConfig, run_server

    config = ServerConfig(host=host, port=port, self_destruct_seconds=0)
    url = f"http://{host}:{port}"
    threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    print(f"Opening {url}")
    run_server(config)
    return 0


def run_launcher(host: str = "127.0.0.1", port: int = 8000) -> int:
    mode = choose_mode()
    if mode == "quit":
        return 0
    if mode == "native":
        from mediahub.cli import cmd_gui

        return cmd_gui()
    return run_web(host=host, port=port)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    host = "127.0.0.1"
    port = int(os.getenv("MEDIAHUB_PORT", "8000"))
    if "--port" in argv:
        try:
            port = int(argv[argv.index("--port") + 1])
        except (IndexError, ValueError):
            pass
    if "--host" in argv:
        try:
            host = argv[argv.index("--host") + 1]
        except IndexError:
            pass
    return run_launcher(host=host, port=port)


if __name__ == "__main__":
    sys.exit(main())
