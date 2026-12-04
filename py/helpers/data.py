"""Test-data helpers (UI). Tests create the records they need, named QA_AUTO_<timestamp>_<label>; every record is
logged by records.record_created for later cleanup (cleanup may only delete what is listed there)."""
import re

from playwright.sync_api import Locator, Page, expect

from helpers.flexplus import open_route, qa_name
from helpers.records import record_created


def dialog(page: Page) -> Locator:
    return page.locator("[role=dialog]").filter(visible=True).first


def open_add_program(page: Page) -> Locator:
    """Open the Add Program dialog. Opened too early it shows 'configuring program types - please try again' with a
    Retry button: click Add once, then wait for the form OR the Retry button and click Retry (bounded, no sleeps)."""
    open_route(page, "/pages/programs", "Add program")
    expect(page.get_by_role("row").nth(1)).to_be_visible()  # the list has rendered
    # Verified tenant fact (standards.md): the program-type configuration loads after the list renders, and clicking Add
    # before the network settles leaves the dialog stuck on 'Retry'. This is the one place a network-idle wait is allowed;
    # specs must not use it (lint-specs.js).
    page.wait_for_load_state("networkidle")
    page.get_by_role("button", name=re.compile("Add program", re.I)).click()
    form = dialog(page).get_by_role("textbox", name=re.compile("Identifier"))
    retry = dialog(page).get_by_role("button", name="Retry")
    for _ in range(6):
        expect(form.or_(retry).first).to_be_visible(timeout=20_000)
        if form.is_visible():
            return dialog(page)
        retry.dispatch_event("click")  # the panel re-renders, so a normal click never sees a stable element
    expect(form).to_be_visible(timeout=20_000)
    return dialog(page)


def fill_program(page: Page, dlg: Locator, identifier: str, program_type: str = "DR - Time of Use") -> None:
    """Fill the Add Program form (does not submit). `program_type` is the exact Program type menu option."""
    dlg.get_by_role("textbox", name=re.compile("Identifier")).fill(identifier)
    dlg.get_by_role("textbox", name="Name").fill(identifier)
    dlg.get_by_role("button", name="(Select a program type)").click()
    page.get_by_text(program_type, exact=True).filter(visible=True).first.click()
    dlg.get_by_role("textbox", name="Description").fill("QA_AUTO synthetic description")
    dlg.get_by_role("textbox", name="Program overview").fill("QA_AUTO synthetic overview")


def create_program_ui(page: Page, label: str = "Program", program_type: str | None = None) -> str:
    """Create a QA_AUTO program through the UI and return its identifier."""
    identifier = qa_name(label)
    dlg = open_add_program(page)
    fill_program(page, dlg, identifier, program_type or "DR - Time of Use")
    dlg.get_by_role("button", name="Submit").click()
    expect(page.get_by_text("Operation successful")).to_be_visible(timeout=20_000)
    record_created("program", identifier)
    page.get_by_role("button", name="OK").click()
    return identifier
