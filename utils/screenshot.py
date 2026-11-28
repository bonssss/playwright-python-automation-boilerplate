"""Failure screenshot helper with one unique file per failed test."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from config.config import Config
from utils.artifacts import safe_name
from utils.logger import get_logger

log = get_logger(__name__)


def take_screenshot(page, test_name: str = "test") -> str | None:
    """Save a screenshot and return its path, or None if capture failed.

    The process id keeps filenames unique when tests run under pytest-xdist.
    """
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"{safe_name(test_name)}_{timestamp}_{os.getpid()}.png"
    directory = Path(Config.SCREENSHOT_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename

    try:
        page.screenshot(path=str(path), full_page=True)
    except Exception as exc:  # never hide the original test failure
        log.warning("Could not capture screenshot for {}: {}", test_name, exc)
        return None

    return str(path)
