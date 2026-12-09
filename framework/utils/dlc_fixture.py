"""Shared Smart-Meter-only DLC fixture for dispatch-scope cases (TC-01, TC-16).

Program with `Enabled device models: None`, three accounts (A1, A2, X_OUT) each with a service point and a Smart Meter
only (never an OpenADR or controllable device: see standards.md > Device Model & Dispatch Eligibility Constraints),
primary subscriptions, a unique Zip on A1 and A2 only, and a group of exactly those two accounts.
"""
import itertools
import time

from framework.pages.flexplus_page import qa_name
from framework.pages.programs_page import ProgramsPage
from framework.pages.resources_page import ResourcesPage

DLC_TYPE = "DR - Direct Load Control"
METER_MODEL = "Smart Meter"  # the service point needs a metering device first (lesson L28)
ROLES = ("A1", "A2", "X_OUT")  # A1, A2 get the group Zip; X_OUT is subscribed but outside the group
GROUP_ROLES = ("A1", "A2")

_mac_counter = itertools.count()


def mac_address() -> str:
    """Unique, locally administered MAC address derived from the current time (and a counter)."""
    digits = f"{(int(time.time() * 1000) + next(_mac_counter)) & 0xFFFFFFFFFF:010x}"
    return "02:" + ":".join(digits[i : i + 2] for i in range(0, 10, 2))


def note_created(state: dict, kind: str, identifier: str) -> None:
    state.setdefault("created_entities", []).append({"kind": kind, "id": identifier})


async def build_smart_meter_fixture(page, state: dict, persist, label: str) -> dict:
    """Idempotent from `state`: every entity is saved through `persist` straight after creation, so a rerun after a
    partial failure reuses it. `label` (e.g. 'TC01', 'TC16') names the entities (`QA_AUTO_<ts>_<label>_...`)."""
    resources, programs = ResourcesPage(page), ProgramsPage(page)
    state.setdefault("run_id", f"{label}-{int(time.time())}")
    state.setdefault("superseded", [])  # fresh program per run: no earlier program to make compatible (L24)
    state.setdefault("created_entities", [])
    for key in ("accounts", "service_points", "meter_ids"):
        state.setdefault(key, {})
    state.setdefault("zip", f"Q{int(time.time()) % 10_000_000:07d}")  # unique per run, derived from the epoch
    persist(state)

    for role in ROLES:
        if role not in state["accounts"]:
            state["accounts"][role] = (await resources.create_account(qa_name(f"{label}_{role}")))["identifier"]
            note_created(state, "account", state["accounts"][role])
            persist(state)
        if role not in state["service_points"]:
            state["service_points"][role] = (
                await resources.create_service_point(qa_name(f"{label}_{role}_SP"), state["accounts"][role])
            )["identifier"]
            note_created(state, "service_point", state["service_points"][role])
            persist(state)
        if role not in state["meter_ids"]:
            state["meter_ids"][role] = (
                await resources.create_device(
                    qa_name(f"{label}_{role}_METER"), state["service_points"][role], mac_address(), METER_MODEL
                )
            )["identifier"]
            note_created(state, "device", state["meter_ids"][role])
            persist(state)

    if not state.get("program_id"):
        for stale in ("subscribed", "program_event", "group_event"):  # these belong to the previous program
            state.pop(stale, None)
        state["subscribed"] = []
        state["program_id"] = await programs.create_program("DLC", DLC_TYPE)
        note_created(state, "program", state["program_id"])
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
        group = await resources.create_group_by_account_zip(qa_name(f"{label}_GRP"), state["zip"], expected_count=2)
        # The UI shows the member preview, not a group id (the id column of the Groups list is not read): no group_id here.
        state.update(group_name=group["group_name"], group_member_count=group["member_count"], group_preview=group["preview"])
        note_created(state, "group", group["group_name"])
        persist(state)
    return state
