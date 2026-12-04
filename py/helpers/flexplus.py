"""Shared FlexPlus helpers (synchronous Playwright). Specs import these; they never write login or navigation code.

FlexPlus is a hash-routed SPA: https://<host>/flex-plus/#/pages/<route>. Routes are passed WITHOUT a leading '#'.
"""
import os
import re
import time
from urllib.parse import urlparse, urlunparse

from dotenv import load_dotenv
from playwright.sync_api import Locator, Page, expect

load_dotenv()

QA_HOST = "qa-test-flexkiosk.ks.autogridsystems.net"

# A heading/landmark that proves each route really rendered (not just that the URL changed).
LANDMARKS = {
    "/pages/sched/vpp": "Market VPP Products",
    "/pages/programs": "Add program",
    "/pages/monitoring": "Service points",
}


def app_url() -> str:
    raw = os.environ.get("APP_URL")
    if not raw:
        raise RuntimeError("APP_URL is required (set it in .env).")
    host = urlparse(raw).hostname
    if host != QA_HOST:
        raise RuntimeError(f"APP_URL must target the FlexPlus QA host {QA_HOST}, got {host}.")
    return raw


def _clean(route: str) -> str:
    return "/" + re.sub(r"^/?#?/?", "", route)


def route_url(route: str) -> str:
    p = urlparse(app_url())
    return urlunparse(p._replace(fragment=_clean(route)))


def visible_text(page: Page, text: str) -> Locator:
    """Text locator that ignores hidden duplicates (e.g. collapsed nav dropdown items with the same label)."""
    return page.get_by_text(text).filter(visible=True).first


def open_route(page: Page, route: str, landmark: str | None = None) -> None:
    """Navigate to a route and wait until the app has actually rendered it."""
    clean = _clean(route)
    page.goto(route_url(clean))
    expect(page).to_have_url(re.compile("#" + re.escape(clean) + "$"))
    expect(page.get_by_role("textbox", name="Username")).to_have_count(0)  # not bounced to login
    text = landmark or LANDMARKS.get(clean)
    if text:
        expect(visible_text(page, text)).to_be_visible()


def login(page: Page) -> None:
    """Log in through the UI. Used only by the session fixture and the login tests."""
    user, pwd = os.environ.get("APP_USERNAME"), os.environ.get("APP_PASSWORD")
    if not user or not pwd:
        raise RuntimeError("APP_USERNAME and APP_PASSWORD must be set in .env.")
    page.goto(app_url(), wait_until="domcontentloaded", timeout=60_000)
    expect(page.get_by_role("textbox", name="Username")).to_be_visible(timeout=30_000)
    expect(page.get_by_role("textbox", name="Password")).to_be_visible(timeout=30_000)
    page.get_by_role("textbox", name="Username").fill(user)
    page.get_by_role("textbox", name="Password").fill(pwd)
    page.get_by_role("button", name="Log in").click()
    expect(page).to_have_url(re.compile(r"#/pages/sched/vpp"), timeout=45_000)
    expect(visible_text(page, LANDMARKS["/pages/sched/vpp"])).to_be_visible(timeout=30_000)


def open_nav(page: Page) -> None:
    """The primary navigation is collapsed behind the hamburger button; open it so the module links are visible."""
    dashboard = page.get_by_role("link", name="Dashboard", exact=True)
    if not dashboard.is_visible():
        page.get_by_role("navigation").get_by_role("button").first.click()
    expect(dashboard).to_be_visible()


def expect_texts_visible(page: Page, texts: list[str]) -> None:
    """Retrying visibility check for a list of visible texts."""
    for text in texts:
        expect(visible_text(page, text), f'"{text}" should be visible').to_be_visible()


def expect_any_visible(*locators: Locator, timeout: float = 10_000) -> None:
    """Retrying check that at least one of the locators becomes visible (e.g. chart OR 'No data')."""
    combined = locators[0]
    for loc in locators[1:]:
        combined = combined.or_(loc)
    expect(combined.first).to_be_visible(timeout=timeout)


def qa_name(label: str) -> str:
    """Unique, identifiable name for records created in QA."""
    return f"QA_AUTO_{int(time.time() * 1000)}_{label}"
