"""FlexPlus Resources page object for QA account and service-point creation."""
import re
from pathlib import Path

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

    async def onboard_device(
        self,
        identifier: str,
        service_point_id: str,
        device_model: str = "OpenADRDevice",
        extra_params: dict | None = None,
    ) -> dict:
        """Onboard a device (default model intent: OpenADR) under an existing QA_AUTO service
        point, verify it shows Status 'Active' in the Devices list, and log it via
        `record_created`. SET-02 Pass 1 (Device Onboarding Building Block).

        `device_model` is matched against the live Device Model ID menu. The literal string
        'OpenADRDevice' (no space) does not exist as a menu option on qe-test (confirmed live,
        86 options read); the app's actual option is 'OpenADR Device' (with a space). Per the
        trust-the-app rule, the default sentinel 'OpenADRDevice' is corrected to 'OpenADR Device'
        internally; pass the exact live menu text directly to target a different model.

        `extra_params` (optional) fills additional Custom-attributes textboxes by label, e.g.
        `{"Device Type": "...", "Dispatch control method": "..."}`. UNVERIFIED: these field names
        were only read from the collapsed section's row labels, never filled live; pass with
        caution and check the returned `created_at`/screenshot evidence after use.

        Mac Address is required by the UI pattern observed for every device created so far
        (create_device); a stable per-identifier value is synthesized internally since the
        requested signature has no mac_address parameter.
        """
        self._require_qa_identifier(identifier)
        self._require_qa_identifier(service_point_id)

        resolved_model = "OpenADR Device" if device_model == "OpenADRDevice" else device_model
        mac_address = ":".join(f"{b:02X}" for b in abs(hash(identifier)).to_bytes(8, "big")[:6])

        search = self.page.get_by_role("textbox", name=re.compile("Device ID", re.I))

        async def _attempt_onboard() -> None:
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
            exact_option = self.page.get_by_text(resolved_model, exact=True).filter(visible=True)
            try:
                await exact_option.last.click(timeout=15_000)
            except Exception:
                await model_button.click()  # menu may have lost the first click; reopen once
                await exact_option.last.click(timeout=10_000)
            # Close any remaining open menu by clicking the field label text, never Escape
            # (Escape dismisses the whole dialog — same quirk as every other FlexPlus dropdown).
            await form.get_by_text("Device Model ID", exact=False).first.click()

            await form.get_by_role("textbox", name="Mac Address").fill(mac_address)

            for label, value in (extra_params or {}).items():
                field = form.get_by_role("textbox", name=label)
                if not await field.count():
                    field = form.get_by_role("row").filter(has_text=label).get_by_role("textbox")
                await field.first.fill(str(value))

            await form.get_by_role("button", name="Submit").click()
            success = self.page.get_by_text("Operation successful")
            failure = self.page.get_by_text("Add resource failed")
            await self.expect_any_visible(success, failure, timeout=30_000)
            if await failure.is_visible():
                error_text = await self.dialog().inner_text()
                raise RuntimeError(f"Device onboarding rejected by the UI: {error_text}")
            await self.page.get_by_role("button", name="OK").click()
            await search.fill(identifier)
            await self.page.keyboard.press("Enter")

        last_error: Exception | None = None
        for _ in range(3):
            try:
                await _attempt_onboard()
                last_error = None
                break
            except Exception as error:
                last_error = error
                if "Device onboarding rejected" in str(error):
                    raise
        if last_error:
            raise last_error

        await expect(search).to_have_value(identifier)
        await expect(self.page.get_by_text("Showing 1 of 1 devices", exact=True)).to_be_visible(timeout=20_000)
        # The Devices grid has no ARIA 'row' role AND no separate <tr> ancestor: the whole row is
        # itself one `button` whose accessible text already includes every cell (ID, Service point,
        # Model, Status) — confirmed live. Match it the same way create_device does and check it
        # directly for 'Active' rather than climbing to a nonexistent row ancestor.
        row = self.page.get_by_role("button").filter(has_text=identifier[:22])
        await expect(row).to_have_count(1, timeout=20_000)
        await expect(row).to_contain_text(re.compile("Active", re.I), timeout=20_000)

        Path("evidence").mkdir(exist_ok=True)
        screenshot_path = f"evidence/onboard-device-{identifier}.png"
        await self.page.screenshot(path=screenshot_path, full_page=True)

        record_created(
            "device",
            identifier,
            {"servicePointId": service_point_id, "deviceModel": resolved_model, "onboarding": "SET-02"},
        )
        return {
            "identifier": identifier,
            "service_point_id": service_point_id,
            "device_model": resolved_model,
            "status": "Active",
            "evidence": screenshot_path,
        }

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

    async def verify_device_event_status(
        self,
        device_id: str,
        event_id: str | None = None,
        evidence_prefix: str = "dlc-e2e",
        program_id: str | None = None,
        service_point_id: str | None = None,
    ) -> dict:
        """Read-only. Device Details > Events and > Dispatch Feedback for a QA_AUTO device, with a screenshot
        of each under evidence/. Device Details tabs are `td` cells of `table.menu-table`, not role=tab, and
        take up to ~30 s to load (DLC-E2E-01). Dispatch Feedback legitimately shows 'Error loading feedback'
        (GET /api/fer/status/<id> 404) while no OpenADR client has reported: that state is recorded, never a
        failure (SME answer 2026-12-07). `event_found` is None when `event_id` is not given; `program_listed` is None when `program_id` is not given; `service_point_event_found` is None unless `service_point_id` and `event_id` are given."""
        self._require_qa_identifier(device_id)
        evidence = Path("evidence")
        evidence.mkdir(exist_ok=True)

        async def _open_tab(name: str) -> None:
            await self.page.get_by_role("cell", name=name, exact=True).first.click()

        async def _panel_text(settle_ms: int) -> str:
            await self.page.wait_for_timeout(settle_ms)
            return re.sub(r"\s+", " ", await self.page.locator("body").inner_text()).strip()

        await self.open_route(f"/pages/resources/device_details/{device_id}")
        await expect(self.page.get_by_role("cell", name="Dispatch Feedback", exact=True).first).to_be_visible(
            timeout=60_000
        )

        program_listed = None
        if program_id:  # Subscriptions tab: the program the account subscribed to reaches the device (Secondary)
            await _open_tab("Subscriptions")
            listed = self.page.get_by_role("cell", name=program_id, exact=True).first
            try:
                await expect(listed).to_be_visible(timeout=45_000)
                program_listed = True
            except AssertionError:
                program_listed = False

        await _open_tab("Events")
        empty = self.page.get_by_text(re.compile(r"No Events found", re.I)).filter(visible=True).first
        rows = self.page.get_by_role("row").filter(visible=True)
        if event_id:
            await expect(
                empty.or_(self.page.get_by_role("cell", name=event_id, exact=True).first)
            ).to_be_visible(timeout=45_000)
        else:
            await expect(empty.or_(rows.nth(1))).to_be_visible(timeout=45_000)
        events_shot = evidence / f"{evidence_prefix}-device-events-{device_id}.png"
        await self.page.screenshot(path=str(events_shot))
        events_text = await _panel_text(0)
        event_found = None if not event_id else await self.page.get_by_role(
            "cell", name=event_id, exact=True
        ).first.is_visible()

        await _open_tab("Dispatch Feedback")
        feedback_text = await _panel_text(8_000)
        feedback_shot = evidence / f"{evidence_prefix}-device-dispatch-feedback-{device_id}.png"
        await self.page.screenshot(path=str(feedback_shot))
        if re.search(r"Error loading feedback", feedback_text, re.I):
            feedback_state = "error_loading_feedback"
        elif re.search(r"No dispatch feedback found", feedback_text, re.I):
            feedback_state = "no_feedback"
        else:
            feedback_state = "other"

        # The event targets the account, so a device that inherits it may list nothing: Service Point Details >
        # Events (columns Event ID | Program | Day | Time | Status | Parent Event ID) is the fallback view.
        service_point_event_found = None
        service_point_shot = None
        if service_point_id and event_id:
            self._require_qa_identifier(service_point_id)
            await self.open_route(f"/pages/resources/service_point_details/{service_point_id}")
            await expect(self.page.get_by_role("cell", name="Events", exact=True).first).to_be_visible(timeout=60_000)
            await _open_tab("Events")
            sp_event = self.page.get_by_role("cell", name=event_id, exact=True).first
            try:
                await expect(sp_event).to_be_visible(timeout=45_000)
                service_point_event_found = True
            except AssertionError:
                service_point_event_found = False
            service_point_shot = evidence / f"{evidence_prefix}-service-point-events-{service_point_id}.png"
            await self.page.screenshot(path=str(service_point_shot))

        return {
            "service_point_event_found": service_point_event_found,
            "service_point_evidence": str(service_point_shot) if service_point_shot else None,
            "device_id": device_id,
            "events_empty": await empty.is_visible(),
            "event_found": event_found,
            "program_listed": program_listed,
            "events_tab_text": events_text[-400:],
            "dispatch_feedback_state": feedback_state,
            "evidence": [str(events_shot), str(feedback_shot)],
        }
