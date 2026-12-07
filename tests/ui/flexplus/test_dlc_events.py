import json
import re
import time
from pathlib import Path

import allure
import pytest

from framework.pages.events_page import EventsPage
from framework.pages.programs_page import ProgramsPage
from framework.pages.resources_page import ResourcesPage

# TC-01 Pass 2: DLC program, account subscription, one standard Entire Program event without notification, and the
# device view. Reused entities (never created here): the account, its service point and the OpenADR device.
# Stages run one at a time: -m fixture, -m preflight, -m schedule, then -m realtime (waits for the event start).
pytestmark = [pytest.mark.asyncio(loop_scope="session")]

ACCOUNT_ID = "QA_AUTO_1796622670229_ACCOUNT"
SERVICE_POINT_ID = "QA_AUTO_1796622685201_SERVICE_POINT"
DEVICE_ID = "QA_AUTO_1796631097241_OADR_DEVICE"
DLC_TYPE = "DR - Direct Load Control"
BDR_PROGRAM_ID = "QA_AUTO_1796622349981_BDR"  # the account is already primary-subscribed to this program
LEAD_MINUTES = 20
HANDOFF = Path(".qa-memory/working/tc01-dlc-fixture.json")


def _load() -> dict:
    if not HANDOFF.exists():
        pytest.fail(f"{HANDOFF} is missing: run `-m fixture` first")
    return json.loads(HANDOFF.read_text())


def _save(data: dict) -> None:
    HANDOFF.parent.mkdir(parents=True, exist_ok=True)
    HANDOFF.write_text(json.dumps(data, indent=2))
    json.loads(HANDOFF.read_text())


@allure.feature("FlexPlus DLC scheduled dispatch (TC-01 Pass 2)")
class TestDlcEvents:
    @pytest.mark.testrail("C9082282")
    @pytest.mark.fixture
    async def test_fixture_dlc_program_and_subscription(self, page):
        previous = json.loads(HANDOFF.read_text()) if HANDOFF.exists() else {}
        # earlier DLC fixtures of this case the account is still subscribed to (incompatible with a new program otherwise)
        superseded = [row["program_id"] for row in previous.get("superseded", [])]
        if previous.get("program_id") and not previous.get("subscribed"):
            program_id = previous["program_id"]  # a fixture run that stopped before subscribing: reuse, do not add another program
        else:
            program_id = await ProgramsPage(page).create_program("DLC", DLC_TYPE)
        _save({**previous, "program_id": program_id})
        subscription = await ProgramsPage(page).subscribe_resource(
            program_id, ACCOUNT_ID, compatible_program_ids=[BDR_PROGRAM_ID, *superseded]
        )
        assert subscription["level"] == "primary"
        _save({**previous, "program_id": program_id, "subscribed": True})

    @pytest.mark.testrail("C9082282")
    @pytest.mark.preflight
    async def test_preflight_dlc_fixture_and_device(self, page):
        fixture = _load()
        assert fixture.get("subscribed"), "fixture program has no subscription recorded"
        device = await ResourcesPage(page).verify_device_event_status(
            DEVICE_ID, evidence_prefix="dlc-e2e-preflight", program_id=fixture["program_id"]
        )
        assert device["program_listed"], f"{fixture['program_id']} is not on {DEVICE_ID} Subscriptions: {device}"
        assert device["dispatch_feedback_state"] in {"error_loading_feedback", "no_feedback", "other"}

    @pytest.mark.testrail("C9082282")
    @pytest.mark.schedule
    async def test_schedule_single_dlc_event_without_notification(self, page):
        fixture = _load()
        if fixture.get("event_id"):  # at most ONE event per run: a rerun verifies the published event, never publishes another
            event_id = fixture["event_id"]
        else:
            result = await EventsPage(page).schedule_standard_event(
                fixture["program_id"],
                lead_minutes=LEAD_MINUTES,
                notifications_enabled=False,
                expect_no_device_models=False,
                status_poll_timeout_s=0,
            )
            event_id = result["event_id"]
            _save({**fixture, "event_id": event_id, "published_at": int(time.time()), "lead_minutes": LEAD_MINUTES})

        # A1/A2: Entire Program scope; the events table shows the one subscribed account as the targeted resource.
        assert re.fullmatch(r"[A-Z0-9]{4,10}", event_id)
        row = await EventsPage(page)._read_event_table_status(fixture["program_id"], event_id)
        assert "1" in row["targeted_resources"], row
        detail = await EventsPage(page).read_event_detail(fixture["program_id"], event_id)
        assert detail.get("Dispatch type", "").upper() == "PROGRAM", detail
        # B1: configured off (delivery itself is not provable in the UI).
        assert detail.get("Template", "").strip() in {"", "-"}, detail
        assert detail.get("Notification time", "").strip() == "-", detail
        allure.attach(json.dumps(detail, indent=2), name="event-detail", attachment_type=allure.attachment_type.JSON)

    @pytest.mark.testrail("C9082282")
    @pytest.mark.realtime
    async def test_event_leaves_idle_and_device_view(self, page):
        fixture = _load()
        start_at = fixture["published_at"] + (fixture["lead_minutes"] + 1) * 60
        status = await EventsPage(page).wait_for_event_start(fixture["program_id"], fixture["event_id"], start_at)
        assert status["status"].strip().lower() != "idle", f"event {fixture['event_id']} stayed Idle: {status}"
        assert "1" in status["targeted_resources"], status

        device = await ResourcesPage(page).verify_device_event_status(
            DEVICE_ID, fixture["event_id"], evidence_prefix="dlc-e2e-realtime", service_point_id=SERVICE_POINT_ID
        )
        # SME 2026-12-07: the event must appear on Device Details > Events and/or Service Point Details > Events.
        assert device["event_found"] or device["service_point_event_found"], (
            f"event {fixture['event_id']} not listed on the device or the service point Events tab: {device}"
        )
        # Dispatch Feedback 'Error loading feedback' (404) is the expected state with no OpenADR client: recorded, not failed.
        assert device["dispatch_feedback_state"] in {"error_loading_feedback", "no_feedback", "other"}
        allure.attach(json.dumps(device, indent=2), name="device-view", attachment_type=allure.attachment_type.JSON)
