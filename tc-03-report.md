# TC-03 Run Report

- **Run ID:** RUN-20261127-134557
- **Date:** 2026-11-27
- **Environment:** qe-test
- **Platform:** FlexPlus
- **Spec commit:** N/A — the TC-03 end-to-end Playwright spec has not been generated.
- **TestRail:** C9080597; approved and uploaded with High priority (P1).
- **Narrowed dispatch-only TestRail case:** C9080598; approved and uploaded with High priority (P1). This case omits notification delivery, control-signal and feedback assertions; it has not yet been automated.

## Assertions

| Assertion | Status | Evidence / reason |
|---|---|---|
| A1 — Each enrolled account notified | NOT VERIFIED | No event notification report with recipient records was found during the 10-minute observation. [Event details](./evidence/FFEKG/event-detail.png) showed notification time `-`. |
| A2 — Notification content matches selected type | NOT VERIFIED | The wizard showed Event start with the Default message template, but actual content was not visible. [Pre-publication summary](./evidence/FFEKG/summary.png) |
| B1 — X_OUT not notified | NOT VERIFIED | Without recipient records, the UI could not establish whether X_OUT had no notification. |
| C1 — No device control signal | NOT VERIFIED | No per-device control-signal view was found; the wizard's Control Strategy step showed “No device models found,” which does not establish that no signal was issued. See [preflight.json](./preflight.json). |
| D1 — No dispatch feedback | PASS | [Dispatch feedback](./evidence/FFEKG/dispatch-feedback.png) showed “No dispatch feedback found” for FFEKG at the 10-minute observation. |

Recipient delivery was not assessed; delivery to a real recipient was out of scope.

## Overall result

**PASS WITH GAPS.** Exactly one QA-owned event, FFEKG, was published. It remained Active at the 10-minute observation and targeted 3 resources. D1 passed; A1, A2, B1, and C1 remain NOT VERIFIED because the required notification and per-device control-signal evidence was not exposed in the observed UI. No assertion failed.

## Event and evidence

- The event appeared once in the Events report under the QA BDR program. The report row showed Active; event details showed 3 targeted resources and notification time `-`.
- The wizard used `PROGRAM` dispatch, Event start notification, and the Default message template. No separate delivery-channel selector was shown.
- Evidence: [summary](./evidence/FFEKG/summary.png), [inventory](./evidence/FFEKG/inventory.png), [event report](./evidence/FFEKG/report-events.png), [event details](./evidence/FFEKG/event-detail.png), and [dispatch feedback](./evidence/FFEKG/dispatch-feedback.png).
- The notification report was not found in the Events UI during the observation window. The Messaging page showed message templates, not event recipient records.

## Lead-time deviation

The event was published 98.36 seconds before its 05:50 PST start, meeting the user-directed one-minute lead. Workbook cell `Unique_Test_Cases!I7` includes a tenant-specific day-ahead option (>24 hours) for Hydro Ottawa GridFlex and San Jose Clean Energy. The qe-test run used the instructed short lead instead; those tenant-specific configurations were not exercised.

## Created entities and cleanup

The following QA-prefixed records were created and remain in qe-test:

| Entity | Count | Details |
|---|---:|---|
| BDR program | 1 | Enabled; eligible account type Residential |
| Accounts | 4 | Three enrolled accounts and unsubscribed `X_OUT`; synthetic contact data only |
| Service points | 4 | One per account |
| Smart meters | 4 | One per service point |
| Primary subscriptions | 3 | Verified in the UI |
| Events | 1 | FFEKG; published once; Active at the observation timeout |

No cleanup was performed, per the user's instruction to ignore deletion.

## Findings and unresolved items

- The live Program Type dropdown offered both BDR and DLC, contrary to the earlier preflight note that DLC was not offered.
- The observed scheduling path was Dashboard > DR Management > Programs > select enabled BDR program > Schedule event > Continue without template.
- The notification report/channel and per-device control-signal view remain unlocated; A1, A2, B1, and C1 are therefore NOT VERIFIED.
- The event was still Active at the 10-minute observation; the event was not followed through its full one-hour window.
- **DROMS was not covered.**
- The mandatory readiness review stopped at preflight: four fixture setup test titles in [tc-03-data-setup.spec.ts](./e2e/flexplus/tc-03-data-setup.spec.ts) lack numeric TestRail ID prefixes. No readiness verdict or TC-03 end-to-end spec was produced. Those fixture-only tests must not be assigned the end-to-end case ID merely to satisfy the linter.
- The latest [case coverage](./.qa-memory/working/case-coverage.json), regenerated from Playwright results after a test-list operation, reports 0 passed, 0 failed, 3 skipped, and 13 not implemented for the currently uploaded cases; C9080597 and C9080598 are NOT IMPLEMENTED. The three skipped entries reflect test listing, not a TC-03 execution.
- No TC-03 automated execution, Confluence audit update, or PR exists yet. The permission to publish a single event was used for FFEKG; another publication requires new authorization.
