# Entity Memory: FlexPlus Login (Sign-in Flow)

Last verified: RUN-20261126-113136 (2026-11-26, 3/3 TestRail cases C9080545–C9080547 PASSED, 0 healing attempts).

## Verified UI facts
Sources: passing tests in `e2e/flexplus/login.spec.ts` + `user_journeys.json` UJ-011 ("Sign in to the dashboard") + implemented helpers (`e2e/helpers/flexplus.ts`, `e2e/helpers/fixtures.ts`).

- **App host:** `appUrl()` enforces QA host `qa-test-flexkiosk.ks.autogridsystems.net` (from `.env` `APP_URL`; value itself never recorded).
- **Sign-in page locators (strict, exact):**
  - Username: `getByRole('textbox', { name: 'Username', exact: true })`
  - Password: `getByRole('textbox', { name: 'Password', exact: true })`
  - Submit: `getByRole('button', { name: 'Log in', exact: true })`
- **Post-login route:** `/#/pages/sched/vpp` (asserted by `login()` URL regex `/#\/pages\/sched\/vpp/`).
- **Dashboard landmark:** visible text **"Market VPP Products"** (exact) — `LANDMARKS['/pages/sched/vpp']` in `e2e/helpers/flexplus.ts`.
- **`openRoute(page, '/pages/sched/vpp')`** asserts both the URL and that the Username textbox has count 0 (no bounce back to login).
- **Wrong password:** submit is denied; user remains on the sign-in page (Username textbox still visible, no dashboard landmark, URL never reaches `#/pages/sched/vpp`).
- **Empty credentials:** access denied the same way; user remains on the sign-in page.

## Unverified (do not assert yet)
- **Error-message wording** for wrong password — `unverified` (UJ-011 `forms[0].validation_messages = []`; tests deliberately assert only "stays on sign-in").
- **Required-field behavior / message** for empty submit — `unverified` (`required = 'unknown'`; Log in button may or may not be disabled when fields are empty — tolerate both).

## Test-design patterns (proven by passing runs)
- **Positive auth cases:** use the authenticated worker fixture `page` from `e2e/helpers/fixtures.ts` (`authContext` logs in once per worker via `login()`; same pattern as `e2e/seed.spec.ts`).
- **Negative auth cases:** always create a fresh unauthenticated context (`browser.newContext()` / page, closed in `finally` — pattern from `e2e/flexplus/authentication.spec.ts`). Do **NOT** use the authenticated fixture or the `login()` helper (it only submits the `.env` password and asserts success).
- **Wrong-password data:** derive at runtime (e.g. real password + suffix); never store or print a secret.

## Environment pitfalls observed (process notes, not UI facts)
- **`.env` can be found scrambled:** in RUN-20261126-113136, `APP_URL` pointed at amazon.in while the real values lived under `APP_URL_X` / `APP_USERNAME_X` / `APP_PASSWORD_X`. Fix by restoring the canonical keys from the `_X` keys — **never print the values**; `.env` is gitignored. Run `scripts/preflight.js` to confirm before any flexplus review/run.
- **`user_journeys.json` can be corrupted/replaced:** restore it from `user_journeys_x.json` and re-run the journeys validator (`validate-journeys OK` confirmed the fix in this run).
