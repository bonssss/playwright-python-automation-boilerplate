"""Helpers for loading JSON fixtures from ``test_data/``."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).parent


def load_json(filename: str) -> Any:
    """Load a JSON fixture by filename, e.g. ``load_json('users.json')``."""
    path = DATA_DIR / filename
    with path.open(encoding="utf-8") as file:
        return json.load(file)
