"""FlexPlus UI fixtures (asynchronous pytest-playwright style, same as the rest of the framework).

One login per session; the anchor tab stays open until the session ends (FlexPlus drops the server session when the
logged-in tab closes, and rejects a replayed saved session, so no storage state). Every test gets its own NEW tab in
that context, so one failing test cannot break the rest. Waits are bounded: Playwright's defaults are unlimited, which
once hung a run for 22 minutes. Runs headless unless --headed is passed; --browser selects chromium, firefox or webkit.

Tests using these fixtures must run on the session event loop: `pytestmark = pytest.mark.asyncio(loop_scope="session")`.
"""
from pathlib import Path

import allure
import pytest
import pytest_asyncio
from playwright.async_api import async_playwright, expect

from framework.pages.flexplus_page import FlexPlusPage

ACTION_TIMEOUT_MS = 60_000
NAVIGATION_TIMEOUT_MS = 90_000
SHOT_DIR = Path("test-results/flexplus")
expect.set_options(timeout=10_000)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """Keep each phase's report on the item so fixtures can tell whether the test failed."""
    outcome = yield
    setattr(item, f"rep_{call.when}", outcome.get_result())


async def _shot(page, name: str) -> None:
    SHOT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        png = await page.screenshot(path=str(SHOT_DIR / f"{name}.png"), timeout=10_000)
        allure.attach(png, name=name, attachment_type=allure.attachment_type.PNG)
    except Exception:  # noqa: BLE001 - diagnostics must never mask the real failure
        pass


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def flexplus_browser(request):
    headless = not request.config.getoption("--headed")
    async with async_playwright() as p:
        browser = await getattr(p, request.config.getoption("--browser")).launch(headless=headless)
        yield browser
        await browser.close()


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def auth_context(flexplus_browser):
    context = await flexplus_browser.new_context(viewport={"width": 1920, "height": 1080})
    context.set_default_timeout(ACTION_TIMEOUT_MS)
    context.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)
    anchor = await context.new_page()
    await FlexPlusPage(anchor).login()  # the anchor stays open until the session ends
    yield context
    await anchor.close()
    await context.close()


@pytest_asyncio.fixture(loop_scope="session")
async def page(request, auth_context):
    """A fresh tab in the logged-in session (overrides the framework's generic `page` for FlexPlus tests)."""
    p = await auth_context.new_page()
    yield p
    rep = getattr(request.node, "rep_call", None)
    if rep is not None and rep.failed:
        await _shot(p, request.node.name)
    await p.close()


@pytest_asyncio.fixture(loop_scope="session")
async def fresh_page(request, flexplus_browser):
    """An unauthenticated page for login-page tests (a separate context, no shared session)."""
    context = await flexplus_browser.new_context(viewport={"width": 1920, "height": 1080})
    context.set_default_timeout(ACTION_TIMEOUT_MS)
    context.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)
    p = await context.new_page()
    yield p
    rep = getattr(request.node, "rep_call", None)
    if rep is not None and rep.failed:
        await _shot(p, request.node.name)
    await context.close()
