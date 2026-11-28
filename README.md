# Playwright Python Automation Boilerplate

A production-ready starting point for UI test automation with **Playwright + pytest** and the **Page Object Model (POM)**.

It ships with **zero-config example tests that run right after cloning**, plus clearly marked templates for your own application's login and OTP flows.

---

## Features

- Page Object Model with a reusable `BasePage`
- One browser fixture, configurable for Chromium / Firefox / WebKit
- Real assertions via Playwright's auto-waiting `expect` API — no `time.sleep()`
- Environment-based configuration with `.env.example` and fail-fast validation
- JSON-driven test data loader
- Unique, per-test screenshots on failure
- Self-contained HTML report
- GitHub Actions workflow with dependency caching, secrets and artifact upload
- `app` / `demo` markers so example and application tests stay separate

---

## Quick start

Requires **Python 3.11+**.

```bash
git clone https://github.com/yourusername/playwright-python-automation-boilerplate.git
cd playwright-python-automation-boilerplate

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

python -m pip install -r requirements.txt
playwright install --with-deps     # or: playwright install chromium

cp .env.example .env               # optional for the demo tests
pytest                             # demo tests pass, app tests skip
```

Open `reports/report.html` for the results.

---

## Project structure

```text
.
├── config/
│   ├── __init__.py
│   └── config.py              # environment-driven settings + validation
├── fixtures/
│   ├── __init__.py
│   └── browser_fixture.py     # browser_page + app_page fixtures
├── pages/
│   ├── base_page.py           # shared navigation / interaction / assertion helpers
│   ├── demo_login_page.py     # working example against a public demo site
│   ├── login_page.py          # template for your app's login page
│   └── forgot_password_page.py# template for your app's OTP flow
├── test_data/
│   ├── loader.py              # load_json("users.json")
│   └── users.json             # example test data
├── tests/
│   ├── test_demo_login.py     # marker: demo — runs immediately
│   ├── test_login.py          # marker: app  — needs your .env
│   └── test_forgot_password.py# marker: app  — needs your .env
├── utils/
│   ├── logger.py              # loguru facade
│   └── screenshot.py          # unique failure screenshots
├── .github/workflows/
│   └── playwright_python.yml
├── .env.example
├── conftest.py                # plugin registration + failure hook
├── pytest.ini
├── requirements.txt
└── README.md
```

Generated output (`reports/`) and `.env` are gitignored.

---

## Configuration

Copy `.env.example` to `.env`. All values can also be supplied as real environment variables (useful in CI).

| Variable | Default | Purpose |
|---|---|---|
| `DEMO_BASE_URL` | `https://www.saucedemo.com` | Public demo app used by the `demo` tests |
| `BASE_URL` | _(empty)_ | Your application; `app` tests skip while empty |
| `USER_NAME` | _(empty)_ | Login / email for your application |
| `PASSWORD` | _(empty)_ | Password for your application |
| `TEST_OTP` | _(empty)_ | OTP for the forgot-password template test |
| `BROWSER` | `chromium` | `chromium`, `firefox` or `webkit` |
| `HEADLESS` | `true` | Set `false` to watch the browser locally |
| `SLOW_MO` | `0` | Milliseconds of delay per Playwright action (debugging) |
| `VIEWPORT_WIDTH` / `VIEWPORT_HEIGHT` | `1280` / `720` | Browser viewport |
| `DEFAULT_TIMEOUT` | `10000` | Default locator timeout in ms |
| `LOG_LEVEL` | `INFO` | Loguru log level |
| `REPORT_DIR` / `SCREENSHOT_DIR` | `reports/...` | Output locations |

`Config.validate()` rejects an unsupported browser or invalid timeout/viewport at fixture setup, so you get a clear error instead of a mysterious crash.

---

## Running tests

```bash
pytest                          # everything: demo passes, app skips if unconfigured
pytest -m demo                  # only the zero-config examples
pytest -m app                   # only your application tests
pytest tests/test_demo_login.py # a single file
pytest -k invalid               # by test name
BROWSER=firefox pytest          # another browser
HEADLESS=false pytest -m demo   # watch the browser
```

---

## Writing a test

1. **Put locators in a page object, not in the test.** Prefer `get_by_role(name=...)` or `get_by_test_id(...)`. Avoid positional XPath like `(//input[...])[1]`.
2. **Use `expect()` instead of sleeps** — Playwright retries until the condition is met, which removes flakiness.
3. **Always assert an outcome.** A test that only performs clicks proves nothing.
4. **Use the right fixture:** `browser_page` for generic tests, `app_page` for tests that need your configured application (it skips cleanly otherwise).
5. **Add a marker** (`@pytest.mark.app` or `@pytest.mark.demo`) and register new markers in `pytest.ini`.

Minimal example:

```python
import pytest
from config.config import Config
from pages.demo_login_page import DemoLoginPage
from test_data.loader import load_json

@pytest.mark.demo
def test_valid_login(browser_page):
    user = load_json("users.json")["valid_user"]
    page = DemoLoginPage(browser_page)
    page.open(Config.DEMO_BASE_URL)
    page.login(user["username"], user["password"])
    page.expect_logged_in()
```

---

## Test data

`test_data/loader.py` loads JSON fixtures relative to its own folder, so tests do not depend on the current working directory:

```python
from test_data.loader import load_json

users = load_json("users.json")
```

Add your own JSON files there and keep real credentials out of git.

---

## Reports and screenshots

- HTML report: `reports/report.html` (configured once in `pytest.ini`, self-contained).
- Failure screenshots: `reports/screenshots/<sanitized-test-nodeid>_<timestamp>.png`.
- Both directories are generated and gitignored. CI uploads them as an artifact on every run, including failures.

---

## CI/CD

`.github/workflows/playwright_python.yml` runs on pushes and pull requests to `master` and `dev`. It caches pip downloads, installs all browsers, runs `pytest`, and uploads the report/screenshots.

To enable your application tests in CI, add repository secrets:

| Secret | Value |
|---|---|
| `BASE_URL` | Your application URL |
| `USER_NAME` | Test user |
| `PASSWORD` | Test password |
| `TEST_OTP` | OTP used by the forgot-password test |

Without these secrets, the `app` tests skip and the workflow still passes — forks work out of the box. If you use GitHub Environments, add an `environment:` block to the job and store the secrets there instead.

---

## Adapting it to your application

1. Set `BASE_URL`, `USER_NAME` and `PASSWORD` in `.env`.
2. Replace the locators in `pages/login_page.py` with selectors from your app.
3. Adjust `LoginPage.expect_logged_in()` to assert a real post-login state (title, URL or a visible element).
4. Do the same in `pages/forgot_password_page.py`; provide `TEST_OTP` through config or a test-only endpoint — never an interactive prompt.
5. Run `pytest -m app`. Keep `tests/test_demo_login.py` as a smoke test that proves the framework itself works.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Executable doesn't exist` | Run `playwright install --with-deps` |
| `ModuleNotFoundError: playwright` | Activate the virtual env and reinstall `requirements.txt` |
| `Strict mode violation: locator resolved to N elements` | Make the locator specific: add a name to `get_by_role` or use `get_by_test_id` |
| App tests skipped | Set `BASE_URL`, `USER_NAME` and `PASSWORD` in `.env` |
| Browser fails to start locally | Set `HEADLESS=true`, or install system dependencies with `playwright install-deps` |

---

## Roadmap (not included yet)

These are deliberate next steps, not hidden gaps:

- Parallel execution (`pytest-xdist`)
- Allure reporting
- Video recording and Playwright trace viewer
- API/UI test mixing and database assertions
- Cross-browser matrix in CI

---

## Author

Created by **Bonsa Desalegn**.
