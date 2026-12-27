from __future__ import annotations

import logging
import logging.handlers
import os
import sys

from .paths import get_logs_dir


class ColorFormatter(logging.Formatter):
    _colors = {
        "DEBUG": "\033[36m",
        "INFO": "\033[32m",
        "WARNING": "\033[33m",
        "ERROR": "\033[31m",
        "CRITICAL": "\033[1;31m",
    }
    _reset = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        levelname = record.levelname
        color = self._colors.get(levelname, "")
        record.levelname = f"{color}{levelname}{self._reset}"
        return super().format(record)


class MediaHubLogger:
    _instance: MediaHubLogger | None = None
    _initialized = False

    def __new__(cls) -> MediaHubLogger:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if MediaHubLogger._initialized:
            return
        MediaHubLogger._initialized = True

        self._root_logger = logging.getLogger("mediahub")
        self._root_logger.setLevel(logging.DEBUG)
        self._root_logger.handlers.clear()

        self._setup_file_handler()
        self._setup_console_handler()

    def _setup_file_handler(self):
        logs_dir = get_logs_dir()
        logs_dir.mkdir(parents=True, exist_ok=True)
        log_file = logs_dir / "mediahub.log"

        file_handler = logging.handlers.RotatingFileHandler(
            filename=str(log_file),
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8",
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(
            logging.Formatter(
                fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        self._root_logger.addHandler(file_handler)

    def _setup_console_handler(self):
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setLevel(logging.INFO)

        use_color = (
            os.environ.get("MEDIAHUB_NO_COLOR", "").lower()
            not in (
                "1",
                "true",
            )
            and sys.stderr.isatty()
        )

        if use_color:
            console_handler.setFormatter(
                ColorFormatter(
                    fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                    datefmt="%H:%M:%S",
                )
            )
        else:
            console_handler.setFormatter(
                logging.Formatter(
                    fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                    datefmt="%H:%M:%S",
                )
            )
        self._root_logger.addHandler(console_handler)

    def get_logger(self, name: str) -> logging.Logger:
        if name.startswith("mediahub."):
            return logging.getLogger(name)
        return logging.getLogger(f"mediahub.{name}")

    def set_level(self, level: int):
        self._root_logger.setLevel(level)
        for handler in self._root_logger.handlers:
            handler.setLevel(level)

    @staticmethod
    def debug(msg: str, *args, **kwargs):
        logging.getLogger("mediahub").debug(msg, *args, **kwargs)

    @staticmethod
    def info(msg: str, *args, **kwargs):
        logging.getLogger("mediahub").info(msg, *args, **kwargs)

    @staticmethod
    def warning(msg: str, *args, **kwargs):
        logging.getLogger("mediahub").warning(msg, *args, **kwargs)

    @staticmethod
    def error(msg: str, *args, **kwargs):
        logging.getLogger("mediahub").error(msg, *args, **kwargs)

    @staticmethod
    def exception(msg: str, *args, **kwargs):
        logging.getLogger("mediahub").exception(msg, *args, **kwargs)
