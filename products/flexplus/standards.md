# FlexPlus standards (product-specific; extends .qa-memory/procedural/qa-standards.md)

## Python suite rules (ACTIVE: `language` is `python` in product.json; team standard confirmed with Rohan Datar)
Follow the repo's existing Python framework: asynchronous Playwright, page objects in `framework/pages/`, shared utilities in `framework/utils/`, fixtures in `conftest.py`, Allure decorators (`@allure.feature`). Run from the repo root with the commands in `product.json` > `commands`.
- Tests: `tests/ui/flexplus/test_<module>.py` (UI) and `tests/api/` (API), one file per module, class-based (`class Test<Module>`), `async def test_<slug>(self, page)`. Use `from playwright.async_api import expect`; never the sync API.
- **TestRail id is a marker**: `@pytest.mark.testrail("C<id>")` on every test (several ids allowed). Stages are markers too (`fixture`, `preflight`, `schedule`, `realtime`, `postcheck`, or the case's own, declared in `pytest.ini`). Every case gets one read-only `preflight` test (the preflight rule below applies unchanged).
- Tests using the FlexPlus session fixtures carry `pytestmark = [pytest.mark.asyncio(loop_scope="session"), ...]`; the logged-in session lives on the session event loop.
- Page objects extend `BasePage`; login, URL building and navigation live only in `FlexPlusPage` and the fixtures. Every imported framework name must be a row in `helper-catalog.md`.
- Banned in tests: `time.sleep`, `page.wait_for_timeout`, `wait_for_load_state("networkidle")` (only `ProgramsPage.open_add_program` may), `pytest.mark.skip/skipif/xfail`, `pytest.skip()`, `storage_state`, reading login credentials, hand-built hash routes, `count()` inside `expect`, new `.ts`/`.js` files, the sync API.
- Waits are bounded (fixtures: 60 s actions, 90 s navigation). Never raise them to hide a missing fact. One logged-in session at a time on the tenant; never use a saved storage state.
- Browsers: chromium, firefox and webkit are supported through `--browser`; headless by default, `--headed` to watch. Chromium and Firefox verified against the QA host; WebKit cannot connect from this machine (see lessons).
- The sections below were written for the TypeScript suite; the FlexPlus facts, selectors, timing and scheduling rules apply to both languages. Translate names as `openRoute` -> `FlexPlusPage.open_route`, `expectAnyVisible` -> `expect_any_visible`, and so on.

## FlexPlus Spec Generation Rules (MANDATORY for generator and healer)
Reference implementation: `e2e/helpers/flexplus.ts`, `e2e/helpers/fixtures.ts`, `e2e/flexplus/navigation-dashboard.spec.ts`. Copy that pattern.

### Required structure
- FlexPlus specs live in `e2e/flexplus/<module>.spec.ts`, ONE file per module (Navigation, Programs, Resources, Energy markets, Reports, Messaging, Tools, Tenant). Never create one big file with an `if (id === ...)` dispatcher.
- Import `test` and `expect` from `../helpers/fixtures` (NOT from `@playwright/test`). The fixture logs in once per worker and gives every test its own fresh `page`.
- Import `openRoute`, `expectTextsVisible`, `expectAnyVisible`, `qaName` from `../helpers/flexplus`. NEVER write your own login, URL-building or navigation code.
- Routes are passed WITHOUT `#`, e.g. `openRoute(page, '/pages/programs')`. NEVER build hash URLs by hand (`'/#/...'` produces a broken `#/#/...` URL).
- One test per TestRail case, title prefixed with the TestRail ID. Every case must have a real implementation: no placeholder branches, no `throw new Error('No implementation ...')`.

### Banned patterns
- `locator.count()` inside an assertion (it does not wait). Use `expect(locator).toBeVisible()`, `toHaveCount()`, or `expectAnyVisible(...)`.
- Navigation tests that only assert the URL. Always also assert rendered content (a heading or landmark) via `openRoute`.
- A `page` or logged-in state shared across tests, or `test.describe.configure({ mode: 'serial' })` to hide dependencies.
- `test.skip(true, ...)` for a case that is meant to run. If a case is genuinely blocked by an application bug, use `test.fixme(true, '<bug/reason>')` and list it in `execution-report.json` under `fixme`. Missing fixtures are NOT a reason to skip: create the data in the test using `qaName('...')`.
- `waitForTimeout` and fixed sleeps. Use web-first assertions.
- Closing the login tab. FlexPlus ends the server session when the logged-in tab closes; the fixture keeps it open for the worker.

### Selectors
- Use only selectors observed in `user_journeys.json` or a live playwright-cli snapshot. Do not guess role/name/text.
- If a selector was not observed, open the page with playwright-cli and record it before writing the test.

### Environment facts
- QA tenant allows one stable logged-in session: run with `workers: 1` (already set in `playwright.config.ts`).
- The QA host may briefly return `503 Service Temporarily Unavailable`; a blank page with an nginx 503 is an environment blip, not a locator bug. Re-run before healing.
- Run the FlexPlus suite with `npx playwright test --project=flexplus`.
- FlexPlus UI facts (verified live): the primary nav (Dashboard, Monitoring, Programs, Resources, Energy markets, Reports, Messaging) is collapsed behind the hamburger button; call `openNav(page)` before asserting nav links. The VPP dashboard has buttons (Market products, Events List, Chart layers, Refresh, Export to CSV) and NO combobox. Many elements expose `data-testid`; prefer them when role/name is ambiguous.
- Text such as "Service points" also exists in hidden nav dropdowns. Use `visibleText(page, text)` (or `.filter({ visible: true })`) instead of `getByText(text).first()`.
- Login: see the LOGIN GUIDANCE block in `e2e/seed.spec.ts` (fixture login, never storageState, never close the first tab, login-page tests use a separate unauthenticated context).
- Run state: `.qa-memory/working/case-coverage.json` is the source of truth for which approved cases are implemented/passing. Legacy results are archived in `.qa-pipeline/archive/` and must not be used for healing.
- FlexPlus dropdowns (e.g. Program type, Time Zone) are plain `button` elements, not `<select>`/combobox: click `getByRole('button', { name: <current text> })` and read/choose from the opened menu. Never mark a case blocked because a fixture value is missing; choose from the dropdown. A case may only be marked BLOCKED with a saved snapshot as evidence.
- Add Program (and similar dialogs): after `openRoute`, call `await page.waitForLoadState('networkidle')` BEFORE clicking the Add button. Clicking too early shows 'configuring program types - please try again / Retry' instead of the form. The form has no client-side validation: invalid submits are rejected by the server with an 'Add resource failed' panel (buttons Cancel/Back). Verified form data: `user_journeys.json` > Programs > forms.
- Creation dialogs (Add Account / market product / Droop Curve / Custom Attribute): no client-side validation; empty Submit shows an 'Add resource failed' panel with a 400 (buttons Back/Cancel). Close dropdown menus by clicking the row label, never Escape (Escape closes the dialog). Menu option labels can differ from the collapsed value (e.g. 'Dynamic Frequency Response' vs 'DYNAMIC_FREQUENCY_RESPONSE'). Add template is 2 steps: pick a type row, then Continue (disabled until selected). Full verified locators/options: `user_journeys.json` forms.
- Test data: never depend on `QA_*` environment variables or on another test having run. Create what a test needs with helpers in `e2e/helpers/data.ts` (e.g. `createProgram`), which name records `QA_AUTO_<timestamp>_<label>` and log them to `.qa-memory/working/qa-auto-records.json`. Cleanup may only delete records listed there. `spec-readiness-reviewer` must mark a case READY before generation.


## Scheduling, timing and result-view facts (verified live 2026-12-01; read before planning any timed case)
- **Time zone:** the app shows and validates event times in the PROGRAM time zone (Pacific, GMT-08:00; the corner label says PST), not the machine's. The app's "today" flips at midnight Pacific (13:30 IST). Compute "now" in that zone (`setEventTimeSoon` does).
- **Same-day rule:** an event cannot span midnight in the program time zone ("Validation failed: Events cannot span a day"). `setEventTimeSoon` sets start (default now + 20 min, rounded to 5), end = start + 1 h capped at 11:59 PM, one day. It stops with a clear message if the start would pass midnight: rerun later; do not heal it.
- **Wizard prefill varies:** the prefilled start ranged from ~20 min to ~2.7 h ahead and can cross midnight. Never rely on it; set start and end explicitly. The end does not follow the start, so set start date, start time, end date and end time.
- **Event gap:** a program enforces a minimum gap between events (observed 15 min: "Must have minimum interval of 15 minutes between events in the program"). Several events on one program need distinct, non-overlapping times; a program that already has events from an earlier run must not be reused for new events: build a fresh fixture. Overlap between concurrent events is an open SME question (TC-41).
- **Budget for timed cases:** each event takes start + 1 h. Plan the day: three events need about 4 h of the Pacific day after "now". Avoid running multi-event cases 09:30-13:30 IST (20:00-24:00 Pacific).
- **Result views that do not prove delivery:** the N-icon Event Notification Report can say "No Report found" while the event is Active, and the notification CSV had only a header row in the archived run. Do not use them as the only proof of delivery. Mailbox arrival is manual evidence (no IMAP tooling). A stage can end when the event leaves Idle (Pending/Active/Completed); event results are a separate later stage (about 80 min after publish).
- **Events list:** DR Management > Events and Reports > Events keep their own saved program filter and date range. A new QA_AUTO program is not in the filter; after adding it check that the "N selected programs" count went up (a late page load can reset it). Use a range from today onward ("Next 3 Days"); "One Month" ends at today 00:00 and hides a late-today event. Event status goes Idle -> Pending -> Active -> Completed. The N icon exists only near the notification time.
- **Validation errors:** the wizard shows them as a modal ("Error - ...") or a red banner ("Validation failed: ...") and disables Next. Fail immediately with that text instead of waiting on a disabled button.
- **Fixtures vs events:** build the fixture once per run (`--grep @fixture`, keep entities), then run the timed stage once against it. After any run that published or drafted an event, build a new fixture.
