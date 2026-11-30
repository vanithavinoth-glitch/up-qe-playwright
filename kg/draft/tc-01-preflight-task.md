# TC-01 Preflight Task (standalone, run first)

**Audience:** the preflight agent, run once by the orchestrator before any other TC-01 agent.
**Parent plan:** [tc-01-automation-plan.md](tc-01-automation-plan.md). Read its sections 0, 1, 4.1 and 9 first.
**Purpose:** confirm the environment is safe and ready, and produce a UI map (`preflight.json`) so later agents do not have to explore the app.

## Rules

1. **Read-only.** Do not create, edit, schedule, publish or delete anything. Open screens and forms, read them, and close them without saving. (Creation is the data-setup agent's job.)
2. **QE test environment only.** Use `APP_URL` from `.env`. If the browser leaves that host, stop and report.
3. **No secrets.** Never write credentials, tokens or real identifiers into output or screenshots.
4. **Report what you see.** If something cannot be found, write `not found` and what you tried. Do not guess selectors or screens.

## Tasks

### P1. Environment and login
- Load `APP_URL`, sign in with the configured test user.
- Record: final host (no path or query), whether login succeeded, the user's visible role or name label if shown (no email).

### P2. Navigation map
- Record the main navigation items and submenus.
- Find and record the route and visible labels for each of: Programs, Accounts, Service points, Devices (including virtual-device option if any), Groups, Event templates, Events (inventory and scheduling wizard), Event notification reports, Device-level or participation reports.
- For each, record URL path or hash route and one stable locator (role plus accessible name, or test id). Prefer `getByRole` and `getByLabel` over CSS.
- Plan assumed `Dashboard > DR Management > Events`. State whether that matches; if not, give the real path.

### P3. Access checks (plan section 4.1, E2 and E3)
For each creation screen (program, account, service point, device, group, event template) and the scheduling wizard, open it and record `available` or `not available / no permission`. Do not submit.
- E3: confirm event templates and groups are available. If not, record it clearly; they may need to be enabled by Uplight Flex Client Success.

### P4. Program and notification settings (E4, E5)
- Open the program-creation form (do not submit). Record the program-type options, and whether a DLC option ("DR - Direct Load Control") exists.
- Record any field showing a minimum lead time or scheduling constraint, and the notification defaults (on or off).
- Open the scheduling wizard with a read-only walk-through and record any lead-time validation text it shows. Do not publish.

### P5. Relative template form
- Open the event-template form and record every field, label and required marker.
- Record exactly how a **relative start** is entered (offset units, field names).
- Record where notification types and channels are set and how to leave them all off.

### P6. Where dispatch status is shown
This is the most important finding. Look at existing events and reports, read only.
- Open an existing event detail. Record which tabs or sections show per-resource status.
- Find any device-level, participation or notification report. Record its location and columns.
- State, for the per-resource status view: does it show **a status only**, or also **a count or history** of dispatches? If no existing event can show this, say so.
- Record the event stages shown in the inventory (for example Scheduled, Pending, Active) and the stage names.

### P7. Test devices
- List devices that look like dedicated test devices (by name or model). Record only counts and model names, not identifiers.
- Record whether the device-creation screen offers a virtual or simulated device, and what fields it needs.
- Record whether a virtual device can be chosen for a DLC program (read the form; do not submit).

## Output: `preflight.json`

```json
{
  "run_id": "",
  "host": "",
  "login_ok": true,
  "decision": "go | no-go",
  "no_go_reasons": [],
  "navigation": { "matches_plan_path": true, "actual_path": "", "routes": { "programs": {"route": "", "locator": ""} } },
  "access": { "program": "", "account": "", "service_point": "", "device": "", "group": "", "template": "", "scheduling": "" },
  "program_settings": { "dlc_option": "", "min_lead_time": "", "notification_default": "" },
  "template_form": { "fields": [], "relative_start_entry": "", "notifications_off_how": "" },
  "dispatch_status_view": { "location": "", "columns": [], "shows_count_or_history": false, "event_stages": [] },
  "devices": { "test_device_count": 0, "models": [], "virtual_option": "", "virtual_usable_for_dlc": "" },
  "not_found": [],
  "screenshots": []
}
```

`decision` is `no-go` only if: the host is not the QE environment, login fails, the user cannot create or schedule, or templates or groups are unavailable. In that case the orchestrator stops and reports `no_go_reasons`. Anything else not found goes into `not_found` and does not stop the run.

## Done when

`preflight.json` exists with every section filled or marked `not found`, and nothing was created or changed in the environment.
