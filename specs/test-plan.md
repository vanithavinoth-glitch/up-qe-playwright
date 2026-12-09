# FlexPlus TC-01 Test Plan: DLC day-ahead dispatch, relative template, no notifications
TestRail: C9082282 (one id for the whole case). Title format: `C9082282 - <stage title>`.
Product: flexplus | host: qe-test only | data prefix: `QA_AUTO_` | language: Python, async pytest-playwright
File: `tests/ui/flexplus/test_tc01_relative_template.py`
Header: `pytestmark = pytest.mark.asyncio(loop_scope="session")`; fixtures `page` and `auth_context` come from `conftest.py` (no login code in tests).
Every test carries `@pytest.mark.testrail("C9082282")` plus its stage marker.
Declare the new markers in `pytest.ini`: `tc01a_program`, `tc01b_group`, `e2e_happy_path`.
`preflight` and `fixture` are already declared.

## Scope and assertions
| Id | Assertion | Stage |
|---|---|---|
| A1 | Entire Program + Relative template, >24h lead: the 3 primary-subscribed resources (A1, A2, X_OUT) are targeted, and zero notifications are configured. | tc01a_program |
| A2 | Group dispatch + Relative template: only the group members A1 and A2 are targeted. X_OUT is NOT targeted. Zero notifications are configured. | tc01b_group |
| B1 | Dispatch feedback is read, and no notification template or notification job exists for the event. | both stages and e2e |

Delivery proof, and proof that no notification was sent, is **not claimed**. Per `standards.md`, the N-icon report, the notification CSV and the mailbox cannot prove absence. Record this as a limitation.

## Run rules
- Run one stage at a time, in this order: preflight, fixture, tc01a_program, tc01b_group, e2e_happy_path.
- Every stage reads and writes `.qa-memory/working/tc01-relative-fixture.json` (the handoff file).
- The fixture is built fresh per run. After any run that published or drafted an event, build a new fixture (L2, L31).
- Never reuse a program that already has events.
- After a failed schedule attempt, clear `program_id` in the handoff file.
- Only `qe-test` is allowed. Never touch the forbidden prod hosts (hk-prod01, us-prod04, ca-prod01, derms-prod01). Never read or print credentials.

## Timing rules (standards: Scheduling, timing and result-view facts; lessons L1, L2, L31)
- All times are Pacific (GMT-08:00, "PST"), not the machine time zone. The app's "today" flips at 13:30 IST.
- Start = Pacific now + 25h, rounded to 5 minutes, end = start + 1h.
  - If `start + 1h` crosses midnight Pacific, the helper stops with `RERUN_LATER: event would span midnight Pacific; rerun after <time>`. It does not heal or shift.
  - In practice this stops when Pacific now is later than about 22:00.
- The template lead (25:00 = 1500 min) is fixed at creation, so schedule immediately after creating the template.
  - The "Schedule From Template" prefill (now + lead) already lands on the next Pacific day and satisfies >24h.
  - Still set start and end explicitly and assert the date is next Pacific day and >24h ahead.
- Program gap rule: events on one program need at least 15 minutes between them. The tc01b and e2e group event must start at least 30 minutes after the program event's end.
  - Start = max(now + 25h, program event end + 30 min).
  - It is still >24h and must still stay within the same Pacific day. If it would cross midnight, stop with RERUN_LATER.
  - OPEN DESIGN CHOICE: the alternative is a second program, which needs `compatible_program_ids` (L24). Default to one program and the gap rule.
- Budget: about 2.5h of Pacific day after "now". Avoid running between 09:30 and 13:30 IST.
- Events stay Idle/Pending for about 25h. Do not wait for Active, and do not poll beyond a short best-effort check.
- The Events tab uses its own saved filter:
  - Reveal the program first, then check that the "N selected programs" count rose (L3).
  - Set the date range to "Next 3 Days" (L4).

## Stage 0: preflight (`@pytest.mark.preflight`, read-only, under 1 minute)
1. Open `/pages/programs` (warm-up), then DR Management `/pages/drdispatch-v2/dr` via `open_route` (no `#`). Assert the tabs Programs, Events, Event Templates are visible.
2. Assert the Event Templates tab has an 'Add template' button.
3. Assert the Program type menu offers 'DR - Direct Load Control'.
4. Assert the Device Model ID options include 'Smart Meter' and 'OpenADR Device'.
5. Compute Pacific now. Assert `now+25h` and `+1h` do not cross midnight. Otherwise stop with RERUN_LATER.
6. Create nothing and record nothing.

## Stage 1: fixture (`@pytest.mark.fixture`)
Pattern: `test_dlc_events.py::test_fixture_dlc_program_and_subscription`. Idempotent from the handoff JSON.
1. Create a unique DLC program with `ProgramsPage.create_program(program_type='DR - Direct Load Control')`, named via `qa_name("DLC")`.
2. Per account (A1, A2, X_OUT), in this order (lesson L28 requires the Smart Meter before the OpenADR device):
   - `ResourcesPage.create_account(qa_name(...))`
   - `create_service_point`
   - `create_device(model='Smart Meter')` (stores `meter_id`)
   - `onboard_device` for the 'OpenADR Device'
3. Subscribe each account at Primary: `ProgramsPage.subscribe_resource(program_id, account_id, level='Primary', account_type='Residential')`.
   - Pass `compatible_program_ids` for superseded programs (L24).
   - Set eligible account types if the helper does not (L10).
4. **NEW helper `set_account_zip`:** set a Zip on A1 and A2 only. Choose a Zip no other account has (unique, derived from the run epoch). X_OUT gets no Zip, or a different one.
5. **NEW helper `create_group_by_account_zip`:** create group `G_IN` (`QA_AUTO_..._GRP`) as a Zip-attribute group. Assert the group count equals exactly 2 (A1 and A2). Fail the fixture if it is not 2.
6. Write the handoff JSON with these keys:
   - `program_id`, `accounts: {A1, A2, X_OUT}`, `service_points`, `meter_ids`, `device_ids`
   - `zip`, `group_id`, `group_name`, `group_member_count`
   - `superseded`, `created_entities`, `run_id`
7. Record each entity with `record_created`.
- Pass: three subscribed accounts, G_IN with 2 members.
- Fail: group count is not 2, or a subscription 422.

## Stage 2: tc01a_program (`@pytest.mark.tc01a_program`)
1. **NEW `EventsPage.create_relative_template(program_id, name, lead='25:00', duration='01:00', dispatch='PROGRAM', group_name=None)`:**
   - Event Templates tab, 'Add template'. In the 'Select Program' dialog, pick the program (reveal it on the Programs tab first), then 'Select'.
   - Event Type: 'Standard', forward arrow.
   - Time Parameters: fill the Name textbox, keep Type = Relative, set Lead time 25:00 and Duration 01:00. Leave Event reason as None (the 'None' button) and Mandatory event unchecked. Forward.
   - Resources: keep PROGRAM, forward.
   - Control Strategy: 'Next' with nothing ticked.
   - Notifications: tick nothing, forward.
   - Summary: assert Name, Program ID, Lead time (mins) 1500, Duration (mins) 60, Resource dispatch type Program, Enabled device models None, **Enabled notifications None**. Click 'OK'.
   - Assert the template row is in the list.
   - Record the template with `record_created(kind='event_template')`.
2. On the Notifications step, assert the Notification, Reminder, Event start and Event end Enabled checkboxes are all unchecked, and 'Show additional notification types (0 selected)'.
3. **NEW `EventsPage.schedule_from_template(program_id, template_name, start, end)`:**
   - Programs tab, select the program row, 'Schedule event'. In 'Select Event Template' click the row (regex on the template name, so a similarly named template is not matched), then 'Select'.
   - 'Schedule From Template': assert start is >24h ahead, next Pacific day, 1 h long. Set start and end explicitly.
   - Forward, then 'Create Draft Event?' > 'Yes'. The wizard goes straight to Summary (Resources, Control and Notifications are skipped).
   - Assert Event ID and Status DRAFT. Read the event id.
   - Stop on any "Validation failed" text.
   - Record the event.
4. **NEW `EventsPage.publish_event()`:**
   - Click 'Publish' on the Summary.
   - Wait for the Summary validation before Publish (L27).
   - Fail if the status is still Draft (read the orange warning tooltip, L28).
5. DR Management > Events: reveal the program, set "Next 3 Days", find the row by event id. Assert status is Idle or Pending.
6. `EventsPage.read_event_detail`:
   - Assert Resource dispatch type = Program, Template = the template name, # Targeted resources = 3, Notification time '-'.
   - **Targeted resource count (L15):** the count is the 'Targeted resources' COLUMN of the DR Management > Events table, not the detail dialog. If `read_event_detail` does not return it, read the table column.
7. A1: assert the count is 3. Targeted identity cannot be shown as a list here. Per-device confirmation comes from Device Details > Events (see Zero-notification and feedback checks).
- Pass: A1 holds and the event is not Draft.
- Fail or stop: see Stop conditions.

## Stage 3: tc01b_group (`@pytest.mark.tc01b_group`)
Same as Stage 2, with these differences:
1. **NEW `create_relative_template(..., dispatch='GROUP', group_name='G_IN')`.** On the template wizard Resources step:
   - Click button 'PROGRAM', then the menuitem 'GROUP' (`.dropdown-menu` visible filter, exact text).
   - Type the G_IN name in the 'Group name' textbox.
   - Tick the matching row (table columns: tick, Group Name, Group ID).
   - **UNVERIFIED (flag it):** the group pick and the saved GROUP template were not observed in the template wizard. The widget is the same as the schedule wizard (search, tick, row moves under 'Targeted Groups').
   - If the group is not retained, or the template saves without a group, stop with NEEDS_EXPLORATION. Do not guess.
2. Template Summary: Resource dispatch type Group, and **Enabled notifications None**.
3. Schedule from the GROUP template with the start rule above, then Yes, then Publish.
4. `read_event_detail`: assert Resource dispatch type Group, Targeted group G_IN, # Targeted resources = 2.
5. A2: assert X_OUT is NOT targeted (A1 and A2 only).
   - The count of 2 is the primary evidence.
   - Also run the Device Details > Events check on X_OUT, expecting the event NOT found. It is best-effort and not claimed unless it was proven for scheduled events.
- Prerequisite: the tc01a event is already published, so use the gap rule.

## Zero-notification and feedback checks (both stages)
- **Template:** Summary 'Enabled notifications None', plus all notification rows unticked.
- **Report:** open View reports for the event. Assert the N icon (`i.fa-circle-n`) is absent while Idle. Use `click(timeout=15_000)` if probing (L6).
  - Do NOT use `read_notification_summary` (it only works once the event is Active, L22).
  - Record as a limitation: this does not prove no notification was sent.
- **Draft Notifications state:** UNVERIFIED. Record as manual evidence.
- **Dispatch feedback (B1):**
  - `ResourcesPage.verify_device_event_status` is READY, but it was only verified on an Active event (2EU0HL). It is unproven for Idle/scheduled events.
  - Call it best-effort, with no hard assertion beyond not crashing. Capture the results and screenshots to `evidence/`.
  - If the Events tab does not show the scheduled event on the device, list that as manual evidence.
  - "Error loading feedback" or HTTP 404 on `/api/fer/status/<id>` is recorded as `dispatch_feedback_state: "error_loading_feedback"`, never a failure (L27, standards).
  - Also read what the event dialog shows. There is no 'dispatch feedback enabled' field in the dialog, so B1 is recorded as observed and not asserted beyond that.

## Stage 4: e2e_happy_path (`@pytest.mark.e2e_happy_path`)
One test chaining every step, with no handoff file. Use its own fresh run id and entities.
1. Fixture steps 1-5 (program, 3 accounts with devices and primary subscriptions, zip, G_IN, count 2).
2. Program template, schedule from template, publish, verify A1 (as Stage 2).
3. GROUP template, schedule from template (gap rule), publish, verify A2 (as Stage 3).
4. Zero-notification checks and feedback as above. Attach details with `allure.attach`.
5. **Teardown ('Delete entities'):**
   - **NEEDS_EXPLORATION / limitation.** There is NO verified delete helper yet.
   - The rule: delete ONLY entities listed in `created_entities` for this run, via the UI, nothing else.
   - The test must not claim teardown ran. It records the entity ids as left behind.
   - Do not delete anything until an explored, verified helper exists. A published event is immutable (SME 2026-12-03), so a published event may not be deletable at all. Both are unverified.

## Helpers
Pre-existing READY, import and do not rewrite:
- `ProgramsPage.create_program`, `open_add_program`, `fill_program`, `dialog`
- `ProgramsPage.subscribe_resource`, `subscribe_primary_account`
- `ResourcesPage.create_account`, `create_service_point`, `create_device`, `onboard_device`
- `ResourcesPage.verify_device_event_status`
- `EventsPage.read_event_detail`
- `EventsPage._open_dr_management`
- `record_created`, `qa_name`, `open_route`, `expect_texts_visible`, `expect_any_visible`
- `auth_context` and `page` fixtures

New helpers to build and add to `helper-catalog.md` as UNVERIFIED until they pass live:
| Helper | Signature |
|---|---|
| `ResourcesPage.set_account_zip` | `(account_id: str, zip_code: str) -> None` |
| `ResourcesPage.create_group_by_account_zip` | `(group_name: str, zip_code: str, expected_count: int) -> dict` (returns `group_id`, `member_count`) |
| `EventsPage.create_relative_template` | `(program_id, name, lead='25:00', duration='01:00', dispatch='PROGRAM', group_name=None, event_reason=None) -> dict` |
| `EventsPage.schedule_from_template` | `(program_id, template_name, start, end) -> dict` (returns `event_id`, `status`, `start`, `end`) |
| `EventsPage.publish_event` | `(event_id: str) -> dict` |
| `EventsPage.pacific_start_plus_25h` | `(now=None, after=None) -> (start, end)`; raises `RerunLater` if it crosses midnight |
| `EventsPage.read_targeted_count` | `(program_id, event_id) -> int` (Events table column) |
| `delete_created_entities` | NEEDS_EXPLORATION, not built |

## Stop conditions (stop and report, do not heal)
- VALIDATION_ERROR text, for example:
  - "Invalid event template name" (empty name, 400 'Events Svc Api Error')
  - "Not enough eligible resources for the event"
  - "Events cannot span a day"
  - "Must have minimum interval of 15 minutes between events"
  - "No Resources were added to event" (warning tooltip, L28)
- Group count is not 2.
- Status stays Draft after Publish.
- The template wizard does not retain the GROUP selection.
- RERUN_LATER from the midnight rule.
- Subscription 422 (incompatible program, L24).
- Blank page or nginx 503: rerun once before treating it as a locator bug.
- Target host is not qe-test.

## Known UNVERIFIED items
1. Group pick in the template wizard, and the saved GROUP template.
2. Draft event Resources, Control Strategy and Notifications state (skipped after 'Yes'; the Events row action menu is unexplored).
3. Publish from the Schedule-From-Template Summary. Publish exists but was not clicked in the probe.
4. Event reason options. Left as None for the template, so no other option is verified.
5. Delete flow: no helper, and published events may not be deletable.
6. Maximum lead time above 25:00.
7. Per-resource targeted list for an Idle event (only the count column is known).
8. `verify_device_event_status` on a scheduled (non-Active) event.
9. Summary on the draft shows '0 resources' ("determined after publishing"). Do not assert a count there.
10. Zip-attribute group creation on Python. It is only ported from TS and unproven.

## Coverage notes
- Negative checks: empty template name gives 'Invalid event template name'. Both stages check that no notification is enabled, and the group stage checks X_OUT is excluded.
- Out of scope: delivery, mailbox, event results (about 80 min after publish), live VTN feedback (TC-46), overlapping events (TC-41).
