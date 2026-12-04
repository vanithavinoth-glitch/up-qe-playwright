"""FlexPlus Programs page object: list, Add Program dialog, create a QA_AUTO program."""
import re

from playwright.async_api import Locator, expect

from framework.pages.flexplus_page import FlexPlusPage, qa_name
from framework.utils.records import record_created


class ProgramsPage(FlexPlusPage):
    def dialog(self) -> Locator:
        return self.page.locator("[role=dialog]").filter(visible=True).first

    async def open_add_program(self) -> Locator:
        """Open the Add Program dialog. Opened too early it shows 'configuring program types - please try again' with a
        Retry button: wait for the list and the network to settle first (verified tenant fact, standards.md; the one
        place a network-idle wait is allowed, tests must not), then wait for the form OR Retry and click Retry."""
        await self.open_route("/pages/programs", "Add program")
        await expect(self.page.get_by_role("row").nth(1)).to_be_visible()
        await self.page.wait_for_load_state("networkidle")
        await self.page.get_by_role("button", name=re.compile("Add program", re.I)).click()
        form = self.dialog().get_by_role("textbox", name=re.compile("Identifier"))
        retry = self.dialog().get_by_role("button", name="Retry")
        for _ in range(6):
            await expect(form.or_(retry).first).to_be_visible(timeout=20_000)
            if await form.is_visible():
                return self.dialog()
            await retry.dispatch_event("click")  # the panel re-renders, so a normal click never sees a stable element
        await expect(form).to_be_visible(timeout=20_000)
        return self.dialog()

    async def fill_program(self, dlg: Locator, identifier: str, program_type: str = "DR - Time of Use") -> None:
        """Fill the Add Program form (does not submit). `program_type` is the exact Program type menu option."""
        await dlg.get_by_role("textbox", name=re.compile("Identifier")).fill(identifier)
        await dlg.get_by_role("textbox", name="Name").fill(identifier)
        await dlg.get_by_role("button", name="(Select a program type)").click()
        await self.page.get_by_text(program_type, exact=True).filter(visible=True).first.click()
        await dlg.get_by_role("textbox", name="Description").fill("QA_AUTO synthetic description")
        await dlg.get_by_role("textbox", name="Program overview").fill("QA_AUTO synthetic overview")

    async def create_program(self, label: str = "Program", program_type: str | None = None) -> str:
        """Create a QA_AUTO program through the UI and return its identifier."""
        identifier = qa_name(label)
        dlg = await self.open_add_program()
        await self.fill_program(dlg, identifier, program_type or "DR - Time of Use")
        await dlg.get_by_role("button", name="Submit").click()
        await expect(self.page.get_by_text("Operation successful")).to_be_visible(timeout=20_000)
        record_created("program", identifier)
        await self.page.get_by_role("button", name="OK").click()
        return identifier
