"""Example test for an OTP-based forgot-password flow.

Requires BASE_URL, USER_NAME and TEST_OTP in .env. The OTP comes from config
instead of an interactive ``input()`` prompt, so this works in CI.
"""

import pytest

from config.config import Config
from pages.forgot_password_page import ForgotPasswordPage
from pages.login_page import LoginPage


@pytest.mark.app
def test_forgot_password_with_otp(app_page):
    if not Config.TEST_OTP:
        pytest.skip("Set TEST_OTP in .env to run the OTP verification test.")

    login_page = LoginPage(app_page)
    forgot_password = ForgotPasswordPage(app_page)

    login_page.open()
    forgot_password.open_forgot_password()
    forgot_password.request_otp(Config.USER_NAME)
    forgot_password.verify_otp(Config.TEST_OTP)

    forgot_password.expect_success()
