"""Template page object for your application's login page.

Replace the locators and ``expect_logged_in`` assertion with selectors that
match your app. Prefer named roles or data-test attributes over positional
XPath expressions such as ``(//input[...])[1]``.
"""

from __future__ import annotations

import re

import allure
from playwright.sync_api import Page, expect

from config.config import Config
from pages.base_page import BasePage


class LoginPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input = page.get_by_placeholder("Email or Username")
        self.password_input = page.get_by_placeholder("Password")
        self.login_button = page.get_by_role("button", name="Sign In")

    @allure.step("Open application login page")
    def open(self) -> None:
        self.navigate(Config.BASE_URL)

    @allure.step("Log in with configured credentials")
    def login(self, username: str | None = None, password: str | None = None) -> None:
        """Log in with explicit values, or fall back to configured credentials."""
        self.username_input.fill(username if username is not None else Config.USER_NAME)
        self.password_input.fill(password if password is not None else Config.PASSWORD)
        self.login_button.click()

    @allure.step("Assert post-login title matches {title_pattern}")
    def expect_logged_in(self, title_pattern: str = "Dashboard") -> None:
        """Wait for the post-login state instead of sleeping for a fixed time."""
        expect(self.page).to_have_title(re.compile(title_pattern, re.IGNORECASE))
