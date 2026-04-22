"""Application logging configuration."""

from __future__ import annotations

import logging
import os
from pathlib import Path


LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"
DEFAULT_LOG_FILE = "bot.log"


def setup_logging() -> None:
    """Configure file-based logging for the application."""
    log_file = Path(os.getenv("BOT_LOG_FILE", DEFAULT_LOG_FILE))

    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format=LOG_FORMAT,
        force=True,
    )

