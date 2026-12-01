# Test Plan — TC-17 Lifecycle Notification Trigger Mapping (FlexPlus)

- **Requirement:** TC-17 "Lifecycle notification trigger mapping" (`extracted_requirements.json`, source `testcase.md`)
- **Application:** FlexPlus QA sandbox (`qa-test-flexkiosk.ks.autogridsystems.net`), hash-routed SPA
- **Target spec module:** `e2e/flexplus/event-notifications.spec.ts` (plus fixture reuse from `e2e/helpers/data.ts`)
- **Seed / code pattern:** `e2e/seed.spec.ts`; reference style `e2e/flexplus/navigation-dashboard.spec.ts`
- **Fixtures & helpers:** `import { test, expect } from '../helpers/fixtures'` (per-worker login, `workers:1`);
  navigation via `openRoute(page, '/pages/...')` / `openNav(page)`; data via `createProgram`, `qaName`,
  `recordCreated`, `dialog` from `e2e/helpers/data.ts` / `e2e/helpers/flexplus.ts`
- **Data policy:** every test creates its own records named `QA_AUTO_<timestamp>_<label>`; no reliance on
  pre-existing data or test ordering; all created records logged to `.qa-memory/working/qa-auto-records.json`
- **Date:** 2026-11-26

## 1. Scope — what this plan honestly verifies

TC-17's full intent (asynchronous notification **production** per lifecycle occurrence) is **not automatable**
in this environment: there are no time-advancement/clock hooks, no email/SMS inbox capture, no connector
stubs, and no DROMS (Classic) interface. This plan therefore covers the automatable UI contract:

1. Navigating to event scheduling through the verified 6-stage dependency chain
   (Program → Account → Service Point → Device → Event → Dispatch — events cannot be created in isolation).
2. Scheduling / draft-creating events with explicit notification toggle vectors
   (all-off `TC17-BASE`, one-hot positives, all-on `TC17-ALL-*`).
3. Verifying the **persisted** notification configuration readback of the draft/published event matches the
   intended vector (flag persistence, per assertion rule: "Assert scheduling succeeded … and persisted
   flags/templates match the intended vector before actions occur").
4. Exercising cancel and reschedule UI actions where observable, verifying persisted state
   (CANCELED-not-deleted; accepted new times; flags unchanged).
5. Opening the event notification report UI (N icon / Reports > Events) and verifying it loads for the test event.

Everything beyond this (message production/delivery, S-mapping, Classic, dispatch-zero proof) is listed in
§5 BLOCKED, per the requirement's own section-10 BLOCKED criteria. Disabled-flag cases are reported as
**persistence-verified only**, never as PASS on "no notification produced" (UNRES-6).

## 2. Readiness gate — items needing UI exploration first

`user_journeys.json` (UJ-010, 2026-11-23) records that **no UI path to create or dispatch an event was
found** (Program Details > Events has no Add button; Reports > Events row Actions icon opened no menu;
Dashboard Events List is read-only). The following are therefore **unverified hints** that must be confirmed
by a UI exploration pass before Suites B–D can be generated as executable code:

| # | Item | Status |
|---|------|--------|
| G1 | DR Management event-scheduling wizard entry (Programs > DLC program > Schedule Event; "Continue without template > Standard"; "Create draft event? > Yes") | NOT observed — needs UI exploration |
| G2 | Notification toggle controls on the wizard Notifications step (Event Notification, Event Reminder, Event Ended, Event Canceled, Event Rescheduled, "More Notifications"); toggles may be plain buttons, not checkboxes/selects | NOT observed — needs UI exploration |
| G3 | Event cancel action selectors (must produce CANCELED, not DELETED) | NOT observed — needs UI exploration |
| G4 | Events > Action > Edit (reschedule) selectors | NOT observed — needs UI exploration |
| G5 | N report icon in DR Management > Events; Reports > Events > Actions > Download CSV > Notifications (Actions icon produced no visible menu when previously clicked) | NOT observed — needs UI exploration |
| G6 | Service Point and Device creation forms (chain stages 3–4); routes beyond Programs are unverified hints | NOT observed — needs UI exploration |
| G7 | "DLC" option text in the Add Program "Program type" menu (only "DR - Time of Use" is exercised by `fillProgram`) | Needs confirmation |
| G8 | FlexPlus-native event Template scheduling mode (Template Details, flag override behavior) | NOT observed — needs UI exploration |

Verified facts the plan relies on (safe to generate now): Programs list/Add Program dialog (incl.
networkidle wait before opening), Program Details tabs incl. Events and Utility User Notifications, the
event detail dialog readback fields (ID, Day, Start/End time, Duration, Status, Template, **Notification
time**, Dispatch type, # Targeted resources), Reports > Events table (Event ID filter; Program, Event ID,
Day, Time, Event Reason, Market product, Status, Actions), Add Account and Add message template (2-step)
form structures, Messaging dashboard route.

## 3. Executable test suites

All cases: fresh QA_AUTO_ data, independent, any order, seed pattern `e2e/seed.spec.ts`, fixtures from
`e2e/helpers/fixtures.ts`. Expected results listed per step group; failure = any expected result not met.

### Suite A — Fixture & dependency chain (`e2e/flexplus/event-notifications.spec.ts`, "TC17 fixtures")

**EN-01 — Create QA_AUTO DLC program fixture**
Seed: `e2e/seed.spec.ts`. Readiness: generate now (G7 caveat on type option text).
1. `openRoute(page, '/pages/programs', 'Add program')`; wait for `networkidle` (transient "configuring
   program types" error otherwise — verified).
2. Use `createProgram(page, 'TC17_DLC')` with Program type set to the DLC option (confirm exact text, G7;
   fall back to recording actual option list as evidence).
3. Filter Programs list by the returned identifier.
**Expected:** "Operation successful" (201) panel; OK dismisses; program row visible with correct type;
identifier logged via `recordCreated`.

**EN-02 — Create QA_AUTO account fixture**
Seed: `e2e/seed.spec.ts`. Readiness: form structure captured; valid creation not yet exercised — verify on
first run.
1. `openRoute(page, '/pages/resources/accounts')`.
2. Open Add Account dialog (`dialog(page)` helper), fill required fields with `qaName('TC17_Acct')` values.
3. Submit; then filter the accounts list by the new name.
**Expected:** creation succeeds with a success panel (server-side-only validation is known: empty submit →
400 "Add resource failed"); account row visible; `recordCreated('account', …)` logged.
**Negative sub-check:** submit the empty form first and assert the server rejection panel appears, then
complete the valid path.

**EN-03 — Build Service Point and Device under the account (chain stages 3–4)**
Seed: `e2e/seed.spec.ts`. Readiness: **needs UI exploration (G6)** — generate after selectors are captured.
1. From the EN-02 account (create fresh inside this test), open its service-point creation flow; create
   `qaName('TC17_SP')`.
2. Create a device `qaName('TC17_Dev')` under the service point; subscribe the chain to the EN-01-style DLC
   program so at least one eligible targeted device exists (BR-8: scheduling fails with no eligible devices).
**Expected:** service point and device rows visible; program subscription visible under Program Details >
Subscriptions (Accounts/Service Points/Devices counts increase); records logged.

**EN-04 — Create reason-tagged message templates**
Seed: `e2e/seed.spec.ts`. Readiness: 2-step Add message template form captured; valid creation not yet
exercised — verify on first run.
1. `openRoute(page, '/pages/messages/dashboard')`.
2. For each needed reason (initial/reminder/ended/canceled/rescheduled), create a template via the 2-step
   Add message template dialog with distinct marker `QA_AUTO_<ts>_TC17_<reason>` in name/subject.
3. Verify each template appears in the templates list.
**Expected:** each template saved and listed with its marker; correct template type per reason recorded as
evidence; records logged.

### Suite B — Notification-vector persistence ("TC17 flag persistence") — all gated on G1/G2

Common steps (helper `scheduleEventWithVector(page, vector)` to be added to `e2e/helpers/data.ts` once G1/G2
selectors are captured): build fresh chain (EN-01–EN-04 helpers) → Programs > program > Schedule Event →
Continue without template > Standard → valid future start/end (publish < notification < reminder < start <
end, with margin; fixture choice, not a product assertion) → Create draft event? Yes → select resources +
valid DLC control strategy → Notifications step: **explicitly set every toggle** (incl. More Notifications;
BR-6: never rely on defaults) → set times + reason templates for enabled flags → Summary → Publish (or stop
at Draft if publish requires unavailable preconditions; record which) → capture event ID → **readback**: open
Program Details > Events > event dialog (verified fields) plus wizard/summary re-open, and assert persisted
configuration matches the vector.

**EN-05 — Readiness gate: discover Schedule Event wizard and enumerate notification toggles**
Seed: `e2e/seed.spec.ts`. Readiness: this IS the exploration gate; generate first, expect it to fail/skip
until G1–G2 resolve.
1. Create fresh DLC program + chain; open Program Details > Events.
2. Assert a Schedule Event (or equivalent) control exists; open it; walk to the Notifications step.
3. Record (as attached evidence) the exact toggle labels present, incl. whether a separate "start" toggle
   exists (feeds UNRES-1/S-mapping) and whether toggles are buttons vs checkboxes.
**Expected:** wizard reachable; Notifications step lists the toggle set; evidence saved. If no scheduling
control exists, the test fails with a clear "scheduling UI not found" message → entire Suite B/C stays gated.

**EN-06 — TC17-BASE: all-off vector persists as no notification configuration**
Vector `{N:0,R:0,S:–,E:0,C:0,Q:0}` (S only if an independent control exists, per BR-10 — never fabricate it).
1. Common steps with every toggle explicitly OFF; no message templates selected.
2. Readback event dialog.
**Expected:** event created (Draft or Published recorded); dialog shows `Notification time: '-'` and blank
`Template` (verified readback signature of an unconfigured event); no toggle persists as enabled on wizard
re-open; status and # Targeted resources ≥ 1.

**EN-07 — TC17-N-ON: one-hot Event Notification persists**
Vector `{N:1,R:0,E:0,C:0,Q:0}`; initial-notification template `TC17_<run>_initial` selected; notification
time set.
**Expected:** readback shows Notification time populated with the chosen time and the selected template;
all other toggles persist OFF; no other reason's template attached.

**EN-08 — TC17-R-ON vector: N+R persist independently**
Vector `{N:1,R:1,E:0,C:0,Q:0}` with distinct notification and reminder times/templates.
**Expected:** both N and R config persist with their own times/templates; E/C/Q persist OFF (BR-1: enabling
one must not enable another — asserted at persistence level).

**EN-09 — TC17-N-OFF vector: disabled N persists while R/E enabled**
Vector `{N:0,R:1,E:1,C:0,Q:0}`.
**Expected:** N persists OFF (no initial-notification time/template); R and E config persist ON. If the UI
refuses R without N, capture the exact behavior as evidence for UNRES-2 and mark the case INCONCLUSIVE
rather than forcing a pass.

**EN-10 — TC17-ALL vector: all independently supported toggles persist ON**
Vector `{N:1,R:1,E:1,C:1,Q:1}` (+S only if EN-05 proved an independent control).
**Expected:** every enabled flag persists with its time/template; readback matches vector exactly; covers
the persistence portion of TC17-ALL-COMPLETE / ALL-CANCEL / ALL-RESCHEDULE rows.

### Suite C — Lifecycle UI actions: persisted state ("TC17 cancel/reschedule") — gated on G3/G4

**EN-11 — Cancel a scheduled event: CANCELED persisted, flags unchanged**
Vector `{N:1,E:1,C:1}` (N retained as documented C prerequisite, UNRES-10). Readiness: **needs UI
exploration (G3)** — implement only from deployed UI/network evidence; do not invent endpoints.
1. Schedule a fresh future event with the vector (common steps).
2. Snapshot readback (baseline). Use the deployed cancel action; confirm once.
3. Re-open event readback / Events list.
**Expected:** event status becomes CANCELED and the row **remains visible** (cancel ≠ delete, BR-5; if the
event disappears, fail with "DELETED instead of CANCELED" evidence); notification flags/templates unchanged
by the cancel action; no completion of cancel+complete on the same event (BR-9 — this test only cancels).

**EN-12 — Reschedule via Events > Action > Edit: accepted new time persisted, flags unchanged**
Vector `{N:1,Q:1}`. Readiness: **needs UI exploration (G4)**.
1. Schedule a fresh future event; snapshot baseline readback **before touching any field** (FlexPlus edits
   can take effect immediately before OK — execution rule).
2. Open Events > Action > Edit; change the start time once (one accepted field, once); review
   Notifications/Summary; accept.
3. Re-open readback.
**Expected:** new start time persisted; all notification flags/templates identical to baseline; event still
eligible (future, not canceled). Any additional auto-accepted changes are captured as evidence.

### Suite D — Notification report UI ("TC17 report access") — partially gated on G5

**EN-13 — Reports > Events loads for the test event; notification report entry point opens**
Readiness: table verified; N icon / Actions > CSV > Notifications **needs UI exploration (G5)**.
1. Schedule a fresh event with vector `{N:1}` (reuse Suite B helper) and capture its Event ID.
2. `openRoute(page, '/pages/reports/events')`; filter by the Event ID.
3. Assert the row shows the expected Program, Day, Time, Status.
4. Attempt the row Actions control and, if present, the Download CSV > Notifications option and/or the N
   icon in DR Management > Events.
**Expected:** report row loads for the test event with correct identity fields. Step 4: if the menu opens,
assert the Notifications option is present (do not assert CSV contents — reason/status enums are
undocumented; no hardcoded invented enums). If the Actions icon again produces no menu (known observation),
record evidence and mark step 4 INCONCLUSIVE, not failed.

## 4. Suite/case summary

| Suite | Cases | Generate now | Gated (needs UI exploration) |
|-------|-------|--------------|------------------------------|
| A — Fixture & dependency chain | EN-01…EN-04 (4) | EN-01, EN-02, EN-04 | EN-03 (G6) |
| B — Flag persistence | EN-05…EN-10 (6) | — | all (G1/G2; EN-05 is the gate) |
| C — Cancel/Reschedule | EN-11, EN-12 (2) | — | both (G3/G4) |
| D — Report UI | EN-13 (1) | partially | step 4 (G5) |
| **Total executable** | **13** | | |

## 5. BLOCKED / out of automation scope (do not drop silently)

Per TC-17 section-10 criteria: "Do not report full TC-17 coverage while required rows remain blocked."

### 5.1 Matrix rows fully BLOCKED (2 rows)
| Row | Reason |
|-----|--------|
| TC17-S-ON | S/start mapping unresolved (UNRES-1, BR-3, BR-10): no independent FlexPlus toggle documented; `event_started` ambiguous. Do not fabricate a sixth switch. |
| TC17-S-OFF | Same S-mapping blocker. |

### 5.2 All 16 matrix rows — notification-**production** assertions BLOCKED
TC17-BASE, N-ON, N-OFF, R-ON, R-OFF, S-ON, S-OFF, E-ON, E-OFF, C-ON, C-OFF, Q-ON, Q-OFF, ALL-COMPLETE,
ALL-CANCEL, ALL-RESCHEDULE: the "message produced / not produced at the lifecycle checkpoint" halves of
every row are BLOCKED because:
- **No time-advancement/clock hooks** (BR-7, UNRES-7): initial/reminder/start/end checkpoints cannot be
  reached deterministically; bounded real-time windows are not approved.
- **No email/SMS inbox capture and no producer/outbox evidence** (UNRES-6): positive deliveries cannot be
  captured; disabled-case zero assertions must be BLOCKED/INCONCLUSIVE, never PASS, without producer
  evidence or bounded negative-observation guarantees.
Suites B–D cover only the flag-persistence and UI-contract halves of rows BASE, N-ON/N-OFF, R-ON, E-ON,
C-ON, Q-ON, ALL-* (and controls).

### 5.3 Interface/mode scope BLOCKED
- **DROMS (Classic) — all 16 rows × both modes:** Classic interface is not available in this automation
  environment; adapter mapping/selectors/defaults unresolved (US-3, UNRES-9; Classic defaults differ —
  default sends for cancel/reschedule/start). Do not copy FlexPlus selectors.
- **FlexPlus Template scheduling mode:** template wizard not observed (G8); add a Template-mode mirror of
  Suite B after exploration; until then Template-mode rows are BLOCKED.

### 5.4 Cross-cutting blocked aspects
| Aspect | Reason |
|--------|--------|
| Connector-dispatch-zero proof ("zero real OEM calls") | No connector stub/sandbox or dispatch-suppression fixture available (BR-8, "No connector dispatch" fixture). |
| Two-recipient fan-out / deduplication oracle (BR-11) | Requires inbox capture and approved dedup policy; unavailable. |
| C-ON/C-OFF in both PENDING **and** ACTIVE | Reaching ACTIVE requires time control; only pre-start (PENDING-equivalent) cancel is attempted in EN-11. |
| Cancel-vs-delete of an unnotified event (UNRES-3), Q gating on prior notification (UNRES-4), reschedule job replay contract (UNRES-5) | Need SME answers + producer evidence. |
| Strict one-hot eligibility for C/Q (UNRES-10); reminder-without-N eligibility (UNRES-2) | Flagged unresolved; EN-09/EN-11/EN-12 record evidence instead of asserting. |
| SMS/voice channels (UNRES-8) | Base matrix email-only; no channel capture available. |

## 6. Cleanup
After each test, cancel/delete only records logged in `.qa-memory/working/qa-auto-records.json` via
supported UI actions; tag cleanup separately so any cleanup-triggered notifications cannot contaminate
future evidence (verdict_criteria.cleanup).

---

# Test Plan — TC-03 BDR Event Dispatch (FlexPlus)

- **Requirement:** TC-03 (P1, Scheduled Dispatch, BDR) — brief `.qa-memory/working/case-brief-TC-03.json`; requirements `.qa-memory/working/tc03-extracted-requirements.json`; journeys EVT-01, EVT-05, S-01, S-03, S-04 (`user_journeys.json`)
- **Environment:** FlexPlus `qe-test` only; forbidden hosts hk-prod01/ca-prod01/derms-prod01; `QA_AUTO_` data only
- **Spec (implemented):** `e2e/flexplus/bdr-event-dispatch.spec.ts` — serial chain, staged `@fixture` / `@event` / `@post-event`. Seed pattern: `e2e/seed.spec.ts`. Helpers all reused from `e2e/helpers/data.ts` per `products/flexplus/helper-catalog.md` (every TC-03 helper READY; **no new UI discovery**)
- **TestRail:** title prefix `C9999903 -` is a placeholder; replace with the real case ID after the TestRail upload gate
- **Run / date:** RUN-20261201-082800 / 2026-12-01

## Stage status for this session

| Stage | Tag | Status | How |
|---|---|---|---|
| 1. Fixture | `@fixture` | **DONE — passed 2026-12-01; reused, do NOT rerun** | Manifest `.qa-memory/working/tc03-fixture.json` (created with `TC03_KEEP=1`) |
| 2. Event dispatch | `@event` | **RUN THIS SESSION** (~25 min: ~20-min notification lead + observation) | `TC03_REUSE=1 npx playwright test --project=flexplus e2e/flexplus/bdr-event-dispatch.spec.ts --grep @event` — no `TC03_KEEP`, so cleanup runs at the end |
| 3. Post-event | `@post-event` | **NOT RUN this session** (~80-min wait for event completion) | D1 reported **NOT VERIFIED**; a later run needs a fresh `@fixture` first, since this session's cleanup removes the data |

## Fixture (stage 1 — done, reused via `TC03_REUSE=1`)

BDR program (`DR - Behavioral Demand Response`); 3 enrolled accounts, each with a contact plus-addressed on the `GMAIL_ID` mailbox (env var referenced by name only; values never read/printed); one service point + smart meter per account; primary subscriptions for the 3 accounts; one non-enrolled decoy account `X_OUT` with its own plus-address (B1). All identifiers `QA_AUTO_<ts>_TC03_*`, recorded in the manifest.

## Stage 2 (`@event`) — assertions

Preflight (same stage): read program Constraints > Event and annotate the Minimum/Maximum Notification Window (qe-test observed: `0 sec` / `24 h`); the wizard keeps the prefilled ~20-min start, so the lead exceeds the believed 15-min minimum. Then schedule via the wizard with the Notification row enabled and publish (single event only).

| ID | Assertion | Verification | Expected |
|---|---|---|---|
| A1 | Enrolled accounts notified | Poll the N-icon Event Notification Report (`toPass`, up to 30 min, 30-s intervals): exactly the 3 `+tc03<ts>` addresses listed; Email summary row (Dispatched 3) annotated | PASS |
| A2 | Notification content per template | Event row/detail show program name and event time; Notifications tab populated; mailbox body check is **manual evidence** (annotation names `GMAIL_ID` only) | PASS |
| B1 | Outside account not notified | `X_OUT` address has count 0 in the report; mailbox quiet-period check is manual | PASS |
| C1 | No device control signal | **Documented, not UI-verified:** event detail > Control strategy shows "Enabled device models: None" / "No device models found"; no per-device view proves absence of a signal | DOCUMENTED / NOT VERIFIED |

## Stage 3 (`@post-event`) — deferred

D1 (no dispatch feedback, smart meters are not connectors) and the notifications CSV download (row count informational; prior run produced a header-only CSV). **Not executed this session — report D1 as NOT VERIFIED.**

## Cleanup

At the end of stage 2 (no `TC03_KEEP`): `cleanupCreatedEntities` deletes only the in-memory tracked list, guarded by `assertNotArchived` against archived `created_entities.json` manifests; entity types without a Delete UI are reported SKIPPED.

## Known limits

- Mailbox delivery is manual evidence (no IMAP tooling; Gmail web automation out of scope). SMS/voice delivery not assessed.
- C1 cannot be proven from the UI; D1 not run this session — expected overall verdict for this session is **PASS WITH GAPS** (A1/A2/B1 automated PASS, C1 documented, D1 NOT VERIFIED).
