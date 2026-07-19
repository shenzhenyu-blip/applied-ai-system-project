"""Logging setup for Applied DocuBot."""

from __future__ import annotations

import logging
from pathlib import Path


def setup_logger(log_path: str = "logs/docubot.log") -> logging.Logger:
    """Create a project logger that writes useful execution traces."""
    logger = logging.getLogger("applied_docubot")
    logger.setLevel(logging.INFO)
    if logger.handlers:
        return logger

    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler = logging.FileHandler(path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
