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
        await expect(self.page.get_by_role("row").first).to_be_visible()  # a filtered list has a single row
        await self.page.wait_for_load_state("networkidle")
        form = self.dialog().get_by_role("textbox", name=re.compile("Identifier"))
        retry = self.dialog().get_by_role("button", name="Retry")
        # Each round: open the dialog when it is not open (a click before the page has wired its handler opens nothing,
        # and Retry CLOSES the dialog after it reloads the program types: verified live after visiting DR Management,
        # lessons L32), then wait for the form OR Retry; Retry is clicked and the next round reopens the dialog.
        for attempt in range(8):
            if not await self.dialog().is_visible():
                await self.page.get_by_role("button", name=re.compile("Add program", re.I)).click()
            try:
                await expect(form.or_(retry).first).to_be_visible(timeout=10_000)
            except AssertionError:
                if attempt == 7:
                    raise
                continue
            if await form.is_visible():
                return self.dialog()
            # the panel re-renders, so a normal click never sees a stable element
            await retry.dispatch_event("click")
            try:  # Retry normally closes the dialog; if it stays open and re-renders, the next round re-checks it
                await expect(self.page.locator("[role=dialog]").filter(visible=True)).to_have_count(0, timeout=5_000)
            except AssertionError:
                pass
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

    async def _open_subscription_rules(self, program_id: str) -> None:
        """Reach Program Details > Subscription Rules the way a user does, not by URL: Dashboard > DR Management >
        Programs tab > (add the program to the 'N selected programs' filter if its row is hidden) > click the
        program > Subscription Rules. Opening program_details directly left 'Loading subscription rules' spinning."""
        from framework.pages.events_page import EventsPage  # local import: events_page already depends on this layer

        events = EventsPage(self.page)
        await events._open_dr_management("Programs")  # nav + warm-up + the Programs tab of DR Management
        row = self.page.get_by_role("row").filter(has_text=program_id).first
        await events._reveal_row(row, program_id)
        await row.get_by_text(program_id, exact=True).first.click()
        await expect(self.page).to_have_url(re.compile(r"program_details/" + re.escape(program_id)), timeout=30_000)
        await self.page.wait_for_load_state("networkidle")
        await self.visible_text("Subscription Rules").click()

    async def _open_loaded_rules(self, program_id: str, attempts: int = 3, patience_ms: int = 45_000) -> None:
        """Open Subscription Rules and wait until it has really loaded (spinner gone, Edit visible). The tenant
        sometimes leaves 'Loading subscription rules' spinning for minutes on one visit while a fresh visit loads in
        seconds, so a stuck spinner is handled like a user would: give it `patience_ms`, then reopen the page and retry.
        Editing before the spinner clears is silently lost (L23), so this never proceeds on a half-loaded panel."""
        edit = self.page.get_by_role("button", name=re.compile("Edit", re.I)).first
        for attempt in range(1, attempts + 1):
            await self._open_subscription_rules(program_id)
            try:
                await expect(self.page.get_by_text("Loading subscription rules")).to_be_hidden(timeout=patience_ms)
                await expect(edit).to_be_visible(timeout=30_000)
                return
            except AssertionError:
                if attempt == attempts:
                    raise

    async def _ensure_eligible_account_types(self, program_id: str, types: list[str]) -> None:
        """Program Details > Subscription Rules > Edit > Select Types > Update. A fresh program has
        none designated and rejects every typed account with HTTP 422 on subscribe (tenant fact).
        Idempotent: no-ops once every type in `types` is already shown."""
        row = self.page.get_by_role("row", name=re.compile("Eligible account types", re.I))

        async def _open_rules() -> str:
            await self._open_loaded_rules(program_id)
            return await row.inner_text() if await row.is_visible() else ""

        current = await _open_rules()
        missing = [t for t in types if t not in current]
        if not missing:
            return
        await self.page.get_by_role("button", name=re.compile("Edit", re.I)).first.click()
        await self.page.get_by_role("button", name="Select Types").click()
        for program_type in missing:
            await self.page.get_by_role("menuitem", name=program_type, exact=True).click()
        await self.page.get_by_text("Subscription rules", exact=True).first.click()  # close the menu
        await self.page.get_by_role("button", name="Update", exact=True).click()
        for program_type in types:
            await expect(row).to_contain_text(program_type, timeout=20_000)
        persisted = await _open_rules()  # the saved rules must survive a reload
        for program_type in types:
            if program_type not in persisted:
                raise RuntimeError(f"Eligible account type {program_type!r} was not saved on {program_id}: {persisted!r}")

    async def _ensure_compatible_programs(self, program_id: str, others: list[str]) -> None:
        """Program Details > Subscription Rules > Edit > Compatible Programs > Update. An account already
        subscribed to another program is rejected with HTTP 422 'already subscribed to incompatible
        program(s)' unless the new program lists that program as compatible (verified live, qe-test).
        Idempotent; verifies the saved rules after a reload."""
        row = self.page.get_by_role("row", name=re.compile("Compatible Programs", re.I))

        async def _open_rules() -> str:
            await self._open_loaded_rules(program_id)
            return await row.inner_text() if await row.is_visible() else ""

        current = await _open_rules()
        missing = [o for o in others if o not in current]
        if not missing:
            return
        await self.page.get_by_role("button", name=re.compile("Edit", re.I)).first.click()
        await self.page.get_by_text("Select programs", exact=True).filter(visible=True).first.click()
        search = self.page.get_by_placeholder("Search...").filter(visible=True).first
        await expect(self.page.get_by_text("Loading...", exact=True)).to_be_hidden(timeout=60_000)  # a search typed while loading is lost
        for other in missing:  # the multi-select stays open between ticks
            await search.fill(other)
            option = self.page.locator("label.msd-item-row").filter(has_text=other).first
            await expect(option).to_be_visible(timeout=30_000)
            await option.click()
        await self.page.get_by_text("Subscription rules", exact=True).first.click()  # close the dropdown
        await self.page.get_by_role("button", name="Update", exact=True).click()
        await expect(row).to_contain_text(missing[-1], timeout=20_000)
        persisted = await _open_rules()
        for other in others:
            if other not in persisted:
                raise RuntimeError(f"Compatible program {other!r} was not saved on {program_id}: {persisted!r}")

    async def subscribe_resource(
        self,
        program_id: str,
        account_id: str,
        level: str = "Primary",
        account_type: str = "Residential",
        compatible_program_ids: list[str] | None = None,
    ) -> dict:
        """Subscribe a QA_AUTO account to `program_id` at Primary level so its service points and devices
        get Secondary subscriptions (DLC allows account-level contracts; service-point-level is unchecked,
        so a direct service-point subscription is not used: SME answer 2026-12-07). Reuses
        `subscribe_primary_account`, which also designates the eligible account type first (HTTP 422 guard).
        `compatible_program_ids` lists programs the account may already be in; if the server rejects the subscription as
        incompatible they are added to this program's Compatible Programs and the subscribe is retried once."""
        if level != "Primary":
            raise ValueError("subscribe_resource only supports level='Primary'")
        for identifier in (program_id, account_id):
            if not identifier.startswith("QA_AUTO_"):
                raise ValueError(f"{identifier!r} is not a QA_AUTO_ entity; refusing to subscribe it")
        try:
            return await self.subscribe_primary_account(program_id, account_id, account_type)
        except RuntimeError as error:
            # Only touch Compatible Programs when the server says the account is in another program (L24): brand-new
            # accounts never need it, and that page is the slow one (L29).
            if not compatible_program_ids or "incompatible" not in str(error).lower():
                raise
        await self._ensure_compatible_programs(program_id, compatible_program_ids)
        return await self.subscribe_primary_account(program_id, account_id, account_type)

    async def subscribe_primary_account(
        self, program_id: str, account_id: str, account_type: str = "Residential"
    ) -> dict:
        """Subscribe one account to `program_id` at Primary level: Programs > Subscriptions.
        Ensures the program's Subscription Rules allow `account_type` first (see
        `_ensure_eligible_account_types`). Ported from the verified TS `subscribePrimaryAccounts`
        (e2e/helpers/data.ts), single-account variant. Verified live (qe-test):
        evidence/tc03-program-subscriptions-primary.png."""
        await self._ensure_eligible_account_types(program_id, [account_type])

        await self.open_route("/pages/sched/vpp", "Market VPP Products")
        await self.open_nav()
        await self.page.get_by_role("link", name="Programs", exact=True).click()
        await expect(self.page.get_by_role("link", name="Subscriptions", exact=True)).to_be_visible()
        await self.page.get_by_role("link", name="Subscriptions", exact=True).click()
        await expect(self.page.get_by_text("Program Subscriptions", exact=True)).to_be_visible()

        await self.page.locator("#program-selection-modal").click()
        chooser = self.page.get_by_role("dialog")
        await expect(chooser.get_by_role("textbox", name="Program name")).to_be_visible()
        await chooser.get_by_role("textbox", name="Program name").fill(program_id)
        await self.page.keyboard.press("Enter")
        await expect(chooser.get_by_role("button", name=program_id, exact=True)).to_be_visible(timeout=20_000)
        await chooser.get_by_role("button", name=program_id, exact=True).click()
        await chooser.get_by_role("button", name="Select", exact=True).click()
        if await chooser.is_visible():
            await chooser.get_by_role("button", name="Cancel", exact=True).click()
        await expect(self.page.locator("#program-selection-modal")).to_have_text(program_id)

        await self.page.get_by_text("Primary", exact=True).filter(visible=True).click()
        header = self.page.get_by_role("columnheader").filter(has_text="Accounts")
        account_count = header.locator("span.font-weight-normal")
        before_count = await account_count.inner_text()

        last_reason = ""
        subscribed = False
        already_subscribed = False
        for _ in range(4):
            await header.locator("i.fa-plus-circle").click()
            account_chooser = self.page.get_by_role("dialog")
            await expect(account_chooser.get_by_role("textbox", name="Account ID")).to_be_visible()
            await account_chooser.get_by_role("textbox", name="Account ID").fill(account_id)
            await self.page.keyboard.press("Enter")
            account_option = account_chooser.get_by_role("button").filter(has_text=account_id)
            await expect(account_option).to_be_visible(timeout=20_000)
            await account_option.click()
            async with self.page.expect_response(
                lambda r: "/api/droms/entity_create/subscriptions" in r.url
            ) as response_info:
                await account_chooser.get_by_role("button", name="Subscribe", exact=True).click()
            response = await response_info.value
            if response.ok:
                await expect(self.page.get_by_text("Operation successful")).to_be_visible(timeout=20_000)
                await self.page.get_by_role("button", name="OK", exact=True).click()
                await expect(self.page.get_by_text("Operation successful")).to_be_hidden(timeout=10_000)
                subscribed = True
                break
            body = await response.text()
            last_reason = f"HTTP {response.status}: {body[:500]}"
            cancel = account_chooser.get_by_role("button", name="Cancel", exact=True)
            if await account_chooser.is_visible():
                try:
                    await cancel.click()
                except Exception:
                    pass
            if re.search(r"already|exists|duplicate", last_reason, re.I) and not re.search(r"incompatible", last_reason, re.I):
                subscribed = True  # a prior attempt actually landed
                already_subscribed = True
                break
            await self.page.wait_for_timeout(1_000)

        if not subscribed:
            raise RuntimeError(f"Subscription for {account_id} failed after retries. Last response {last_reason}")

        if already_subscribed:  # idempotent rerun: the count cannot change, it must just be non-zero
            await expect(account_count).not_to_have_text("(0)", timeout=20_000)
        else:
            await expect(account_count).not_to_have_text(before_count, timeout=20_000)
        record_created("subscription", f"{program_id}:{account_id}", {"level": "primary"})
        return {"program_id": program_id, "account_id": account_id, "level": "primary"}
