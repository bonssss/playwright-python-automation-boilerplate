"""Shared helpers for naming and tracking per-test artifacts.

The failure state is kept in-process, which is safe under pytest-xdist because
each worker runs in its own process.
"""

from __future__ import annotations

import re

_failed_nodeids: set[str] = set()


def safe_name(name: str) -> str:
    """Turn a pytest nodeid into a filesystem-safe basename."""
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_") or "test"


def mark_failed(nodeid: str) -> None:
    _failed_nodeids.add(nodeid)


def is_failed(nodeid: str) -> bool:
    return nodeid in _failed_nodeids
