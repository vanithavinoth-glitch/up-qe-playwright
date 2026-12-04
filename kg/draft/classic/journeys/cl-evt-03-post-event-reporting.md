# CL-EVT-03: Post-event tasks and event reporting in the classic UI

| Field | Value |
|---|---|
| ID | CL-EVT-03 |
| Status | proposed |
| FlexPlus counterpart | [EVT-05](../../journeys/evt-05-manage-events.md) (manage scheduled and past events; includes event reports and notification reports). Partial match only: EVT-05 has no documented procedure for post-event notifications or for adding or removing resources on past events. Counterpart for those parts: not documented. |
| Variant | Classic Flex UI (UI plus one CSV import path; no API named in the sources) |
| Confidence | High for the numbered UI steps and the Notification Status Report; Medium for report preconditions (mostly implied); Low for report contents (shown only in images) and for canceled events (conflict, see below) |

## Purpose

After an event ends, classic Flex lets a user (a) schedule a post-event notification, (b) add resources to or remove resources from the past event, and (c) view or download reports. Quotes: «You can schedule Flex to send post-event notifications for completed and canceled events» — [postevent](../../../extracted/src/xmlsrc/prog/droms/events/postevent.dita.json); «Flex can report load-shed performance for individual resources and for entire programs.» — [event_reporting](../../../extracted/src/xmlsrc/prog/droms/events/event_reporting.dita.json). Event creation is in [CL-EVT-01](cl-evt-01-create-schedule-event.md); ad hoc notifications are in [CL-EVT-02](cl-evt-02-ad-hoc-event.md); the Messaging tab is in [CL-EVT-04](cl-evt-04-messaging-tab.md).

Not documented: any M&V run steps or settlement steps. The topic is titled "Post-event tasks" but contains neither (CLQ-501).

## Preconditions

- A completed or canceled event under Past Events (stated, medium). Quote: «post-event notifications for completed and canceled events» — postevent. See conflict C1.
- A messaging template available for the post-event notification (implied, medium). Quote: «select a template of your choice» — postevent.
- For adding resources to a past event (stated, high): «At the time of the event, the resource has a primary or secondary subscription to the program from which the event was scheduled.» and «The resource did not participate in an overlapping event.» — postevent.
- For the Download Event Performance CSV (stated, medium): «the Download Event Performance CSV button appears disabled until the M&V jobs are run» — event_reporting.
- For the Notification Status Report (stated, high): «The Notification Status Report option is not available for idle events.» — event_reporting.
- For the targeted resource report (stated, medium): «reports about targeted resources that were included in an event called at the resource level» — event_reporting.
- Role permitted to do these tasks: not documented.

## Ordered steps

### A. Schedule a post-event notification (postevent, steps 1-8)

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Go to the Events tab of a program | Programs > program > Events tab | «Go to the Events tab of a program.» |
| 2 | In Past Events, click the tool icon next to the event, then Schedule Post Event Notification; the window opens with a banner about calculation status | Past Events section | «Scroll down to the Past Events section, click the tool icon next to the event for which you want to send a post-event notification» (sentence continues in the source; rest not quoted) |
| 3 | In the Messaging Template box, select a template | window | «In the Messaging Template box, select a template of your choice.» |
| 4 | Modify the notification time and date, if required | window | «Modify the notification time and date, if required.» |
| 5 | Click Next; a confirmation screen appears | window | «Click Next. The following screen appears:» |
| 6 | Click Preview | confirmation screen | «Click Preview for a preview of the post-event notification message.» |
| 7 | Click Back | preview | «Click Back.» |
| 8 | Click Save | confirmation screen | «Click Save.» |

Whether Preview and Back (steps 6-7) are optional: not documented. Default notification time: not documented.

### B. Add resources to a past event — Flex UI (postevent, steps 1-9)

| # | Step | Source and quote |
|---|---|---|
| 1 | Identify the event | «Identify the event to which you want to add resources.» |
| 2 | Identify the resources | «Identify the resources that you want to add to the past event.» |
| 3 | Check the subscription and no-overlap conditions (see Preconditions) | «Make sure the following conditions are met:» |
| 4 | Go to the program, click the Events tab | «In the Flex UI, go to the program, and then click the Events tab.» |
| 5 | Click the link in the Targeted Resources column; the Targeted Resource for event ID page lists primary resources | «The number in the Targeted Resources column is a link.» |
| 6 | Click Not Targeted | «To add a resource to this past event, click the Not Targeted option. All the non-targeted resources appear.» |
| 7 | Select Include Secondary Resources | «Select the Include Secondary Resources option.» |
| 8 | Select the resource type in the drop-down list; optionally refine with the search field | «Use the drop-down list to select the type of resource that you want to add to the event.» |
| 9 | Select the resources and click Add Resource | «Select the resources that you want to add, and then click Add Resource.» |

Outcome message after Add Resource: not documented.

### C. Add resources to a past event — CSV import (postevent, steps 1-7)

| # | Step | Source and quote |
|---|---|---|
| 1 | Create a new CSV file | «Create a new CSV file in an editor.» |
| 2 | Add the first line version:v3,,, | «Add the following line in the beginning of the file:version:v3,,,.» |
| 3 | Add a header row: type, action, resource_type, resource_identifier, event_identifier | «Add a header row with the following fields in the CSV file:» |
| 4 | Add one data row per resource | «add multiple rows of data, one for each resource that you want to add» |
| 5 | Save with the .CSV extension | «Save the file with the .CSV extension.» |
| 6 | Go to Resources > Manage > Import from CSV; the Upload File window opens | «In the Flex UI, go to Resources, and then click Manage > Import from CSV. The Upload File window opens.» |
| 7 | Browse to the file and click Upload | «Browse to the CSV file that you created, and then click Upload.» |

CSV field values: type = EP; action = add; resource_type = A (accounts), S (service points) or D (devices); resource_identifier = unique resource ID; event_identifier = unique event ID (all required, stated). Quote: «Set this to A for accounts, S for service points, and D for devices.» Format rules are in an xref not defined in the topic: «AutoGrid-standard CSV file format requirements» (CLQ-507).

### D. Remove resources from a past event — Flex UI (postevent, steps 1-7)

| # | Step | Source and quote |
|---|---|---|
| 1-2 | Identify the event and the resources to remove | «Identify the resources that you want to remove from the past event.» |
| 3 | Go to the program, click the Events tab | «In the Flex UI, go to the program, and then click the Events tab.» |
| 4 | Click the link in the Targeted Resources column; a list of primary resources appears | «a list appears showing all the primary resources that the event targeted.» |
| 5 | Select Include Secondary Resources | «Select the Include Secondary Resources option.» |
| 6 | Select the resource type in the drop-down list | «Use the drop-down list to select the type of resource that you want to remove from the event.» |
| 7 | Select the resources and click Drop Resource | «Select the resources that you want to remove, and then click Drop Resource.» |

### E. Remove resources from a past event — CSV import

Same seven steps as C, with action = del and the rows removing resources. Quotes: «action: Set this to del»; «one for each resource that you want to remove» — postevent.

### F. Reports (event_reporting; the source does not say in which order to use them or that any must follow another)

| Report | UI path | Steps (source) | Source and quote |
|---|---|---|---|
| Past events report (CSV) | Events tab > Past Events > Export | Click Export | «Click the Export button in the Past Events section of the Events tab to download a comprehensive CSV file of the listed past events» |
| Program-level event report | Programs > Events tab > event link | 1 Click Programs > Events tab. 2 Locate the event. 3 Click the event link; report displays. 4 Click Back, or Print to PDF. 5 Browser Back. | «Click the link for the event when you locate it.»; «click the Print to PDF button to create a PDF of the report» |
| Targeted resource event report | Events tab > Targeted Resources link > Report | 1 Programs > Events tab. 2 Click the number in Targeted Resources. 3 Select resource type; refine with search. 4 Click the Report link. 5 Back. | «click the Report link to display that report.» |
| View secondary resources | Targeted Resource page | 1 Select Include Secondary Resources. 2 Use the drop-down list. | «Use the drop-down list to see all the service points and devices that participated in the event as secondary resources.» |
| Event performance CSV | Targeted Resource page > Actions > Download Event Performance CSV | Programs > program > Events tab > Targeted Resources link > Actions | «click Actions > Download Event Performance CSV.» |
| Notification status CSV | Targeted Resource page > Actions > Download Notification Status CSV | Same navigation | «click Actions > Download Notification Status CSV.» |
| Notification Status Report | Targeted Resource page > Actions > Notification Status Report | Same navigation, then click a red or green status link, then a contact name | «To drill down further, click the hyperlinked contact name.» |

Targeted resource report options (stated): View with Alternate Baseline Configuration and Set for Event. Quote: «The Targeted Resource report offers two options for viewing other aspects of a resource's event response:». How to choose the alternate baseline: not documented in text.

## Outcomes and checks

- Notification: Job Status values In Progress or Successfully Completed; banner «Post-Event calculations for this event is complete.» when complete. Success message after Save: not documented (the extraction notes only «Click Save.»).
- Add or remove by CSV: «The result of this operation sent by email.» — postevent. Add or remove in the UI: no outcome documented.
- Program-level report: «Flex displays a report of the event.» PDF: «Flex takes a few seconds to export and format the report and then displays it on your screen.»
- Event performance CSV: «A zip file is downloaded, which contains the event performance report in a CSV file.» Fields (22 columns documented, none with required/optional flags) include Participation Status, Actual use (kwh), Baseline use (kwh), Reduction achieved (kWh) and Baseline Method.
- Notification status CSV: «A zip file is automatically downloaded, which contains the notification status CSV file.» Column headers only; no per-column descriptions.
- Notification Status Report colors: yellow = dispatched to the network provider or mail server; green = successful delivery; red = unsuccessful delivery. Lists the email, SMS and voice values under green and red (for example red: Bounce, Dropped, Deferred, Undelivered, Failed, Busy, No answer).
- Past events CSV and program-level report column contents: shown only in images; not documented in text.

## Constraints

- Post-event notification, Job Status In Progress: «Post-Event calculations for this event is not yet complete.» The notification can be scheduled to send on completion, or scheduled anyway.
- Both Job Status cases: «if data has not been ingested, notifications will contain inaccurate values»
- Event performance CSV is regenerated on each M&V run: «The event performance CSV files are generated every time the M&V jobs are run.» M&V jobs can be run on demand: «You can run the M&V jobs on-demand on the M&V portal.» Location of the portal: not documented.
- «You can't download a report for a subset of resources.»
- Secondary resources: «You cannot, however, view any event reports for only the secondary resources.»
- Morning of Adjustment is shown only for an individual device; totals show N/A.
- Set for Event: baseline changes «do not appear in the Program-level Event Report until the daily aggregation job runs»; by default only events from the past 60 days are refreshed.
- Notification Status Report: 100 records per page; opening it for a pending event may give a Status Unavailable error.

## API / CSV parallels

- API: none named in either source.
- CSV: the add and remove CSV imports above (type EP). FlexPlus equivalent: not documented in EVT-05.

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic (this page) | FlexPlus (EVT-05) |
|---|---|---|
| Where past events are listed | Events tab > Past Events section | `Dashboard > DR Management > Events` |
| Event list export | Export button in Past Events: CSV of listed past events | Inventory export: documented |
| Program-level event report | Click event link; Print to PDF available; no stated M&V prerequisite | «The report is generated only after running the M&V calculations for the report.» (EVT-05) |
| Performance CSV | Disabled until M&V jobs run, but may appear enabled with incomplete data | Not documented |
| Notification reports | Notification Status Report and CSV from the Targeted Resource page | Notification reports "where the event state permits" (EVT-05) |
| Post-event notification | Documented (section A) | Not documented in EVT-05 |
| Add or remove resources on a past event | Documented (UI and CSV, sections B-E) | Not documented in EVT-05 |

## Conflicts (recorded, not resolved)

- C1. The intro says post-event notifications work for «completed and canceled events» (postevent), but the extraction notes that the events_droms topic says the tool icon (the entry used in step A2) does not appear for canceled or deleted events. That topic is outside the two sources of this page, so it was not read here. See CLQ-502.
- C2. Download button state: it is disabled until M&V jobs run, yet «the download button may appear enabled even before the subsequent run of the M&V jobs» (event_reporting). See CLQ-503.
- C3. The field table lists «Device Mode» but the sample CSV header shows «Device Model». See CLQ-504.
- C4. Column named «Targeted Resources» here; the extraction says events_droms uses «Target Resources». See CLQ-506.

## Open questions

CLQ-501 to CLQ-510 in [gaps-section-5.md](../gaps-section-5.md).
