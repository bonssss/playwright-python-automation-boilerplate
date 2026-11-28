"""Zero-config example tests against a public demo application.

These run immediately after cloning; no .env or secrets are required.
"""

import pytest

from config.config import Config
from pages.demo_login_page import DemoLoginPage
from test_data.loader import load_json

USERS = load_json("users.json")


@pytest.mark.demo
def test_valid_login(browser_page):
    login_page = DemoLoginPage(browser_page)
    login_page.open(Config.DEMO_BASE_URL)

    user = USERS["valid_user"]
    login_page.login(user["username"], user["password"])

    login_page.expect_logged_in()


@pytest.mark.demo
def test_invalid_login_shows_error(browser_page):
    login_page = DemoLoginPage(browser_page)
    login_page.open(Config.DEMO_BASE_URL)

    user = USERS["invalid_user"]
    login_page.login(user["username"], user["password"])

    login_page.expect_error("Username and password do not match")
