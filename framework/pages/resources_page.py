"""FlexPlus Resources page object for QA account and service-point creation."""
import re

from playwright.async_api import Locator, expect

from framework.pages.flexplus_page import FlexPlusPage, mailbox_plus_address
from framework.utils.records import record_created


class ResourcesPage(FlexPlusPage):
    def dialog(self) -> Locator:
        return self.page.locator("[role=dialog]").filter(visible=True).first

    @staticmethod
    def _require_qa_identifier(identifier: str) -> None:
        if not identifier.startswith("QA_AUTO_"):
            raise ValueError("Resource identifiers must start with QA_AUTO_.")

    async def create_account(
        self,
        identifier: str,
        name: str | None = None,
        account_type: str = "Residential",
    ) -> dict:
        """Create and verify a QA account through Resources > Accounts."""
        self._require_qa_identifier(identifier)
        account_name = name or identifier

        await self.open_route("/pages/resources/accounts", "Add account")
        await self.page.wait_for_load_state("networkidle")
        await self.page.get_by_role("button", name=re.compile("Add account", re.I)).click()

        form = self.dialog()
        await expect(form.get_by_role("button", name="Submit")).to_be_visible(timeout=20_000)
        await form.get_by_role("textbox", name="Identifier").fill(identifier)
        await form.get_by_role("textbox", name="Account Name").fill(account_name)

        account_type_button = form.get_by_role("row").filter(has_text="Account Type").get_by_role("button")
        await account_type_button.click()
        await self.page.get_by_text(account_type, exact=True).filter(visible=True).last.click()

        await form.get_by_role("button", name="Submit").click()
        await expect(self.page.get_by_text("Operation successful")).to_be_visible(timeout=30_000)
        record_created("account", identifier, {"name": account_name, "accountType": account_type})
        await self.page.get_by_role("button", name="OK").click()

        search = self.page.get_by_role("textbox", name="Account ID")
        await expect(search).to_be_visible(timeout=20_000)
        await search.fill(identifier)
        await self.page.keyboard.press("Enter")
        await expect(self.page.get_by_text(identifier, exact=True).filter(visible=True).last).to_be_visible(
            timeout=20_000
        )
        return {"identifier": identifier, "name": account_name, "account_type": account_type}

    async def create_service_point(self, identifier: str, account_id: str) -> dict:
        """Create and verify a QA service point linked to an existing account."""
        self._require_qa_identifier(identifier)
        self._require_qa_identifier(account_id)

        await self.open_route("/pages/resources/service_points", "Service points")
        await self.page.wait_for_load_state("networkidle")
        search = self.page.get_by_role("textbox", name=re.compile("Service Point ID", re.I))
        if await search.is_visible():
            await search.fill(identifier)
            await self.page.keyboard.press("Enter")

        await self.page.get_by_role("button", name=re.compile("Add service point", re.I)).click()
        form = self.dialog()
        await expect(form.get_by_role("button", name="Submit")).to_be_visible(timeout=20_000)
        await form.get_by_role("textbox", name="Identifier").fill(identifier)
        await form.get_by_role("textbox", name="Account ID").fill(account_id)

        await form.get_by_role("button", name="Submit").click()
        await expect(self.page.get_by_text("Operation successful")).to_be_visible(timeout=30_000)
        record_created("service_point", identifier, {"accountId": account_id})
        await self.page.get_by_role("button", name="OK").click()

        await expect(search).to_be_visible(timeout=20_000)
        await search.fill(identifier)
        await self.page.keyboard.press("Enter")
        result = self.page.get_by_role("button").filter(has_text=identifier[:22])
        await expect(result).to_have_count(1, timeout=20_000)
        await expect(result).to_contain_text(account_id[:20])
        return {"identifier": identifier, "account_id": account_id}

    async def create_device(
        self,
        identifier: str,
        service_point_id: str,
        mac_address: str,
        device_model: str = "Smart Meter",
    ) -> dict:
        """Create a device (default model: Smart Meter) via Resources > Devices > Add device, linked
        to an existing service point. The qe-test SPA intermittently redirects to the VPP dashboard
        mid-dialog (background refresh), which closes the form; retried as an idempotent whole (each
        attempt re-navigates and checks whether the device already exists before reopening the
        dialog). Ported from the verified TS `createSmartMeterDevice` (e2e/helpers/data.ts)."""
        self._require_qa_identifier(identifier)
        self._require_qa_identifier(service_point_id)
        search = self.page.get_by_role("textbox", name=re.compile("Device ID", re.I))

        async def _attempt_create() -> None:
            await self.open_route("/pages/resources/devices")
            await self.page.wait_for_load_state("networkidle")
            await search.fill(identifier)
            await self.page.keyboard.press("Enter")
            try:
                await self.page.get_by_text("Showing 1 of 1 devices", exact=True).wait_for(
                    state="visible", timeout=5_000
                )
                return  # a prior attempt already landed before a redirect
            except Exception:
                pass

            await self.page.get_by_role("button", name=re.compile("Add device", re.I)).click()
            form = self.dialog()
            await expect(form.get_by_role("button", name="Submit")).to_be_visible(timeout=20_000)
            await form.get_by_role("textbox", name="Identifier").fill(identifier)
            await form.get_by_role("textbox", name="Service Point ID").fill(service_point_id)
            model_button = form.get_by_role("row").filter(has_text="Device Model ID").get_by_role("button")
            await model_button.click()
            exact_option = self.page.get_by_text(device_model, exact=True).filter(visible=True)
            try:
                await exact_option.last.click(timeout=15_000)
            except Exception:
                await model_button.click()  # menu may have lost the first click; reopen once
                await exact_option.last.click(timeout=10_000)
            await form.get_by_role("textbox", name="Mac Address").fill(mac_address)
            await form.get_by_role("button", name="Submit").click()
            success = self.page.get_by_text("Operation successful")
            failure = self.page.get_by_text("Add resource failed")
            await self.expect_any_visible(success, failure, timeout=30_000)
            if await failure.is_visible():
                error_text = await self.dialog().inner_text()
                raise RuntimeError(f"Device creation rejected by the UI: {error_text}")
            await self.page.get_by_role("button", name="OK").click()
            await search.fill(identifier)
            await self.page.keyboard.press("Enter")

        last_error: Exception | None = None
        for _ in range(3):
            try:
                await _attempt_create()
                last_error = None
                break
            except Exception as error:
                last_error = error
                if "Device creation rejected" in str(error):
                    raise
        if last_error:
            raise last_error

        record_created("device", identifier, {"servicePointId": service_point_id, "deviceModel": device_model})
        await expect(search).to_have_value(identifier)
        await expect(self.page.get_by_text("Showing 1 of 1 devices", exact=True)).to_be_visible(timeout=20_000)
        result = self.page.get_by_role("button").filter(has_text=identifier[:22])
        await expect(result).to_have_count(1)
        return {"identifier": identifier, "service_point_id": service_point_id, "device_model": device_model}

    async def add_contact(
        self,
        account_id: str,
        tag: str,
        first_name: str = "QA",
        last_name: str = "Auto",
        email_notification: bool = True,
    ) -> dict:
        """Add a contact to an existing QA account: Account Details > Contacts > Add contact. The
        control opens an email-search dialog first (avoids duplicate contacts); searching an email
        with no match reveals the full contact form with Email carried over. The email is a
        plus-addressed QE test-mailbox address built from `tag` via `mailbox_plus_address` (never
        logged, printed or written to a file — only the `tag` is recorded). Verified live (qe-test)
        using a placeholder, non-mailbox address for discovery; the UI flow matches
        evidence/tc03-add-contact-form.png."""
        self._require_qa_identifier(account_id)
        email = mailbox_plus_address(tag)

        await self.open_route(f"/pages/resources/account_details/{account_id}", "Account Details")
        await self.page.wait_for_load_state("networkidle")
        await self.visible_text("Contacts").click()
        # The Contacts panel loads asynchronously ('Loading contacts' spinner). An account with no
        # contacts yet shows 'No contacts found' next to an icon-only add control (no accessible
        # name/role, same pattern as the N icon and the '+' subscription controls elsewhere); a
        # populated list instead shows a labelled 'Add contact' button. Handle both.
        await expect(self.page.get_by_text("Loading contacts")).to_be_hidden(timeout=20_000)
        labeled_add = self.page.get_by_role("button", name=re.compile("Add contact", re.I))
        icon_add = self.page.locator("span.icon--primary.link").filter(visible=True).first
        await self.expect_any_visible(labeled_add, icon_add)
        if await labeled_add.is_visible():
            await labeled_add.click()
        else:
            await icon_add.click()

        # First dialog: search by email to avoid creating a duplicate contact. A non-match reveals
        # the full Add contact form below with Email already carried over from the search box.
        search_dlg = self.dialog()
        await expect(search_dlg.get_by_role("button", name="Search")).to_be_visible(timeout=20_000)
        await search_dlg.get_by_role("textbox").fill(email)
        await search_dlg.get_by_role("button", name="Search").click()

        form = self.dialog()
        await expect(form.get_by_role("button", name="Submit")).to_be_visible(timeout=20_000)
        await form.get_by_role("textbox", name="First name").fill(first_name)
        await form.get_by_role("textbox", name="Last name").fill(last_name)
        await expect(form.get_by_role("textbox", name="Email")).to_have_value(email)
        if email_notification:
            # The native checkbox input is visually hidden behind a custom-styled box, so a normal
            # click fails viewport/visibility actionability checks (same pattern as the Retry button
            # in ProgramsPage.open_add_program); dispatch the click event directly instead.
            checkbox = form.get_by_role("checkbox", name="Email notification")
            for _ in range(3):
                if await checkbox.is_checked():
                    break
                await checkbox.dispatch_event("click")
            if not await checkbox.is_checked():
                raise RuntimeError("Email notification checkbox did not toggle to checked.")

        await form.get_by_role("button", name="Submit").click()
        await expect(self.page.get_by_text("Operation successful")).to_be_visible(timeout=30_000)
        record_created("contact", f"{account_id}:{tag}", {"accountId": account_id, "mailboxTag": tag})
        await self.page.get_by_role("button", name="OK").click()

        await expect(self.visible_text(f"{first_name} {last_name}")).to_be_visible(timeout=20_000)
        return {"account_id": account_id, "tag": tag, "first_name": first_name, "last_name": last_name}
