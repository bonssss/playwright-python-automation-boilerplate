"""Template page object for an OTP-based 'forgot password' flow.

All locators are name-based so they do not break Playwright strict mode when
the page contains more than one link or textbox. Adapt names to your app.
"""

from __future__ import annotations

import re

import allure
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class ForgotPasswordPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.forgot_password_link = page.get_by_role("link", name=re.compile("forgot", re.I))
        self.email_input = page.get_by_role("textbox", name=re.compile("email", re.I))
        self.send_otp_button = page.get_by_role("button", name=re.compile(r"send\s+otp", re.I))
        self.otp_input = page.get_by_role("textbox", name=re.compile(r"otp|code", re.I))
        self.verify_button = page.get_by_role("button", name=re.compile(r"verify\s+otp", re.I))
        self.success_message = page.get_by_text(re.compile(r"success|reset", re.I))

    @allure.step("Open forgot-password flow")
    def open_forgot_password(self) -> None:
        self.forgot_password_link.click()

    @allure.step("Request OTP for {email}")
    def request_otp(self, email: str) -> None:
        self.email_input.fill(email)
        self.send_otp_button.click()
        # Auto-wait replaces the old fixed time.sleep(5).
        expect(self.otp_input).to_be_visible()

    @allure.step("Verify OTP")
    def verify_otp(self, otp: str) -> None:
        self.otp_input.fill(otp)
        self.verify_button.click()

    @allure.step("Assert password reset succeeded")
    def expect_success(self) -> None:
        expect(self.success_message).to_be_visible()
