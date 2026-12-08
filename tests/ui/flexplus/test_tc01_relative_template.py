"""TC-01 / C9082282: DLC program, event scheduled MORE THAN A DAY AHEAD from a RELATIVE event template with NO
notification configured, for both dispatch scopes:
  A1 (tc01a_program): Entire Program   -> the 3 primary-subscribed resources are targeted (count 3)
  A2 (tc01b_group):   Group dispatch   -> only the 2 group members are targeted (count 2); X_OUT is not
  B1 (both):          zero notifications configured (template Summary 'Enabled notifications None', default rows unticked)

Stages run ONE AT A TIME, in this order, each with `-m <stage>`:
  preflight -> fixture -> tc01a_program -> tc01b_group      (or `-m e2e_happy_path`: the whole chain, no handoff file)
Handoff file between stages: .qa-memory/working/tc01-relative-fixture.json. Every entity is also logged with
`record_created` (cleanup log, never a fixture source). Build a NEW fixture (`-m fixture`) after any run that drafted
or published an event (lessons L2/L31); this file does that itself when the handoff already holds an event.

All times are Pacific (program time zone). The template lead is 25:00 and the start is set explicitly to now + 25 h
(rounded up to 5 min), 1 h long. The group event (tc01b / e2e) starts at least 30 min after the program event ends (a
program needs 15 min between events). Each event must stay inside one Pacific day: otherwise the stage stops with
'RERUN_LATER:' (rerun later; never heal the time). Events stay Idle/Pending for ~25 h: nothing here waits for Active.

NOT CLAIMED (standards.md): delivery, 'dispatched exactly once' and 'no notification sent' cannot be proven in the UI.
Evidence is the template Summary, the unticked notification rows, the Targeted resources count and Dispatch type.
UNVERIFIED steps (each marked '# UNVERIFIED' at its call site): picking a group in the TEMPLATE wizard, Publish from a
template draft, the event dialog's Template / Targeted group(s) values. There is NO verified delete helper: the tests
record what they leave behind and never claim deletion.
"""
import asyncio
import itertools
import json
import re
import time
from datetime import datetime, timedelta
from pathlib import Path

import allure
import pytest
from playwright.async_api import Error as PlaywrightError
from playwright.async_api import expect

from framework.pages.events_page import EventsPage
from framework.pages.flexplus_page import qa_name
from framework.pages.programs_page import ProgramsPage
from framework.pages.resources_page import ResourcesPage
from framework.utils.pacific_time import RerunLater, pacific_now

pytestmark = [pytest.mark.asyncio(loop_scope="session")]

DLC_TYPE = "DR - Direct Load Control"
METER_MODEL = "Smart Meter"  # the service point needs a metering device BEFORE the OpenADR device (lesson L28)
DEVICE_MODEL = "OpenADR Device"
LEAD = "25:00"  # 1500 min: the template's own lead, fixed at creation
DURATION = "01:00"
ROLES = ("A1", "A2", "X_OUT")  # A1, A2 get the group Zip; X_OUT is subscribed but outside the group
GROUP_ROLES = ("A1", "A2")
EXPECTED_COUNT = {"program": 3, "group": 2}
HANDOFF = Path(".qa-memory/working/tc01-relative-fixture.json")
STATUS_OK = {"idle", "pending"}  # a >24 h event cannot be Active yet; Draft would mean Publish failed

PREFLIGHT_TIMEOUT_S = 240
FIXTURE_TIMEOUT_S = 25 * 60
STAGE_TIMEOUT_S = 25 * 60
E2E_TIMEOUT_S = 75 * 60

_mac_counter = itertools.count()


def _mac_address() -> str:
    """Unique, locally administered MAC address derived from the current time (and a counter)."""
    digits = f"{(int(time.time() * 1000) + next(_mac_counter)) & 0xFFFFFFFFFF:010x}"
    return "02:" + ":".join(digits[i : i + 2] for i in range(0, 10, 2))


def _load() -> dict:
    if not HANDOFF.exists():
        pytest.fail(f"{HANDOFF} is missing: run `-m fixture` first")
    return json.loads(HANDOFF.read_text())


def _save(state: dict) -> None:
    HANDOFF.parent.mkdir(parents=True, exist_ok=True)
    HANDOFF.write_text(json.dumps(state, indent=2))
    json.loads(HANDOFF.read_text())


def _no_save(_state: dict) -> None:
    """e2e_happy_path keeps its state in memory: no handoff file."""


def _note(state: dict, kind: str, identifier: str) -> None:
    state.setdefault("created_entities", []).append({"kind": kind, "id": identifier})


def _attach(name: str, data) -> None:
    allure.attach(json.dumps(data, indent=2, default=str), name=name, attachment_type=allure.attachment_type.JSON)


def _require_fixture(state: dict) -> None:
    missing = [
        key
        for key in ("program_id", "accounts", "device_ids", "service_points", "group_name")
        if not state.get(key)
    ]
    if missing or len(state.get("subscribed", [])) != len(ROLES) or state.get("group_member_count") != 2:
        pytest.fail(f"fixture in {HANDOFF} is incomplete ({missing or 'subscriptions/group'}): run `-m fixture` again")


async def _build_fixture(page, state: dict, persist) -> dict:
    """Program, 3 accounts (A1, A2, X_OUT) each with service point + Smart Meter + OpenADR device, Primary subscriptions,
    a unique Zip on A1 and A2 only, and the group G_IN (Account Zip attribute) that must preview exactly 2 accounts.
    Idempotent from `state`: every entity is saved straight after creation, so a rerun after a partial failure reuses it."""
    resources, programs = ResourcesPage(page), ProgramsPage(page)
    state.setdefault("run_id", f"TC01-{int(time.time())}")
    state.setdefault("superseded", [])  # fresh program per run: no earlier program to make compatible (L24)
    state.setdefault("created_entities", [])
    for key in ("accounts", "service_points", "meter_ids", "device_ids"):
        state.setdefault(key, {})
    state.setdefault("zip", f"Q{int(time.time()) % 10_000_000:07d}")  # unique per run, derived from the epoch
    persist(state)

    for role in ROLES:
        if role not in state["accounts"]:
            state["accounts"][role] = (await resources.create_account(qa_name(f"TC01_{role}")))["identifier"]
            _note(state, "account", state["accounts"][role])
            persist(state)
        if role not in state["service_points"]:
            state["service_points"][role] = (
                await resources.create_service_point(qa_name(f"TC01_{role}_SP"), state["accounts"][role])
            )["identifier"]
            _note(state, "service_point", state["service_points"][role])
            persist(state)
        if role not in state["meter_ids"]:
            state["meter_ids"][role] = (
                await resources.create_device(
                    qa_name(f"TC01_{role}_METER"), state["service_points"][role], _mac_address(), METER_MODEL
                )
            )["identifier"]
            _note(state, "device", state["meter_ids"][role])
            persist(state)
        if role not in state["device_ids"]:
            state["device_ids"][role] = (
                await resources.create_device(
                    qa_name(f"TC01_{role}_OADR"), state["service_points"][role], _mac_address(), DEVICE_MODEL
                )
            )["identifier"]
            _note(state, "device", state["device_ids"][role])
            persist(state)

    if not state.get("program_id"):
        state["program_id"] = await programs.create_program("DLC", DLC_TYPE)
        _note(state, "program", state["program_id"])
        persist(state)

    subscribed = state.setdefault("subscribed", [])
    for role in ROLES:
        if role not in subscribed:
            subscription = await programs.subscribe_resource(
                state["program_id"], state["accounts"][role], compatible_program_ids=state["superseded"] or None
            )
            assert subscription["level"] == "primary"
            subscribed.append(role)
            persist(state)

    zip_set = state.setdefault("zip_set", [])
    for role in GROUP_ROLES:  # X_OUT gets no Zip, so only A1 and A2 can be in the Zip group
        if role not in zip_set:
            await resources.set_account_zip(state["accounts"][role], state["zip"])
            zip_set.append(role)
            persist(state)

    if not state.get("group_name"):
        group = await resources.create_group_by_account_zip(qa_name("TC01_GRP"), state["zip"], expected_count=2)
        # The UI shows the member preview, not a group id (the id column of the Groups list is not read): no group_id here.
        state.update(group_name=group["group_name"], group_member_count=group["member_count"], group_preview=group["preview"])
        _note(state, "group", group["group_name"])
        persist(state)
    return state


async def _device_view(page, state: dict, role: str, event_id: str, prefix: str) -> dict:
    """Best-effort Device Details > Events / Dispatch Feedback read. Verified only for ACTIVE events, so it carries no
    hard assertion: an error is returned as text and listed as manual evidence ('Error loading feedback' / 404 is the
    expected dispatch_feedback_state on qe-test, L27)."""
    try:
        return await ResourcesPage(page).verify_device_event_status(
            state["device_ids"][role],
            event_id,
            evidence_prefix=prefix,
            service_point_id=state["service_points"][role],
        )
    except Exception as error:  # noqa: BLE001 - best effort by design, reported in the attachment
        return {"device_id": state["device_ids"].get(role), "error": f"{type(error).__name__}: {str(error)[:300]}"}


async def _run_scope(page, state: dict, scope: str, persist, after_end: datetime | None = None) -> dict:
    """One scope end to end: Relative template (zero notifications) -> schedule from the template (>24 h, Pacific, explicit
    times) -> Publish -> Events table + event dialog checks -> best-effort N-icon and device views. At most ONE event per
    scope per fixture: a rerun after Publish only re-verifies."""
    events = EventsPage(page)
    key = f"{scope}_event"
    saved = state.get(key, {})
    program_id = state["program_id"]
    expected = EXPECTED_COUNT[scope]
    dispatch = "PROGRAM" if scope == "program" else "GROUP"
    group_name = state["group_name"] if scope == "group" else None

    if saved.get("event_id") and not saved.get("published"):
        raise AssertionError(
            f"{key} {saved['event_id']} was drafted but not published: build a new fixture (`-m fixture`; lessons L2/L31)."
        )
    if not saved.get("published"):
        # Fail fast, before anything is created, when the window cannot fit in the Pacific day (RERUN_LATER).
        events.pacific_start_plus_25h(now=pacific_now() + timedelta(minutes=5), after=after_end)
        template_name = saved.get("template") or qa_name(f"TC01_REL_TPL_{scope.upper()}")
        if not saved.get("template_created"):
            # UNVERIFIED for GROUP: the group pick in the template wizard (written from the schedule-wizard group search).
            template = await events.create_relative_template(
                program_id, template_name, lead=LEAD, duration=DURATION, dispatch=dispatch, group_name=group_name
            )
            assert all(template["summary"].values()), template
            assert template["notification_rows_unchecked"] == ["Notification", "Reminder", "Event start", "Event end"], template
            saved = {"template": template_name, "template_created": True, "template_result": template}
            state[key] = saved
            _note(state, "event_template", template_name)
            persist(state)

        # The start is computed AFTER the template (and the fixture) so 'now + 25 h' is current.
        start, end = events.pacific_start_plus_25h(after=after_end)
        draft = await events.schedule_from_template(program_id, template_name, start, end)
        assert draft["status"] == "DRAFT", draft
        saved.update(
            event_id=draft["event_id"], event_long_id=draft["event_long_id"], start=start.isoformat(),
            end=end.isoformat(), published=False,
        )
        _note(state, "event", draft["event_id"])
        persist(state)

        # UNVERIFIED: Publish from a template draft (the probe never clicked it). Any validation text raises VALIDATION_ERROR.
        await events.publish_event(draft["event_id"], program_id)
        saved["published"] = True
        persist(state)

    event_id = saved["event_id"]
    # Events table: status Idle/Pending (never Draft) and the 'Targeted resources' COLUMN (lesson L15).
    row = await events.read_event_row(program_id, event_id)
    assert row["status"].strip().lower() in STATUS_OK, f"event {event_id} status {row['status']!r} is not Idle/Pending: {row}"
    assert row["targeted_count"] == expected, (
        f"'Targeted resources' for the {dispatch} event is {row['targeted_resources']!r}, expected {expected} "
        f"(A1/A2{', X_OUT' if scope == 'program' else ' only; X_OUT must not be targeted'}): {row}"
    )

    detail = await events.read_event_detail(program_id, event_id)
    assert detail.get("Dispatch type", "").strip().upper() == dispatch, detail
    assert detail.get("Notification time", "").strip() == "-", detail  # no notification time scheduled
    if "# Targeted resources" in detail:  # absent from the dialog on earlier events (L15): checked only when shown
        assert re.fullmatch(rf"\s*{expected}\s*", detail["# Targeted resources"]), detail
    # Attached OBSERVATIONS only (unverified for template-scheduled events): the schedule-wizard GROUP event showed
    # 'Targeted group(s)' = 'None specified' even after Publish, so it is never asserted.
    observations = {
        "Template": detail.get("Template"),
        "Targeted group(s)": detail.get("Targeted group(s)"),
        "# Targeted resources (dialog)": detail.get("# Targeted resources"),
    }

    # Zero-notification evidence is the template Summary and unticked rows asserted above; the N icon only exists once
    # the event leaves Idle (L6), so this look is short, best-effort and proves nothing about 'no notification sent'.
    n_icon_visible = None
    try:
        event_row = await events._find_event_row(program_id, event_id)
        n_icon_visible = await event_row.locator("i.fa-circle-n").is_visible()
    except Exception as error:  # noqa: BLE001
        n_icon_visible = f"not read: {type(error).__name__}"

    device_views = {"A1": await _device_view(page, state, "A1", event_id, f"tc01-{scope}")}
    if scope == "group":
        device_views["X_OUT"] = await _device_view(page, state, "X_OUT", event_id, f"tc01-{scope}-xout")

    result = {
        "scope": scope,
        "event_id": event_id,
        "event_long_id": saved.get("event_long_id"),
        "template": saved["template"],
        "start": saved["start"],
        "end": saved["end"],
        "status": row["status"],
        "targeted_resources_column": row["targeted_resources"],
        "event_dialog": detail,
        "observations_unverified": observations,
        "n_icon_visible_best_effort": n_icon_visible,
        "device_views_best_effort": device_views,
        "dispatch_feedback_state": {r: v.get("dispatch_feedback_state") for r, v in device_views.items()},
    }
    if scope == "group":
        x_out = device_views.get("X_OUT", {})
        result["x_out_event_listed"] = x_out.get("event_found") or x_out.get("service_point_event_found")
        result["x_out_note"] = (
            "best-effort and not claimed (device Events view is verified for ACTIVE events only). If x_out_event_listed is "
            "True it CONTRADICTS A2: review the evidence screenshots manually."
        )
    _attach(f"{scope}-scope-result", result)
    allure.attach(
        "Not proven in the UI: delivery, 'each resource dispatched exactly once', and 'no notification sent' (the N-icon "
        "report, notification CSV and mailbox cannot show absence). Evidence used: template Summary 'Enabled notifications "
        "None', the four default notification rows unticked, the Events table 'Targeted resources' count and Dispatch type.",
        name="limitations",
        attachment_type=allure.attachment_type.TEXT,
    )
    state[key]["verified"] = True
    persist(state)
    return result


def _left_behind(state: dict) -> dict:
    """Everything this run created and did NOT delete (no verified delete helper exists)."""
    entities = list(state.get("created_entities", []))
    return {
        "run_id": state.get("run_id"),
        "teardown": "NOT PERFORMED: no verified delete helper exists (a published event may not be deletable at all)",
        "left_behind": entities,
        "count": len(entities),
    }


def _end_of(state: dict, key: str) -> datetime | None:
    value = state.get(key, {}).get("end")
    return datetime.fromisoformat(value) if value else None


@allure.feature("FlexPlus DLC day-ahead dispatch from a Relative template (TC-01)")
class TestTc01RelativeTemplate:
    @allure.title("C9082282 - preflight: tabs, template list, program type, device models, Pacific window, event read")
    @pytest.mark.testrail("C9082282")
    @pytest.mark.preflight
    async def test_preflight_template_flow_assumptions(self, page):
        """Read-only (creates and records nothing). Every value the stages assert is read from an EXISTING record of the
        same kind through the same helpers the stages use; a miss fails with the exact location."""
        events = EventsPage(page)
        async with asyncio.timeout(PREFLIGHT_TIMEOUT_S):
            # Pacific window (pure maths, first: stop before touching the UI when the window cannot fit).
            start, end = events.pacific_start_plus_25h()
            assert end.date() == start.date() and end - start == timedelta(hours=1), (start, end)
            try:
                events.pacific_start_plus_25h(after=end)
                pair_note = "tc01b_group / e2e_happy_path fit in today's Pacific window"
            except RerunLater as stop:
                pair_note = f"tc01b_group / e2e_happy_path would stop now: {stop}"

            # DR Management tabs and the Event Templates list.
            await events._open_dr_management("Event Templates")
            tabs = page.get_by_text("Event Templates", exact=True).filter(visible=True).first.locator("xpath=..")
            for tab in ("Programs", "Events", "Event Templates"):
                await expect(tabs.get_by_text(tab, exact=True).first, f"DR Management tab '{tab}'").to_be_visible()
            await expect(page.get_by_role("button", name=re.compile("Add template"))).to_be_visible(timeout=20_000)
            for column in ("Template", "Template Identifier", "Program ID", "Dispatch type"):
                await expect(
                    page.get_by_role("columnheader", name=column, exact=True), f"Event Templates column '{column}'"
                ).to_be_visible()

            # Program type menu offers 'DR - Direct Load Control' (nothing is submitted).
            dialog = await ProgramsPage(page).open_add_program()
            await dialog.get_by_role("button", name="(Select a program type)").click()
            await expect(
                page.get_by_text(DLC_TYPE, exact=True).filter(visible=True).first, "Program type option"
            ).to_be_visible(timeout=20_000)

            # Device Model ID menu offers 'Smart Meter' and 'OpenADR Device' (the dialog is opened, never submitted).
            resources = ResourcesPage(page)
            await resources.open_route("/pages/resources/devices")
            await expect(page.get_by_role("textbox", name=re.compile("Device ID", re.I))).to_be_visible(timeout=30_000)
            await page.get_by_role("button", name=re.compile("Add device", re.I)).click()
            form = resources.dialog()
            await expect(form.get_by_role("button", name="Submit")).to_be_visible(timeout=20_000)
            await form.get_by_role("row").filter(has_text="Device Model ID").get_by_role("button").click()
            for model in (METER_MODEL, DEVICE_MODEL):
                await expect(
                    page.get_by_text(model, exact=True).filter(visible=True).last, f"Device Model ID option '{model}'"
                ).to_be_visible(timeout=20_000)

            # Existing event of the same kind: the Events-table columns and the event dialog labels the stages read.
            source = None
            own = json.loads(HANDOFF.read_text()) if HANDOFF.exists() else {}
            if own.get("program_event", {}).get("event_id"):
                source = (own["program_id"], own["program_event"]["event_id"])
            elif Path(".qa-memory/working/tc01-dlc-fixture.json").exists():  # the Pass 2 DLC event, published earlier
                earlier = json.loads(Path(".qa-memory/working/tc01-dlc-fixture.json").read_text())
                if earlier.get("program_id") and earlier.get("event_id"):
                    source = (earlier["program_id"], earlier["event_id"])
            event_note = "no existing event record found: the Events-table and event-dialog reads were NOT checked"
            observed = {}
            if source:
                try:
                    row = await events.read_event_row(source[0], source[1], wait_for_count=False)
                except (AssertionError, PlaywrightError, TimeoutError) as error:
                    row = None
                    event_note = f"existing event {source[1]} not found in the Events table range: {type(error).__name__}"
                if row is not None:
                    assert row["status"], f"Events table has no 'Status' value for existing event {source[1]}: {row}"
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

    @allure.title("C9082282 - fixture: DLC program, 3 subscribed accounts with devices, Zip group of exactly 2")
    @pytest.mark.testrail("C9082282")
    @pytest.mark.fixture
    async def test_fixture_program_accounts_and_zip_group(self, page):
        state = json.loads(HANDOFF.read_text()) if HANDOFF.exists() else {}
        if state.get("program_event") or state.get("group_event"):
            # An event was drafted/published on that program: never reuse it (15-min gap rule, lessons L2/L31).
            HANDOFF.with_suffix(".previous.json").write_text(json.dumps(state, indent=2))
            state = {}
        async with asyncio.timeout(FIXTURE_TIMEOUT_S):
            await _build_fixture(page, state, _save)
        assert sorted(state["subscribed"]) == sorted(ROLES), state
        assert sorted(state["zip_set"]) == sorted(GROUP_ROLES), state  # X_OUT has no Zip
        assert state["group_member_count"] == 2, state  # the group previewed exactly A1 and A2
        _attach("fixture", state)

    @allure.title("C9082282 - tc01a: Entire Program dispatch from a Relative template, >24 h, zero notifications")
    @pytest.mark.testrail("C9082282")
    @pytest.mark.tc01a_program
    async def test_tc01a_entire_program_relative_template(self, page):
        state = _load()
        _require_fixture(state)
        async with asyncio.timeout(STAGE_TIMEOUT_S):
            result = await _run_scope(page, state, "program", _save)
        assert result["targeted_resources_column"].strip() == "3", result  # A1, A2 and X_OUT, each primary-subscribed

    @allure.title("C9082282 - tc01b: Group dispatch from a Relative template, only group members targeted, zero notifications")
    @pytest.mark.testrail("C9082282")
    @pytest.mark.tc01b_group
    async def test_tc01b_group_relative_template(self, page):
        state = _load()
        _require_fixture(state)
        async with asyncio.timeout(STAGE_TIMEOUT_S):
            # Gap rule: start >= the program event's end + 30 min when tc01a ran; absent (tc01a not run) means no gap needed.
            result = await _run_scope(page, state, "group", _save, after_end=_end_of(state, "program_event"))
        assert result["targeted_resources_column"].strip() == "2", result  # A1 and A2 only; X_OUT subscribed but outside G_IN

    @allure.title("C9082282 - e2e: fixture, Entire Program and Group events from Relative templates, zero notifications")
    @pytest.mark.testrail("C9082282")
    @pytest.mark.e2e_happy_path
    async def test_e2e_relative_template_both_scopes(self, page):
        state: dict = {}  # own run id and entities, no handoff file
        async with asyncio.timeout(E2E_TIMEOUT_S):
            # Stop BEFORE building the fixture when both events cannot fit in the Pacific day (fixture ~10-15 min: margin 30 min).
            _, first_end = EventsPage(page).pacific_start_plus_25h(now=pacific_now() + timedelta(minutes=30))
            EventsPage(page).pacific_start_plus_25h(now=pacific_now() + timedelta(minutes=30), after=first_end)
            try:
                await _build_fixture(page, state, _no_save)
                assert sorted(state["subscribed"]) == sorted(ROLES), state
                assert state["group_member_count"] == 2, state
                program = await _run_scope(page, state, "program", _no_save)
                assert program["targeted_resources_column"].strip() == "3", program
                group = await _run_scope(page, state, "group", _no_save, after_end=_end_of(state, "program_event"))
                assert group["targeted_resources_column"].strip() == "2", group
            finally:
                # Teardown: NOT performed and NOT claimed. Record what is left for a later, verified delete helper.
                left = _left_behind(state)
                _attach("left-behind", left)
                allure.attach(left["teardown"], name="teardown-note", attachment_type=allure.attachment_type.TEXT)
