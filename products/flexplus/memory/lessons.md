# FlexPlus lessons: failure -> cause -> fix (agents read this BEFORE diagnosing a failure)

Format: one row per verified failure. Add a row after a verified fix: do not delete rows; correct a row if it turns out wrong.
`source` says how it was established. Match the new symptom against this table first; if a row fits, apply its fix and
do not re-diagnose. Facts that apply to planning (not only to a failure) also live in `standards.md`.

| # | Symptom | Cause (evidence) | Fix / where it lives | Source |
|---|---|---|---|---|
| L1 | Wizard Next stays disabled; test waits for the whole timeout; final screenshot is a logged-out login page | Event Time prefill crossed midnight program time: "Validation failed: Events cannot span a day" (modal "Error - Event Time"; screenshot evidence/diag-resources-5s.png) | `setEventTimeSoon` sets start/end explicitly; `wizardForward` and the draft prompt throw on any "Validation failed" text | probe against live wizard, 2026-12-01 |
| L2 | "Validation failed: Must have minimum interval of 15 minutes between events in the program (relevant events: ...)" when creating the draft | The reused fixture program already had events/drafts from an earlier run | Build a fresh fixture after any run that published or drafted an event (standards: Event gap) | probe, 2026-12-01 |
| L3 | Events row for a new program not found although the event exists; header says "10 selected programs" | A late page load resets the saved program filter after `addProgramToViewFilter` | `openDrEventsRow` waits for the table, checks the "N selected programs" count rose, retries | probe + header counts, 2026-12-01 |
| L4 | Events list "No events found" for an event that starts later today | Saved date range "One Month" ends at today 00:00; also stale ranges (Aug 1 - Nov 30) | `widenEventsDateRange` picks "Next 3 Days" (today onward) | probe of range options, 2026-12-01 |
| L5 | `strict mode violation: getByText(/Event Notification Report/) resolved to 2 elements` | The N icon's hover tooltip also says "Event Notification Report", plus the dialog title | Match `.modal-title` filtered by the text | error-context, 2026-12-01 |
| L6 | N-icon click hangs until the test timeout | `i.fa-circle-n` does not exist while the event is Idle; click has no default timeout | `click({ timeout: 15_000 })` so one poll attempt fails fast | probe, 2026-12-01 |
| L7 | Table-ready wait never succeeds (`getByRole('row').nth(1)`) | `nth(1)` matched a row of a hidden table of another tab | Filter rows `{ visible: true }`; never let that wait fail the run | error-context, 2026-12-01 |
| L8 | N-icon report says "No Report found" while the event is Active; notification CSV has only a header | UI limitation (test owner confirmed); the report appeared once in the archived run only | Do not use the report as proof of delivery. `@event` ends when the event leaves Idle; delivery is manual mailbox evidence | owner statement + 2 runs, 2026-12-01 |
| L9 | `@post-event` run in a new process has an empty event id | The id was only kept in memory by `@event` | The id is written to the fixture file when the event is created | code review, 2026-12-01 |
| L10 | Subscribe returns HTTP 422 for typed accounts | A new program has no eligible account types | `setProgramEligibleAccountTypes` (Program Details > Subscription Rules > Edit > Select Types) | live run, 2026-11-30 |
| L11 | "Operation successful" dialog blocks the next step | Success dialogs must be closed with OK | `subscribePrimaryAccounts` clicks OK and waits for the dialog to hide | live run, 2026-11-30 |
| L12 | `.check()` times out on a status/type checkbox | Custom-styled menu items, not native checkboxes | Click the menuitem for each type, then close the menu | live run, 2026-11-30 |
| L13 | Agent ran a whole multi-stage test to debug an early stage (20-45 min, many credits) | No stage discipline and no probe step | Orchestrator run rules 1, 2, 6; probe-before-rerun rule (healer) | session review, 2026-12-01 |
| L14 | `@post-event`: Reports > Events row for the event not found right after the poll found it ('Showing events from 10 selected programs', 'No Events found') | Same race as L3 on Reports > Events: reloading the page resets the saved program filter; the 'add program' click was made before the late load finished | One shared `findEventRow` in `e2e/helpers/events-view.ts` (settle, add program, verify the selected-programs count rose, widen range, retry) used by both DR Events and Reports > Events; events are identified by the id read from the wizard header (`readWizardEventId`), never by list position | error-context + live probe (feedback and download dialogs opened in 16 s), 2026-12-01 |

## Probe pattern (how L1-L7 were found in minutes, not hours)
When a long stage fails: (1) read the failure's `error-context.md` and screenshot; (2) if they do not explain it (for example a logged-out
page), write a TEMPORARY spec that walks only to the failing step with a 30-60 s default timeout, prints the visible text/state and saves a
screenshot; (3) fix; (4) rerun the failing stage once; (5) delete the temporary spec; (6) add a row above. Never probe while another test
holds the tenant session (the QA tenant keeps one stable session).
