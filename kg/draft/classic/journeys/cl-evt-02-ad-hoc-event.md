# CL-EVT-02: Schedule, reschedule or delete an ad hoc notification for an event in the classic UI

| Field | Value |
|---|---|
| ID | CL-EVT-02 |
| Status | proposed |
| FlexPlus counterpart | None found: a text search of the FlexPlus journey pages (evt-01..evt-09) finds no "ad hoc" notification procedure. Nearest: [EVT-05](../../journeys/evt-05-manage-events.md) (manage events), not equivalent. Counterpart: not documented. |
| Variant | Classic Flex UI (UI only; no API named in the sources) |
| Confidence | High for the create steps (eleven numbered steps quoted); Low for reschedule/delete (no sub-steps documented) |

## Purpose

The source topic documents an **ad hoc notification**, not an ad hoc event: it sends an extra notification for an event that is already scheduled. Quote: «send notifications for the pending or active events until the event ends» — [adhoc](../../../extracted/src/xmlsrc/prog/droms/events/adhoc.dita.json). Because the sources do not describe an "ad hoc event" (an event created outside the normal schedule), this page is about the notification only. Whether classic Flex has a separate ad hoc event procedure: not documented (CLQ-307). Event scheduling itself is in [CL-EVT-01](cl-evt-01-create-schedule-event.md); the Messaging tab is in [CL-EVT-04](cl-evt-04-messaging-tab.md).

## Preconditions

- An already-scheduled event in the pending or active state. Stated, high. Quote: «Identify an already-scheduled event, which is in the pending or active state.» — adhoc.
- At least one messaging template available (implied, medium). Quote: «select an available template» — adhoc. Where templates come from: see [CL-EVT-04](cl-evt-04-messaging-tab.md).
- Role permitted to send ad hoc notifications: not documented.
- Fields (adhoc entity): Messaging template (required: not documented), Email Notification section (optional edits), Notification Date/Time (required: not documented).

## Ordered steps — schedule (stated in adhoc, numbered 1-11 in the source)

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Go to the Events tab of a program | Programs > program > Events tab | «Go to the Events tab of a program.» |
| 2 | Identify an already-scheduled event in the pending or active state | Events tab | «Identify an already-scheduled event, which is in the pending or active state.» |
| 3 | Click the drop-down menu next to the event name | Events tab | «Click the drop-down menu next to the event name.» |
| 4 | Click Schedule Ad-hoc notification; the Schedule Ad-hoc Notification window opens | drop-down menu | «Click Schedule Ad-hoc notification.» |
| 5 | In the Messaging template menu, select an available template | window | «In the Messaging template menu, select an available template.» |
| 6 | Make additional changes in the Email Notification section, if required | window | «Flex saves the changes in the form of a new message template» |
| 7 | Specify notification time and date in the Notification Date/Time section | window | «Specify notification time and date in the» (sentence truncated in the extraction) |
| 8 | Click Next; a confirmation screen appears | window | «Click Next. The following screen appears:» |
| 9 | Click Preview to preview the email message | confirmation screen | «Click Preview for a preview of the email ad-hoc notification message.» |
| 10 | Click Back | preview | «Click Back.» |
| 11 | Click Save; the notification is scheduled | confirmation screen | «Click Save. The ad-hoc notification is scheduled.» |

Steps 9-10 are listed in the source as part of the sequence; whether Preview is required or optional: not documented.

## Ordered steps — reschedule or delete

| # | Step | Source and quote |
|---|---|---|
| 1 | Open the drop-down menu next to the event name for which the notification is scheduled | «you can reschedule or delete the notification from the drop-down menu next to the name of the event» |
| 2 | Choose reschedule or delete | Menu item labels and sub-steps: not documented |

Precondition (stated, high): the notification already exists — «After an ad-hoc notification is scheduled, you can reschedule or delete the notification».

## Outcomes and checks

- «The ad-hoc notification is scheduled.» (step 11).
- Changes made to a template are saved as a new message template, and appear as Ad-hoc Notification templates under the Messaging tab: «saved as Ad-hoc Notification templates under the» (adhoc; sentence truncated in extraction).
- How a user verifies delivery of the notification afterwards: not documented.

## Constraints

- Only pending or active events, until the event ends (adhoc shortdesc, quoted above).
- Preview is email only: «The Preview feature doesn't show a preview of the SMS or IVR message.»

## API / CSV parallels

None named.

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic | FlexPlus |
|---|---|---|
| Ad hoc notification | Documented (above) | No matching procedure found on the FlexPlus journey pages; not documented |
| Entry point | Events tab, drop-down menu next to the event name | Not documented |

## Conflicts

None stated within the source. Note the topic title is «Ad hoc notification»; the request for an "ad hoc event" page is not supported by it (CLQ-307).

## Open questions

CLQ-307 to CLQ-310 in [gaps-section-3.md](../gaps-section-3.md). From the extraction: step 6 says changes in "these sections" save a new template, but only the Email Notification section is named, so whether SMS/IVR sections exist is not documented; reschedule/delete steps and whether a notification can be rescheduled after its time has passed are not documented; whether idle events can receive ad hoc notifications is not stated (text mentions pending or active only).
