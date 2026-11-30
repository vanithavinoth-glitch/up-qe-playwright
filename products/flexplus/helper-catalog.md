# Helper catalog (reuse before you explore or write)

Rule: before exploring the UI or writing any step in a spec, look here. If a helper exists, import it. If a step is missing, explore and implement **only that step**, add it to `e2e/helpers/`, then add a row here. Never copy steps into a spec.

| Capability | Helper (file) | Status | Journey / notes |
|---|---|---|---|
| Sign in (once per worker) | `test` fixture (`e2e/helpers/fixtures.ts`) | READY | Do not write login code in specs |
| Open a route and wait for landmark | `openRoute` (`flexplus.ts`) | READY | |
| Build a unique `QA_AUTO_` name | `qaName` (`flexplus.ts`) | READY | |
| Assert texts visible | `expectTextsVisible`, `expectAnyVisible` (`flexplus.ts`) | READY | |
| Create a program | `createProgram(page, label)` (`data.ts`) | READY, BDR only? | S-01. Confirm which program types it supports; add a `type` parameter for DLC/AFC |
| Record created entity | `recordCreated` (`data.ts`) | READY | Cleanup deletes only these |
| Build app / route URL | `appUrl`, `routeUrl` (`flexplus.ts`) | READY | Prefer `openRoute` in specs |
| Find visible text; open the nav | `visibleText`, `openNav` (`flexplus.ts`) | READY | |
| Open a dialog; open Add program; fill the program form | `dialog`, `openAddProgram`, `fillProgram` (`data.ts`) | READY | Used by `createProgram` |
| Create account + contact | none | MISSING | S-03. Contact email must be a unique test-mailbox address |
| Create service point | none | MISSING | |
| Create smart meter / device | none | MISSING | |
| Create primary subscription | none | MISSING | S-04 |
| Schedule an event (wizard, Continue without template) | none | MISSING | EVT-01. Parameters: program, scope, lead minutes, notification toggles |
| Publish an event | none | MISSING | Gate: single event only |
| Read the N-icon notification report | none | MISSING | EVT-05 |
| Download and parse the notification CSV | none | MISSING | Reports > Events > Actions |
| Poll the test mailbox | none | MISSING | Mailbox settings by variable name only |
| Cancel / delete an event | none | MISSING | Needed by TC-20, TC-21 |
| Delete entities listed in qa-auto-records.json | none | MISSING | Cleanup |

Update this table in the same change that adds or alters a helper.
