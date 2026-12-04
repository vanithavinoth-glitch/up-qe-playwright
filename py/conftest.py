"""FlexPlus pytest fixtures (synchronous pytest-playwright).

One login per session; the anchor tab stays open until the session ends (FlexPlus drops the server session when the
logged-in tab closes). Every test gets its own NEW tab in that context, so one failing test cannot break the rest.
Bounded waits: Playwright's defaults are unlimited, which once hung a run for 22 minutes.
"""
from pathlib import Path

import pytest
from playwright.sync_api import BrowserContext, Page, expect

from helpers.auth import ensure_flexplus_session

ACTION_TIMEOUT_MS = 60_000
NAVIGATION_TIMEOUT_MS = 90_000
expect.set_options(timeout=10_000)


@pytest.fixture(scope="session")
def auth_context(browser):
    context = browser.new_context()
    context.set_default_timeout(ACTION_TIMEOUT_MS)
    context.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)
    anchor = ensure_flexplus_session(context)  # stays open until the session ends
    yield context
    anchor.close()
    context.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Failure diagnostics: pytest-playwright only captures pages from its own `context` fixture, and ours come from
    the shared session context, so save a screenshot of the test's page ourselves."""
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        p = item.funcargs.get("page") or item.funcargs.get("fresh_page")
        if p is not None:
            out = Path("test-results/py")
            out.mkdir(parents=True, exist_ok=True)
            try:
                p.screenshot(path=str(out / f"{item.name}.png"), timeout=10_000)
            except Exception:  # noqa: BLE001 - diagnostics must never mask the real failure
                pass


@pytest.fixture
def page(auth_context: BrowserContext):
    p = auth_context.new_page()
    yield p
    p.close()


@pytest.fixture
def fresh_page(browser):
    """An unauthenticated page for login-page tests (a separate context, no shared session)."""
    context = browser.new_context()
    context.set_default_timeout(ACTION_TIMEOUT_MS)
    context.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)
    p = context.new_page()
    yield p
    context.close()


@pytest.fixture(scope="session")
def api_client():
    from helpers.flex_api import FlexApi

    return FlexApi()
