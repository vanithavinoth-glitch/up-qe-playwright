# CL-EVT-01: Schedule an event (with or without a template) and view the Events tab in the classic UI

| Field | Value |
|---|---|
| ID | CL-EVT-01 |
| Status | proposed |
| FlexPlus counterpart | [EVT-01](../../journeys/evt-01-standard-dr.md) (read-only) |
| Variant | Classic Flex UI (UI only; no API named in the sources). Two sub-variants: from an existing event template, or without a template. |
| Confidence | Medium (step lists are summaries; the field-by-field screens are not in these extractions; ordering is stated only as step lists) |

## Purpose

Schedule a demand-response event in a program, then follow it in the program's Events tab. Sources: [events_droms](../../../extracted/src/xmlsrc/prog/droms/events/events_droms.dita.json) (Events tab), [schedule](../../../extracted/src/xmlsrc/prog/droms/events/schedule.dita.json) (scheduling), [events/_index](../../../extracted/src/xmlsrc/prog/droms/events/_index.dita.json) (section index; body empty, no procedure). Ad hoc events are in [CL-EVT-02](cl-evt-02-ad-hoc-event.md); post-event actions in [CL-EVT-03](cl-evt-03-post-event-reporting.md); the notification messaging templates in [CL-EVT-04](cl-evt-04-messaging-tab.md).

## Preconditions

- A program exists (implied, medium) — events_droms: «From the Programs tab, click any listed program to display the» Events tab. Create it per [CL-S-03](cl-s-03-create-program.md).
- Sub-variant A (with template): an event template created in classic Flex. Stated, high. Quote: «make sure event templates are created within the classic Flex UI.» — [schedule](../../../extracted/src/xmlsrc/prog/droms/events/schedule.dita.json). How to create a template: not documented in these sources.
- Sub-variant B (without template), optional program constraints, stated: to enable group-based dispatch, or resource add/remove in an event, update the program first. Quote: «The Add/Remove Resources option isn't enabled by default.» — schedule. The exact program page and field names beyond the constraint text: not documented in these extractions.
- If program resources were changed: «wait for at least 5 minutes before scheduling a new event.» — schedule.
- Role permitted to schedule events: not documented.
- Resources subscribed to the program ([CL-S-04](cl-s-04-subscribe-resources.md)): not stated in these topics; implied only.

## Ordered steps — A: from a template (stated in schedule)

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Open the program and choose Schedule Event | Programs > Program > Events > Schedule Event | [schedule](../../../extracted/src/xmlsrc/prog/droms/events/schedule.dita.json) |
| 2 | Select a template | same | not documented beyond the step name |
| 3 | Adjust event and notification timing | same | not documented beyond the step name |
| 4 | Select resources, when enabled | same | resource selection is disabled when dispatch granularity is Entire Program (schedule constraint) |
| 5 | Configure storage, notifications and reason, as applicable | same | not documented beyond the step name |
| 6 | Review details, then Dispatch | same | «click Dispatch to schedule the event.» |

## Ordered steps — B: without a template (stated in schedule)

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Open the program and choose Create New Event | Programs > Program > Schedule Event > Create New Event | [schedule](../../../extracted/src/xmlsrc/prog/droms/events/schedule.dita.json) |
| 2 | Set event date, start and end | same | not documented beyond the step name |
| 3 | Configure storage control, reason and the mandatory setting, as applicable | same | «This option is supported only if the device protocol of the battery is AutoGrid Message Bus» (storage control) |
| 4 | Select target groups or resources | same | not documented beyond the step name |
| 5 | Configure notifications and dispatch strategy | same | not documented beyond the step name |
| 6 | Review on the confirmation page and click Dispatch | same | «review the details, and then click Dispatch.» |

The order of steps within each list is as extracted from the topic; the topic is not shown here to number them on screen. Whether steps 2-5 may be done in a different order: not documented.

## Following the event: Events tab (stated in events_droms)

| # | Step | Source and quote |
|---|---|---|
| 1 | From Programs, click the program to open its Events tab | «From the Programs tab, click any listed program to display the» (events_droms) |
| 2 | Review the Active (green), Pending (yellow), Idle (blue) and Past (gray) sections | extracted rule: status determines the colour-coded section |
| 3 | Click an event link to see its results report | «Click the link for any listed event to see a report of that event's results.» |
| 4 | Sort by date/time column arrows | «Click the arrows next to the date/time columns to sort listings by ascending (1-9) or descending (9-1) order» |

Past-events actions (Export, tool icon) are in [CL-EVT-03](cl-evt-03-post-event-reporting.md).

## Outcomes and checks

- Dispatch schedules the event (schedule quote above); a confirmation page precedes Dispatch in sub-variant B.
- Participants are notified automatically at the scheduled notification time: «Flex notifies program participants automatically at the scheduled notification time within the program time zone» — events_droms.
- «Its color code on the Dashboard changes to reflect its event status.» — events_droms.
- «Flex keeps a record of past events and the actual load-reduction achieved.» — events_droms.
- What the user sees immediately after Dispatch (which section, any banner): not documented.

## Constraints

- Event duration must remain within the program's event window (schedule constraint, extracted).
- Resource selection is disabled when dispatch granularity is Entire Program (schedule).
- Resource add/remove in an event requires Individual Resources dispatch granularity plus Add/Remove Resources in Event = Yes; group dispatch requires Non-overlapping Groups or Individual Resources (schedule).
- Fully charge / fully discharge storage modes are supported only for AutoGrid Message Bus batteries; changing between target-power and charge/discharge modes while rescheduling is restricted (schedule).
- Status-dependent changes (events_droms, extracted): Active events can modify End Date/Time or be cancelled; Pending events can modify Start and End Date/Time or be cancelled; Idle events can modify Notification, Start and End Date/Time, or be deleted. A Program Manager can delete a scheduled event only until the notification time; afterwards cancel or reschedule. Deleted events have no load-reduction data; events cancelled after becoming active have actual performance data.
- Modification Date/Time sorts in ascending order only (events_droms).
- Target Resources column is hidden when the program cannot target resources or groups (events_droms).

## API / CSV parallels

None named in the classic event topics. FlexPlus EVT-01 and EVT-06 describe an event API; whether it applies to classic programs is not documented.

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic | FlexPlus (EVT-01 page) |
|---|---|---|
| Entry | `Programs > Program > Events > Schedule Event` (A) or `Programs > Program > Schedule Event > Create New Event` (B) | Per the EVT-01 page: FlexPlus event scheduling, with or without a template |
| Template | Templates must be created in classic Flex | Template origin not stated here; see EVT-01 |
| Final action | Dispatch (after a confirmation page in B) | See EVT-01 |
| Device-specific control strategy | Not covered in these topics | EVT-01 lists per-device Control Strategy screens and model-specific dispatch limits |
| Wait after resource change | 5 minutes (schedule) | EVT-01 lists model-specific waits (for example Google Nest, 5 minutes after adding a device) |

Whether the two UIs share one event engine, and whether a classic-created template is usable in FlexPlus: not documented; not resolved.

## Conflicts recorded (not resolved)

- Pending definition: events_droms describes Pending events as ones for which Flex has already sent notifications and dispatch signals; the shared event-stages snippet conref'd by postevent describes Pending as having no notifications sent yet. See CLQ-301.
- Column name «Target Resources» in events_droms versus «Targeted Resources» in event_reporting and postevent. See CLQ-302.

## Open questions

CLQ-301 to CLQ-306 in [gaps-section-3.md](../gaps-section-3.md). Also: the UI steps for modifying, cancelling, deleting or rescheduling an event from the tab are not documented; whether Idle events can be cancelled is not stated.
