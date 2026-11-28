"""Small logging facade built on loguru."""

from __future__ import annotations

import os
import sys

from loguru import logger

_FORMAT = (
    "<green>{time:HH:mm:ss}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan> - <level>{message}</level>"
)


def configure_logging(level: str | None = None) -> None:
    """Configure the process-wide logger. Safe to call more than once."""
    logger.remove()
    logger.add(sys.stderr, level=(level or os.getenv("LOG_LEVEL", "INFO")).upper(), format=_FORMAT)


def get_logger(name: str | None = None):
    """Return the shared logger, optionally bound to a component name."""
    return logger.bind(component=name) if name else logger


configure_logging()
