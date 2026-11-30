# TC-01 (Scheduled Dispatch, DLC) — questions for SME

**Scope:** platform FlexPlus, environment qe-test (the production environments listed in the test-case sheet are not used).

**Why we are asking:** We are automating TC-01 end to end on FlexPlus with dummy data only (QA-prefixed accounts, devices, program and group; nothing real is touched). A read-only look at the QE tenant found no event-creation control for our test user, so the test cannot start. The docs do not say which role or flag controls this, and they do not describe where per-resource dispatch status can be seen. Short answers are fine.

**What the test checks (for context):** for a DLC program, an event scheduled with no notifications must (A) dispatch every resource resolved at the primary-subscription level exactly once, (B) dispatch no resource outside the target scope, and (C) send no notification. It runs twice: dispatch to the entire program, and dispatch to a group. Device receipt is out of scope; we verify only that FlexPlus dispatched to each targeted resource.

## Blockers: the test cannot start without these

1. **Scheduling access.** In the QE tenant, which role or feature flag shows the Schedule/Create Event wizard in FlexPlus? Who can enable it for our test user?
2. **Test tenant and user.** TC-01 in the test-case sheet covers six tenants (Ameren Missouri, CLP Hong Kong, Eversource, Hydro One myEnergy Rewards, Puget Sound Energy, Sonoma Clean Power). Which of them does qe-test mirror? Does qe-test have event scheduling, groups, event templates and program creation enabled for our test user? If not, can we get a user or tenant that does?
3. **Templates.** Is an event template required to schedule an event? If it is optional, where does the "without template" path appear in the UI?

## Needed to verify the results

4. **Per-resource dispatch status.** After Publish, which screen shows which resources were dispatched and the status of each? Does any view show a dispatch count or history, so we can confirm "exactly once"?
5. **Event stage after Publish.** Is it Scheduled, Pending or Draft? At which stage does dispatch happen?
6. **Notifications.** Where do we see whether a notification was sent for an event? Does the event notification report show an empty result when none were sent?

## Needed to build the dummy data

7. **Test devices.** Are there existing test devices we can use? Can a virtual device be subscribed to a DLC program and dispatched from it?
8. **Group dispatch.** Does GROUP dispatch target only group members with an active program subscription? What happens to a member who is not subscribed?

## Needed because we start the event 1 minute ahead

9. **Lead time.** What is the program's minimum lead time? Is an event starting within 15 minutes treated as Immediate? Do notifications behave differently for short-lead events?

## Fallback if the wizard stays unavailable

10. **Events API.** What does `POST /api/operations/v1/events` do: create a draft, schedule, publish or dispatch? What does `utility_program_uid` reference, and what permissions does it need?

**If time allows for only three:** questions 1, 4 and 9.
