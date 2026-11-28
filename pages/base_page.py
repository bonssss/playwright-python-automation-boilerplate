"""Reusable page-object helpers built on Playwright's auto-waiting API."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def navigate(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded")

    @staticmethod
    def click(locator: Locator) -> None:
        locator.click()

    @staticmethod
    def fill(locator: Locator, value: str) -> None:
        locator.fill(value)

    @staticmethod
    def expect_visible(locator: Locator) -> None:
        expect(locator).to_be_visible()

    @staticmethod
    def expect_text(locator: Locator, text: str) -> None:
        expect(locator).to_contain_text(text)

    def wait_for_url(self, pattern: str) -> None:
        self.page.wait_for_url(pattern)

    @property
    def title(self) -> str:
        return self.page.title()
