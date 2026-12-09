import re

import allure
import pytest
from playwright.async_api import expect

from framework.pages.flexplus_page import FlexPlusPage, app_url

# Reference pattern for FlexPlus UI tests (port of e2e/flexplus/navigation-dashboard.spec.ts):
#  - the logged-in session comes from conftest.py; every test gets its own fresh page
#  - navigation through FlexPlusPage.open_route (verifies rendered content)
#  - retrying assertions only; the TestRail id is the `testrail` marker

pytestmark = [pytest.mark.asyncio(loop_scope="session"), pytest.mark.smoke]


@allure.feature("FlexPlus navigation and VPP dashboard")
class TestNavigationDashboard:
    @pytest.mark.testrail("C9075722")
    async def test_navigate_to_sign_in_page(self, fresh_page):
        await fresh_page.goto(app_url())
        await expect(fresh_page.get_by_role("textbox", name="Username")).to_be_visible()
        await expect(fresh_page.get_by_role("textbox", name="Password")).to_be_visible()
        await expect(fresh_page.get_by_role("button", name="Log in")).to_be_visible()

    @pytest.mark.testrail("C9075723")
    async def test_sign_in_with_the_configured_qa_account(self, page):
        await FlexPlusPage(page).open_route("/pages/sched/vpp")
        await expect(page.get_by_text("Market VPP Products", exact=True).first).to_be_visible()

    @pytest.mark.testrail("C9075725")
    async def test_verify_primary_module_navigation(self, page):
        fp = FlexPlusPage(page)
        await fp.open_route("/pages/sched/vpp")
        await fp.open_nav()
        for name in ["Dashboard", "Monitoring", "Programs", "Resources", "Energy markets", "Reports", "Messaging"]:
            await expect(page.get_by_role("link", name=name, exact=True)).to_be_visible()

    @pytest.mark.testrail("C9075726")
    async def test_open_every_primary_module(self, page):
        fp = FlexPlusPage(page)
        for route in [
            "/pages/sched/vpp", "/pages/monitoring", "/pages/programs", "/pages/resources/accounts",
            "/pages/energymarkets", "/pages/reports/events", "/pages/messages/dashboard",
        ]:
            await fp.open_route(route)

    @pytest.mark.testrail("C9075729")
    async def test_verify_vpp_dashboard_controls(self, page):
        await FlexPlusPage(page).open_route("/pages/sched/vpp")
        for name in ["Market products", "Events List", "Chart layers"]:
            await expect(page.get_by_role("button", name=name)).to_be_visible()
        await expect(page.get_by_role("button", name=re.compile("Refresh"))).to_be_visible()
        await expect(page.get_by_role("button", name=re.compile("Export to CSV"))).to_be_visible()

    @pytest.mark.testrail("C9075730")
    async def test_verify_vpp_graph_data_and_empty_states(self, page):
        fp = FlexPlusPage(page)
        await fp.open_route("/pages/sched/vpp")
        await fp.expect_any_visible(page.locator('svg, canvas, [role="img"]'), page.get_by_text(re.compile("No data", re.I)))

    @pytest.mark.testrail("C9075732")
    async def test_inspect_monitoring_views(self, page):
        fp = FlexPlusPage(page)
        await fp.open_route("/pages/monitoring")
        await fp.expect_texts_visible(["Program", "Service points", "Devices"])
