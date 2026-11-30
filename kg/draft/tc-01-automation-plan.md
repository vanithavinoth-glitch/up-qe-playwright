# TC-01 End-to-End Automation Plan (for the orchestrator)

**Status:** Draft. Not approved, not executed. Derived from `Flex Platform - Test Cases.xlsx` (row TC-01), journey EVT-01 and its prerequisites (S-01, S-02, S-03, S-04, SET-02), and the conventions in `up-qe-playwright`.
**Execution status: ON HOLD (blocked).** A read-only exploration of the live QE FlexPlus UI (no data created, nothing published) found no event-creation control, so neither the template path nor a no-template path can be run yet. See section 9, blocker B-1.
**Priority:** P0. **Category:** Scheduled Dispatch. **Program type:** DLC (DR - Direct Load Control).

## 0. Read first: rules for every agent

1. **Run only on the dedicated QE test environment (`qe-test`, platform FlexPlus).** The workbook lists `derms-prod01, us-prod04, ca-prod01, hk-prod01` as where this behavior matters; those are production and must never be targeted. Use the QE test environment URL from `APP_URL` in `.env` (do not hard-code it). Preflight must record the URL and stop if the browser ever leaves it.
2. **Create your own data.** Create every entity with the prefix `QA_AUTO_<timestamp>_`. Never edit, reuse or delete existing records.
3. **No real dispatch to real devices.** Use only QA-only or simulated devices. Never record credentials, tokens or real device IDs in artifacts.
4. **Never invent a result.** The test verifies up to **dispatch from FlexPlus** (the dispatch is issued to each targeted resource). Whether the command **reached the physical or virtual device is out of scope** (virtual-device and device limitations); do not check it, fail on it, or block on it. If a check inside the scope cannot be observed, report it as `NOT VERIFIED` with the reason. Do not report `PASS`.
5. **Do not assume undocumented behavior.** Items in section 9 are unresolved. Do not guess them.

## 1. Objective

For a DLC program, with an event scheduled more than 24 hours ahead and no notification configuration:

- **A.** Every resource resolved at the primary-subscription level is dispatched **exactly once**.
- **B.** No resource outside the targeted scope is dispatched.
- **C.** No notification is sent.

Run it as **two use cases**, both with a **relative event template**:

| ID | Dispatch scope | Template type |
|---|---|---|
| UC-1 | Entire program (`PROGRAM`) | Template - Relative |
| UC-2 | Group dispatch (`GROUP`) | Template - Relative |

**Deliberate deviation from the workbook (decided by the test owner):** TC-01 specifies a lead time of more than 24 hours. For automation, the event start is set **1 minute ahead** so dispatch happens during the run. This changes the timing category from "Future (day-ahead)" to a very short lead (the workbook treats events created within 15 minutes of start as "Immediate", TC-05). The result therefore proves target resolution and dispatch behavior, **not** the >24h scheduling path. The report must state this. Notification behavior for short-lead events may differ, so a C1 failure must be flagged for review, not read automatically as a product defect.

The device model does not matter. The test checks which resources are targeted, not device behavior. Use the simplest available QA device. Avoid EcobeePlus, because it adds S-02 and an unresolved bulk-add wait.

## 2. Platform scope

- **FlexPlus:** required.
- **DROMS (Classic):** out of scope (test owner's decision). The workbook marks it in scope for every tenant except Puget Sound Energy, so the final report must state that DROMS was not covered.

## 3. Agent roles and handoffs

| # | Agent | Responsibility | Output handed to next agent |
|---|---|---|---|
| 1 | **Preflight agent** | Check `.env`/`APP_URL`, confirm the QA tenant, confirm login works, confirm the test user can schedule events. | `preflight.json` (go or no-go, tenant URL, user role) |
| 2 | **Data-setup agent** | Build the fixture in section 4 through UI or API. | `fixture.json` (IDs and names of everything created, expected target sets) |
| 3 | **Template agent** | Create the relative event template(s) with notifications off. | Template IDs in `fixture.json` |
| 4 | **Scheduling agent** | Schedule and publish UC-1 and UC-2 from the templates, more than 24 hours ahead. | Event IDs, published start times |
| 5 | **Observation agent** | Collect dispatch and notification evidence per event (section 6). | `evidence/<event-id>/` |
| 6 | **Assertion agent** | Compare evidence to expected sets, decide PASS, FAIL or NOT VERIFIED per assertion. | `result.json` |
| 7 | **Cleanup agent** | Remove only the `QA_AUTO_` entities created in this run. Cancel or delete the events first. | `cleanup.json` |
| 8 | **Reporter agent** | Write the final report. | `tc-01-report.md` |

The orchestrator runs agents 1 to 8 in order. If any agent returns FAIL or cannot continue, still run agent 7 (cleanup) and agent 8 (report).

## 4. Test data (fixture)

Build the following with the shared sub-journeys. All names use the `QA_AUTO_<timestamp>_` prefix.

| Item | Spec | Journey |
|---|---|---|
| Program | DR - Direct Load Control, enabled, accepts account subscriptions | S-03 |
| Accounts | At least 5 | S-01 |
| Service points | One per account | S-01 |
| Devices | One QA-safe device per service point, any model | SET-02 |
| Subscriptions | All 5 accounts subscribed to the program at the primary level | S-04 |
| Group `G_IN` | Contains 2 of the 5 subscribed resources | Manage groups |
| Out-of-group resources | The other 3 subscribed resources, **not** in `G_IN` (must not be dispatched in UC-2) | S-04 |
| Foreign resource `X_OUT` | 1 extra account, service point and device, **not** subscribed to this program (decoy for B in UC-1 and UC-2) | S-01, SET-02 |
| Relative event template `T_REL_PROGRAM` | Notifications all off | Event templates |
| Relative event template `T_REL_GROUP` | Notifications all off, target = `G_IN` | Event templates |

### 4.1 Access and environment prerequisites (check, do not create)

| # | Prerequisite | Check | If missing |
|---|---|---|---|
| E1 | QE test environment reachable, URL from `.env` | Login page loads | Stop |
| E2 | Test user can sign in and has rights to create programs, accounts, devices, groups and templates, and to schedule events | Open each creation screen and the scheduling wizard | Stop and report the missing right |
| E3 | Tenant features needed are enabled: event templates and groups | Template and group screens are available | Stop; features may need Uplight Flex Client Success to enable them |
| E4 | Program-level notification setting is off, or can be set off | Read program and template settings | Set off if allowed; otherwise stop |
| E5 | Program minimum lead time and any program constraints are known | Read from the program or from the wizard's validation message | Record the minimum, use it instead of 1 minute if larger |

### 4.2 Creation order (each step must pass its check before the next)

| Order | Create | Readiness check |
|---|---|---|
| 1 | DLC program (S-03) | Program shows as enabled |
| 2 | 6 accounts (5 subscribed plus `X_OUT`) (S-01) | All listed |
| 3 | 6 service points, one per account (S-01) | Each linked to its account |
| 4 | 6 devices, existing test devices or virtual (SET-02) | Each under its service point |
| 5 | Primary subscriptions for the 5 accounts only (S-04) | 5 subscriptions on the program, none for `X_OUT` |
| 6 | Group `G_IN` with 2 subscribed resources (Manage groups) | Group lists exactly 2 members, both subscribed |
| 7 | Relative templates `T_REL_PROGRAM` and `T_REL_GROUP`, notifications off | Both listed, notifications off confirmed |
| 8 | Write expected target sets to `fixture.json` | File saved before any event is scheduled |

Cleanup runs in reverse order: events, templates, group, subscriptions, devices, service points, accounts, program. Remove only entities with this run's `QA_AUTO_<timestamp>_` prefix.

Expected target sets (record these in `fixture.json` before scheduling):

- **UC-1 expected:** all 5 subscribed resources. **Must not be dispatched:** `X_OUT`.
- **UC-2 expected:** the 2 resources in `G_IN`. **Must not be dispatched:** the other 3 subscribed resources and `X_OUT`.

**Devices:** first look for test devices that already exist in the environment and use them if they fit. If none do, create virtual devices (prefixed `QA_AUTO_`) to simulate them. Record in `fixture.json` which kind was used. Never touch a device that is not clearly a test device.

If a fixture item cannot be created (for example, virtual devices cannot be subscribed to the program), stop the run, report which item failed and why, then run cleanup and report.

## 5. Steps

For each use case (UC-1, then UC-2), on FlexPlus:

| # | Step | Expected result |
|---|---|---|
| 1 | Open `Dashboard > DR Management > Events` and start scheduling from the relative template | Wizard opens with template values loaded |
| 2 | Select the fixture program | Program accepted; program constraints applied |
| 3 | Set start **1 minute ahead** (relative offset; if the program enforces a larger minimum lead, record the minimum and use it) | No validation errors |
| 4 | Set dispatch type: `PROGRAM` (UC-1) or `GROUP` with `G_IN` (UC-2) | Target accepted |
| 5 | Leave every notification type off and every channel off | No errors |
| 6 | Review the summary | Summary shows program, times, target, no notifications |
| 7 | Click **Publish** | Success confirmation, no error |
| 8 | Open the Events inventory and filter by the event marker | The event is listed once, with values from step 3 and 4 |
| 9 | Wait for the event start (about 1 minute), then poll the event and per-resource status in the FlexPlus UI until it settles or a timeout (suggest 10 minutes) | Status evidence available |
| 10 | Collect evidence and assert (section 6) | See section 7 |

## 6. Evidence to collect (per event)

**Observation is UI status only** (test owner's decision). No simulator or connector logs are available, so every assertion rests on what the FlexPlus UI shows.

| Evidence | Purpose | Source |
|---|---|---|
| Event record: program, target type, event stage | Event is listed once with the right values | Events inventory and event detail in FlexPlus UI |
| Per-resource status for the event (resolved resources and their dispatch or device status) | A1, A2, B1, F1 | Event detail, device-level or participation view in FlexPlus UI. The preflight agent must find which view exists. |
| Notification records for the event | C1 | Event notification report in the Events UI |
| Screenshot of summary, inventory row and status views at each poll | Audit trail | Playwright |

## 7. Assertions and pass criteria

| ID | Assertion | PASS when | FAIL when |
|---|---|---|---|
| A1 | Resolved resources equal the expected set | Sets equal | Missing or extra resource |
| A2 | Each expected resource is dispatched **exactly once** | Count = 1 for every expected resource | Count 0 or 2 or more for any resource |
| B1 | No resource outside scope is dispatched | Count = 0 for every must-not-dispatch resource | Any outside resource has a dispatch record |
| C1 | No notification is produced for the event | Zero notification records for the event | Any notification record |
| F1 | Dispatch status is recorded in FlexPlus for each dispatched resource (workbook: "Verifies Dispatch Feedback = Yes"), as far as FlexPlus shows it | A dispatch status is shown for each targeted resource | Status missing for a targeted resource |

**Out of scope (not assessed, not a failure):** whether the dispatch reached the device. If a resource shows a device-side failure or no device acknowledgement because of virtual-device or device limitations, record it in the report as "device receipt not assessed" and do not fail any assertion because of it.

**Limit of status-only evidence:** a UI status shows that a resource was dispatched or not, but may not show how many times. If the UI exposes no per-resource count or history, report A2 as "dispatched (status present); exactly-once count NOT VERIFIED". Do not report PASS for the "exactly once" part.

Overall: **PASS** only if every assertion passes for **both** UC-1 and UC-2. Any FAIL gives overall FAIL. If no assertion fails but some are NOT VERIFIED, overall is **PASS WITH GAPS**, listing exactly what was not verified.

## 8. Implementation notes (Playwright)

- Repo: `/Users/Vanitha.Vinoth/uplight_QE_Repo/up-qe-playwright`. Add the spec at `e2e/flexplus/tc-01-scheduled-dispatch.spec.ts`; the `flexplus` project in `playwright.config.ts` picks up `e2e/flexplus/*.spec.ts`.
- Reuse the helpers in `e2e/helpers/flexplus.ts`, `fixtures.ts` and `data.ts`. Run with `npm run test:flexplus`.
- Read credentials and `APP_URL` from `.env`. Never hard-code them.
- Use `npm run qa:preflight` and `npm run qa:lint-specs` before running.
- Where the API is faster and documented, use it for fixture setup (`POST /api/configuration/v1/accounts`, `service-points`, `devices`, `programs`, `subscriptions`). Use the UI for scheduling and publishing, because that is the path under test.
- Tag the test `@P0 @TC-01` and report to TestRail with `scripts/upload-testrail.js` only if the user asks.

## 9. Open items the orchestrator must resolve or escalate

These are **not answered** by the workbook, journey catalog or docs. The plan is written so each can be settled by an agent or a person without changing the structure.

| # | Open item | Why it matters | Suggested resolution |
|---|---|---|---|
**Resolved by the test owner**

| Topic | Decision |
|---|---|
| Environment | Dedicated QE test environment (URL from `.env`). |
| Dispatch timing | Event start 1 minute ahead (deviation from the >24h wording; see section 1). |
| Observation | UI status only; no simulator or connector logs. |
| UI mismatch | Ignore; the feature is available in FlexPlus. Preflight still records the real navigation path and adapts selectors. |

**Blocker found during live exploration (read-only)**

| # | Finding | Impact | Needed to unblock |
|---|---|---|---|
| B-1 | The relative-template dependency can be dropped in principle (direct, no-template scheduling is documented). But in the live QE tenant the UI exposed **no Schedule/Create Event control and no continue-without-template option**. An existing event's detail showed Template blank, target type `PROGRAM`, and `0` targeted resources. The wizard's resource-availability-at-a-time view was not reachable. | Steps 1 to 7 of section 5 cannot run in the UI. A1, A2, B1 and F1 cannot be assessed. The existing event showing 0 targeted resources also means the per-resource view (open item 1) is still unconfirmed. | Update: the QE team schedules events manually on qe-test with the same credentials as `.env`, so tenant enablement and user role are ruled out as the cause. Likely causes are the navigation path used or missing UI prerequisites (no subscribed resources or template yet). Next step: get the QE team's exact click path, or re-explore with fixture creation allowed (dummy data on qe-test is permitted by rule 2), then check `Dashboard > DR Management > Events` and the template route. |

**Still open**

| # | Open item | Why it matters | Suggested resolution |
|---|---|---|---|
| 1 | **Which FlexPlus view shows per-resource dispatch status, and does it show a count?** The docs do not map the stage after Publish or a dispatch history view. | A1, A2, B1 and F1 depend on it. | Preflight agent explores the app and reports the feasible views (event detail, device-level participation report). The owner said feasibility can be found in the application. If no count is visible, A2's "exactly once" is reported NOT VERIFIED. |
| 2 | **QA-safe devices.** Decided: use test devices already in the environment if available; otherwise create virtual devices to simulate them. | The fixture needs resources that can be dispatched without real impact. | Data-setup agent checks for existing test devices first, creates `QA_AUTO_` virtual devices only if none fit, and records which it used. Confirm virtual devices can be subscribed to and dispatched from a DLC program (the workbook has a virtual-device case, TC-48, with no steps written). |
| 3 | **Relative template fields.** How the relative start is entered is not documented in what I read. | Step 3 depends on it. | Template agent reads `schedule_fp_temp.dita` and the live form, then records the exact fields. |
| 4 | **Minimum lead time and the 15-minute rule.** A 1-minute start may be rejected or treated as Immediate. | Step 3 and C1. | Record the program minimum and the behavior seen. |
| 5 | **Event stage after Publish** (Scheduled, Pending or Draft). | Step 8 should assert a specific stage. | Until confirmed, accept "scheduled or pending". |
| 6 | **DROMS.** Decided: out of scope. | Workbook marks it in scope for 5 of 6 tenants. | TC-01 runs on FlexPlus only; the report must say DROMS was not covered. |
| 7 | **Group dispatch resolution.** Docs state GROUP needs resources with active program subscriptions. | The fixture assumes this. | Confirm that `G_IN` members are all subscribed. |

## 10. Final report format

`tc-01-report.md` must contain:

1. Run ID, date, tenant URL, platform (FlexPlus), and commit of the spec.
2. Table: use case, assertion ID, status (PASS, FAIL, NOT VERIFIED), evidence link. Add a note that device receipt was out of scope.
3. Overall result.
4. List of entities created and the cleanup result.
5. Open items still unresolved (from section 9).
6. No credentials, tokens or real identifiers.
