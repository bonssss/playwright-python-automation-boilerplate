"""Example test for your own application's login page.

Requires BASE_URL, USER_NAME and PASSWORD in .env; skips with a clear reason
when they are not configured. Run only these with ``pytest -m app``.
"""

import pytest

from pages.login_page import LoginPage


@pytest.mark.app
def test_login_with_valid_credentials(app_page):
    login_page = LoginPage(app_page)
    login_page.open()
    login_page.login()

    login_page.expect_logged_in()
