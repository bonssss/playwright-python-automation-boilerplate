"""Playwright fixtures.

Loaded once from the root ``conftest.py`` via ``pytest_plugins`` so there is a
single source of truth for browser creation.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import sync_playwright

from config.config import Config


@pytest.fixture(scope="function")
def browser_page():
    """A fresh browser context and page for every test."""
    Config.validate()

    with sync_playwright() as playwright:
        launcher = getattr(playwright, Config.BROWSER)
        browser = launcher.launch(headless=Config.HEADLESS, slow_mo=Config.SLOW_MO)
        context = browser.new_context(
            viewport={"width": Config.VIEWPORT_WIDTH, "height": Config.VIEWPORT_HEIGHT},
        )
        context.set_default_timeout(Config.DEFAULT_TIMEOUT)
        page = context.new_page()
        try:
            yield page
        finally:
            context.close()
            browser.close()


@pytest.fixture(scope="function")
def app_page(browser_page):
    """A page with your application configured; skips cleanly when it is not."""
    if not Config.app_is_configured():
        pytest.skip(
            "App tests need BASE_URL, USER_NAME and PASSWORD in .env "
            "(they are skipped by default until you configure them)."
        )
    return browser_page
