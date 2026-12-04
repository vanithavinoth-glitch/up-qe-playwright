# Classic gaps and conflicts, section 3 (CL-EVT-01, CL-EVT-02)

All items are proposed questions for the SME. Nothing is resolved here. Rows are taken from the "Conflicts" and "Open questions" sections of the two pages.

| ID | Severity | Question / conflict | Evidence |
|---|---|---|---|
| CLQ-301 | Medium | Conflict: events_droms describes Pending events as ones for which Flex has already sent notifications and dispatch signals; the shared event-stages snippet used by postevent describes Pending as having no notifications sent yet. Which is right? | See the Conflicts section of [CL-EVT-01](journeys/cl-evt-01-create-schedule-event.md) |
| CLQ-302 | Low | Column name differs: «Target Resources» in events_droms versus «Targeted Resources» in event_reporting and postevent. | See [CL-EVT-01](journeys/cl-evt-01-create-schedule-event.md) |
| CLQ-303 | Medium | UI steps for modifying, cancelling, deleting or rescheduling an event from the Events tab are not documented. | Not documented; [CL-EVT-01](journeys/cl-evt-01-create-schedule-event.md) |
| CLQ-304 | Low | Whether Idle events can be cancelled is not stated. | Not documented; [CL-EVT-01](journeys/cl-evt-01-create-schedule-event.md) |
| CLQ-305 | Medium | Whether classic and FlexPlus share one event engine, and whether a classic-created template is usable in FlexPlus, is not documented. | [CL-EVT-01](journeys/cl-evt-01-create-schedule-event.md), differences section |
| CLQ-306 | Low | Device-specific control strategy screens and model-specific waits are covered in FlexPlus EVT-01 but not in the classic topics. | [CL-EVT-01](journeys/cl-evt-01-create-schedule-event.md), differences table |
| CLQ-307 | Medium | Whether classic Flex has a separate ad hoc event procedure (an event created outside the normal schedule) is not documented; the topic covers only an ad hoc notification. | [CL-EVT-02](journeys/cl-evt-02-ad-hoc-event.md) |
| CLQ-308 | Low | Step 6 says changes in "these sections" save a new template, but only the Email Notification section is named. Whether SMS/IVR sections exist is not documented. | [CL-EVT-02](journeys/cl-evt-02-ad-hoc-event.md), extraction note |
| CLQ-309 | Medium | Reschedule and delete steps for an ad hoc notification, and whether one can be rescheduled after its time has passed, are not documented. | [CL-EVT-02](journeys/cl-evt-02-ad-hoc-event.md) |
| CLQ-310 | Low | Whether idle events can receive ad hoc notifications is not stated (the text mentions pending or active only). | «send notifications for the pending or active events until the event ends» (adhoc) |
