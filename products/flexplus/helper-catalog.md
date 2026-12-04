# Helper catalog (reuse before you explore or write) - Python (`py/helpers/`)

Rule: before exploring the UI or writing any step in a spec, look here. If a helper exists, import it. If a step is missing, explore and implement **only that step**, add it to `py/helpers/`, then add a row here in the same change. Never copy steps into a spec. The TypeScript helpers (`e2e/helpers/`, catalog in `helper-catalog.typescript.md`) are the reference for porting: port a helper only when a case needs it.

| Capability | Helper (file) | Status | Journey / notes |
|---|---|---|---|
| Sign in (once per session) | `auth_context`, `page` fixtures (`py/conftest.py`), `ensure_flexplus_session` (`auth.py`) | READY | Do not write login code in specs. One anchor tab stays open; each test gets a new tab |
| Unauthenticated page for login tests | `fresh_page` fixture (`py/conftest.py`) | READY | Separate context |
| Open a route and wait for landmark | `open_route` (`flexplus.py`) | READY | Routes without `#` |
| Build app / route URL | `app_url`, `route_url` (`flexplus.py`) | READY | Prefer `open_route` in specs |
| Find visible text; open the nav | `visible_text`, `open_nav` (`flexplus.py`) | READY | |
| Assert texts / any locator visible | `expect_texts_visible`, `expect_any_visible` (`flexplus.py`) | READY | |
| Build a unique `QA_AUTO_` name | `qa_name` (`flexplus.py`) | READY | |
| Log in through the UI | `login` (`flexplus.py`) | READY | Used by the session fixture only |
| Record created entity | `record_created` (`records.py`) | READY | Cleanup deletes only these |
| OAuth token for the REST API | `get_oauth_token`, `api_base_url` (`auth.py`) | UNVERIFIED | Needs env names `FLEX_API_BASE_URL`, `FLEX_CLIENT_ID`, `FLEX_CLIENT_SECRET` in `.env` (not present yet) |
| REST client | `FlexApi` fixture `api_client` (`flex_api.py`) | UNVERIFIED | Methods below; paths from the KG, request bodies not yet exercised live |
| Create account / service point / program / device / subscription / group via API | `create_account`, `create_service_point`, `create_program`, `create_device`, `subscribe_resource`, `create_group` (`flex_api.py`) | UNVERIFIED | S-01, S-03, S-04, SET-02. Caller supplies the body |
| Post mock telemetry; read event and participation report via API | `post_mock_telemetry`, `get_event_details`, `get_participation_report` (`flex_api.py`) | UNVERIFIED | S-06, EVT-06, MM-03 |
| Create a program through the UI | `create_program_ui(page, label, program_type?)`, `open_add_program`, `fill_program`, `dialog` (`data.py`) | READY | S-03. `program_type` is the exact Program type menu option, default `'DR - Time of Use'`. Verified live (C9075739 passes, 24 s). Waits for network idle inside the helper (tenant fact: Add before idle leaves the dialog on Retry); specs must not |
| Wizard helpers (account, service point, device, schedule event, read event dialog and table count) | `createAccountWithContact`, `createServicePoint`, `createSmartMeterDevice`, `scheduleEventWithNotification`, `readEventDetail`, `readEventTableCount` (TypeScript, `e2e/helpers/`) | NOT_PORTED | Port on demand; see `helper-catalog.typescript.md` |

A helper is READY only after it ran against the tenant; UNVERIFIED helpers must not be relied on until a live call has passed.
