# TC-EVT-01: Schedule and publish a simple standard DR event (smoke)

**Status:** Draft for SME review; not approved or executed.
**Priority:** P0 (smoke). **Area:** Events. **Journey:** [EVT-01](journeys/evt-01-standard-dr.md) (FlexPlus UI, no template, PROGRAM dispatch). **Related:** S-03, S-04, S-01/SET-02.

## 1. Objective

Verify that an operator can schedule a simple standard DR event without a template, targeting a whole program, publish it, and see it in the event inventory (EVT-05) as a scheduled event with the configured values.

Simplest discriminating check: publish one event and read it back from `Dashboard > DR Management > Events`. If it appears with the right program, times and target, the schedule-and-publish path works end to end at UI level.

## 2. Preconditions

| # | Precondition | Journey source |
|---|---|---|
| P1 | Non-production tenant; user can schedule events and view the inventory | EVT-01 / EVT-05 |
| P2 | A DR program (for example DR - Direct Load Control) exists and is enabled (S-03) | EVT-01 step 1 |
| P3 | At least one eligible device is subscribed to the program through account, service point and subscription (S-01, SET-02, S-04) | EVT-01 step 1; scheduling fails with no eligible devices |
| P4 | No overlapping event on the same program and window | Assumed |
| P5 | Notifications may be left at their default (all disabled in FlexPlus) | tc-17 note |

Avoid EcobeePlus for this smoke test, since it adds S-02 and an unresolved bulk-add wait.

## 3. Test data

| Field | Value |
|---|---|
| Program | `<test DLC program>` |
| Scheduling path | Without a template |
| Dispatch type | PROGRAM |
| Event name or marker | `TC_EVT01_<run-id>` |
| Start | Now + 1 day (comfortably in the future, within the program's allowed window) |
| Duration | Program minimum, or 1 hour if unconstrained |
| Control strategy | Program default |
| Notifications | Defaults (none enabled) |

## 4. Steps and expected results

| # | Step | Expected result |
|---|---|---|
| 1 | Open `Dashboard > DR Management > Events` and schedule a new event without a template | Scheduling wizard opens |
| 2 | Select the test program | Program is accepted; program constraints are applied |
| 3 | Set start, duration and the dispatch type PROGRAM | Values accepted; no validation errors |
| 4 | Leave the control strategy and notifications at defaults | No errors |
| 5 | On the summary page, review the details | Summary shows the selected program, times, PROGRAM target and no notifications |
| 6 | Click **Publish** | Success confirmation; no error |
| 7 | Return to the Events inventory and search or filter by program or marker | The new event appears |
| 8 | Open the event row | Program, start, end and target match the test data; stage is a scheduled or pending stage |

## 5. Pass and fail

**Pass:** steps 1-8 complete with the expected results; the event is listed once, with values matching step 3.

**Fail:** any of these:
- Publish returns an error with valid inputs.
- The event is missing from the inventory, or is listed twice.
- Displayed program, time or target differs from the input.

## 6. Negative variants (optional, same fixture)

| ID | Variation | Expected |
|---|---|---|
| N1 | Program with no eligible subscribed devices | Scheduling fails, per the docs |
| N2 | Start time in the past | Validation error |
| N3 | Duration outside program constraints | Validation error |
| N4 | Overlapping event on the same program | Rejected or warned; confirm the expected behavior with an SME |

## 7. Open questions (from the journey graph)

- Which stage follows Publish (Scheduled, Pending, Draft)? Step 8 asserts only "scheduled or pending" until this is confirmed. The source does not map Publish to a stage.
- Is Publish the dispatch moment, or are signals sent at event start? This test deliberately does not check dispatch.
- Exact messages for N2-N4 are not documented. Confirm them against the deployed UI.
- Do all dispatch types need active subscriptions, or only GROUP?
