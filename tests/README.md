# Python test suite (pytest + Playwright, asynchronous)

Team standard (confirmed with Rohan Datar): pytest with Playwright for Python, following the existing `framework/` style.
The TypeScript suite in `e2e/` is a frozen reference; new tests are written here.

## Layout
| Path | Purpose |
|---|---|
| `tests/ui/<product>/test_<module>.py` | UI tests, class-based, `async def test_...` |
| `tests/api/` | API tests |
| `framework/pages/` | Page objects (extend `BasePage`): `flexplus_page.py` (login, routes, nav), `programs_page.py` |
| `framework/utils/` | Shared utilities: `records.py` (cleanup log), `flex_api.py` and `flex_auth.py` (REST, unverified) |
| `conftest.py` (root) | Generic fixtures, `--browser` / `--headed` options, TestRail id hook |
| `tests/ui/flexplus/conftest.py` | FlexPlus session: one login per run, a fresh tab per test |
| `pytest.ini` | Markers, Allure and JSON report options |

## Setup
```
python3 -m venv .venv
.venv/bin/pip install -e .          # installs the dependencies in pyproject.toml
.venv/bin/playwright install chromium firefox webkit
cp .env.example .env                # fill APP_URL, APP_USERNAME, APP_PASSWORD (never commit .env)
```
Behind the corporate proxy also export `REQUESTS_CA_BUNDLE` and `SSL_CERT_FILE` pointing at the corporate CA bundle.

## Run
```
.venv/bin/pytest tests/ui/flexplus                       # headless, chromium
.venv/bin/pytest tests/ui/flexplus --browser firefox     # chromium | firefox | webkit
.venv/bin/pytest tests/ui/flexplus --headed -m smoke     # watch a stage
.venv/bin/pytest tests/ui/flexplus --collect-only -q     # list tests without running
```
Run one process at a time against the FlexPlus tenant: it keeps a single stable session, and a second run ends the first.

## Writing a test
1. Put the TestRail id on the test: `@pytest.mark.testrail("C9075739")`. Add a stage marker if the case has stages (`fixture`, `preflight`, ...; declared in `pytest.ini`).
2. Add `pytestmark = [pytest.mark.asyncio(loop_scope="session")]` at module level (the logged-in session lives on the session event loop).
3. Use the `page` fixture (a fresh tab in the logged-in session) or `fresh_page` (unauthenticated, for login tests).
4. Navigate and act through page objects (`FlexPlusPage(page).open_route("/pages/programs")`). Never write login or URL code in a test.
5. Use only retrying assertions (`await expect(locator)...`). No `time.sleep`, `wait_for_timeout` or `networkidle` in tests.
6. Create the data a test needs through a helper that names records `QA_AUTO_<timestamp>_<label>` and logs them (`record_created`).
7. Add a row to `products/<product>/helper-catalog.md` for every new page-object method; `node scripts/lint-specs.js` checks this.

Reference tests: `tests/ui/flexplus/test_navigation_dashboard.py`, `test_programs.py`.

## Results and reporting
- Allure results go to `reports/allure-results`; the JSON report to `.qa-pipeline/logs/pytest-results.json` (read by `node scripts/update-coverage.js`, which maps each `testrail` marker to a case).
- Failure screenshots: `test-results/flexplus/`.

## Known limits
- WebKit cannot connect to the QA host from some networks (Chromium and Firefox verified).
- The REST helpers need `FLEX_API_BASE_URL`, `FLEX_CLIENT_ID`, `FLEX_CLIENT_SECRET` in `.env` and have not run against the tenant.
- A backend slowdown shows as a "Loading programs" spinner and timeouts: re-run once before changing a test.
