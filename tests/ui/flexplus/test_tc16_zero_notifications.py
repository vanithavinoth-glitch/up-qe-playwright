"""TC-16 / C9082295: DLC program, SHORT-LEAD event from a RELATIVE event template with NO notification types and NO
channels enabled, for both dispatch scopes; the event must still dispatch to every targeted resource and run
Pending -> Active -> Completed:
  A (tc16a_program): Entire Program -> the 3 primary-subscribed resources are targeted (count 3)
  B (tc16b_group):   Group dispatch -> only the 2 group members are targeted (count 2); X_OUT is not

Stages run ONE AT A TIME, in this order, each with `-m <stage>`:
  preflight -> fixture -> tc16a_program -> tc16b_group
Handoff file between stages: .qa-memory/working/tc16-fixture.json. Every entity is also logged with `record_created`
(cleanup log, never a fixture source). Build a NEW fixture (`-m fixture`) after any run that drafted or published an
event (lessons L2/L31); the fixture stage does that itself when the handoff already holds an event.

Fixture: Smart Meter only, program `Enabled device models: None` (standards.md > Device Model & Dispatch Eligibility
Constraints). No OpenADR or controllable device, otherwise the GROUP/RESOURCE resolvers return 0 targets. AFC is deferred
until connector mock telemetry exists.

Timing (Pacific, the program time zone): template lead 00:03, duration 00:01 (accepted on qe-test, TC16-SHORT-LEAD);
start = now + 5 min rounded up to 5 min, 1 min long. A program needs 15 min between events, so the group event starts at
least 20 min after the program event ends (the stage then waits for its own start). An event cannot span midnight
Pacific: a window that does not fit stops with 'RERUN_LATER:' (rerun later, never heal the time).

NOT CLAIMED (standards.md): 'zero notification jobs enqueued' / 'no notification sent' cannot be proven in the UI
(unverifiable_in_ui, suggested verification: DB). Evidence is the template Summary 'Enabled notifications None', the
four default notification rows unticked, the event dialog 'Notification time' '-' and the Targeted resources count.
The N icon report is attached as best effort only (it can say 'No Report found'). Status transitions are read by
polling the Events table: a poll can miss a short-lived state, so the observed sequence is attached.
There is NO verified delete helper: the tests record what they leave behind and never claim deletion.
"""
import asyncio
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

import allure
import pytest
from playwright.async_api import Error as PlaywrightError
from playwright.async_api import expect

from framework.pages.events_page import EventsPage
from framework.pages.flexplus_page import qa_name
from framework.pages.programs_page import ProgramsPage
from framework.utils.dlc_fixture import DLC_TYPE, GROUP_ROLES, ROLES, build_smart_meter_fixture, note_created
from framework.utils.pacific_time import RerunLater, pacific_now

pytestmark = [pytest.mark.asyncio(loop_scope="session")]

LEAD = "00:03"
DURATION = "00:01"
LEAD_MINUTES = 5  # start = now + 5 min (rounded up to 5), after the template and fixture exist
DURATION_MINUTES = 1
EXPECTED_COUNT = {"program": 3, "group": 2}
HANDOFF = Path(".qa-memory/working/tc16-fixture.json")
TC01_HANDOFF = Path(".qa-memory/working/tc01-relative-fixture.json")  # read-only source for the preflight
PRE_START = {"idle", "pending", "active"}  # right after Publish: never Draft (Publish failed) or Completed

PREFLIGHT_TIMEOUT_S = 240
FIXTURE_TIMEOUT_S = 25 * 60
STAGE_TIMEOUT_S = 50 * 60
COMPLETE_GRACE_S = 10 * 60  # how long after the event's end the status may take to become Completed


def _load() -> dict:
    if not HANDOFF.exists():
        pytest.fail(f"{HANDOFF} is missing: run `-m fixture` first")
    return json.loads(HANDOFF.read_text())


def _save(state: dict) -> None:
    HANDOFF.parent.mkdir(parents=True, exist_ok=True)
    HANDOFF.write_text(json.dumps(state, indent=2))
    json.loads(HANDOFF.read_text())


def _attach(name: str, data) -> None:
    allure.attach(json.dumps(data, indent=2, default=str), name=name, attachment_type=allure.attachment_type.JSON)


def _require_fixture(state: dict) -> None:
    missing = [key for key in ("program_id", "accounts", "meter_ids", "service_points", "group_name") if not state.get(key)]
    if missing or len(state.get("subscribed", [])) != len(ROLES) or state.get("group_member_count") != 2:
        pytest.fail(f"fixture in {HANDOFF} is incomplete ({missing or 'subscriptions/group'}): run `-m fixture` again")


def _end_of(state: dict, key: str) -> datetime | None:
    value = state.get(key, {}).get("end")
    return datetime.fromisoformat(value) if value else None


async def _run_scope(page, state: dict, scope: str, after_end: datetime | None = None) -> dict:
    """One scope end to end: Relative template (zero notifications, lead 00:03 / duration 00:01) -> draft from it with a
    start ~5 min ahead -> Publish -> Events table count + event dialog -> wait through to Completed. At most ONE event per
    scope per fixture: a rerun after Publish only re-verifies."""
    events = EventsPage(page)
    key = f"{scope}_event"
    saved = state.get(key, {})
    program_id = state["program_id"]
    expected = EXPECTED_COUNT[scope]
    dispatch = "PROGRAM" if scope == "program" else "GROUP"
    group_name = state["group_name"] if scope == "group" else None

    if saved.get("event_id") and not saved.get("published"):
        raise AssertionError(f"{key} {saved['event_id']} was drafted but not published: build a new fixture (`-m fixture`).")
    if not saved.get("published"):
        events.pacific_short_lead_window(after=after_end)  # fail fast (RERUN_LATER) before anything is created
        template_name = saved.get("template") or qa_name(f"TC16_REL_TPL_{scope.upper()}")
        if not saved.get("template_created"):
            template = await events.create_relative_template(
                program_id, template_name, lead=LEAD, duration=DURATION, dispatch=dispatch, group_name=group_name
            )
            assert all(template["summary"].values()), template  # incl. 'Enabled device models None', 'Enabled notifications None'
            assert template["notification_rows_unchecked"] == ["Notification", "Reminder", "Event start", "Event end"], template
            assert (template["lead_minutes"], template["duration_minutes"]) == (3, 1), template
            saved = {"template": template_name, "template_created": True, "template_result": template}
            state[key] = saved
            note_created(state, "event_template", template_name)
            _save(state)

        # The window is computed AFTER the template so 'now + 5 min' is current.
        start, end = events.pacific_short_lead_window(
            after=after_end, lead_minutes=LEAD_MINUTES, duration_minutes=DURATION_MINUTES
        )
        draft = await events.schedule_from_template(
            program_id, template_name, start, end, min_lead=timedelta(0), require_later_day=False
        )
        assert draft["status"] == "DRAFT", draft
        saved.update(
            event_id=draft["event_id"], event_long_id=draft["event_long_id"], start=start.isoformat(),
            end=end.isoformat(), published=False,
        )
        note_created(state, "event", draft["event_id"])
        _save(state)

        await events.publish_event(draft["event_id"], program_id)  # any validation text raises VALIDATION_ERROR
        saved["published"] = True
        _save(state)

    event_id = saved["event_id"]
    end_pt = datetime.fromisoformat(saved["end"]).replace(tzinfo=None)  # Pacific wall clock, like pacific_now() below
    row = await events.read_event_row(program_id, event_id)
    assert row["status"].strip().lower() in PRE_START | {"completed"}, f"event {event_id} status {row['status']!r}: {row}"
    assert row["targeted_count"] == expected, (
        f"'Targeted resources' for the {dispatch} event is {row['targeted_resources']!r}, expected {expected} "
        f"(A1/A2{', X_OUT' if scope == 'program' else ' only; X_OUT must not be targeted'}): {row}"
    )

    detail = await events.read_event_detail(program_id, event_id)
    assert detail.get("Dispatch type", "").strip().upper() == dispatch, detail
    assert detail.get("Notification time", "").strip() == "-", detail  # no notification time scheduled

    # Lifecycle: wait for the event's own start/end (Pacific), then up to COMPLETE_GRACE_S more for Completed.
    now_pt = pacific_now().replace(tzinfo=None)
    timeout_s = max(0.0, (end_pt - now_pt).total_seconds()) + COMPLETE_GRACE_S
    lifecycle = await events.wait_for_event_completed(program_id, event_id, timeout_s=timeout_s)
    first = row["status"].strip().lower()
    seen = [first] + [s for s in lifecycle["statuses"] if s != first]
    assert lifecycle["final"]["status"].strip().lower() == "completed", lifecycle
    assert {"pending", "active"} & set(seen), f"never saw Pending or Active before Completed: {seen} {lifecycle}"
    # Every targeted resource was dispatched: the count must still be there once the event is over.
    assert lifecycle["final"]["targeted_count"] == expected, lifecycle

    # Best effort only (can say 'No Report found'; proves nothing about 'no notification sent').
    n_icon_visible = None
    try:
        event_row = await events._find_event_row(program_id, event_id)
        n_icon_visible = await event_row.locator("i.fa-circle-n").is_visible()
    except Exception as error:  # noqa: BLE001
        n_icon_visible = f"not read: {type(error).__name__}"

    result = {
        "scope": scope,
        "event_id": event_id,
        "event_long_id": saved.get("event_long_id"),
        "template": saved["template"],
        "start": saved["start"],
        "end": saved["end"],
        "status_after_publish": row["status"],
        "status_sequence": seen,
        "lifecycle": lifecycle,
        "targeted_resources_column": row["targeted_resources"],
        "event_dialog": detail,
        "n_icon_visible_best_effort": n_icon_visible,
    }
    _attach(f"{scope}-scope-result", result)
    allure.attach(
        "Not proven in the UI: 'zero notification jobs enqueued' / 'no notification sent' (unverifiable_in_ui, verify in "
        "the DB). Evidence used: template Summary 'Enabled notifications None', the four default notification rows "
        "unticked, event dialog 'Notification time' '-', the Events table 'Targeted resources' count and the polled "
        "status sequence.",
        name="limitations",
        attachment_type=allure.attachment_type.TEXT,
    )
    state[key]["verified"] = True
    _save(state)
    return result


@allure.feature("FlexPlus zero-notification short-lead dispatch lifecycle (TC-16)")
class TestTc16ZeroNotifications:
    @allure.title("C9082295 - preflight: tabs, template list, Pacific window, Events table and event dialog reads")
    @pytest.mark.testrail("C9082295")
    @pytest.mark.preflight
    async def test_preflight_short_lead_assumptions(self, page):
        """Read-only (creates and records nothing). Every value the stages assert is read from an EXISTING event through
        the same helpers the stages use; a miss fails with the exact location."""
        events = EventsPage(page)
        async with asyncio.timeout(PREFLIGHT_TIMEOUT_S):
            start, end = events.pacific_short_lead_window(lead_minutes=LEAD_MINUTES, duration_minutes=DURATION_MINUTES)
            assert end.date() == start.date() and end - start == timedelta(minutes=DURATION_MINUTES), (start, end)
            try:
                events.pacific_short_lead_window(after=end, lead_minutes=LEAD_MINUTES, duration_minutes=DURATION_MINUTES)
                pair_note = "tc16b_group fits in today's Pacific window"
            except RerunLater as stop:
                pair_note = f"tc16b_group would stop now: {stop}"

            await events._open_dr_management("Event Templates")
            tabs = page.get_by_text("Event Templates", exact=True).filter(visible=True).first.locator("xpath=..")
            for tab in ("Programs", "Events", "Event Templates"):
                await expect(tabs.get_by_text(tab, exact=True).first, f"DR Management tab '{tab}'").to_be_visible()
            await expect(page.get_by_role("button", name=re.compile("Add template"))).to_be_visible(timeout=20_000)
            for column in ("Template", "Template Identifier", "Program ID", "Dispatch type"):
                await expect(
                    page.get_by_role("columnheader", name=column, exact=True), f"Event Templates column '{column}'"
                ).to_be_visible()

            dialog = await ProgramsPage(page).open_add_program()
            await dialog.get_by_role("button", name="(Select a program type)").click()
            await expect(
                page.get_by_text(DLC_TYPE, exact=True).filter(visible=True).first, "Program type option"
            ).to_be_visible(timeout=20_000)

            source = None
            earlier = json.loads(TC01_HANDOFF.read_text()) if TC01_HANDOFF.exists() else {}
            if earlier.get("program_id") and earlier.get("program_event", {}).get("event_id"):
                source = (earlier["program_id"], earlier["program_event"]["event_id"])
            event_note = "no existing event record found: the Events-table and event-dialog reads were NOT checked"
            observed = {}
            if source:
                try:
                    row = await events.read_event_row(source[0], source[1], wait_for_count=False)
                except (AssertionError, PlaywrightError, TimeoutError) as error:
                    row = None
                    event_note = f"existing event {source[1]} not found in the Events table range: {type(error).__name__}"
                if row is not None:
                    assert row["status"].strip().lower() in events._LIFECYCLE, f"unknown Status value in {row}"
                    assert row["targeted_count"] is not None, (
                        f"DR Management > Events table 'Targeted resources' column is not a number for existing event "
                        f"{source[1]}: {row}"
                    )
                    detail = await events.read_event_detail(*source)
                    for label in ("Dispatch type", "Notification time"):
                        assert label in detail, f"event dialog has no '{label}' row for {source[1]}: {sorted(detail)}"
                    observed = {"row": row, "dialog_labels": sorted(detail), "dialog": detail}
                    event_note = f"read existing event {source[1]} of program {source[0]}"
            _attach("preflight", {"window": [start.isoformat(), end.isoformat()], "pair": pair_note, "event": event_note, **observed})

    @allure.title("C9082295 - fixture: DLC program, 3 subscribed accounts with Smart Meters only, Zip group of exactly 2")
    @pytest.mark.testrail("C9082295")
    @pytest.mark.fixture
    async def test_fixture_program_accounts_and_zip_group(self, page):
        state = json.loads(HANDOFF.read_text()) if HANDOFF.exists() else {}
        if state.get("program_event") or state.get("group_event"):
            # An event was drafted/published on that program: never reuse it (15-min gap rule, lessons L2/L31).
            HANDOFF.with_suffix(".previous.json").write_text(json.dumps(state, indent=2))
            state = {}
        async with asyncio.timeout(FIXTURE_TIMEOUT_S):
            await build_smart_meter_fixture(page, state, _save, "TC16")
        assert sorted(state["subscribed"]) == sorted(ROLES), state
        assert sorted(state["zip_set"]) == sorted(GROUP_ROLES), state  # X_OUT has no Zip
        assert state["group_member_count"] == 2, state  # the group previewed exactly A1 and A2
        _attach("fixture", state)

    @allure.title("C9082295 - tc16a: Entire Program short-lead event, zero notifications, Pending -> Active -> Completed")
    @pytest.mark.testrail("C9082295")
    @pytest.mark.tc16a_program
    async def test_tc16a_entire_program_zero_notifications(self, page):
        state = _load()
        _require_fixture(state)
        async with asyncio.timeout(STAGE_TIMEOUT_S):
            result = await _run_scope(page, state, "program")
        assert result["targeted_resources_column"].strip() == "3", result  # A1, A2 and X_OUT, each primary-subscribed

    @allure.title("C9082295 - tc16b: Group dispatch short-lead event, X_OUT excluded, zero notifications, lifecycle")
    @pytest.mark.testrail("C9082295")
    @pytest.mark.tc16b_group
    async def test_tc16b_group_zero_notifications(self, page):
        state = _load()
        _require_fixture(state)
        async with asyncio.timeout(STAGE_TIMEOUT_S):
            result = await _run_scope(page, state, "group", after_end=_end_of(state, "program_event"))
        assert result["targeted_resources_column"].strip() == "2", result  # A1 and A2 only; X_OUT is not targeted
