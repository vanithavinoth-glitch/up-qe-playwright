"""FlexPlus page object (asynchronous Playwright, same style as the other page objects).

FlexPlus is a hash-routed SPA: https://<host>/flex-plus/#/pages/<route>. Routes are passed WITHOUT a leading '#'.
Tests never write login, URL-building or navigation code: they use this class.
"""
import os
import re
import time
from urllib.parse import urlparse, urlunparse

from dotenv import load_dotenv
from playwright.async_api import Locator, Page, expect

from framework.pages.base_page import BasePage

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


def qa_name(label: str) -> str:
    """Unique, identifiable name for records created in QA."""
    return f"QA_AUTO_{int(time.time() * 1000)}_{label}"


def mailbox_plus_address(tag: str) -> str:
    """Plus-addressed QE test-mailbox address for `tag` (e.g. mailbox_plus_address('tc03a1')).
    Reads the mailbox from the GMAIL_ID env var by NAME only; the computed address is only ever
    passed to a Playwright fill() call and must never be logged, printed or written to a file."""
    mailbox = os.environ.get("GMAIL_ID")
    if not mailbox:
        raise RuntimeError("GMAIL_ID must be set in .env (QE test mailbox; the value is never logged).")
    at = mailbox.find("@")
    if at < 1:
        raise RuntimeError("GMAIL_ID must be a full email address (value not logged).")
    return f"{mailbox[:at]}+{tag}{mailbox[at:]}"


class FlexPlusPage(BasePage):
    @staticmethod
    def clean_route(route: str) -> str:
        return "/" + re.sub(r"^/?#?/?", "", route)

    def route_url(self, route: str) -> str:
        return urlunparse(urlparse(app_url())._replace(fragment=self.clean_route(route)))

    def visible_text(self, text: str) -> Locator:
        """Text locator that ignores hidden duplicates (e.g. collapsed nav dropdown items with the same label)."""
        return self.page.get_by_text(text).filter(visible=True).first

    async def open_route(self, route: str, landmark: str | None = None) -> None:
        """Navigate to a route and wait until the app has actually rendered it."""
        clean = self.clean_route(route)
        await self.page.goto(self.route_url(clean))
        await expect(self.page).to_have_url(re.compile("#" + re.escape(clean) + "$"))
        await expect(self.page.get_by_role("textbox", name="Username")).to_have_count(0)  # not bounced to login
        # The tenant bootstraps slowly: "Configuring program types" / "Configuring market products" shows until it is done.
        await expect(self.page.get_by_text(re.compile(r"Configuring (program types|market products)", re.I))).to_have_count(0, timeout=30_000)
        text = landmark or LANDMARKS.get(clean)
        if text:
            await expect(self.visible_text(text)).to_be_visible(timeout=30_000)

    async def login(self) -> None:
        """Log in through the UI. Used only by the session fixture and the login tests."""
        user, pwd = os.environ.get("APP_USERNAME"), os.environ.get("APP_PASSWORD")
        if not user or not pwd:
            raise RuntimeError("APP_USERNAME and APP_PASSWORD must be set in .env.")
        await self.page.goto(app_url(), wait_until="domcontentloaded", timeout=60_000)
        await expect(self.page.get_by_role("textbox", name="Username")).to_be_visible(timeout=30_000)
        await expect(self.page.get_by_role("textbox", name="Password")).to_be_visible(timeout=30_000)
        await self.page.get_by_role("textbox", name="Username").fill(user)
        await self.page.get_by_role("textbox", name="Password").fill(pwd)
        await self.page.get_by_role("button", name="Log in").click()
        await expect(self.page).to_have_url(re.compile(r"#/pages/sched/vpp"), timeout=45_000)
        await expect(self.visible_text(LANDMARKS["/pages/sched/vpp"])).to_be_visible(timeout=30_000)

    async def open_nav(self) -> None:
        """The primary navigation is collapsed behind the hamburger button; open it so the module links are visible."""
        dashboard = self.page.get_by_role("link", name="Dashboard", exact=True)
        if not await dashboard.is_visible():
            await self.page.get_by_role("navigation").get_by_role("button").first.click()
        await expect(dashboard).to_be_visible()

    async def expect_texts_visible(self, texts: list[str]) -> None:
        for text in texts:
            await expect(self.visible_text(text), f'"{text}" should be visible').to_be_visible()

    async def expect_any_visible(self, *locators: Locator, timeout: float = 10_000) -> None:
        """Retrying check that at least one of the locators becomes visible (e.g. chart OR 'No data')."""
        combined = locators[0]
        for loc in locators[1:]:
            combined = combined.or_(loc)
        await expect(combined.first).to_be_visible(timeout=timeout)
