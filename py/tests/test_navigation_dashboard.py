import re

import pytest
from playwright.sync_api import Page, expect

from helpers.flexplus import app_url, expect_any_visible, expect_texts_visible, open_nav, open_route

# Reference pattern for generated FlexPlus Python specs (port of e2e/flexplus/navigation-dashboard.spec.ts):
#  - the logged-in session comes from conftest.py; every test gets its own fresh page
#  - navigation through open_route (verifies rendered content)
#  - retrying assertions only
# Test names carry the TestRail id: test_c<id>_<slug>.

pytestmark = pytest.mark.smoke


def test_c9075722_navigate_to_sign_in_page(fresh_page: Page):
    fresh_page.goto(app_url())
    expect(fresh_page.get_by_role("textbox", name="Username")).to_be_visible()
    expect(fresh_page.get_by_role("textbox", name="Password")).to_be_visible()
    expect(fresh_page.get_by_role("button", name="Log in")).to_be_visible()


def test_c9075723_sign_in_with_the_configured_qa_account(page: Page):
    open_route(page, "/pages/sched/vpp")
    expect(page.get_by_text("Market VPP Products", exact=True).first).to_be_visible()


def test_c9075725_verify_primary_module_navigation(page: Page):
    open_route(page, "/pages/sched/vpp")
    open_nav(page)
    for name in ["Dashboard", "Monitoring", "Programs", "Resources", "Energy markets", "Reports", "Messaging"]:
        expect(page.get_by_role("link", name=name, exact=True)).to_be_visible()


def test_c9075726_open_every_primary_module(page: Page):
    for route in [
        "/pages/sched/vpp", "/pages/monitoring", "/pages/programs", "/pages/resources/accounts",
        "/pages/energymarkets", "/pages/reports/events", "/pages/messages/dashboard",
    ]:
        open_route(page, route)


def test_c9075729_verify_vpp_dashboard_controls(page: Page):
    open_route(page, "/pages/sched/vpp")
    for name in ["Market products", "Events List", "Chart layers"]:
        expect(page.get_by_role("button", name=name)).to_be_visible()
    expect(page.get_by_role("button", name=re.compile("Refresh"))).to_be_visible()
    expect(page.get_by_role("button", name=re.compile("Export to CSV"))).to_be_visible()


def test_c9075730_verify_vpp_graph_data_and_empty_states(page: Page):
    open_route(page, "/pages/sched/vpp")
    expect_any_visible(page.locator('svg, canvas, [role="img"]'), page.get_by_text(re.compile("No data", re.I)))


def test_c9075732_inspect_monitoring_views(page: Page):
    open_route(page, "/pages/monitoring")
    expect_texts_visible(page, ["Program", "Service points", "Devices"])
