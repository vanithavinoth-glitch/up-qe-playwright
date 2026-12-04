# Helper catalog (reuse before you explore or write) - Python (`framework/`)

Rule: before exploring the UI or writing any step in a spec, look here. If a helper exists, import it. If a step is missing, explore and implement **only that step**, add it to `framework/`, then add a row here in the same change. Never copy steps into a spec. The TypeScript helpers (`e2e/helpers/`, catalog in `helper-catalog.typescript.md`) are the reference for porting: port a helper only when a case needs it.

| Capability | Helper (file) | Status | Journey / notes |
|---|---|---|---|
| Sign in (once per session) | `auth_context`, `page` fixtures (`tests/ui/flexplus/conftest.py`), `FlexPlusPage.login` | READY | Do not write login code in tests. One anchor tab stays open; each test gets a new tab. Tests need `pytestmark = pytest.mark.asyncio(loop_scope="session")` |
| Unauthenticated page for login tests | `fresh_page` fixture (`conftest.py`) | READY | Separate context |
| Open a route and wait for landmark | `FlexPlusPage.open_route` (`framework/pages/flexplus_page.py`) | READY | Routes without `#` |
| Build app / route URL | `app_url`, `route_url`, `clean_route` (`flexplus_page.py`) | READY | Prefer `open_route` in tests |
| Find visible text; open the nav | `visible_text`, `open_nav` (`flexplus_page.py`) | READY | |
| Assert texts / any locator visible | `expect_texts_visible`, `expect_any_visible` (`flexplus_page.py`) | READY | |
| Build a unique `QA_AUTO_` name | `qa_name` (`flexplus_page.py`) | READY | |
| Record created entity | `record_created` (`framework/utils/records.py`) | READY | Cleanup deletes only these |
| Create a program through the UI | `ProgramsPage.create_program`, `open_add_program`, `fill_program`, `dialog` (`framework/pages/programs_page.py`) | READY | S-03. `program_type` is the exact Program type menu option, default `'DR - Time of Use'`. Verified live (C9075739). Waits for network idle inside the helper (tenant fact: Add before idle leaves the dialog on Retry); tests must not |
| OAuth token for the REST API | `get_oauth_token`, `api_base_url` (`framework/utils/flex_auth.py`) | UNVERIFIED | Needs env names `FLEX_API_BASE_URL`, `FLEX_CLIENT_ID`, `FLEX_CLIENT_SECRET` in `.env` (not present yet) |
| REST client | `FlexApi` (`framework/utils/flex_api.py`) | UNVERIFIED | Paths from the KG, request bodies not yet exercised live |
| Create account / service point / program / device / subscription / group via API | `create_account`, `create_service_point`, `create_program`, `create_device`, `subscribe_resource`, `create_group` (`flex_api.py`) | UNVERIFIED | S-01, S-03, S-04, SET-02. Caller supplies the body |
| Post mock telemetry; read event and participation report via API | `post_mock_telemetry`, `get_event_details`, `get_participation_report` (`flex_api.py`) | UNVERIFIED | S-06, EVT-06, MM-03 |
| Wizard helpers (account, service point, device, schedule event, read event dialog and table count) | `createAccountWithContact`, `createServicePoint`, `createSmartMeterDevice`, `scheduleEventWithNotification`, `readEventDetail`, `readEventTableCount` (TypeScript, `e2e/helpers/`) | NOT_PORTED | Port on demand as page objects; see `helper-catalog.typescript.md` |

A helper is READY only after it ran against the tenant; UNVERIFIED helpers must not be relied on until a live call has passed.
