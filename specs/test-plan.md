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

---

# Test Plan — TC-08 DLC Event Dispatch Scope Resolution & Immutability (FlexPlus)

- **TestRail:** C9082289 — "Verify that a FlexPlus event resolves its dispatch scope from its own
  `resource_dispatch_type` for all three scope values, never consulting the program-level `target_dispatch`,
  and that the resolved scope is immutable once the event is scheduled" (P0, DLC, L1, FlexPlus)
- **Requirement sources:** brief `.qa-memory/working/case-brief-TC-08.json` (verdict PROCEED); journey
  `.qa-memory/working/tc08-journey.json` (TC08-J1); `user_journeys.json` UJ-013 plus reusable journeys
  S-01 / S-03 / S-04 / EVT-01 / EVT-05
- **Environment:** FlexPlus `qe-test` only; forbidden hosts hk-prod01 / ca-prod01 / derms-prod01;
  `QA_AUTO_` data only; never read or print credential values
- **Spec (to implement):** `e2e/flexplus/event-dispatch-scope.spec.ts` — serial chain, staged
  `@fixture` / `@scope-program` / `@scope-group` / `@scope-resource` / `@b1-crosscheck`, each stage runnable
  alone via `--grep`. Seed pattern `e2e/seed.spec.ts`; `test`/`expect` from `../helpers/fixtures`; helpers per
  `products/flexplus/helper-catalog.md`. Describe/test titles start **`C9082289 - `**
- **Timing rules honored (products/flexplus/standards.md):** program time zone (Pacific), 15-min minimum
  event gap *per program*, no midnight crossing (`setEventTimeSoon` throws — rerun, do not heal), avoid
  09:30–13:30 IST for multi-event sessions; after any run that drafted/published an event, build a fresh fixture
- **Wizard entry (verified 2026-12-01):** hamburger nav > Dashboard > **DR Management**
  (`#/pages/drdispatch-v2/dr`) > select a program row > **Schedule event** (enabled only after row selection)

## 0. TC-08a plan (2026-12-03) — SUPERSEDES sections 1-7 below for TC-08a

- **TestRail:** C9082841 (TC-08A). TC-08 overall = **PARTIAL**: TC-08b (GROUP member count, count after a
  membership change, program-config API evidence) stays **BLOCKED_SME** (kg/draft/tc-08-sme-answers.md rows 3, 4, 6).
  `target_dispatch` is ignored entirely (SME row 3: not a FlexPlus constraint). Sections 1-7 below are the earlier
  TC-08 plan, kept for reference only.
- **Spec:** `e2e/flexplus/event-dispatch-scope.spec.ts`; titles start `C9082841 - `. One program, one fixture, no
  exploration (evidence: `.qa-memory/working/probe-tc08/`, UJ-013).
- **Assertions:** A1 PROGRAM: detail Dispatch type PROGRAM, # Targeted resources = subscribed accounts in the fixture (3).
  A2 GROUP: Dispatch type GROUP, the group under Targeted group(s); no member count. A3 RESOURCE: Dispatch type
  RESOURCE, # Targeted resources = 1. B1: the three events share one fixture and show three scopes.
  C1 Draft: change the Dispatch type in the wizard, continue, confirm the new scope saved. C1 Published: no edit
  control in the event detail; scope and count unchanged.
- **Timing (standards: Pacific time, events cannot span midnight, 15-min gap):** do not start `@fixture` before
  13:30 IST (Pacific midnight). `@scopes` events start at now + 120 / 240 / 360 min; the C1 Draft at now + 480 min.
  The helper refuses any start after 17:00 PST. # Targeted resources is calculated asynchronously (SME row 7): poll
  up to 3 min, never assert right after Publish, record the observed delay.

| Stage | Tag | Does | Est. | Command (`NODE_EXTRA_CA_CERTS=.qa-pipeline/corp-ca-bundle.pem npx playwright test --project=flexplus e2e/flexplus/event-dispatch-scope.spec.ts`) |
|---|---|---|---|---|
| 1 | `@fixture` | DLC program (`DR - Direct Load Control`), eligible type Residential, 3 accounts + service points + smart meters, 3 primary subscriptions; group `QA_AUTO_1796128583000_TC08_GRP` is reused (not created, never cleaned) | ~5 min | `TC08A_KEEP=1 ... --grep @fixture` |
| 2 | `@scopes` | Three tests, one event each: PROGRAM (lead 120), GROUP (240), RESOURCE (360). Each: wizard, pick scope, Create Draft, Publish, then poll the Program Details > Events dialog up to 3 min for A1/A2/A3. Event ids saved to the fixture file | ~25 min (asks go-ahead: over 5 min) | `TC08A_REUSE=1 TC08A_KEEP=1 ... --grep @scopes` |
| 3 | `@immutability` | C1 Published: re-open the three published event details, only Close control, scope and count unchanged. C1 Draft: new Draft (lead 480), change PROGRAM to RESOURCE, Next, Back, confirm RESOURCE kept. Cleanup at the end | ~10 min | `TC08A_REUSE=1 ... --grep @immutability` |

C1 Draft limit: Draft rows in Program Details > Events do not open a detail dialog, so the saved scope is confirmed in
the wizard (Next, then Back to Resources); the Draft is left unpublished.

## 1. Scope — what this plan honestly verifies

| ID | Assertion | Automation status |
|---|---|---|
| A1 | Entire Program ⇒ event detail shows Dispatch type **PROGRAM**, # Targeted resources **4** (all subscribed) | READY — PROGRAM scope and detail fields verified live (UJ-013 steps 3, 8) |
| A2 | Group Dispatch ⇒ Dispatch type **GROUP**, # Targeted resources **2** (group `G_IN` members); names checked if dialog lists them | **PENDING-EXPLORATION** (G1, G3) |
| A3 | Individual Resources ⇒ Dispatch type **RESOURCE**, # Targeted resources **1**; names checked if dialog lists them | **PENDING-EXPLORATION** (G2) |
| B1 | Event-level scope wins: one unchanged account/device fixture resolves three different scopes (counts **4 / 2 / 1**); program-level `target_dispatch` never consulted (O2 Dispatch-type check) | Partially READY — count triangulation automatic; `target_dispatch` proof **PENDING-EXPLORATION** (G4) |
| C1 | Scope immutable once scheduled: change attempt finds the control read-only, absent, or rejected, and the dialog still shows the original Dispatch type + targeted count — asserted **BOTH after Create Draft AND after Publish** | READY for the detail-dialog path — published event MM1UZ dialog verified fully read-only (only control: Close ×); Draft dialog read-only supported by observed Draft event 1NVXJ0; residual edit paths gated by G6 |

## 2. Readiness gate — PENDING-EXPLORATION items (explore ONLY these; ~40-action cap per O1)

| Gate | Unverified UI fact | Blocks | Exploration task |
|---|---|---|---|
| G1 | Wizard Resources step **GROUP** selection control (never captured; detail showed only "Targeted group(s): None specified") | A2, helper H1 | Open wizard on a scratch program; capture the Resources-step dispatch-target controls and the group picker |
| G2 | Wizard Resources step **RESOURCE** selection control ("Individual Resources" text seen near "Dispatch type:", no control captured) | A3, helper H1 | Same session as G1; capture the individual-resource picker and its selected state |
| G3 | Group creation flow — `/#/pages/resources/groups` shows an **Add group** button (observed) but the form/member picker is uncaptured; unknown whether members need active program subscriptions (gaps.md line 10) | A2 fixture, helper H2 | Open Add group; capture form fields, member selection, save confirmation |
| G4 | Program Details > Constraints > General **"Dispatch type"** editability (showed "None" on the BDR program) — O2 | B1 strength | If editable: set a conflicting value per program pre-scheduling and assert events ignore it (strong B1). If read-only: record "never consults `target_dispatch`" as manual/API evidence |
| G5 | Event detail **"Targeted resources"** button was disabled in the captured state | name-listing sub-checks of A2/A3 (counts suffice) | If enabled on a targeted event, click and assert member/resource names |
| G6 | Draft-event row actions in DR Management > Events (possible Edit affordance outside the read-only dialog) | C1 draft-stage completeness | Check the Draft event row's action menu/kebab for any edit path; attempt it if present |

A stage whose gate is open runs its verified steps and reports the gated assertion **BLOCKED (PENDING-EXPLORATION)** — never a silent pass.

## 3. Fixture (`@fixture`) — one unchanged resource set, one fresh program per scope value (O7)

All identifiers `QA_AUTO_<ts>_TC08_*`, recorded via `recordCreated`, manifest
`.qa-memory/working/tc08-fixture.json`; guarded by `assertNotArchived`. Run with `TC08_KEEP=1`; scope stages
reuse via `TC08_REUSE=1`.

1. **Programs (3):** `createProgram(page, label, 'DR - Direct Load Control')` →
   `…_TC08_P_PROG`, `…_TC08_P_GRP`, `…_TC08_P_RES`. One fresh program per scope value avoids the
   15-min-gap / overlap constraints and lets each stage rerun independently.
2. **Eligibility:** `setProgramEligibleAccountTypes` on each program (a new program designates none → HTTP 422
   on subscribe otherwise).
3. **Accounts (4):** `createAccountWithContact` → `…_TC08_A1…A4`, unique `mailboxPlusAddress` emails
   (referenced by name only; notification delivery is NOT under test here).
4. **Service points (4) + smart meters (4):** `createServicePoint`, `createSmartMeterDevice`, one per account.
5. **Subscriptions:** `subscribePrimaryAccounts(page, programId, [A1..A4])` for **each** of the 3 programs
   → every program has exactly **4** subscribed resources.
6. **Group `G_IN`** (`…_TC08_GRP`): resources of A1 + A2 only (**2** members) — helper H2,
   **PENDING-EXPLORATION (G3)**.
7. **Individual target:** A3's resource (**1**) — no creation step, selection happens in the wizard (G2).
8. **O2 baseline (G4):** read Program Details > Constraints > General "Dispatch type" on all 3 programs and
   annotate; if editable, set a deliberately conflicting value on each.

**Expected counts under test: 4 (program) / 2 (group) / 1 (resource).**
Fixture rebuild rule: any rerun after a draft/publish uses a fresh fixture (or a stage self-provisions a fresh
`QA_AUTO_` DLC program + subscriptions when its manifest program already carries an event).

## 4. Scope stages — identical skeleton, one per scope value

Each stage (serial, independent via `--grep`, assumes fixture manifest present):

1. Open DR Management (`openRoute(page, '/pages/drdispatch-v2/dr')`); select the stage's program row; assert
   **Schedule event** becomes enabled; open the wizard (extend `scheduleEventWithNotification` with a
   `dispatchTarget` parameter — do **not** duplicate wizard steps).
2. `setEventTimeSoon` (explicit start/end, program time zone; fail fast on any "Validation failed" banner /
   "Error -" modal per standards).
3. Resources step — select the dispatch target (helper H1):
   - `@scope-program`: Entire Program (verified).
   - `@scope-group`: Group Dispatch + pick `G_IN` — **PENDING-EXPLORATION (G1)**.
   - `@scope-resource`: Individual Resources + pick A3's resource — **PENDING-EXPLORATION (G2)**.
   - *Negative sub-check (GROUP/RESOURCE, gated):* with no group/resource picked, Next is disabled or a
     validation message appears; record the exact text.
4. Answer "Create Draft Event?" Yes; `readWizardEventId(page)` (never parse list rows).
5. **Draft detail read (helper H3):** `findEventRow` (program filter count verified, range "Next 3 Days") or
   Program Details > Events; open the event dialog; assert Status=Draft, **Dispatch type**, **Targeted
   group(s)**, **# Targeted resources** match the stage's expectation (A1/A2/A3 at Draft). If the "Targeted
   resources" button is enabled (G5), assert listed names.
6. **C1 @ Draft (helper H4):** in the dialog, assert the only interactive control is Close (×) — no edit
   affordance for scope/targets; check the row action menu for edit paths (G6); re-open and assert Dispatch
   type + count unchanged.
7. **Publish:** `publishEvent(page)` from the wizard Summary (single event only).
8. **Published detail read:** repeat step 5 against the published event (A1/A2/A3 at Published).
9. **C1 @ Published:** repeat step 6 (precedent: MM1UZ dialog fully read-only). Any writable scope control, or
   any change surviving a re-read, is an immediate **FAIL** with the dialog text captured.

**Success criteria per stage:** dialog shows exactly the expected Dispatch type and count (4/2/1) at *both*
Draft and Published, and both C1 attempts leave them unchanged. **Failure:** wrong type, wrong count, scope
drawn from the program-level value, or any successful post-schedule edit.

## 5. B1 cross-check (`@b1-crosscheck`)

1. Re-read all three event dialogs from the manifest: assert the three distinct scopes **PROGRAM/4,
   GROUP/2, RESOURCE/1** coexist against the one unchanged account/device fixture — the event's own
   `resource_dispatch_type` resolved each.
2. Re-read each program's Constraints "Dispatch type": if G4 made it conflicting, assert every event detail
   still shows its wizard-chosen scope (program-level value demonstrably ignored); if read-only/"None",
   annotate **"never consults target_dispatch: manual/API evidence"** — do not claim an automated pass.

## 6. Stage summary, run commands, duration (basis: TC-03 actuals — fixture ~2 min; event stage ~17 min incl. ~10-min notification waits not needed here; post checks ~3 min)

| Stage | Tag | Est. duration | Command (`npx playwright test --project=flexplus e2e/flexplus/event-dispatch-scope.spec.ts`) |
|---|---|---|---|
| 1. Fixture | `@fixture` | ~6 min (≈3× TC-03 fixture volume: 3 programs, 12 subscriptions, 1 group) | `TC08_KEEP=1 … --grep @fixture` |
| 2. PROGRAM scope | `@scope-program` | ~10 min (17 − ~10 delivery wait + 3 post-check C1 reads); cap 17 | `TC08_REUSE=1 … --grep @scope-program` |
| 3. GROUP scope | `@scope-group` | ~10 min, cap 17 — **gated G1/G3** | `TC08_REUSE=1 … --grep @scope-group` |
| 4. RESOURCE scope | `@scope-resource` | ~10 min, cap 17 — **gated G2** | `TC08_REUSE=1 … --grep @scope-resource` |
| 5. B1 cross-check | `@b1-crosscheck` | ~3 min (TC-03 post-check actual) | `TC08_REUSE=1 … --grep @b1-crosscheck` (no `TC08_KEEP` → cleanup) |

Nominal total ~39 min; conservative ~60 min. Separate programs remove cross-stage 15-min-gap coupling, but
events still budget start + 1 h of the Pacific day — schedule the session outside 09:30–13:30 IST.

## 7. Cleanup

At the end of `@b1-crosscheck` (no `TC08_KEEP`): `cleanupCreatedEntities` deletes only the in-memory tracked
list, guarded by `assertNotArchived`. Events have no delete helper (catalog: Cancel/delete event MISSING) and
entity types without a Delete UI are reported **SKIPPED**, never silently dropped; programs carrying events may
be undeletable — report SKIPPED with reason.

## 8. Known limits & expected verdict

- GROUP/RESOURCE wizard controls (G1/G2) and group creation (G3) are unobserved: until explored, A2/A3 report
  **BLOCKED (PENDING-EXPLORATION)**; a session running only `@fixture` + `@scope-program` yields A1 PASS,
  C1 PASS (detail-dialog path), B1 partial, A2/A3 BLOCKED.
- "Never consults `target_dispatch`" is only fully provable in-UI if the Constraints Dispatch type is editable
  (G4); otherwise it stays manual/API evidence — report **PASS WITH GAPS**, not PASS.
- C1 covers the observed UI surfaces (event detail dialog, row actions per G6); API-level mutation attempts are
  out of scope for this UI plan.
- Immutability precedent is strongest at Published (MM1UZ verified read-only); Draft relies on the observed
  read-only Draft dialog (1NVXJ0) plus the G6 row-action sweep.
