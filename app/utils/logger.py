import logging
import os
from logging.handlers import (
    RotatingFileHandler
)
from pathlib import Path


LOG_DIR = Path("app/logs")

LOG_FILE = LOG_DIR / "app.log"

LOG_FORMAT = (
    "%(asctime)s | "
    "%(levelname)s | "
    "%(message)s"
)


def _build_stream_handler(formatter):

    handler = logging.StreamHandler()

    handler.setFormatter(formatter)

    return handler


def _build_file_handler(formatter):

    try:

        LOG_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        handler = RotatingFileHandler(
            os.fspath(LOG_FILE),
            maxBytes=1024 * 1024,
            backupCount=5,
            encoding="utf-8"
        )

    except OSError:

        return None

    handler.setFormatter(formatter)

    return handler


def configure_logger(name="election_app"):

    logger_obj = logging.getLogger(name)

    logger_obj.setLevel(logging.INFO)

    logger_obj.propagate = False

    if logger_obj.handlers:

        return logger_obj

    formatter = logging.Formatter(
        LOG_FORMAT
    )

    file_handler = _build_file_handler(
        formatter
    )

    if file_handler:

        logger_obj.addHandler(
            file_handler
        )

    logger_obj.addHandler(
        _build_stream_handler(formatter)
    )

    return logger_obj


logger = configure_logger()
