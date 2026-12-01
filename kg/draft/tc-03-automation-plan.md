# TC-03 End-to-End Automation Plan (BDR, for the orchestrator)

**Status:** Draft v3 (2026-11-30; v3 replaces the agent-role table with the qa-orchestrator pipeline, section 3). Revised after run RUN-20261127-134557 (PASS WITH GAPS; see `tc-03-report.md`) and the documentation findings in [tc-03-doc-findings.md](tc-03-doc-findings.md). Not approved.
**Source:** `Flex Platform - Test Cases.xlsx` (row TC-03), journeys EVT-01 and EVT-05 and their prerequisites (S-01, S-03, S-04).
**Priority:** P1. **Category:** Scheduled Dispatch. **Program type:** `DR - Behavioral Demand Response` (BDR). **Platform:** FlexPlus. **Environment:** `qe-test`.

## What changed from v1

| Topic | v1 | v2 | Why |
|---|---|---|---|
| Event lead | 1 minute | **20 minutes** (must exceed the 15-minute minimum; confirm the program's Minimum Notification Window in preflight) | A 98-second lead produced notification time `-` and no records. 15 minutes is the believed minimum; TC-05 treats <=15 min as "Immediate". |
| Observation window | 10 minutes | **until 10 minutes after the start**, up to 35 minutes total | The notification and the Active stage arrive near the start. |
| Notification evidence | "Event notification report" (not found) | The **N icon** in the Events table, the **CSV download** (Reports > Events > Actions > Download CSV > Notifications), and the **test mailbox** | Documented routes; the run missed the N icon. |
| Contacts | Fake, non-routable | **Unique addresses in the QE-owned test mailbox**, email as the notification method | Lets A1, A2 and B1 be proven for email. |
| C1 | Assertion | **Documented expectation; NOT VERIFIED in UI** | "No device model found" is documented for smart meters but does not prove no signal was sent. |
| Scheduling path | Unknown | Dashboard > DR Management > Programs > program > Schedule event > Continue without template | Observed in the run. |

## 0. Read first: rules for every agent

1. **Run only on `qe-test` (FlexPlus).** The workbook lists `hk-prod01, ca-prod01, derms-prod01` for TC-03; those are production and must never be targeted. Take the URL from `APP_URL` in `.env` (never hard-code it). Preflight records the URL and stops if the browser leaves the host.
2. **Create your own data.** Every entity uses the prefix `QA_AUTO_<timestamp>_`. Never edit, reuse or delete records that are not in this run's `created_entities.json`. Existing leftovers from earlier runs (including event FFEKG) are not yours.
3. **Contacts and mailbox.** Use only addresses in the QE-owned test mailbox (unique per account per run) and no real person's address or number. Read mailbox settings from `.env` by variable name only. **Never read, print or copy credential values; never write them into any artifact.** No SMS or voice testing (no phone is available).
4. **Never invent a result.** If a check cannot be observed, report `NOT VERIFIED` with the reason. Email delivery to the test mailbox is in scope; SMS and voice delivery are not assessed.
5. **Do not assume undocumented behavior.** Items in section 8 are unresolved. Record what you observe.
6. **Do not edit anything under `kg/`.** Record disagreements between the app and the knowledge graph in the report's findings list.

## 1. Objective

For a BDR program with enrolled participant accounts (smart meters only) and an event dispatched from FlexPlus:

- **A.** Every enrolled participant account is **notified** by email according to the notification settings enabled on the event, with correct content.
- **B.** No account outside the program is notified.
- **C.** No device control signal is issued (documented expectation; not observable in the UI).
- **D.** No dispatch feedback is produced (smart meters are not connectors).

Scope: **Entire Program** only, created through the wizard (**Continue without template**).

**Deviation from the workbook:** TC-03 gives a day-ahead (>24h) or same-day (~5-6h) lead depending on the tenant. This run uses a **20-minute lead** so the result appears during the run while still clearing the 15-minute minimum. The report must say the lead category differs from the workbook and that the day-ahead and same-day tenant configurations were not exercised.

## 2. Platform scope

FlexPlus only. DROMS is not covered; the workbook marks TC-03 FlexPlus & DROMS, so the report must say DROMS was not covered.

## 3. How the orchestrator runs this case (v3)

**The deliverable is a Playwright spec and a pull request, not a one-off live run.** The roles below (preflight, data setup, scheduling, observation, assertion, cleanup, report) are **phases of the spec and of the exploration**, not separate agents. Do not drive the UI yourself to "do the test". Run the repo's own pipeline in `.github/agents/qa-orchestrator.agent.md` and use only the agents listed there.

| Pipeline step (qa-orchestrator) | Agent | What it does for TC-03 | Gate |
|---|---|---|---|
| 1. Retrieve context | memory-librarian | Fetch TC-03 context | |
| 2. Exploration | ui-explorer | One exploration run: confirm `qe-test`, BDR, the Minimum/Maximum Notification Window, scheduling path, N icon, CSV route, mailbox reachability. Output `user_journeys.json` with `environment_record`. It may create `QA_AUTO_` data only to learn selectors and timings, logs it in `created_entities.json` and cleans up. | `node scripts/validate-journeys.js` must print OK. **Human approval of the exploration result** |
| 3. Plan | playwright-test-planner | Write the TC-03 section of `specs/test-plan.md` from this plan (sections 4-7) | Present to user |
| 4. TestRail format | testrail-formatter | FORMAT, then the sequential approval gate. Titles carry the numeric TestRail ID | Human Approve / Edit / Skip |
| 5. Readiness | spec-readiness-reviewer | Verdict must be READY, otherwise back to ui-explorer or add a helper in `e2e/helpers/data.ts` | `case-readiness.json` |
| 6. Write code | spec-writer (no browser) | `e2e/flexplus/tc-03-bdr-dispatch.spec.ts`. Fixture creation, scheduling with a 20-minute lead, polling, assertions A1/A2/B1/C1/D1 and cleanup all live **in the spec** and in `e2e/helpers/` | `--list` smoke gate, then run the one spec |
| 7. Execute | test-runner-logger | Run the spec, log results | |
| 8. Heal | playwright-test-healer | At most 2 cycles; never weaken `expect()` | `FAILED_NEEDS_REVIEW` pauses for the user |
| 9. Report and PR | reporter-pr-agent | Audit log and a GitHub PR only if the run passed | Never claim success if a script fails |

A live walk-through that creates programs, accounts, events and sends mail **without generating a spec is a failed run**, even if the app behaved correctly. Evidence from an exploration run is input to step 6, not the result.

Assertion rules, cleanup rules and report content (sections 5-7 and 10) apply to the generated spec and its run output.

## 4. Test data (fixture)

| Item | Spec | Journey |
|---|---|---|
| Program | `DR - Behavioral Demand Response`, enabled | S-03 |
| Enrolled accounts | 3, each with one contact whose email is a **unique test-mailbox address** and notification method **email** | S-01 |
| Service points | One per account | S-01 |
| Devices | One smart meter per service point | SET-02 |
| Subscriptions | All 3 accounts, primary level | S-04 |
| Outside account `X_OUT` | 1 account, service point and smart meter, **not** subscribed, with **its own unique test-mailbox address** (decoy for B1) | S-01, SET-02 |

Creation order, each step checked before the next: program -> 4 accounts and contacts -> 4 service points -> 4 smart meters -> 3 subscriptions -> write expected sets to `fixture.json` before scheduling.

**Expected sets (record before scheduling):**
- **Notified:** the 3 enrolled addresses. **Must not be notified:** the `X_OUT` address.
- **Device control signal:** none. **Dispatch feedback:** none.

Address format: unique per run and per account, using the mailbox's own addressing scheme (preflight confirms what it supports, for example plus-addressing). Never reuse an address from an earlier run.

### 4.1 Prerequisites (check, do not create)

| # | Prerequisite | If missing |
|---|---|---|
| E1 | `qe-test` reachable, URL from `.env` | Stop |
| E2 | BDR offered; user can create programs, accounts, devices; user can schedule | Stop and report |
| E3 | Notification types can be enabled on the event | Stop |
| E4 | Program Minimum/Maximum Notification Window read; event lead must exceed the minimum (use 20 minutes, or more if the window is larger) | Record and adjust |
| E5 | Test mailbox readable by the spec | Run continues; A1, A2 and B1 fall back to the report and CSV and mailbox checks are NOT VERIFIED |
| E6 | Outbound email from qe-test is enabled | If a manual test shows mail never arrives, record it and stop mailbox checks |

## 5. Steps

| # | Step | Expected result |
|---|---|---|
| 1 | Dashboard > DR Management > Programs > select the fixture BDR program > **Schedule event** > **Continue without template** | Wizard opens |
| 2 | Confirm the program | Constraints applied |
| 3 | Set the start **20 minutes ahead** (or more, per E4) | No validation errors |
| 4 | Dispatch type `PROGRAM` | Accepted |
| 5 | On the Control Strategy screen, expect "No device model found" (documented for smart meters) and continue | Message shown, no required inputs |
| 6 | On the Notifications screen, enable **Event Notification** (default template); leave other types off | Accepted. All notifications are off by default |
| 7 | Review the summary | Shows program, times, target, the enabled notification |
| 8 | **Publish** | Success; event listed once |
| 9 | Open DR Management > Events; record stage and the notification time. The notification time must not be `-` | Notification scheduled |
| 10 | Poll until **10 minutes after the start** (max 35 minutes): event stage, the **N icon** report, mailbox | Evidence per section 6 |
| 11 | Download the notification CSV (Reports > Events > row Actions > Download CSV > Notifications row) | File saved to evidence |
| 12 | Open Dispatch feedback for the event | Record what it shows |

If step 9 still shows `-`, stop observing for notifications, record the program's window values and the lead used, and report A1, A2 and B1 as NOT VERIFIED with that reason. Do not shorten the lead.

## 6. Evidence

| Evidence | Purpose | Source |
|---|---|---|
| Event record: program, target type, stage, notification time, targeted resources | Event listed once; notification scheduled | Events table and event detail |
| **N icon** Event Notification Report: per recipient delivery status | A1, B1 | DR Management > Events > View/Report > N |
| **Notification CSV** (Resource Identifier, Account Name/Identifier, Notification Method, Contact Number, Reason, Status, Last Update) | A1, B1 (X_OUT absent), parseable | Reports > Events > Actions > Download CSV |
| **Test mailbox**: message arrival per address, subject, body, time | A1, A2, B1 | QE-owned mailbox |
| Dispatch feedback view | D1 | Event detail |
| Screenshots at each poll | Audit trail | Playwright |

For B1 (nothing sent to `X_OUT`), wait for the other addresses' messages to arrive, then wait a further quiet period (suggest 5 minutes) before concluding the `X_OUT` mailbox is empty.

## 7. Assertions

| ID | Assertion | PASS when | FAIL when | NOT VERIFIED when |
|---|---|---|---|---|
| A1 | Each enrolled account is notified | The report/CSV lists all 3 enrolled accounts **and** each enrolled address received the message | Any enrolled account missing from both | Neither report nor mailbox is observable (report the reason) |
| A2 | Content matches the selected template | Subject/body match the Default template, with clips such as first name and event start time filled | Content wrong or unfilled clips | The mailbox is not readable |
| B1 | No outside account is notified | `X_OUT` absent from the report/CSV **and** its address received nothing after the quiet period | Any record or message for `X_OUT` | Neither evidence source available |
| C1 | No device control signal issued | A per-device view shows none | A signal is shown | **Default.** Only the documented expectation ("No device model found", BDR inputs have little effect) is available |
| D1 | No dispatch feedback produced | "No dispatch feedback found" **after the event start** | Any dispatch feedback exists | Checked before the event started, so the result is weak |

Out of scope: SMS and voice delivery. Record "SMS/voice delivery not assessed."

Overall: **PASS** only if every assertion passes. Any FAIL gives FAIL. NOT VERIFIED without FAIL gives **PASS WITH GAPS**, listing what was not verified. C1 will normally keep an otherwise clean run at PASS WITH GAPS unless a per-device view is found.

## 8. Open items

| # | Open item | Resolution |
|---|---|---|
| 1 | Is the 15-minute minimum the program's Minimum Notification Window or a minimum scheduling lead? | Preflight reads the program's constraints and records it |
| 2 | Does the N icon list recipients on qe-test, and does the CSV include the 3 accounts? | Observation; record as findings |
| 3 | Is outbound email enabled on qe-test, and does the mailbox accept the sender? | A one-event manual check, then E6 |
| 4 | Is there any per-device view proving no control signal? | If none, C1 stays NOT VERIFIED |
| 5 | Is "Event Notification" the same trigger as "event start"? | Conflict recorded in `tc-17-notification-trigger-matrix.md`; record what the product sends |
| 6 | Is Kafka read-only evidence available for C1 and notifications? | SME question; optional |
| 7 | DROMS not covered | The report states it |

## 9. Implementation notes (Playwright)

- Repo: `up-qe-playwright`. Spec: `e2e/flexplus/tc-03-bdr-dispatch.spec.ts`; the `flexplus` project picks up `e2e/flexplus/*.spec.ts`. Reuse `e2e/helpers/flexplus.ts`, `fixtures.ts`, `data.ts`. Run `npm run qa:preflight` and `npm run qa:lint-specs` first.
- **TestRail naming:** every test title in the spec must carry a numeric TestRail ID prefix, or the readiness review fails (it did last run for four fixture tests in `tc-03-data-setup.spec.ts`). Put fixture setup in `beforeAll`/helpers, not in separately titled tests, or give each a valid ID. Do not reuse the end-to-end case ID for fixture-only tests just to pass the linter.
- Read credentials, `APP_URL` and mailbox settings from `.env` by variable name. Never hard-code or print values.
- Mailbox access: use whatever read method preflight confirms (IMAP or API). Poll with conditions, not fixed sleeps.
- Tag the test `@P1 @TC-03`. Report to TestRail only if the user asks.

## 10. Final report format

`tc-03-report.md` contains: run ID, date, environment, platform, spec commit; the table of assertion, status and evidence link; the overall result; the lead-time deviation (20 minutes, with the program's window values); mailbox findings (arrival times, addresses by label only, not the addresses themselves if they are shared); SMS/voice not assessed; entities created and cleanup result; unresolved open items; DROMS not covered; and no credentials, tokens or real contact details.
