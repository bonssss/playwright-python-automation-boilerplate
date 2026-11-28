"""Failure screenshot helper with one unique file per failed test."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from config.config import Config
from utils.logger import get_logger

log = get_logger(__name__)


def take_screenshot(page, test_name: str = "test") -> str | None:
    """Save a screenshot and return its path, or None if capture failed."""
    safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", test_name).strip("_") or "test"
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    directory = Path(Config.SCREENSHOT_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{safe_name}_{timestamp}.png"

    try:
        page.screenshot(path=str(path), full_page=True)
    except Exception as exc:  # never hide the original test failure
        log.warning("Could not capture screenshot for {}: {}", test_name, exc)
        return None

    return str(path)
