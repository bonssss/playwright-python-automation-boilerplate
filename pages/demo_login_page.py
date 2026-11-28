"""Page object for the public demo app used by the zero-config example tests.

Locators use accessible labels and roles (with a ``data-test`` fallback for the
error banner). Adapt this file if you swap the demo site.
"""

from __future__ import annotations

import re

import allure
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class DemoLoginPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input = page.get_by_label("Username")
        self.password_input = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.error_message = page.locator('[data-test="error"]')
        self.products_heading = page.get_by_text("Products", exact=True)

    @allure.step("Open demo site: {base_url}")
    def open(self, base_url: str) -> None:
        self.navigate(base_url)

    @allure.step("Log in as {username}")
    def login(self, username: str, password: str) -> None:
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()

    @allure.step("Assert login succeeded")
    def expect_logged_in(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/inventory\.html$"))
        expect(self.products_heading).to_be_visible()

    @allure.step("Assert error: {text}")
    def expect_error(self, text: str) -> None:
        expect(self.error_message).to_contain_text(text)
