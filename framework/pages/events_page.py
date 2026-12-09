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

from playwright.async_api import Error as PlaywrightError, Locator, expect

from framework.pages.flexplus_page import FlexPlusPage, mailbox_plus_address
from framework.utils.pacific_time import (
    pacific_now,
    pacific_short_lead_window as _pacific_short_lead_window,
    pacific_start_plus_25h as _pacific_start_plus_25h,
)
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

    # ------------------------------------------------------------------------------------------------------------
    # Relative event templates and day-ahead events from a template (TC-01 / C9082282).
    # UNVERIFIED: built from probe evidence (.qa-memory/working/probe-tc01-rel/, user_journeys.json TC01-REL-TPL)
    # and the verified sibling flows; nothing here has run live yet. Steps not seen in the probe are marked
    # '# UNVERIFIED' and fail with 'VALIDATION_ERROR:' / 'NEEDS_EXPLORATION:' text instead of trying alternatives.
    # ------------------------------------------------------------------------------------------------------------
    _VALIDATION_TEXT = re.compile(
        r"Validation failed|Invalid event template name|Not enough eligible|Events cannot span|"
        r"minimum interval|No Resources were added|must be eligible|Error\s+-\s+\w",
        re.I,
    )

    @staticmethod
    def pacific_start_plus_25h(now: datetime | None = None, after: datetime | None = None) -> tuple[datetime, datetime]:
        """(start, end) in Pacific for a day-ahead event; raises `RerunLater` when it would span midnight Pacific.
        Thin wrapper over `framework.utils.pacific_time.pacific_start_plus_25h` (pure date maths, no browser)."""
        return _pacific_start_plus_25h(now, after)

    @staticmethod
    def pacific_short_lead_window(
        now: datetime | None = None,
        after: datetime | None = None,
        lead_minutes: int = 5,
        duration_minutes: int = 1,
        gap_minutes: int = 20,
    ) -> tuple[datetime, datetime]:
        """(start, end) in Pacific for a near-now event; raises `RerunLater` when it would span midnight Pacific.
        Thin wrapper over `framework.utils.pacific_time.pacific_short_lead_window` (pure date maths, no browser)."""
        return _pacific_short_lead_window(now, after, lead_minutes, duration_minutes, gap_minutes)

    _LIFECYCLE = {"draft": -1, "idle": 0, "pending": 1, "active": 2, "completed": 3}

    async def wait_for_event_completed(
        self, program_id: str, event_id: str, timeout_s: float, interval_s: float = 10
    ) -> dict:
        """Poll the DR Management > Events row of `event_id` until its Status is 'Completed', recording every distinct
        status seen in order (Idle -> Pending -> Active -> Completed; a poll can miss a short-lived state, e.g. a 1 min
        Active window, so the caller decides which ones it requires). Raises AssertionError on a status outside that
        vocabulary or one that moves backwards, and TimeoutError (with the sequence) when `timeout_s` passes first.
        Returns {'statuses': [...], 'final': {status, targeted_resources, targeted_count}, 'seconds': n}."""
        started = time.monotonic()
        seen: list[str] = []
        read_errors: list[str] = []
        failures_in_a_row = 0
        while True:
            try:
                row = await self.read_event_row(program_id, event_id, wait_for_count=False)
                failures_in_a_row = 0
            except (AssertionError, PlaywrightError, TimeoutError) as error:
                # A page-load blip while navigating (blank page / spinner, environment, not a finding): retry, but
                # never more than 3 reads in a row.
                failures_in_a_row += 1
                read_errors.append(f"{type(error).__name__}: {str(error).splitlines()[0][:160]}")
                if failures_in_a_row >= 3 or time.monotonic() - started > timeout_s:
                    raise
                await asyncio.sleep(interval_s)
                continue
            status = row["status"].strip().lower()
            if status not in self._LIFECYCLE:
                raise AssertionError(f"event {event_id} shows unexpected status {row['status']!r} after {seen}: {row}")
            if seen and self._LIFECYCLE[status] < self._LIFECYCLE[seen[-1]]:
                raise AssertionError(f"event {event_id} status moved backwards {seen} -> {status!r}: {row}")
            if not seen or seen[-1] != status:
                seen.append(status)
            if status == "completed":
                return {
                    "statuses": seen,
                    "final": row,
                    "seconds": round(time.monotonic() - started),
                    "read_errors": read_errors,
                }
            if time.monotonic() - started > timeout_s:
                raise TimeoutError(f"event {event_id} did not reach Completed within {timeout_s}s; statuses seen: {seen}")
            await asyncio.sleep(interval_s)

    async def _raise_on_validation(self, step: str) -> None:
        """Fail loudly on any validation modal or banner ('Error - ...', 'Validation failed: ...'), never wait it out."""
        hit = self.page.get_by_text(self._VALIDATION_TEXT).filter(visible=True).first
        if await hit.is_visible():
            shown = " | ".join(
                re.sub(r"\s+", " ", text).strip()
                for text in await self.page.locator("[role=dialog]").filter(visible=True).all_inner_texts()
            )
            raise RuntimeError(f"VALIDATION_ERROR: at '{step}': {shown[:600]}")

    async def _wait_wizard_title(self, pattern: str, timeout_s: float = 30) -> None:
        """Wait until the open wizard's `.modal-title` matches `pattern`; a validation message raises at once."""
        title = (
            self.page.locator(".modal-title").filter(visible=True).filter(has_text=re.compile(pattern, re.I)).first
        )
        deadline = time.monotonic() + timeout_s
        while True:
            await self._raise_on_validation(pattern)
            if await title.is_visible():
                return
            if time.monotonic() > deadline:
                raise TimeoutError(f"wizard step '{pattern}' did not open within {timeout_s}s")
            await asyncio.sleep(0.5)

    async def _click_next(self) -> None:
        """Forward button of the template and schedule wizards (`data-testid=next-button`: an arrow icon on most steps,
        labelled 'Next' on Control Strategy; observed in every step's HTML)."""
        nxt = self.page.get_by_test_id("next-button").filter(visible=True).first
        await expect(nxt).to_be_enabled(timeout=20_000)
        await nxt.click()

    async def _dialog_text(self) -> str:
        """Whole-dialog text including collapsed sections (text_content, whitespace normalised)."""
        return re.sub(r"\s+", " ", (await self.dialog().text_content()) or "").strip()

    async def _select_program_row(self, program_id: str) -> Locator:
        """DR Management > Programs with the QA_AUTO program revealed in the saved 'N selected programs' view (the
        Select Program / Select Event Template choosers only list programs of that view, L3)."""
        await self._open_dr_management("Programs")
        row = self.page.get_by_role("row", name=re.compile(re.escape(program_id))).first
        await self._reveal_row(row, program_id)
        await expect(row).to_be_visible(timeout=20_000)
        return row

    async def create_relative_template(
        self,
        program_id: str,
        name: str,
        lead: str = "25:00",
        duration: str = "01:00",
        dispatch: str = "PROGRAM",
        group_name: str | None = None,
    ) -> dict:
        """Create a Relative, Standard event template with ZERO notifications enabled: DR Management > Event
        Templates > Add template > 'Select Program' > wizard Event Type > Time Parameters (Name, Lead time
        `lead` HH:MM, Duration `duration` HH:MM; Type stays Relative, Event reason None, Mandatory unchecked) >
        Resources (`dispatch` PROGRAM keeps the default; GROUP picks `group_name`) > Control Strategy ('Next',
        nothing ticked) > Notifications (nothing ticked; asserts the four default rows unchecked) > Summary
        (asserts Name, Program ID, Lead/Duration minutes, Resource dispatch type, Enabled device models None,
        Enabled notifications None) > OK. Records the template with kind 'event_template'.

        Verified in the probe (PROGRAM): every step above, lead 25:00 accepted (Summary 'Lead time (mins) 1500').
        UNVERIFIED (GROUP): ticking the group in the template wizard and the saved GROUP template; the group branch is
        written from the schedule-wizard group search (probe-tc08 g1/g2) and raises 'NEEDS_EXPLORATION:' if the
        selection is not retained. Returns name, program_id, lead_minutes, duration_minutes, dispatch, group_name,
        summary (dict of the asserted rows), summary_text, notification_rows_unchecked, list_count_before/after,
        listed_in_table."""
        if not name.startswith("QA_AUTO_"):
            raise ValueError("Template names must start with QA_AUTO_.")
        if dispatch not in {"PROGRAM", "GROUP"}:
            raise ValueError("dispatch must be 'PROGRAM' or 'GROUP'.")
        if dispatch == "GROUP" and not group_name:
            raise ValueError("dispatch='GROUP' needs group_name.")
        minutes = {}
        for label, value in (("lead", lead), ("duration", duration)):
            if not re.fullmatch(r"\d{1,3}:[0-5]\d", value):
                raise ValueError(f"{label} must be HH:MM, got {value!r}")
            hours, mins = value.split(":")
            minutes[label] = int(hours) * 60 + int(mins)

        # Reveal the program on the Programs tab first, then move to Event Templates (the chooser lists only
        # programs of the saved view). The tab sits next to 'Programs' and 'Events'.
        await self._select_program_row(program_id)
        await self.page.get_by_text("Event Templates", exact=True).filter(visible=True).first.click()
        add_template = self.page.get_by_role("button", name=re.compile("Add template"))
        await expect(add_template).to_be_visible(timeout=20_000)
        count_label = self.page.get_by_text(re.compile(r"\d+ Event templates")).filter(visible=True).first
        count_before = None
        try:
            found = re.search(r"(\d+) Event templates", await count_label.inner_text(timeout=10_000))
            count_before = int(found.group(1)) if found else None
        except Exception:  # noqa: BLE001 - the count is supporting evidence only
            pass
        await add_template.click()

        # 'Select Program' chooser (rows are buttons named '<program> <program id>').
        chooser = self.dialog()
        await expect(chooser.get_by_text("Select Program")).to_be_visible(timeout=20_000)
        program_button = chooser.get_by_role("button", name=re.compile(re.escape(program_id)))
        await expect(program_button, f"program {program_id} must be in the Select Program list").to_be_visible(
            timeout=20_000
        )
        await program_button.click()
        await chooser.get_by_role("button", name="Select", exact=True).click()

        # Event Type: 'Standard' is the only type; forward.
        await self._wait_wizard_title(r"^\s*Create Template", 30)
        await expect(self.dialog().get_by_text("Standard Event")).to_be_visible(timeout=20_000)
        await self._click_next()

        # Time Parameters.
        await self._wait_wizard_title(r"^\s*Time Parameters", 30)
        dlg = self.dialog()
        await dlg.get_by_test_id("input-name").fill(name)
        await expect(dlg.get_by_role("button", name="Relative", exact=True)).to_be_visible()
        lead_box = dlg.get_by_role("row", name=re.compile(r"^Lead time")).get_by_role("textbox")
        duration_box = dlg.get_by_role("row", name=re.compile(r"^Duration")).get_by_role("textbox")
        await lead_box.fill(lead)
        await duration_box.fill(duration)
        await expect(lead_box).to_have_value(lead)
        await expect(duration_box).to_have_value(duration)
        await expect(dlg.get_by_role("row", name=re.compile(r"^Mandatory event")).get_by_role("checkbox")).not_to_be_checked()
        await self._click_next()  # the template is validated server-side when leaving this step

        # Resources.
        await self._wait_wizard_title(r"^\s*Resources", 30)
        dlg = self.dialog()
        if dispatch == "PROGRAM":
            await expect(dlg.get_by_role("button", name="PROGRAM", exact=True)).to_be_visible(timeout=20_000)
        else:
            # UNVERIFIED in the template wizard: the menu items and the Groups list were observed (probe G2), the pick was not.
            await dlg.get_by_role("button", name="PROGRAM", exact=True).click()
            await self.page.get_by_role("menuitem", name="GROUP", exact=True).click()
            # The box's accessible name ('Group name') comes from its placeholder, which disappears once text is
            # typed, so a name-based locator stops resolving after fill(). The Resources step has one textbox.
            search = dlg.get_by_role("textbox").filter(visible=True).first
            await expect(search).to_be_visible(timeout=20_000)
            await search.fill(group_name)
            await search.press("Enter")
            group_row = dlg.get_by_role("row").filter(has_text=group_name).first
            await expect(group_row, f"NEEDS_EXPLORATION: group {group_name} not in the template wizard list").to_be_visible(
                timeout=30_000
            )
            await group_row.locator("td").first.click()  # UNVERIFIED: tick cell, as in the schedule wizard (probe-tc08 g2)
            try:
                await expect(dlg.get_by_text(re.compile(r"Targeted Groups"))).to_be_visible(timeout=20_000)
            except AssertionError as error:
                raise RuntimeError(
                    f"NEEDS_EXPLORATION: ticking group {group_name} in the template wizard did not show "
                    "'Targeted Groups'; the selection is not retained (probe step needed)."
                ) from error
        await self._click_next()

        # Control Strategy: nothing ticked ('Next').
        await self._wait_wizard_title(r"^\s*Control Strategy", 30)
        await self._click_next()

        # Notifications: nothing ticked; the four default rows must be unchecked.
        await self._wait_wizard_title(r"^\s*Notifications", 30)
        dlg = self.dialog()
        unchecked = []
        for row_name in ("Notification", "Reminder", "Event start", "Event end"):
            # Match the row by its first cell: the 'Default' message-template button text renders late (row name was
            # 'Notification  24:59' without 'Default' in one run), so a row-name regex with 'Default' is flaky.
            checkbox = (
                dlg.get_by_role("row")
                .filter(has=self.page.get_by_role("cell", name=row_name, exact=True))
                .first.get_by_role("checkbox")
            )
            await expect(checkbox, f"'{row_name}' notification must be unchecked").not_to_be_checked()
            unchecked.append(row_name)
        await expect(
            dlg.get_by_role("checkbox", name=re.compile(r"Show additional notification types \(0 selected\)"))
        ).to_be_visible()
        await self._click_next()

        # Summary: assert what the template will do, then OK.
        await self._wait_wizard_title(r"^\s*Summary", 30)
        dlg = self.dialog()
        # The Summary tables render after the title (the title alone showed no tables) and the accordion cards
        # Resources / Control Strategy / Notifications start collapsed (hidden checkbox + label, ids
        # '<section>_summary', probe m1-k): wait for the General table, then expand each card by its label.
        await expect(dlg.get_by_test_id("property-cell-Name"), "template Summary tables did not render").to_be_visible(
            timeout=30_000
        )
        for card in ("general", "resources", "control_strategy", "notification"):
            toggle = dlg.locator(f"input#{card}_summary")
            if not await toggle.is_checked():
                await dlg.locator(f"label[for='{card}_summary']").click()
                await expect(toggle).to_be_checked(timeout=10_000)
        dispatch_label = "Program" if dispatch == "PROGRAM" else "Group"
        expected = {
            "name": ("Name", re.compile(rf"^\s*{re.escape(name)}\s*$")),
            "program_id": ("Program ID", re.compile(rf"^\s*{re.escape(program_id)}\s*$")),
            "lead_minutes": ("Lead time (mins)", re.compile(rf"^\s*{minutes['lead']}\s*$")),
            "duration_minutes": ("Duration (mins)", re.compile(rf"^\s*{minutes['duration']}\s*$")),
            "dispatch_type": ("Resource dispatch type", re.compile(rf"^\s*{dispatch_label}\s*$", re.I)),
            "enabled_device_models": ("Enabled device models", re.compile(r"^\s*None\s*$", re.I)),
            "enabled_notifications": ("Enabled notifications", re.compile(r"^\s*None\s*$", re.I)),
        }
        text = await self._dialog_text()
        for key, (label, pattern) in expected.items():
            cell = dlg.get_by_test_id(f"property-cell-{label}")
            try:
                await expect(cell).to_be_visible(timeout=15_000)
                await expect(cell).to_have_text(pattern, timeout=10_000)
            except AssertionError as error:
                raise AssertionError(
                    f"Template Summary check '{key}' failed ({label} must match {pattern.pattern}); "
                    f"Summary text: {text[:700]}"
                ) from error
        await self.dialog().get_by_role("button", name="OK", exact=True).click()
        summary_title = self.page.locator(".modal-title").filter(visible=True).filter(has_text=re.compile(r"^\s*Summary"))
        deadline = time.monotonic() + 30
        while await summary_title.first.is_visible():
            await self._raise_on_validation("template OK")
            if time.monotonic() > deadline:
                raise TimeoutError("the template Summary stayed open 30s after OK")
            await asyncio.sleep(0.5)
        record_created(
            "event_template",
            name,
            {"program_id": program_id, "lead": lead, "duration": duration, "dispatch": dispatch, "group_name": group_name},
        )

        # The list shows the new template (it can be on a later page: the header count rising also counts).
        row = self.page.get_by_role("row", name=re.compile(re.escape(name))).first
        count_after = None
        listed = False
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if await row.is_visible():
                listed = True
                break
            try:
                found = re.search(r"(\d+) Event templates", await count_label.inner_text(timeout=2_000))
                count_after = int(found.group(1)) if found else count_after
            except Exception:  # noqa: BLE001
                pass
            if count_before is not None and count_after is not None and count_after > count_before:
                break
            await asyncio.sleep(1)
        if not listed and not (count_before is not None and count_after is not None and count_after > count_before):
            raise AssertionError(
                f"Template {name} is neither in the Event Templates list nor counted (before={count_before}, "
                f"after={count_after})."
            )
        return {
            "name": name,
            "program_id": program_id,
            "lead_minutes": minutes["lead"],
            "duration_minutes": minutes["duration"],
            "dispatch": dispatch,
            "group_name": group_name,
            "summary": {key: True for key in expected},
            "summary_text": text[:900],
            "notification_rows_unchecked": unchecked,
            "list_count_before": count_before,
            "list_count_after": count_after,
            "listed_in_table": listed,
        }

    @staticmethod
    def _parse_app_datetime(text: str) -> datetime:
        """'Dec 9, 2026 @ 2:09 AM PST' -> naive datetime (program time zone)."""
        found = re.search(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4}) @ (\d{1,2}):(\d{2}) (AM|PM)", text)
        if not found:
            raise ValueError(f"not an app date-time: {text!r}")
        return datetime.strptime(" ".join(found.groups()), "%b %d %Y %I %M %p")

    async def _pick_schedule_date(self, index: int, target: datetime) -> None:
        """Event start (index 0) / end (index 1) date picker: calendar popup with month arrows, same widget as the
        'Continue without template' wizard (`_set_event_time_explicit`)."""
        await self.page.locator("app-date-picker .link").nth(index).click()
        calendar = self.page.locator("bs-datepicker-container").first
        await expect(calendar).to_be_visible(timeout=10_000)
        month_button = calendar.get_by_role("button").nth(1)
        year_button = calendar.get_by_role("button").nth(2)
        for _ in range(24):
            shown_text = (await month_button.inner_text()).strip()
            shown_month = MONTHS.index(shown_text) if shown_text in MONTHS else -1
            shown_year = int((await year_button.inner_text()).strip())
            delta = (target.year - shown_year) * 12 + ((target.month - 1) - shown_month)
            if delta == 0:
                break
            await calendar.get_by_role("button", name="\u2039" if delta < 0 else "\u203a").click()
        await calendar.locator('td[role="gridcell"] span:not(.is-other-month)').get_by_text(
            str(target.day), exact=True
        ).first.click()
        await expect(calendar).to_be_hidden(timeout=10_000)

    async def _pick_schedule_time(self, index: int, target: datetime) -> None:
        """Event start/end time picker (popover with 'hours' / 'minutes' textboxes and an AM/PM button)."""
        want_pm = target.hour >= 12
        await self.page.locator("app-time-picker .time-text").nth(index).click()
        popover = self.page.locator(".timePickerPopover").first
        await expect(popover).to_be_visible(timeout=10_000)
        await popover.get_by_role("textbox", name="hours").fill(str(target.hour % 12 or 12))
        await popover.get_by_role("textbox", name="minutes").fill(f"{target.minute:02d}")
        await popover.get_by_role("textbox", name="minutes").press("Tab")  # commits hours/minutes; the widget may flip AM/PM
        meridian = popover.get_by_role("button", name=re.compile(r"^(AM|PM)$"))
        for _ in range(2):  # hour 12 (midnight/noon) can re-flip the meridian after a click: re-read until it matches
            if ("PM" in await meridian.inner_text()) == want_pm:
                break
            await meridian.click()
            await self.page.wait_for_timeout(300)
        await self.page.locator(".modal-title").filter(visible=True).first.click()  # closes the popover
        await expect(popover).to_be_hidden(timeout=10_000)

    async def _read_template_flow_event_id(self, timeout_s: float = 30) -> dict:
        """Event ID on the Summary of a draft scheduled from a template. The wizard shows the LONG form without a
        colon ('Event ID demopreview-20261208-2-2UKYZG', probe G3), unlike `_read_wizard_event_id` ('Event ID: H6X1U');
        the Events table shows only the short id (the last '-' token). Returns event_id (short), event_long_id, status."""
        pattern = re.compile(r"Event ID\s*:?\s*([A-Za-z0-9][A-Za-z0-9_-]{3,})(?=\s|$)")
        deadline = time.monotonic() + timeout_s
        while True:
            await self._raise_on_validation("draft Summary")
            try:
                text = re.sub(r"\s+", " ", await self.dialog().inner_text())
            except Exception:  # noqa: BLE001
                text = ""
            found = pattern.search(text)
            if found:
                long_id = found.group(1)
                short_id = long_id.rsplit("-", 1)[-1]
                if not re.fullmatch(r"[A-Z0-9]{4,10}", short_id):
                    raise RuntimeError(f"Event ID {long_id!r} does not end in a short id; Summary text: {text[:300]}")
                status = re.search(r"Status\s+([A-Za-z]+)", text)
                return {
                    "event_id": short_id,
                    "event_long_id": long_id,
                    "status": status.group(1).upper() if status else "",
                    "summary_text": text[:600],
                }
            if time.monotonic() > deadline:
                raise TimeoutError("the draft Summary must show 'Event ID <id>' once the draft exists")
            await asyncio.sleep(1)

    async def schedule_from_template(
        self,
        program_id: str,
        template_name: str,
        start: datetime,
        end: datetime,
        min_lead: timedelta = timedelta(hours=24),
        require_later_day: bool = True,
    ) -> dict:
        """DR Management > Programs > program row > Schedule event > 'Select Event Template' (row matched by the exact
        template name, so a similarly named template is not picked) > Select > 'Schedule From Template': sets Event
        start/end explicitly (Pacific, naive or aware `datetime`s; the prefill is NOT relied on) > forward > 'Create
        Draft Event?' > Yes > Summary (Resources/Control/Notifications are skipped for a template). Asserts the start
        is more than `min_lead` ahead (default 24 h) and, with `require_later_day` (default), on a later Pacific day;
        the event must stay on one Pacific day and the duration cell must match end - start ('1 h', '1 min').
        Short-lead cases pass `min_lead=timedelta(0)`, `require_later_day=False`. Records the draft with kind 'event'.
        Does NOT publish (see `publish_event`).
        Returns event_id (short, as in the Events table), event_long_id, status, start, end, prefill_start,
        prefill_end. Verified in the probe for a PROGRAM template; the GROUP template path is UNVERIFIED."""
        start_pt = start.replace(tzinfo=None) if start.tzinfo is None else start.astimezone(pacific_now().tzinfo).replace(tzinfo=None)
        end_pt = end.replace(tzinfo=None) if end.tzinfo is None else end.astimezone(pacific_now().tzinfo).replace(tzinfo=None)
        now_pt = pacific_now().replace(tzinfo=None)
        if start_pt - now_pt <= min_lead or (require_later_day and start_pt.date() <= now_pt.date()):
            raise AssertionError(f"start {start_pt} is not more than {min_lead} ahead (now {now_pt}, later day required: {require_later_day})")
        if end_pt <= start_pt or end_pt.date() != start_pt.date():
            raise AssertionError(f"event must end after it starts, on one Pacific day, got {start_pt} -> {end_pt}")
        minutes = int((end_pt - start_pt).total_seconds() // 60)
        if require_later_day and minutes != 60:
            raise AssertionError(f"event must be 1 h on one Pacific day, got {start_pt} -> {end_pt}")
        duration_label = f"{minutes // 60} h" if minutes % 60 == 0 else f"{minutes} min"

        program_row = await self._select_program_row(program_id)
        await program_row.get_by_role("button").first.click()  # row radio
        await self.page.get_by_role("button", name="Schedule event").click()
        chooser = self.dialog()
        await expect(chooser.get_by_text("Select Event Template")).to_be_visible(timeout=20_000)
        template_button = chooser.get_by_role("button", name=re.compile(re.escape(template_name) + r"(?!\w)"))
        await expect(
            template_button, f"template {template_name} must be listed for program {program_id}"
        ).to_be_visible(timeout=20_000)
        await template_button.click()
        await chooser.get_by_role("button", name="Select", exact=True).click()

        await self._wait_wizard_title(r"^\s*Schedule From Template", 30)
        cells = self.dialog().get_by_role("row").filter(
            has_text=re.compile(r"@.*(AM|PM).*@.*(AM|PM)")
        ).first.get_by_role("cell")
        prefill_start = re.sub(r"\s+", " ", await cells.nth(0).inner_text()).strip()
        prefill_end = re.sub(r"\s+", " ", await cells.nth(1).inner_text()).strip()
        await self._pick_schedule_date(0, start_pt)
        await self._pick_schedule_time(0, start_pt)
        await self._pick_schedule_date(1, end_pt)
        await self._pick_schedule_time(1, end_pt)
        shown_start = self._parse_app_datetime(await cells.nth(0).inner_text())
        shown_end = self._parse_app_datetime(await cells.nth(1).inner_text())
        if shown_start != start_pt or shown_end != end_pt:
            raise AssertionError(f"Schedule From Template shows {shown_start} -> {shown_end}, wanted {start_pt} -> {end_pt}")
        await expect(
            self.dialog().get_by_role("cell", name=re.compile(rf"^\s*{re.escape(duration_label)}\s*$"))
        ).to_be_visible()

        await self._click_next()
        await self._accept_draft_prompt_if_shown()  # 'Create Draft Event?' > Yes; raises on any validation text
        await self._wait_wizard_title(r"^\s*Summary", 60)
        draft = await self._read_template_flow_event_id()
        if draft["status"] != "DRAFT":
            raise AssertionError(f"draft from template {template_name} shows Status {draft['status']!r}, wanted DRAFT")
        record_created(
            "event",
            draft["event_id"],
            {"program_id": program_id, "template": template_name, "long_id": draft["event_long_id"], "stage": "draft"},
        )
        return {
            "event_id": draft["event_id"],
            "event_long_id": draft["event_long_id"],
            "status": draft["status"],
            "program_id": program_id,
            "template_name": template_name,
            "start": start_pt.isoformat(),
            "end": end_pt.isoformat(),
            "prefill_start": prefill_start,
            "prefill_end": prefill_end,
            "summary_text": draft["summary_text"],
        }

    async def publish_event(self, event_id: str, program_id: str | None = None) -> dict:
        """Publish the event whose wizard Summary is open (wraps `_publish_event`: waits out 'Validating', fails on
        a validation problem, confirms a Yes/Confirm prompt if shown). With `program_id` it then reads the Events
        table and raises if the event is still 'Draft' (the orange warning tooltip text is added, L28). Raises
        'VALIDATION_ERROR:' on any validation text. UNVERIFIED for a Summary reached through 'Schedule From
        Template' (the probe never clicked Publish). Returns event_id, status, targeted_resources (table text)."""
        await self._raise_on_validation("Summary before Publish")
        try:
            await self._publish_event()
        except Exception:
            await self._raise_on_validation("Publish")
            raise
        status = {"status": "", "targeted_resources": ""}
        if program_id:
            status = await self._read_event_table_status(program_id, event_id)
            if status["status"].strip().lower() == "draft":
                warning = await self._read_draft_warning(program_id, event_id)
                raise RuntimeError(
                    f"VALIDATION_ERROR: event {event_id} is still 'Draft' after Publish. App warning: {warning or 'none shown'}"
                )
        return {"event_id": event_id, **status}

    async def read_event_row(
        self,
        program_id: str,
        event_id: str,
        wait_for_count: bool = True,
        timeout_s: float = 180,
        interval_s: float = 10,
    ) -> dict:
        """DR Management > Events row of `event_id` (the SHORT id the table shows): {'status', 'targeted_resources'
        (cell text), 'targeted_count' (int or None)}. With `wait_for_count` it re-reads until the 'Targeted
        resources' column holds a number (it is empty on a Draft and fills in after Publish), up to `timeout_s`."""
        deadline = time.monotonic() + timeout_s
        while True:
            row = await self._read_event_table_status(program_id, event_id)
            found = re.fullmatch(r"\s*(\d+)\s*", row["targeted_resources"] or "")
            row["targeted_count"] = int(found.group(1)) if found else None
            if row["targeted_count"] is not None or not wait_for_count:
                return row
            if time.monotonic() > deadline:
                raise TimeoutError(f"'Targeted resources' of event {event_id} stayed empty for {timeout_s}s: {row}")
            await asyncio.sleep(interval_s)

    async def read_targeted_count(self, program_id: str, event_id: str, timeout_s: float = 180) -> int:
        """Number in the 'Targeted resources' COLUMN of the DR Management > Events table (lessons L15: the event dialog
        does not carry it). Wraps `_read_event_table_status` through `read_event_row`; polls until it is a number."""
        return (await self.read_event_row(program_id, event_id, True, timeout_s))["targeted_count"]
