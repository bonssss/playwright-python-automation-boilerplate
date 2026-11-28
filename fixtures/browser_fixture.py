"""Playwright fixtures.

Loaded once from the root ``conftest.py`` via ``pytest_plugins`` so there is a
single source of truth for browser creation and per-test diagnostics.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from config.config import Config
from utils.artifacts import is_failed, safe_name


@pytest.fixture(scope="function")
def browser_page(request):
    """A fresh browser context and page for every test.

    Video and trace capture are controlled by the VIDEO and TRACE settings.
    Both support ``off``, ``on`` and ``retain-on-failure``.
    """
    Config.validate()
    nodeid = request.node.nodeid
    basename = safe_name(nodeid)

    video_dir = Path(Config.VIDEO_DIR)
    trace_dir = Path(Config.TRACE_DIR)
    capture_video = Config.VIDEO != "off"
    capture_trace = Config.TRACE != "off"
    if capture_video:
        video_dir.mkdir(parents=True, exist_ok=True)
    if capture_trace:
        trace_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        launcher = getattr(playwright, Config.BROWSER)
        browser = launcher.launch(headless=Config.HEADLESS, slow_mo=Config.SLOW_MO)

        context_options = {
            "viewport": {"width": Config.VIEWPORT_WIDTH, "height": Config.VIEWPORT_HEIGHT},
        }
        if capture_video:
            context_options["record_video_dir"] = str(video_dir)
            context_options["record_video_size"] = {
                "width": Config.VIEWPORT_WIDTH,
                "height": Config.VIEWPORT_HEIGHT,
            }

        context = browser.new_context(**context_options)
        context.set_default_timeout(Config.DEFAULT_TIMEOUT)

        if capture_trace:
            context.tracing.start(screenshots=True, snapshots=True, sources=True)

        page = context.new_page()
        video = page.video if capture_video else None

        try:
            yield page
        finally:
            # The call-phase report is available by now, so failure-aware
            # retention must be evaluated here, not before the test runs.
            failed = is_failed(nodeid)
            if capture_trace:
                if Config.TRACE == "on" or failed:
                    context.tracing.stop(path=str(trace_dir / f"{basename}.zip"))
                else:
                    context.tracing.stop()  # discard
            context.close()

            if video is not None:
                try:
                    recorded_path = video.path()
                except Exception:
                    recorded_path = None
                if recorded_path:
                    if Config.VIDEO == "on" or failed:
                        os.replace(recorded_path, video_dir / f"{basename}.webm")
                    else:
                        os.remove(recorded_path)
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
