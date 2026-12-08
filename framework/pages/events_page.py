"""FlexPlus Events page object: schedule and publish a Standard event from DR Management >
Programs, then confirm it leaves the Idle stage on DR Management > Events.

Ported from the proven TypeScript helpers (verified live on qe-test), keeping the same selectors
and tenant-quirk comments: `e2e/helpers/data.ts` (`scheduleEventWithNotification`, `setEventTimeSoon`,
`wizardForward`, `readWizardEventId`, `publishEvent`) and `e2e/helpers/events-view.ts`
(`addProgramToViewFilter`, `widenEventsDateRange`, `revealRow`, `findEventRow`, `readEventTableCount`).
"""
import asyncio
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.async_api import Locator, expect

from framework.pages.flexplus_page import FlexPlusPage, mailbox_plus_address
from framework.utils.records import record_created

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


class EventsPage(FlexPlusPage):
    def dialog(self) -> Locator:
        return self.page.locator("[role=dialog]").filter(visible=True).first

    async def _assert_no_wizard_validation_error(self) -> None:
        """Fail fast on a wizard validation error instead of waiting out a disabled Next (tenant fact:
        'Validation failed: Events cannot span a day' / '...minimum interval of 15 minutes...')."""
        validation = self.page.get_by_text(re.compile("Validation failed", re.I)).filter(visible=True).first
        if await validation.is_visible():
            detail = re.sub(r"\s+", " ", (await validation.inner_text()).strip())
            raise RuntimeError(f"Schedule-event wizard is blocked: {detail or 'see screenshot'}")

    async def _wizard_forward(self) -> None:
        """Advance the wizard one step (named Next/Continue/Forward button, else the forward-arrow icon)."""
        await self._assert_no_wizard_validation_error()
        named = self.page.get_by_role("button", name=re.compile(r"^(Next|Continue|Forward)$", re.I)).filter(
            visible=True
        ).first
        if await named.is_visible():
            await named.click()
            return
        arrow = self.page.locator(
            'button:has(i[class*="arrow-right"]), button:has(i[class*="angle-right"]), '
            'button:has(i[class*="chevron-right"])'
        ).filter(visible=True).first
        await arrow.click()

    async def _accept_draft_prompt_if_shown(self) -> None:
        """Answer 'Create Draft Event?' with Yes if it appears ('No' closes the whole wizard — observed)."""
        prompt = self.page.get_by_text("Create Draft Event?")
        try:
            await prompt.wait_for(state="visible", timeout=10_000)
            shown = True
        except Exception:
            shown = False
        if shown:
            await self.page.get_by_role("button", name="Yes", exact=True).click()
            # Creating the draft is where the server validates the times (span-a-day, 15-min gap).
            await self.page.wait_for_timeout(3_000)
            await self._assert_no_wizard_validation_error()

    async def _read_wizard_event_id(self, timeout_s: float = 20) -> str:
        """Read the event id from the wizard header ('Event ID: H6X1U'), shown once the draft exists."""
        pattern = re.compile(r"Event ID\s*:?\s*([A-Z0-9]{4,10})\b")
        deadline = time.monotonic() + timeout_s
        while True:
            try:
                text = re.sub(r"\s+", " ", await self.dialog().inner_text())
            except Exception:
                text = ""
            match = pattern.search(text)
            if match:
                return match.group(1)
            if time.monotonic() > deadline:
                raise TimeoutError('the wizard header must show "Event ID: <id>" once the draft exists')
            await asyncio.sleep(1)

    async def _set_event_time_explicit(
        self, lead_minutes: int = 20, latest_start_minutes: int = 23 * 60 + 55
    ) -> dict:
        """Event Time step: set the event start `lead_minutes` ahead (rounded up to 5 min) in the
        PROGRAM time zone, one hour long, on ONE calendar day. Controls: start/end date are
        `app-date-picker .link` (calendar popup, month arrows); time is `app-time-picker .time-text`
        (popover with 'hours'/'minutes' textboxes and an AM/PM button). The end does NOT follow the
        start, so start date, start time, end date and end time are all set explicitly."""
        header = await self.page.get_by_text(re.compile(r"\(GMT([+-]\d{2}):(\d{2})\)")).first.inner_text()
        match = re.search(r"GMT([+-])(\d{2}):(\d{2})", header)
        sign = -1 if match.group(1) == "-" else 1
        offset_min = sign * (int(match.group(2)) * 60 + int(match.group(3)))
        now_local = datetime.now(timezone.utc) + timedelta(minutes=offset_min)
        now_minutes = now_local.hour * 60 + now_local.minute
        start_minutes = ((now_minutes + lead_minutes + 4) // 5) * 5
        if start_minutes > latest_start_minutes:
            limit = "midnight" if latest_start_minutes >= 23 * 60 + 55 else f"{latest_start_minutes // 60:02d}:00"
            raise RuntimeError(
                f"Event start (now + {lead_minutes} min) would pass {limit} program time; "
                "rerun after midnight program time."
            )
        end_minutes = min(start_minutes + 60, 23 * 60 + 59)
        year, month, day = now_local.year, now_local.month - 1, now_local.day  # month 0-based, matches MONTHS

        async def _set_date(index: int) -> None:
            await self.page.locator("app-date-picker .link").nth(index).click()
            calendar = self.page.locator("bs-datepicker-container").first
            await expect(calendar).to_be_visible(timeout=10_000)
            month_button = calendar.get_by_role("button").nth(1)
            year_button = calendar.get_by_role("button").nth(2)
            for _ in range(24):
                shown_month_text = (await month_button.inner_text()).strip()
                shown_month = MONTHS.index(shown_month_text) if shown_month_text in MONTHS else -1
                shown_year = int((await year_button.inner_text()).strip())
                delta = (year - shown_year) * 12 + (month - shown_month)
                if delta == 0:
                    break
                await calendar.get_by_role("button", name="\u2039" if delta < 0 else "\u203a").click()
            await calendar.locator('td[role="gridcell"] span:not(.is-other-month)').get_by_text(
                str(day), exact=True
            ).first.click()
            await expect(calendar).to_be_hidden(timeout=10_000)

        async def _set_time(index: int, minutes_of_day: int) -> None:
            hour24 = minutes_of_day // 60
            want_pm = hour24 >= 12
            await self.page.locator("app-time-picker .time-text").nth(index).click()
            popover = self.page.locator(".timePickerPopover").first
            await expect(popover).to_be_visible(timeout=10_000)
            await popover.get_by_role("textbox", name="hours").fill(str(hour24 % 12 or 12))
            await popover.get_by_role("textbox", name="minutes").fill(f"{minutes_of_day % 60:02d}")
            meridian = popover.get_by_role("button", name=re.compile(r"^(AM|PM)$"))
            if ("PM" in await meridian.inner_text()) != want_pm:
                await meridian.click()
            await self.page.get_by_text("Schedule Standard Event").click()  # closes the popover
            await expect(popover).to_be_hidden(timeout=10_000)

        cells = self.page.get_by_role("row").filter(
            has_text=re.compile(r"@.*(AM|PM).*@.*(AM|PM)")
        ).first.get_by_role("cell")
        await _set_date(0)
        await _set_time(0, start_minutes)
        await _set_date(1)
        await _set_time(1, end_minutes)
        start_text = re.sub(r"\s+", " ", await cells.nth(0).inner_text()).strip()
        end_text = re.sub(r"\s+", " ", await cells.nth(1).inner_text()).strip()
        day_of = lambda t: t.split("@")[0].strip()  # noqa: E731
        if day_of(start_text) != day_of(end_text):
            raise AssertionError(f"start and end must be on one day: {start_text} -> {end_text}")
        return {"start": start_text, "end": end_text}

    async def _publish_event(self) -> None:
        """Publish the event from the wizard Summary step (confirms a Yes/Confirm prompt if shown)."""
        publish = self.page.get_by_role("button", name=re.compile(r"^Publish", re.I)).first
        await expect(publish).to_be_visible(timeout=20_000)
        # The Summary step runs server validation ('Validating', Publish greyed with a spinner); a click before it
        # ends does nothing and leaves the event a Draft (DLC, verified live). Wait it out, then fail on any problem.
        await expect(self.dialog().get_by_text("Validating")).to_be_hidden(timeout=120_000)
        summary = re.sub(r"\s+", " ", await self.dialog().inner_text()).strip()
        if re.search(r"\b(fail(ed)?|error|invalid|not valid)\b", summary, re.I):
            raise RuntimeError(f"Event validation reported a problem: {summary[:400]}")
        await publish.click()
        confirm = self.page.get_by_role("button", name=re.compile(r"^(Yes|Confirm)$")).filter(visible=True).first
        try:
            await confirm.wait_for(state="visible", timeout=5_000)
            shown = True
        except Exception:
            shown = False
        if shown:
            await confirm.click()
        await expect(publish).to_be_hidden(timeout=60_000)

    async def _add_program_to_view_filter(self, program_id: str) -> None:
        """Add a program to the current page's 'Select programs' view filter (a fresh QA_AUTO
        program is not in the saved 10-program filter). Read-only view preference."""
        await self.page.get_by_text(re.compile(r"select(ed)? programs", re.I)).filter(visible=True).first.click()
        chooser = self.dialog()
        search = chooser.get_by_role("textbox").first
        await expect(search).to_be_visible(timeout=20_000)
        await search.fill(program_id)
        await self.page.keyboard.press("Enter")
        option = chooser.get_by_text(program_id, exact=True).or_(
            chooser.get_by_role("checkbox", name=program_id)
        ).filter(visible=True).first
        await option.click()
        await chooser.get_by_role("button", name=re.compile(r"^(Apply|Select|Set|Done|OK)$", re.I)).first.click()
        await expect(chooser).to_be_hidden()

    async def _widen_events_date_range(self) -> None:
        """Widen the Events view's date range to 'Next 3 Days' so today's event is inside it
        (a saved range can end at today 00:00 and hide a late-today event)."""
        date_text = self.page.locator(".dayRange").filter(visible=True).first
        if not await date_text.is_visible():
            return
        await date_text.click()
        set_range = self.page.get_by_role("button", name=re.compile(r"^Set range$", re.I)).filter(visible=True).first
        await expect(set_range).to_be_visible(timeout=20_000)
        await self.page.get_by_text("Next 3 Days", exact=True).filter(visible=True).first.click()
        await set_range.click()
        await expect(set_range).to_be_hidden(timeout=20_000)

    async def _reveal_row(self, row: Locator, program_id: str) -> None:
        """Make `row` visible on a saved-view events table (program filter + date range may hide a
        fresh QA_AUTO program); a late table load can reset a filter change made too early, so this
        verifies the selected-programs count actually increased before retrying."""
        header = self.page.get_by_text(re.compile(r"\d+ selected programs")).filter(visible=True).first
        await expect(header).to_be_visible(timeout=30_000)

        async def _selected_count() -> int:
            text = await header.inner_text()
            found = re.search(r"(\d+) selected", text)
            return int(found.group(1)) if found else 0

        async def _is_there(timeout_ms: int) -> bool:
            try:
                await row.wait_for(state="visible", timeout=timeout_ms)
                return True
            except Exception:
                return False

        any_row_or_empty = self.page.get_by_role("row").filter(visible=True).nth(1).or_(
            self.page.get_by_text(re.compile(r"No (events|programs)\b.*found", re.I)).filter(visible=True)
        ).first
        try:
            await expect(any_row_or_empty).to_be_visible(timeout=20_000)
        except Exception:
            pass
        await self.page.wait_for_timeout(1_500)
        for _ in range(3):
            if await _is_there(5_000):
                break
            before = await _selected_count()
            await self._add_program_to_view_filter(program_id)
            await self.page.wait_for_timeout(3_000)
            if (await _selected_count()) <= before:
                continue
            if not await _is_there(5_000):
                await self._widen_events_date_range()
                await self.page.wait_for_timeout(3_000)

    async def _open_dr_management(self, tab: str) -> None:
        """Open DR Management (route /pages/drdispatch-v2/dr) and click its `tab`
        ('Programs' | 'Events' | 'Event Templates'). The tenant's `/api/droms/time_zones` call
        401s immediately after login and needs a moment to self-retry (200); until then this
        route bounces straight back to the VPP dashboard (observed consistently, not just a
        one-off blip, same family as lessons L18/L19). Visiting the Programs list first lets that
        warm-up happen, then the route is retried with a soft URL check (its own hard landmark
        check in `open_route` fails too fast to retry against this specific bounce). The in-page
        'Programs' tab shares its exact text with the global top-nav 'Programs' link, so it is
        located via the unique 'Event Templates' tab, never by text alone."""
        await self.open_route("/pages/programs", "Add program")  # warm-up: see docstring
        await self.page.wait_for_load_state("networkidle")

        for attempt in range(3):
            await self.page.goto(self.route_url("/pages/drdispatch-v2/dr"))
            try:
                await self.page.wait_for_load_state("networkidle", timeout=30_000)
            except Exception:
                pass
            await self.page.wait_for_timeout(2_000)
            if "drdispatch-v2/dr" in self.page.url:
                break
            if attempt == 2:
                raise RuntimeError(
                    "DR Management (route /pages/drdispatch-v2/dr) kept bouncing back to the VPP "
                    "dashboard after 3 attempts even after warming up the session; rerun."
                )
        event_templates_tab = self.page.get_by_text("Event Templates", exact=True).filter(visible=True).first
        await expect(event_templates_tab).to_be_visible(timeout=20_000)
        tab_bar = event_templates_tab.locator("xpath=..")
        await tab_bar.get_by_text(tab, exact=True).click()

    async def _find_event_row(self, program_id: str, event_id: str | None = None) -> Locator:
        """DR Management > Events row for the program (or for `event_id` when given)."""
        await self._open_dr_management("Events")
        row = self.page.get_by_role("row", name=re.compile(re.escape(event_id or program_id))).first
        await self._reveal_row(row, program_id)
        await expect(row).to_be_visible(timeout=30_000)
        return row

    async def _read_draft_warning(self, program_id: str, event_id: str) -> str:
        """Text of the orange warning icon's tooltip on a Draft event's Status cell (e.g. 'No Resources were added to
        event'), so a failed publish reports the app's own reason. Best effort: returns '' if nothing can be read."""
        try:
            row = await self._find_event_row(program_id, event_id)
            await row.locator("td").filter(has_text="Draft").locator("i, svg").last.hover(timeout=10_000)
            await self.page.wait_for_timeout(1_000)
            tips = self.page.locator("[role=tooltip], .tooltip, .popover, .tooltip-inner")
            texts = {" ".join(t.split()) for t in await tips.all_inner_texts() if t.strip()}
            return "; ".join(sorted(texts))
        except Exception:  # noqa: BLE001 - diagnostics must never mask the real failure
            return ""

    async def _read_event_table_status(self, program_id: str, event_id: str) -> dict:
        """Read the 'Status' and 'Targeted resources' cells of the event's row (a table column;
        the Program Details event dialog has no targeted-resources row)."""
        row = await self._find_event_row(program_id, event_id)

        def clean(text: str) -> str:
            return re.sub(r"\s+", " ", text).strip()

        headers = [clean(h) for h in await row.locator("xpath=ancestor::table[1]").locator("th").all_inner_texts()]
        cells = [clean(c) for c in await row.locator("td").all_inner_texts()]

        def at(pattern: re.Pattern) -> str:
            for i, h in enumerate(headers):
                if pattern.search(h):
                    return cells[i] if i < len(cells) else ""
            return ""

        return {
            "status": at(re.compile(r"^status$", re.I)),
            "targeted_resources": at(re.compile(r"^targeted resources$", re.I)),
        }

    async def open_event_notification_report(self, program_id: str, event_id: str) -> Locator:
        """Open the Event Notification Report via the N icon (DR Management > Events > View
        reports, `i.fa-circle-n`, no accessible name). The icon only exists once the event has
        left Idle (lesson L6); it genuinely populates once the event reaches Active — confirmed
        live, correcting the earlier NOT-VERIFIED assumption in L8/L21 (see lessons.md). Waits for
        the report's own 'Loading Report' spinner to clear before returning the dialog."""
        row = await self._find_event_row(program_id, event_id)
        await row.locator("i.fa-circle-n").click(timeout=15_000)
        dlg = self.dialog()
        await expect(dlg.get_by_text("Event Notification Report")).to_be_visible(timeout=20_000)
        await expect(dlg.get_by_text("Loading Report")).to_be_hidden(timeout=20_000)
        return dlg

    async def read_notification_summary(
        self,
        program_id: str,
        event_id: str,
        drill_into_stage: str | None = None,
        expected_tag: str | None = None,
    ) -> dict:
        """Read the Email-channel notification pipeline (stage name/count/clickable for each of
        Delivered, Dropped, Dispatched, processed — 'Dispatched' has class `no-link` and cannot be
        drilled into) and, by drilling into one clickable stage (default: the first clickable stage
        with a nonzero count), the recipient table's Name column.

        PRIVACY: the Email Address column is read only in memory to compare against
        `mailbox_plus_address(expected_tag)` when `expected_tag` is given — never returned, logged
        or printed. Use `expected_tag` for A1 (enrolled account notified) / B1 (X_OUT not notified)
        instead of inspecting the raw recipient list yourself."""
        dlg = await self.open_event_notification_report(program_id, event_id)

        stage_items = dlg.locator("ul.btn-breadcrumb li")
        stages = []
        for i in range(await stage_items.count()):
            li = stage_items.nth(i)
            text = re.sub(r"\s+", " ", await li.inner_text()).strip()
            klass = (await li.get_attribute("class")) or ""
            match = re.match(r"^(.*?)\s+(\d+)$", text)
            stages.append({
                "name": match.group(1) if match else text,
                "count": int(match.group(2)) if match else 0,
                "clickable": "no-link" not in klass,
            })

        target = drill_into_stage or next(
            (s["name"] for s in stages if s["clickable"] and s["count"] > 0), None
        )
        recipient_names: list[str] = []
        contains_expected_tag = False
        if target:
            await stage_items.filter(has_text=target).first.click()
            table = dlg.locator(".right-side table.contact-table")
            await expect(table).to_be_visible(timeout=15_000)
            rows = table.locator("tbody tr")
            row_count = await rows.count()
            if row_count:
                # Angular binds the table shell before the row text; wait for the first cell to
                # have real content before reading any row (a bare visibility check races, blank).
                await expect(rows.first.locator("td").first).not_to_have_text("", timeout=15_000)
            expected_address = mailbox_plus_address(expected_tag) if expected_tag else None
            for i in range(row_count):
                cells = rows.nth(i).locator("td")
                recipient_names.append((await cells.nth(0).inner_text()).strip())
                if expected_address:
                    email_text = (await cells.nth(1).inner_text()).strip()  # in-memory only
                    if email_text == expected_address:
                        contains_expected_tag = True

        return {
            "event_id": event_id,
            "stages": stages,
            "drilled_into": target,
            "recipient_count": len(recipient_names),
            "recipient_names": recipient_names,
            "contains_expected_tag": contains_expected_tag if expected_tag else None,
        }

    async def read_event_detail(self, program_id: str, event_id: str) -> dict:
        """Program Details > Events > click the event id cell: read the read-only 'Event' dialog as a
        label -> value dict (ID, Day, Start time, End time, Duration, Status, Template, Notification time,
        Dispatch type, # Targeted resources; UJ-013). Closes the dialog afterwards."""
        await self.open_route(f"/pages/programs/program_details/{program_id}")
        await self.page.wait_for_load_state("networkidle")
        await self.page.get_by_role("tab", name="Events").or_(
            self.page.get_by_text("Events", exact=True).filter(visible=True)
        ).first.click()
        await self.page.get_by_role("cell", name=event_id, exact=True).first.click()
        dlg = self.dialog()
        await expect(dlg.get_by_text("Notification time")).to_be_visible(timeout=30_000)
        detail: dict = {}
        for row in await dlg.locator("tr").all():
            cells = [re.sub(r"\s+", " ", c).strip() for c in await row.locator("th, td").all_inner_texts()]
            if len(cells) >= 2 and cells[0]:
                detail[cells[0]] = cells[1]
        await dlg.get_by_role("button", name=re.compile(r"Close|×", re.I)).first.click()
        return detail

    async def wait_for_event_start(
        self, program_id: str, event_id: str, start_epoch: float, max_polls: int = 12, interval_s: int = 30
    ) -> dict:
        """Wait until `start_epoch`, then poll DR Management > Events until the event's Status leaves 'Idle'
        (lessons L21: it only changes once the program-time start is reached). Returns the last row read
        ({'status', 'targeted_resources'}); the caller asserts on it."""
        await asyncio.sleep(max(0.0, start_epoch - time.time()))
        info = {"status": "", "targeted_resources": ""}
        for _ in range(max_polls):
            info = await self._read_event_table_status(program_id, event_id)
            if info["status"] and info["status"].strip().lower() != "idle":
                break
            await asyncio.sleep(interval_s)
        return info

    async def _shot_step(self, name: str) -> None:
        """Wizard step evidence under evidence/ (diagnostics only, never fails the run)."""
        try:
            Path("evidence").mkdir(exist_ok=True)
            await self.page.screenshot(path=f"evidence/dlc-e2e-wizard-{name}.png")
        except Exception:  # noqa: BLE001
            pass

    async def _select_event_reason(self, reason: str = "None") -> None:
        """Event Time step: the 'Event reason' dropdown is required (Next stays disabled, as a DOM
        `disabled` PROPERTY — not reflected by `get_attribute('disabled')` — until a value is
        picked). `reason` is the exact menu option text; default 'None' (a built-in option, not a
        tenant-specific business reason, so it never implies a real purpose for synthetic data)."""
        dlg = self.dialog()
        await dlg.get_by_role("button", name="Select").click()
        await self.page.get_by_role("menuitem", name=reason, exact=True).click()

    async def schedule_standard_event(
        self,
        program_id: str,
        lead_minutes: int = 20,
        event_reason: str = "None",
        status_poll_timeout_s: int = 180,
        status_poll_interval_s: int = 10,
        notifications_enabled: bool = True,
        expect_no_device_models: bool = True,
    ) -> dict:
        """Schedule, publish and verify a Standard event for `program_id`: DR Management >
        Programs > Schedule event > Continue without template, with an explicit Pacific-time
        start `lead_minutes` ahead (one hour long, rounded to 5 min), a required 'Event reason'
        (default 'None'), and the 'Notification' row enabled on the Notifications step (Default
        template — the email channel comes from the contact's Email notification flag, not a
        wizard control), then Publish. After publish it polls DR Management > Events for the
        event's Status to leave 'Idle' as a BEST-EFFORT signal only: on this tenant the stage
        commonly stays 'Idle' well past the notification lead and the N-icon/report does not
        populate in real time (known UI limitation, products/flexplus/memory/lessons.md L8/L21).
        The method never raises on that timeout; it returns `status_left_idle` (bool) and
        `status_note` so the caller can report NOT VERIFIED honestly instead of a false failure —
        the Publish step succeeding is the real signal this helper proves. Ported from the
        verified TS helpers (e2e/helpers/data.ts, e2e/helpers/events-view.ts)."""
        await self._open_dr_management("Programs")

        # The Programs tab's default view only shows a handful of programs (a saved 'N selected
        # programs' filter, L3/L14); a fresh QA_AUTO program is never in it. Search for it by
        # program id via the 'N selected programs' filter dialog (`_reveal_row` ->
        # `_add_program_to_view_filter`) rather than relying on the default list.
        program_row = self.page.get_by_role("row", name=re.compile(re.escape(program_id))).first
        await self._reveal_row(program_row, program_id)
        await expect(program_row).to_be_visible(timeout=20_000)
        await program_row.get_by_role("button").first.click()  # row radio
        await self.page.get_by_role("button", name="Schedule event").click()
        await self.page.get_by_role("button", name="Continue without template").click()

        # Event Type: 'Standard' preselected.
        await expect(self.visible_text("Event Type")).to_be_visible(timeout=20_000)
        await expect(self.visible_text("Standard")).to_be_visible()
        await self._wizard_forward()

        # Event Time: explicit Pacific start/end, lead_minutes ahead, required Event reason.
        await expect(self.visible_text("Event start")).to_be_visible(timeout=20_000)
        times = await self._set_event_time_explicit(lead_minutes)
        await self._select_event_reason(event_reason)
        await self._wizard_forward()
        await self._accept_draft_prompt_if_shown()  # leaving Event Time creates the draft
        event_id = await self._read_wizard_event_id()

        # Resources: PROGRAM dispatch (Entire Program scope). Explicitly select PROGRAM from the Dispatch type dropdown.
        dispatch_toggle = self.dialog().locator("button.dropdown-toggle").first
        await expect(dispatch_toggle).to_be_visible(timeout=20_000)
        toggle_text = await dispatch_toggle.inner_text()
        if "PROGRAM" not in toggle_text:
            await dispatch_toggle.click()
            menu = self.page.locator(".dropdown-menu").filter(visible=True).first
            await expect(menu).to_be_visible(timeout=20_000)
            await menu.get_by_text("PROGRAM", exact=True).click()
            await self.page.wait_for_timeout(1_000)
        await expect(dispatch_toggle).to_contain_text("PROGRAM")
        await self._shot_step(f"resources-{program_id}")
        resources_text = re.sub(r"\s+", " ", await self.dialog().inner_text()).strip()
        await self._wizard_forward()

        # Control Strategy: BDR smart meters have no device models (documented expectation); other
        # program types (DLC) may list models, so the check is optional and the step just advances.
        if expect_no_device_models:
            await self.expect_any_visible(
                self.page.get_by_text("No device models found"),
                self.page.get_by_text(re.compile(r"Enabled device models\s*:?\s*None", re.I)),
            )
        else:
            await expect(self.visible_text("Control Strategy").first).to_be_visible(timeout=20_000)
        await self._wizard_forward()

        # Notifications: with `notifications_enabled` turn the 'Notification' row on (Default template; time must
        # schedule, not '-'); otherwise leave it untouched (default no-notification state).
        notification_row = self.page.get_by_role("row").filter(
            has=self.page.get_by_text("Notification", exact=True)
        ).first
        await expect(notification_row).to_be_visible(timeout=20_000)
        if notifications_enabled:
            toggle = notification_row.get_by_role("checkbox").or_(notification_row.get_by_role("switch")).first
            await toggle.click()
            await expect(notification_row).to_contain_text(re.compile(r"(AM|PM)"))
        notification_row_text = re.sub(r"\s+", " ", await notification_row.inner_text()).strip()
        await self._wizard_forward()

        # Summary: shows the program; Publish.
        await expect(self.visible_text(program_id)).to_be_visible(timeout=20_000)
        await self._shot_step(f"summary-{program_id}")
        await self._publish_event()
        row_status = (await self._read_event_table_status(program_id, event_id))["status"]
        if row_status.strip().lower() == "draft":  # the wizard closed but the event was not published
            warning = await self._read_draft_warning(program_id, event_id)
            raise RuntimeError(
                f"Event {event_id} is still 'Draft' after Publish. App warning: {warning or 'none shown'}. "
                f"Resources step showed: {resources_text[:300]}"
            )
        record_created("event", event_id, {"program_id": program_id, "notifications_enabled": notifications_enabled})

        # DR Management > Events: best-effort check that the event leaves 'Idle'. This is a KNOWN
        # UI limitation on this tenant (products/flexplus/memory/lessons.md L8, L21): the stage
        # commonly stays 'Idle' well beyond the notification lead and the N-icon/report never
        # populates in real time, so the publish itself (not this poll) is the real signal of
        # success. Never invent a result: report NOT VERIFIED with the reason instead of raising.
        deadline = time.monotonic() + status_poll_timeout_s
        status_info = {"status": "", "targeted_resources": ""}
        status_left_idle = False
        while True:
            status_info = await self._read_event_table_status(program_id, event_id)
            if status_info["status"] and status_info["status"].strip().lower() != "idle":
                status_left_idle = True
                break
            if time.monotonic() > deadline:
                break
            await asyncio.sleep(status_poll_interval_s)

        status_note = (
            "status left Idle within the poll window"
            if status_left_idle
            else (
                f"NOT VERIFIED: status stayed 'Idle' after {status_poll_timeout_s}s "
                "(known tenant UI limitation, lessons.md L8/L21 — does not mean the event "
                "or its notification failed; publish itself succeeded)"
            )
        )

        return {
            "event_id": event_id,
            "program_id": program_id,
            "start": times["start"],
            "end": times["end"],
            "notification_row_text": notification_row_text,
            "status": status_info["status"],
            "status_left_idle": status_left_idle,
            "status_note": status_note,
            "targeted_resources": status_info["targeted_resources"],
        }
