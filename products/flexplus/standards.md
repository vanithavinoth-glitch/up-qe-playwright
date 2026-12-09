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
- The FlexPlus facts, selectors, timing and scheduling rules below were first verified with the TypeScript suite and apply unchanged. The legacy TypeScript rules are in `standards.typescript.md`.

## FlexPlus Spec Generation Rules (MANDATORY for generator and healer)
Reference implementation: `framework/pages/flexplus_page.py`, `tests/ui/flexplus/conftest.py`, `tests/ui/flexplus/test_navigation_dashboard.py`. Copy that pattern. The previous TypeScript version of these rules is kept in `standards.typescript.md` (legacy reference only).

### Required structure
- FlexPlus specs live in `tests/ui/flexplus/test_<module>.py`, ONE file per module (Navigation, Programs, Resources, Energy markets, Reports, Messaging, Tools, Tenant). Never create one big file with an `if id == ...` dispatcher.
- Use the `page` and `fresh_page` fixtures from `tests/ui/flexplus/conftest.py` (one login per session, every test gets its own new tab) and `from playwright.async_api import expect`.
- Import `FlexPlusPage` helpers (`open_route`, `expect_texts_visible`, `expect_any_visible`, `qa_name`) from `framework.pages.flexplus_page`. NEVER write your own login, URL-building or navigation code.
- Routes are passed WITHOUT `#`, e.g. `open_route(page, '/pages/programs')`. NEVER build hash URLs by hand (`'/#/...'` produces a broken `#/#/...` URL).
- One test per TestRail case, carrying `@pytest.mark.testrail("C<id>")`. Every case must have a real implementation: no placeholder branches, no `raise NotImplementedError`.

### Banned patterns
- `locator.count()` inside an assertion (it does not wait). Use `await expect(locator).to_be_visible()`, `to_have_count()`, or `expect_any_visible(...)`.
- Navigation tests that only assert the URL. Always also assert rendered content (a heading or landmark) via `open_route`.
- A `page` or logged-in state shared across tests, or ordering tests to hide dependencies.
- `pytest.mark.skip/skipif/xfail` and `pytest.skip()` for a case that is meant to run. If a case is genuinely blocked by an application bug, record it as BLOCKED in the case brief with the bug/reason and a saved snapshot. Missing fixtures are NOT a reason to skip: create the data in the test using `qa_name('...')`.
- `time.sleep`, `wait_for_timeout` and fixed sleeps. Use web-first assertions.
- Closing the login tab. FlexPlus ends the server session when the logged-in tab closes; the session fixtures keep it open.

### Selectors
- Use only selectors observed in `user_journeys.json` or a live playwright-cli snapshot. Do not guess role/name/text.
- If a selector was not observed, open the page with playwright-cli and record it before writing the test.

### Environment facts
- QA tenant allows one stable logged-in session: run one worker (no xdist).
- The QA host may briefly return `503 Service Temporarily Unavailable`; a blank page with an nginx 503 is an environment blip, not a locator bug. Re-run before healing.
- Run the FlexPlus suite with `.venv/bin/pytest tests/ui/flexplus` (see `product.json` > `commands`).
- FlexPlus UI facts (verified live): the primary nav (Dashboard, Monitoring, Programs, Resources, Energy markets, Reports, Messaging) is collapsed behind the hamburger button; call `open_nav(page)` before asserting nav links. The VPP dashboard has buttons (Market products, Events List, Chart layers, Refresh, Export to CSV) and NO combobox. Many elements expose `data-testid`; prefer them when role/name is ambiguous.
- Text such as "Service points" also exists in hidden nav dropdowns. Use `visible_text(page, text)` (or `.filter(visible=True)`) instead of `get_by_text(text).first`.
- Login: see the docstring of `tests/ui/flexplus/conftest.py` (fixture login, never storage state, never close the first tab, login-page tests use the separate unauthenticated `fresh_page` context).
- Run state: `.qa-memory/working/case-coverage.json` is the source of truth for which approved cases are implemented/passing. Legacy results are archived in `.qa-pipeline/archive/` and must not be used for healing.
- FlexPlus dropdowns (e.g. Program type, Time Zone) are plain `button` elements, not `<select>`/combobox: click `get_by_role('button', name=<current text>)` and read/choose from the opened menu. Never mark a case blocked because a fixture value is missing; choose from the dropdown. A case may only be marked BLOCKED with a saved snapshot as evidence.
- Add Program (and similar dialogs): `ProgramsPage.open_add_program` waits for network idle BEFORE clicking Add (the only place that may). Clicking too early shows 'configuring program types - please try again / Retry' instead of the form. The form has no client-side validation: invalid submits are rejected by the server with an 'Add resource failed' panel (buttons Cancel/Back). Verified form data: `user_journeys.json` > Programs > forms.
- Creation dialogs (Add Account / market product / Droop Curve / Custom Attribute): no client-side validation; empty Submit shows an 'Add resource failed' panel with a 400 (buttons Back/Cancel). Close dropdown menus by clicking the row label, never Escape (Escape closes the dialog). Menu option labels can differ from the collapsed value (e.g. 'Dynamic Frequency Response' vs 'DYNAMIC_FREQUENCY_RESPONSE'). Add template is 2 steps: pick a type row, then Continue (disabled until selected). Full verified locators/options: `user_journeys.json` forms.
- Test data: never depend on `QA_*` environment variables or on another test having run. Create what a test needs with page-object helpers (e.g. `ProgramsPage.create_program`), which name records `QA_AUTO_<timestamp>_<label>` via `qa_name` and log them with `record_created` (`framework/utils/records.py`) to `.qa-memory/working/qa-auto-records.json`. Cleanup may only delete records listed there. `spec-readiness-reviewer` must mark a case READY before generation.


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
- **Device Dispatch Feedback:** on `qe-test`, synthetic QA_AUTO_* OpenADR devices (OADR / OpenADR) with no external VTN/VEN simulator attached legitimately show "Error loading feedback" on Device Details > Dispatch Feedback because `GET /api/fer/status/<device_id>` returns HTTP 404 until a field client reports feedback. This is NOT a test failure or platform bug. For platform-only dispatch tests (such as TC-01): record `dispatch_feedback_state: "error_loading_feedback"`, verify event targeting on Device Details > Events instead, and reserve live VTN feedback assertions for simulator-backed cases (such as TC-46).

## Device Model & Dispatch Eligibility Constraints (verified in TC-01, 2026-12-08/09; read before building any fixture)
Dispatch targets are resolved from the program's primary subscription AND the program's `Enabled device models` setting. A device whose model is not enabled on the program is not an eligible target.
- **Zero-signal / telemetry-only cases (`TC-01`, `TC-03` BDR, `TC-16`):** enroll Service Point + Smart Meter only (primary subscription) with `Enabled device models: None`. Never attach a secondary OpenADR device or a controllable connector device while `Enabled device models` is `None`: it makes the `GROUP` and `RESOURCE` dispatch resolvers return 0 targets (event shows `Targeted resources: 0`).
- **Controllable device cases (`TC-02`, `TC-04`, `TC-43`, `TC-44`, `TC-45`, `TC-47`):** attach the matching controllable device models (e.g. SolarEdge, Enphase, FranklinWH) and enable the corresponding Device Model / Control Strategy (e.g. charge/discharge) on the program. These cases need connector mock telemetry, so they stay at layer L1+/L2 until the connectors team provides it.
- **OpenADR-specific cases (`TC-46`, `TC-50`):** attach OpenADR VEN devices only when the case explicitly tests OpenADR payload/dispatch behaviour, and only with the OpenADR device model enabled on the program. Synthetic OADR devices show "Error loading feedback" (see Device Dispatch Feedback above).
- **Out of scope for FlexPlus runs:** the DROMS-only Tesla Passive Dispatch cases (Cases 1-3: passive daily events, auto Dispatch Group ID) are excluded. They are available only in the DROMS UI. Never plan, explore or generate them for this product.
