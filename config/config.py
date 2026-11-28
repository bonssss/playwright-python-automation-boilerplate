"""Central configuration for the test framework.

Everything is read from environment variables (or a local ``.env`` file).
Copy ``.env.example`` to ``.env`` to get started.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def _env_bool(name: str, default: bool = False) -> bool:
    """Read a boolean environment variable without failing on unset values."""
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    """Read an integer environment variable with a safe fallback."""
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    return int(value)


class Config:
    """Settings shared by fixtures, page objects and tests."""

    # Public demo application. Used by the zero-config example tests.
    DEMO_BASE_URL = os.getenv("DEMO_BASE_URL", "https://www.saucedemo.com").rstrip("/")

    # Your application. Leave empty to skip the tests marked `app`.
    BASE_URL = (os.getenv("BASE_URL") or "").rstrip("/")
    USER_NAME = os.getenv("USER_NAME") or ""
    PASSWORD = os.getenv("PASSWORD") or ""
    TEST_OTP = os.getenv("TEST_OTP") or ""

    # Browser / runtime
    BROWSER = os.getenv("BROWSER", "chromium").strip().lower()
    HEADLESS = _env_bool("HEADLESS", default=True)
    SLOW_MO = _env_int("SLOW_MO", 0)
    VIEWPORT_WIDTH = _env_int("VIEWPORT_WIDTH", 1280)
    VIEWPORT_HEIGHT = _env_int("VIEWPORT_HEIGHT", 720)
    DEFAULT_TIMEOUT = _env_int("DEFAULT_TIMEOUT", 10_000)

    # Output
    REPORT_DIR = os.getenv("REPORT_DIR", "reports")
    SCREENSHOT_DIR = os.getenv("SCREENSHOT_DIR", "reports/screenshots")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

    SUPPORTED_BROWSERS = ("chromium", "firefox", "webkit")

    @classmethod
    def validate(cls) -> None:
        """Fail fast with a clear message when configuration is invalid."""
        if cls.BROWSER not in cls.SUPPORTED_BROWSERS:
            raise ValueError(
                f"Unsupported BROWSER={cls.BROWSER!r}. "
                f"Choose one of: {', '.join(cls.SUPPORTED_BROWSERS)}"
            )
        if cls.DEFAULT_TIMEOUT <= 0:
            raise ValueError("DEFAULT_TIMEOUT must be greater than zero")
        if cls.VIEWPORT_WIDTH <= 0 or cls.VIEWPORT_HEIGHT <= 0:
            raise ValueError("Viewport dimensions must be greater than zero")

    @classmethod
    def app_is_configured(cls) -> bool:
        """Return True when the application-specific tests can run."""
        return bool(cls.BASE_URL and cls.USER_NAME and cls.PASSWORD)
