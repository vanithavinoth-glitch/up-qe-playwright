# Classic gaps, conflicts and SME questions (proposed)

Classic-only. These rows are not part of `../gaps.md` or `../sme-review-list.md`. Conflicts are recorded, never resolved. Row IDs: CLQ-1xx (setup, admin, options, M&V), CLQ-3xx (event scheduling), CLQ-4xx (DR, dispatch), CLQ-5xx (post-event), CLQ-6xx (messaging, flex2020 event). Catalog: [classic-catalog.md](classic-catalog.md).

## Classic gaps: section 1 (setup, resources, admin, program options, M&V)

All rows proposed. Conflicts are recorded, never resolved. "Source" is a topic under `kg/extracted/src/xmlsrc/`.

| ID | Priority | Affected | Source topic | Gap, conflict or SME question |
|---|---|---|---|---|
| CLQ-101 | Medium | CL-S-01 | accounts/*_droms, service_points/*_droms | Which roles may create accounts, service points and groups? Not documented. |
| CLQ-102 | Medium | CL-S-01 | mgrres/grp_res/grp_classic | Classic group procedure vs FlexPlus group topics: differences were not extracted (FlexPlus group topics not re-read). Is the same group model used in both UIs? |
| CLQ-103 | Low | CL-S-01 | mgrres/del_res_droms | Can a resource be deleted from the account/service-point views, or only via Search? Source says only "Search for the resource again". |
| CLQ-104 | Low | CL-S-01 | mgrres/grp_res/grp_classic | Group Refresh shows a "started" message but no completion message. How does a user know it finished? |
| CLQ-105 | Medium | CL-S-03 | prog/droms/_index | The topic mentions a tools menu with Delete and a gear button; are they the same control? What does an "inactive" program mean? |
| CLQ-106 | Medium | CL-S-03 | prog/droms/new_prog | After cloning, which event templates should be reviewed and how? The topic says to review them but gives no steps. |
| CLQ-107 | High | CL-S-04, CL-01 | prog/droms/options/subs_rule | Subscription Rules controls appear only in a screenshot; how are the options set, enabled or disabled? |
| CLQ-108 | Medium | CL-S-04 | prog/droms/options/subs_rule | Account Type table: "Commercial" program row shows N for C&I while "Residential and C&I" shows Y. Intended? Not explained. |
| CLQ-109 | Medium | CL-S-04, CL-02 | prog/droms/program_resources/prog-res-mgmt | Does Delete (removes account from the program) differ from Unsubscribe? Wording is loose. |
| CLQ-110 | High | CL-S-04, CL-SET-02 | uploading/_index | Conflict: classic section names Flex Administrator or Participant and Device Manager roles for CSV upload; FlexPlus section (conref) says users with any role. Also the subscription CSV layout is not in classic topics. Which is correct? |
| CLQ-111 | Medium | CL-SET-02 | devices/*/onboarding | Only googlenest and virtual were read in detail; per-model steps for about 30 other classic onboarding topics were not compared. Confirm the common pattern holds. |
| CLQ-112 | Low | CL-SET-02 | devices/googlenest/onboarding | Conflict: UI sets device_protocol_id to `nest`; API table and example say `Nest`. |
| CLQ-113 | Low | CL-SET-02 | uploading/_index, devices/* | CSV path is worded `Resources > Manage > Import from CSV` in uploading and `Resources > Accounts > Manage > Import from CSV` in device topics. Same menu? |
| CLQ-114 | Low | CL-SET-02 | devices/franklinwh/onboarding | The classic task mentions an API path (`POST /api/v1/custome...`, truncated in the extract). Confirm the path and whether it applies in classic. |
| CLQ-115 | Medium | CL-ADM-01 | flexuiadmin/setting/custatt, flexuiadmin/user/user_permissions | Which roles may create/modify/delete custom attributes? Application Administrator and Participant and Device Manager are named; not resolved. |
| CLQ-116 | Low | CL-ADM-01 | flexuiadmin/setting/custatt | Edit says levels can be "reassigned"; Add says already selected levels cannot be deselected. Can Edit remove a level? |
| CLQ-117 | Medium | CL-ADM-01 | flexuiadmin/setting/custatt | How is an attribute value assigned to an individual resource? CSV column format and Save action not documented. FlexPlus edit/delete steps not documented in this topic. |
| CLQ-118 | High | CL-01 | prog/droms/options/_index, options_access | The Options pages have no stated order. Is there a required or recommended order for configuring them? |
| CLQ-119 | Medium | CL-01 | prog/droms/options/options_access | Does the green check mark save immediately? Roles allowed to edit options: not documented. |
| CLQ-120 | Low | CL-01 | prog/droms/options/gen_options | shortdesc mentions defaults for when events can be dispatched but no such field is listed. Allowed Status values and default for contact auto-assign not documented. |
| CLQ-121 | Low | CL-01 | prog/droms/options/opt | Optimizer run frequency: name, unit, range and steps not documented. |
| CLQ-122 | Low | CL-01 | prog/droms/options/settle_det | Page says Flex does not use settlement determinants; confirm intended use (custom scripts only?). |
| CLQ-123 | Low | CL-01 | prog/droms/options/holidays | Is Regenerate Holidays only usable on the last day of the year? Defaults for non-US countries not documented. |
| CLQ-124 | Medium | CL-01 | prog/droms/options/prog_constr | Section names: third section is headed like the second; which of 24 constraints belong to which section is only in images. Maximum Notification Window wording duplicates event-duration wording. |
| CLQ-125 | Medium | CL-01 | prog/droms/options/* | Menu paths for Settlement Determinants, Utility User Notification, Holidays, Constraints, Subscription Rules not stated. |
| CLQ-126 | Low | CL-02 | prog/droms/program_resources/contactinfo | Step 6 says Approve adds the contact "to the selected account" while the topic is about programs. Required fields (*) not listed; no edit procedure. |
| CLQ-127 | Low | CL-02 | prog/droms/program_resources/prog-res-mgmt | Message Save is described as sending immediately and at scheduled time; are these alternatives? (Messaging tab is covered by K2.) |
| CLQ-128 | Low | CL-02 | prog/droms/program_resources/download_progdata | Actions drop-down labels documented only for Download Contract Status CSV; enrollment, contact and connectivity labels not documented. |
| CLQ-129 | Low | CL-02 | prog/droms/program_resources/download_progdata | Roles, filters and customization extent for downloads not documented; connectivity note refers to a Device Poll Status column that is not in the table. |
| CLQ-130 | Medium | CL-03 | prog/droms/program_resources/contract_info | Conflict with FlexPlus contracts extract: commitment types (Load Shed, Firm Demand, Buy-through Days) vs (Load Shed, Firm Demand Commitment); labels "Committed Load Shed" vs "Commitment Load Shed". Which are correct? |
| CLQ-131 | High | CL-03 | prog/droms/program_resources/contract_info | Classic gates Contract Commitments on Resource Capacity Option = Commitment-Based Shed and baselines/constraints on Uplight Client Support; FlexPlus extract states other gates or none. Do the mechanisms match? |
| CLQ-132 | Medium | CL-03 | prog/droms/program_resources/contract_info | How to reach Commitments, Unavailable Periods and Contract Baseline pages from the contract page is not documented; first-visit page unknown. |
| CLQ-133 | Medium | CL-03 | prog/droms/program_resources/contract_info | Classic has assigned contacts, IVR and Contract Constraints; FlexPlus extract has neither. Is this a real product difference? |
| CLQ-134 | High | CL-04 | flexuiadmin/_index, user_permissions | Are "Flex administrator", "Application Administrator" and "system administrator" the same role? |
| CLQ-135 | Medium | CL-04 | flexuiadmin/user/create_users | SSO note says the "new Flex UI" does not support SSO; does that mean the FlexPlus UI? UI path for SSO setup not documented. |
| CLQ-136 | Low | CL-04 | flexuiadmin/user/create_users | create_users does not describe Save or all fields; user_permissions lists First name, Last name, Email, User name. Same screen? |
| CLQ-137 | Medium | CL-04 | flexuiadmin/user/user_permissions | Resource aggregator and M&V administrator roles are not in the RBAC permission list; where are they assigned? Does Allowed Programs apply to other roles? |
| CLQ-138 | Medium | CL-04 (ADM-03) | flexuiadmin/user/user_permissions | No classic or role source for ADM-03 (notification languages); which roles may set them? Not documented. |
| CLQ-139 | Medium | CL-MM-02 | prog/droms/options/analytics/baselines | Conflict with FlexPlus extract: classic path Program > Options > Analytics Options and Primary toggle + OK icon vs FlexPlus Program > Analytics Profiles > M&V and star icon. |
| CLQ-140 | Medium | CL-MM-02 | prog/droms/options/analytics/mnv_data | Classic M&V Schedule has no enable step; FlexPlus extract records an Enabled field. Differences not resolved. |
| CLQ-141 | Low | CL-MM-02 | prog/droms/options/analytics/baselines | Six default profiles but five methods listed (Custom unmapped); High 8 of 10 vs X Value default 10. |
| CLQ-142 | Low | CL-MM-02 | prog/droms/options/analytics/resource_capacity | Forecast recalculated every 15 minutes vs calculation takes up to five minutes; steerable-asset requirement for Measured Asset Availability not documented. |
| CLQ-143 | Low | CL-MM-02 | prog/droms/options/analytics/mnv_data | Look-back window wording: start is relative to run date, end to the lookback start; example "start 10; end 10" unclear. Roles allowed to view/select baselines (navigate) not documented. |
| CLQ-144 | Low | CL-MM-01 | monitor/monitoring_droms | Refresh interval and where to configure it not documented. |
| CLQ-145 | Medium | CL-MM-01 | monitor/monitoring_droms | Classic `Monitoring > Open menu icon > Dashboards` vs FlexPlus `Monitoring > Advanced Monitoring > Dashboards`: identical dashboards stated only in monitoring.dita ("same graphs and charts"). Also: should CL-MM-01 be a journey or a sub-journey (one procedural topic)? |

Total: 45 rows (CLQ-101 to CLQ-145): High 5, Medium 21, Low 19.

## Classic gaps and conflicts, section 3 (CL-EVT-01, CL-EVT-02)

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

## Classic gaps: section 4 (CLQ-401 onward)

| ID | Severity | Question / conflict | Evidence |
|---|---|---|---|
| CLQ-401 | High | gs-bdr is tagged classic and recommends classic for DR management, but documents only FlexPlus click paths. What is the classic procedure to create a BDR program, holidays and constraints? Conflict recorded, not resolved. | gs-bdr: «it's recommended that the classic Flex UI be used for DR management.» (CL-EVT-06) |
| CLQ-402 | Medium | Which event-related parameters (dispatch granularity, event templates) are set in classic, and on which page, for BDR programs? | gs-bdr: «some program parameters such as dispatch granularity and event templates can't be configured under the Program details section in the FlexPlus UI» |
| CLQ-403 | Medium | What do the General, Subscription and Dispatch program constraints contain for BDR? Only the category names are documented. | gs-bdr open question; Program Constraints task |
| CLQ-404 | Medium | Are programs created in classic and in FlexPlus interchangeable for DLC? | gs-dlc open question |
| CLQ-405 | Low | Which parameter tabs does a DLC program have and what do they set? What post-cloning review is required? | gs-dlc: «Multiple tabs under the program present a set of parameters that can be configured to control how the program works.» |
| CLQ-406 | High | In what order must the flex2020 setup run (program, account, service points, devices, subscription, telemetry)? Only document order exists; dependencies are stated for service points (needs account), devices (needs service points) and subscription (needs resources). | gsflex2020 open question: «the topic gives no explicit statement of order between its sections» |
| CLQ-407 | Medium | Which follow-up procedures need FlexPlus UI, given «Some of the follow-up procedures require the use of the FlexPlus UI.» yet next steps allow either UI? | gsflex2020 intro versus gs-06 |
| CLQ-408 | Medium | Dispatch Granularity option names differ ("Entire program" versus "Entire Program", "Individual Resources", "Non-overlapping Groups"). Which are correct? | gsflex2020 gs-02c and gs-02d |
| CLQ-409 | Medium | Who performs create resources, add to program and provide data sets? Is a role beyond administrator needed? Which device types support Dispatch Control Method POWER_SCHEDULE_CONTROL? | gsflex2020 actor note; «Flex can create power schedules only for a subset of supported device types.» |
| CLQ-410 | Low | Does Local Bill Optimization need Demand Charge Management or Time-of-Use flags on service points? Parameter ranges (gap, duration, notification window, consecutive days) and Time Zone values are not documented. Fully charge and discharge are beta. | gsflex2020 open questions; gs-02d «This is a beta feature.» |
| CLQ-411 | High | After saving the event template, how is the device event scheduled and published, and how is success checked? Not documented for Eaton, JET Charge, Smartcar, SolarEdge. | JET Charge open question; SolarEdge: no statement of how an event is created/published after the template is saved |
| CLQ-412 | Medium | Smartcar Controllable default is true in this topic; sibling topics say false. Which is correct? | smartcars/dispatch: «The Controllable parameter is automatically set to true by default for all the enrolled Smartcar devices.» |
| CLQ-413 | Medium | Optiwatt ends with Dispatch while others end with Save. Does it dispatch immediately? Which strategy inputs apply? | optiwatt open questions |
| CLQ-414 | Low | SolarEdge Storage Control options are not listed; is the topic classic (tagged by wizard wording)? | solaredge_pv open questions |
| CLQ-415 | Low | Eaton: defaults for cycle period and criticality; behavior when the event is not divisible by the cycle period beyond failure. | eaton open question; «Flex doesn't round up the event duration with cycle counts if the event duration isn't completely divisible by the provided cycle period.» |

## Classic gaps and conflicts, section 5 (CL-EVT-03)

All items are proposed questions for the SME. Nothing is resolved here.

| ID | Severity | Question / conflict | Evidence |
|---|---|---|---|
| CLQ-501 | High | The topic is titled "Post-event tasks" but has no M&V run or settlement steps. How does a user run M&V and settlement for a past event in classic Flex, and in what order relative to the notification and reports? Not documented. | postevent: «You can also add resources to or remove resources from past events.» |
| CLQ-502 | High | Conflict: post-event notifications are said to work for completed and canceled events, but the extraction says the tool icon used as the entry point is absent for canceled or deleted events (per events_droms, not read here). Which is right? | postevent: «post-event notifications for completed and canceled events» |
| CLQ-503 | High | Conflict: the Download Event Performance CSV button is disabled until M&V jobs run, yet may appear enabled before the next run, when the CSV may be incomplete. What is the real button behavior, and how does a user know the CSV is complete? | event_reporting: «the download button may appear enabled even before the subsequent run of the M&V jobs» |
| CLQ-504 | Low | Conflict: field table says «Device Mode», sample CSV header says Device Model. Which is the real column name? | event_reporting: «The model of the device.» |
| CLQ-505 | Medium | Does adding or removing resources on a past event trigger recalculation of M&V or settlement? Not documented. | postevent: «You can also add resources to or remove resources from past events.» |
| CLQ-506 | Low | Column is named «Targeted Resources» here; the extraction says events_droms uses «Target Resources». Also unclear whether program-level reports exist for events called at the resource level. | event_reporting: «navigate to the events list in the Programs > Events tab and select Targeted Resources.» |
| CLQ-507 | Medium | The CSV format rules (AutoGrid-standard) are referenced by an xref not defined in the topic. Where are they documented, and what happens to invalid rows? | postevent: «AutoGrid-standard CSV file format requirements» |
| CLQ-508 | Medium | Is Include Secondary Resources required when adding resources? In the add steps it follows Not Targeted; the remove steps have no Not Targeted step. | postevent: «Select the Include Secondary Resources option.» |
| CLQ-509 | Medium | Report contents (past events CSV, program-level report, targeted resource report) and how to choose the alternate baseline are shown only in images. Where are they documented in text? Where is the M&V portal and who may access it? | event_reporting: «This is a portion of a past events report with expanded columns to show column headers:» |
| CLQ-510 | Low | Status color legend mixes channel wording (for example Email "Processed" described via the network provider; SMS "Sent" listed under green; Deferred is red). Confirm the intended mapping. Also: role permissions, the default post-event notification time, whether Preview is required, and the success message after Save are not documented. | event_reporting: «Processed: Indicates the network provider (phone) has confirmed the message was accepted.» |

## Classic gaps: section 6 (CL-EVT-04, CL-EVT-05)

All items are open questions or recorded conflicts; none is resolved.

| ID | Severity | Question / conflict | Evidence |
|---|---|---|---|
| CLQ-601 | Medium | What is the FlexPlus counterpart of the classic Messaging tab? The suggested EVT-04 is the portfolio journey and has no messaging content. | EVT-04 page header (FlexPlus journey page, not an extraction): «Schedule a portfolio of events» |
| CLQ-602 | Medium | On template creation, the source lists two Save actions (after choosing the reason type, and at the end). Does the first Save create the template? | messaging_tab extraction steps: «Select a reason type and Save» ... «Save» |
| CLQ-603 | Medium | Which reason types exist, which templates are defaults, and where is a template chosen during event scheduling or ad hoc notification? | «It's recommended that you don't delete any default templates.» |
| CLQ-604 | Low | Which role or permission is needed to open and change the Messaging tab? Not documented. | Extraction lists no preconditions for create |
| CLQ-605 | Medium | Can a template that a scheduled event or notification uses be edited or deleted? Only the "last template of the reason type" block is stated. | «Flex prevents you from deleting a template if no other templates of the same reason type exist» |
| CLQ-606 | High | What is the final dispatch or submit action? Steps end at Event Reason and no button is named. | Extraction open question; «You can click Reset at any point in this process until you dispatch the event» |
| CLQ-607 | Medium | Conflict: shortdesc names one program type; Storage Control is also described for two VPP storage programs; one VPP program does not show the field. Which programs are supported? | «the VPP - Direct Marketing - Renewables program doesn't present this field» |
| CLQ-608 | Low | Conflict: the Notifications step says four configurable notifications; step 5 names two (notification and reminder). | Extraction open question on the Notifications step |
| CLQ-609 | Low | Conflict: two default statements for the Power field (total calculated power; power in the event template). Which applies? | Extraction open question on the Power bullet |
| CLQ-610 | High | Classic events and market products: the source says not to use the classic UI for market product operations. What happens to events scheduled here when market products are in use? | «Don't use the classic Flex UI for any market product operations, such as updating or deleting events that depend on market products.» |
| CLQ-611 | Medium | Which FlexPlus journey is the counterpart of CL-EVT-05? Not compared in this pass. | Not documented |
| CLQ-612 | Low | The source reuses one id on several list items (flex-event-2a), so step identity is ambiguous. Does the step order still hold? | Extraction open question on duplicate ids |
| CLQ-613 | Medium | Is CL-EVT-05 a variant of CL-EVT-01 (storage programs) or a separate procedure? CL-EVT-01 was not read in this pass. | Not documented |
| CLQ-614 | Medium | What are the steps to reschedule a classic event? Only a constraint on Storage Control mode changes is given. | «You cannot change a preconfigured target power setting to the Fully charge or Fully discharge mode while rescheduling an event.» |
