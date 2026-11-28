"""Root pytest configuration: plugin registration and cross-cutting hooks."""

import pytest

from utils.logger import get_logger
from utils.screenshot import take_screenshot

pytest_plugins = ["fixtures.browser_fixture"]

log = get_logger(__name__)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach a uniquely named screenshot to every failed test."""
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return

    page = item.funcargs.get("browser_page")
    if page is None:
        return

    path = take_screenshot(page, item.nodeid)
    if path:
        log.error("Screenshot for {} saved to {}", item.nodeid, path)
