# Playwright Python Automation Boilerplate

A production-ready starting point for UI test automation with **Playwright + pytest** and the **Page Object Model (POM)**.

It ships with **zero-config example tests that run right after cloning**, plus clearly marked templates for your own application's login and OTP flows.

---

## Features

- Page Object Model with a reusable `BasePage` and Allure steps
- One browser fixture, configurable for Chromium / Firefox / WebKit
- Real assertions via Playwright's auto-waiting `expect` API — no `time.sleep()`
- Parallel execution with `pytest-xdist`
- Allure reporting plus a self-contained HTML report
- Video recording and trace snapshots, with `retain-on-failure` support
- Environment-based configuration with `.env.example` and fail-fast validation
- JSON-driven test data loader
- Unique, per-test screenshots on failure
- GitHub Actions cross-browser matrix with caching, secrets and artifact upload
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

Open `reports/report.html` for the HTML results. To browse Allure locally (requires Java):

```bash
allure serve allure-results
```

---

## Project structure

```text
.
├── config/
│   ├── __init__.py
│   └── config.py              # environment-driven settings + validation
├── fixtures/
│   ├── __init__.py
│   └── browser_fixture.py     # browser_page + app_page, video/trace capture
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
│   ├── artifacts.py           # safe filenames + failure tracking
│   ├── logger.py              # loguru facade
│   └── screenshot.py          # unique failure screenshots
├── .github/workflows/
│   └── playwright_python.yml  # 3-browser matrix
├── .env.example
├── conftest.py                # plugin registration + failure hook
├── pytest.ini
├── requirements.txt
└── README.md
```

Generated output (`reports/`, `allure-results/`) and `.env` are gitignored.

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
| `VIDEO` | `off` | `off`, `on` or `retain-on-failure` |
| `TRACE` | `off` | `off`, `on` or `retain-on-failure` |
| `REPORT_DIR` | `reports` | HTML report / screenshot / video / trace root |
| `SCREENSHOT_DIR` | `reports/screenshots` | Failure screenshots |
| `VIDEO_DIR` | `reports/videos` | Recorded videos |
| `TRACE_DIR` | `reports/traces` | Trace ZIP files |
| `ALLURE_RESULTS` | `allure-results` | Allure result JSON files |
| `LOG_LEVEL` | `INFO` | Loguru log level |

`Config.validate()` rejects an unsupported browser, timeout, viewport or capture mode at fixture setup, so you get a clear error instead of a mysterious crash.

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

### Parallel execution

`pytest-xdist` is installed. Use `-n auto` for one worker per CPU, or a fixed count:

```bash
pytest -n auto                  # all cores
pytest -n 2 -m demo             # two workers
```

Each test gets its own browser context, and screenshot/video/trace filenames include a process id, so parallel runs never overwrite each other's artifacts.

### Video and traces

Recording is disabled by default because it adds overhead. Enable it with:

```bash
VIDEO=on TRACE=on pytest -m demo           # record everything
VIDEO=retain-on-failure pytest              # keep video only for failures
TRACE=retain-on-failure pytest              # keep traces only for failures
```

Videos land in `reports/videos/<test>.webm` and traces in `reports/traces/<test>.zip`. Open a trace with:

```bash
playwright show-trace reports/traces/<test>.zip
# or: https://trace.playwright.dev
```

### Allure

Allure results are written on every run (`--alluredir` is in `pytest.ini`). Page actions are wrapped in `@allure.step`, and failure screenshots are attached automatically.

```bash
pip install allure-cli           # optional helper, or use the Allure CLI
allure serve allure-results      # requires Java
```

CI uploads `allure-results/` as an artifact so you can render the report locally after a run.

---

## Writing a test

1. **Put locators in a page object, not in the test.** Prefer `get_by_role(name=...)` or `get_by_label(...)`. Avoid positional XPath like `(//input[...])[1]`.
2. **Use `expect()` instead of sleeps** — Playwright retries until the condition is met, which removes flakiness.
3. **Always assert an outcome.** A test that only performs clicks proves nothing.
4. **Use the right fixture:** `browser_page` for generic tests, `app_page` for tests that need your configured application (it skips cleanly otherwise).
5. **Add a marker** (`@pytest.mark.app` or `@pytest.mark.demo`) and register new markers in `pytest.ini`.
6. **Wrap multi-step page actions in `@allure.step`** so reports describe behaviour, not just clicks.

Minimal example:

```python
import allure
import pytest
from config.config import Config
from pages.demo_login_page import DemoLoginPage
from test_data.loader import load_json

@pytest.mark.demo
@allure.epic("Authentication")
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

## Reports and artifacts

| Output | Location | Gitignored |
|---|---|---|
| HTML report | `reports/report.html` | yes |
| Failure screenshots | `reports/screenshots/` | yes |
| Videos | `reports/videos/` | yes |
| Traces | `reports/traces/` | yes |
| Allure results | `allure-results/` | yes |

CI uploads all of these per browser after every run, including failures.

---

## CI/CD

`.github/workflows/playwright_python.yml` runs on pushes and pull requests to `master` and `dev`.

- **Cross-browser matrix:** Chromium, Firefox and WebKit each run in a separate job (`fail-fast: false`).
- **Parallel:** each job runs `pytest -n auto`.
- **Diagnostics:** `VIDEO` and `TRACE` are set to `retain-on-failure`, so only failing tests produce videos/traces.
- **Caching:** pip downloads are cached against `requirements.txt`.
- **Artifacts:** `playwright-report-<browser>` contains the HTML report, screenshots, videos, traces and Allure results.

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
| `Strict mode violation: locator resolved to N elements` | Make the locator specific: add a name to `get_by_role` or use `get_by_label` |
| App tests skipped | Set `BASE_URL`, `USER_NAME` and `PASSWORD` in `.env` |
| Browser fails to start locally | Set `HEADLESS=true`, or install system dependencies with `playwright install-deps` |
| Empty Allure report | Check `allure-results/` exists; `allure serve` needs Java |
| Artifacts missing after a parallel run | Look for the process-id suffix in filenames; each worker writes its own files |

---

## Not included yet

Possible next steps beyond this boilerplate:

- API/UI test mixing and database assertions
- Test data factories / Faker integration
- Allure report generation hosted on GitHub Pages
- Visual regression via screenshot comparison

---

## Author

Created by **Bonsa Desalegn**.
