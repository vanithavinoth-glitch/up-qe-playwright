# TC-03 gaps: what the documentation says

Source run: `tc-03-report.md` (RUN-20261127-134557, PASS WITH GAPS: D1 PASS; A1, A2, B1, C1 NOT VERIFIED).
Status of everything below: **doc-derived, not SME-confirmed, not yet checked on qe-test.** Paths are under `documentation/src/xmlsrc/`.

## 1. A1 / B1: where the notification records are (the main gap)

The run did not find the notification report. The docs describe two routes, and the run's note ("Messaging page showed message templates, not recipient records") matches the docs: Messaging is templates only.

| Route | Steps (as documented) | What it shows | Source |
|---|---|---|---|
| **In-app window** | DR Management dashboard > Events section > find the event > **View/Report** column > click the **N** icon > "Event Notification Report" window | Delivery status of each notification to each recipient, color-coded | `events/standard_events/events_inv.dita` (topic `notif`, lines ~137 and ~156-165) |
| **CSV download** | **Reports > Events** > event row > **Actions** (three dots) > **Download CSV** > "Download event reports" window > **Notifications** row > **Download** | Per resource: Resource Identifier, Account Name, Account Identifier, Notification Method (email or SMS), Contact Number, Event Identifier, Notification Reason, Status, Last Update, Time Zone | `measure_analyze/event_reports/event_notification.dita` |

Consequence for the assertions:
- **A1** (each enrolled account notified): check that the report lists the 3 enrolled resources/accounts.
- **B1** (X_OUT not notified): check that X_OUT's Resource Identifier and Account Identifier are absent.
- The CSV is a file, so it can be parsed by the spec instead of read from a screenshot.
- Use the **N icon in the Events table** first. It was not mentioned in the run; the run looked at the event report and event details.

## 2. Likely reason no notification was produced (hypothesis, verify)

The event showed "notification time `-`" and was published 98 seconds before start. The docs say:
- All event notifications are **disabled by default** and must be enabled per type (`events/standard_events/schedule_fp.dita`). The run enabled Event Notification, so that was done.
- Programs have **Minimum Notification Window** ("event notifications can't be sent any later than N minutes before the event starts") and **Maximum Notification Window** ("can't be sent any sooner than N minutes before") (`dr-mgmt/gs-bdr.dita`). Defaults are not stated in the pages I read.
- If the program's minimum window is larger than the 98-second lead, the notification may not be scheduled at all. That would explain `-`.

**Update (from the test owner):** the minimum time is believed to be **15 minutes**. This matches the workbook, where TC-05 treats events created within 15 minutes of start as "Immediate (<=15 min lead)". Not yet confirmed whether the 15 minutes is the program's Minimum Notification Window or a minimum scheduling lead; confirm on qe-test. If it is the notification window, a 98-second lead was below it, which fits `-` as the notification time.

**This is an inference from documented rules, not a documented behavior.** To test it: read the BDR program's Minimum/Maximum Notification Window on qe-test, then schedule an event whose lead exceeds the minimum window. If the notification time then appears, the 1-minute shortcut is what blocked A1/B1, not a missing report.

## 3. C1: no device control signal

- On the Control Strategy step, "Some devices such as smart meters don't offer any input fields for Flex users ... you may see the **No device model found** message" (`schedule_fp.dita`). So the message the run saw is **documented and expected for smart meters**.
- For BDR programs, "any inputs provided on the Dispatch Strategy screen have little effect on the actual event," because participants control their own devices against Flex notifications (`dr-mgmt/gs-bdr.dita`).
- This supports the expectation, but it is **not UI evidence that no signal was issued.** C1 should be reported as "documented expectation, not observable in the UI," and stay NOT VERIFIED unless a per-device view is found.

## 4. D1: no dispatch feedback

- The Dispatch feedback tool shows the dispatch status of devices in an event (`measure_analyze/event_reports/dispatch_feedback.dita`).
- "No dispatch feedback found" is consistent with TC-03's expectation (smart meters are not connectors). It is a weak positive: it would also appear for an event with no dispatch yet. The run's D1 PASS should carry that caveat.

## 5. A2: notification content

- Content depends on the message template and clips (e.g. `[Contact First Name]`, `[Event Start Time]`) filled from Flex data (`events/event_config/messaging_tab.dita`). The preview (i icon, next to the template dropdown in the wizard) shows the template, not the rendered message for a recipient.
- Rendered content per recipient is not documented as visible in the report. A2 stays NOT VERIFIED unless the QE team knows a view.

## 6. Other corrections from the report

- **DLC is offered on qe-test**, contrary to the earlier preflight note. TC-01's on-hold reason (no DLC type) no longer holds; the earlier "no event-creation control" finding is also answered by the documented path below.
- **Scheduling path observed:** Dashboard > DR Management > Programs > select program > Schedule event > Continue without template. The docs describe the wizard steps (`schedule_fp.dita`); this entry point is new and should go into `environment_record` / journey EVT-01.
- **Event stages** (`_dita_resources/event_snippets.dita`): Draft, Idle (scheduled, no notifications sent yet), Pending, Active (starts at the start time), Completed, Canceled, Deleted. The run's "Active" at the 10-minute check is consistent with a 1-minute lead. This also answers plan open item 5 (stage after Publish): after publishing, expect Idle or Pending until start.
- **Smart-meter and wizard facts in the report are consistent with the docs:** "Event start" notification and "Default" message template; no delivery-channel selector shown. Channels come from the **contact's preferences** and the template's Email/SMS/Voice sections (`messaging_tab.dita`), not from a wizard control. That is why the run found no channel selector. Contact preferences are set on the account contact (`accounts/manage_contact.dita`).

## 7. Open after this pass (needs SME or the live app)

1. Does the N icon exist in the Events table on qe-test, and does it list the 3 recipients? (live app)
2. What are the BDR program's Minimum and Maximum Notification Window values on qe-test? (live app)
3. Do notifications get skipped, or sent late, when the lead is shorter than the minimum window? (SME)
4. Is there any per-device or per-resource view that proves no control signal was issued? (SME)
5. Is "Event Notification" the same trigger as "event start", or are they separate? Conflict recorded in `tc-17-notification-trigger-matrix.md` and unresolved.

## 8. Suggested change to the TC-03 plan

- Replace open item 2 ("which view shows who was notified") with the two routes in section 1.
- Add a step to check the program's Minimum/Maximum Notification Window in preflight and set the event lead above it. Record this as a deviation from the 1-minute shortcut.
- Reword C1 to "documented expectation; NOT VERIFIED in UI" unless a view is found.
- Keep the D1 caveat from section 4.
