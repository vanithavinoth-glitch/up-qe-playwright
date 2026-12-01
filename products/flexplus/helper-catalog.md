# Helper catalog (reuse before you explore or write)

Rule: before exploring the UI or writing any step in a spec, look here. If a helper exists, import it. If a step is missing, explore and implement **only that step**, add it to `e2e/helpers/`, then add a row here. Never copy steps into a spec.

| Capability | Helper (file) | Status | Journey / notes |
|---|---|---|---|
| Sign in (once per worker) | `test` fixture (`e2e/helpers/fixtures.ts`) | READY | Do not write login code in specs |
| Open a route and wait for landmark | `openRoute` (`flexplus.ts`) | READY | |
| Build a unique `QA_AUTO_` name | `qaName` (`flexplus.ts`) | READY | |
| Assert texts visible | `expectTextsVisible`, `expectAnyVisible` (`flexplus.ts`) | READY | |
| Create a program | `createProgram(page, label, type?)` (`data.ts`) | READY | S-01. `type` is the exact Program type menu option (e.g. `'DR - Behavioral Demand Response'`); defaults to `'DR - Time of Use'` |
| Record created entity | `recordCreated` (`data.ts`) | READY | Cleanup deletes only these |
| Build app / route URL | `appUrl`, `routeUrl` (`flexplus.ts`) | READY | Prefer `openRoute` in specs |
| Find visible text; open the nav | `visibleText`, `openNav` (`flexplus.ts`) | READY | |
| Open a dialog; open Add program; fill the program form | `dialog`, `openAddProgram`, `fillProgram` (`data.ts`) | READY | Used by `createProgram` |
| Plus-address the test mailbox | `mailboxPlusAddress(tag)` (`data.ts`) | READY | Reads `GMAIL_ID` by variable name only; value never printed |
| Set a program's eligible account types | `setProgramEligibleAccountTypes(page, programId, types)` (`data.ts`) | READY | S-01. Program Details > Subscription Rules > Edit > Select Types > Update. Verified live. Required before subscribing typed accounts: a new program designates none and returns HTTP 422 |
| Create account + contact | `createAccountWithContact(page, { identifier, firstName, lastName, email, phone?, accountType? })` (`data.ts`) | READY | S-03. Contact email must be a unique test-mailbox address. `accountType` defaults to Residential; the program must allow it (see the row above) |
| Create service point | `createServicePoint(page, { identifier, accountId })` (`data.ts`) | READY | Adapted from archive RUN-20261130-124700 |
| Create smart meter / device | `createSmartMeterDevice(page, { identifier, servicePointId, macAddress, deviceModel? })` (`data.ts`) | READY | Defaults to model `'Smart Meter'` |
| Create primary subscription | `subscribePrimaryAccounts(page, programId, accountIds)` (`data.ts`) | READY | S-04. Fresh program assumed (counter starts at 0); asserts the subscriptions API response |
| Read program notification windows | `readProgramEventConstraints(page, programId)` (`data.ts`) | READY | Program Details > Constraints > Event; returns both row texts |
| Schedule an event (wizard, Continue without template) | `scheduleEventWithNotification(page, programId)` (`data.ts`) | READY | EVT-01. Keeps the prefilled ~20-min lead (>15 min), answers `Create Draft Event?` with Yes, enables the `Notification` row, stops on Summary |
| Publish an event | `publishEvent(page)` (`data.ts`) | READY | Gate: single event only; call from the wizard Summary step |
| Add program to a page's 'Select programs' view filter | `addProgramToViewFilter(page, programId)` (`data.ts`) | READY | Needed on DR Management > Events and Reports > Events for fresh QA_AUTO programs |
| Set the Event Time step: start ~20 min ahead, 1 h, one day (program time zone) | `setEventTimeSoon(page, leadMinutes?)` (`data.ts`) | READY | Wizard prefill varies (20 min to ~2.7 h ahead) and can cross midnight -> 'Events cannot span a day'; sets start/end dates and times explicitly. Throws if start would pass midnight (rerun after midnight program time). Program must have no other event within 15 min (min event gap): use a fresh fixture program after any run that published or drafted an event |
| Widen an Events view's date range to 'Next 3 Days' | `widenEventsDateRange(page)` (`data.ts`) | READY | DR Management > Events and Reports > Events are date-scoped; a saved view can pin a stale day ('No events found'). Clicks the `dayRange` date text > 'Select range' dialog > 'One Month' > 'Set range' (archived preflight RUN-20261130-124700). No-op when the view has no date control |
| Find ONE event row (DR Management > Events or Reports > Events), saved view handled | `findEventRow(page, { where: 'dr' \| 'reports', programId, eventId? })` (`events-view.ts`; `openDrEventsRow` is a wrapper) | READY | Identify events by ID. Waits for the table, adds the program to the 'N selected programs' filter (count verified), widens the range to 'Next 3 Days', retries (lessons L3, L4, L14). Reports needs `eventId` |
| Make a row visible on a saved-view table (Programs tab, Events tab, Reports > Events) | `revealRow(page, row, programId)` (`events-view.ts`) | READY | The building block of `findEventRow`; also used by `scheduleEventWithNotification` for the Programs tab. Settle, add program (count verified), widen range, retry (lessons L3, L4, L14) |
| Read the event id from the wizard | `readWizardEventId(page)` (`events-view.ts`) | READY | Wizard header shows 'Event ID: XXXXX' once the draft exists (after 'Create Draft Event?' Yes); `scheduleEventWithNotification` returns it as `eventId`. Do not parse list rows |
| Read the N-icon notification report | `openEventNotificationReport(page, eventRow)` (`data.ts`) | READY | EVT-05. Icon is `i.fa-circle-n` in the row (no accessible name) |
| Download and parse the notification CSV | `openEventReportsDownloadDialog(page, eventId, programId)` (`data.ts`) | READY | Reports > Events > Actions > Download CSV; `Notifications` row `Download`. Row-count is informational (archive: header-only CSV) |
| Open Dispatch feedback for an event | `openDispatchFeedback(page, eventId, programId)` (`data.ts`) | READY | Reports > Events > Actions > Feedback; reachable post-completion (D1) |
| Guard against archived-run entities | `assertNotArchived(entities, manifestPath)` (`data.ts`) | READY | Throws if any identifier appears in an archived created_entities.json |
| Poll the test mailbox | none | MISSING | No IMAP library installed; Gmail web login is not automated — mailbox arrival stays manual evidence (annotation names `GMAIL_ID` only) |
| Cancel / delete an event | none | MISSING | Needed by TC-20, TC-21 |
| Delete entities listed in qa-auto-records.json | `cleanupCreatedEntities(page, entities)` (`data.ts`) | READY (best-effort) | Deletes only the caller's in-memory list; entity types without a Delete UI are reported SKIPPED (archived cleanup.json precedent) |

Update this table in the same change that adds or alters a helper.
