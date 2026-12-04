# CL-EVT-08: Get started with flexibility management (flex2020, DERMS - Aggregate Flexible Capacity - Energy Storage) in the classic UI

| Field | Value |
|---|---|
| ID | CL-EVT-08 |
| Status | proposed |
| FlexPlus counterpart | [EVT-03](../../journeys/evt-03-battery.md) (battery event; read-only, skimmed); program creation [S-03](../../journeys/s-03-create-program.md), resources [S-04](../../journeys/s-04-subscribe-resources.md) if present |
| Variant | Classic Flex UI («The tasks in this procedure use the classic Flex UI.»); two tasks differ: Rate Plans (FlexPlus UI), Provide data sets (telemetry API / Flex Message Bus). No METHOD /path is written in the topic. |
| Confidence | Medium for each task's own steps; **Low for ordering between tasks** (document order only) |

## Purpose

First-time setup in the classic UI to deliver flexibility with an energy-storage program: program, program pages, account, service points, devices, subscription, telemetry. Source: [gsflex2020](../../../extracted/src/xmlsrc/flex2020/gsflex2020.dita.json), 16 tasks (gs-01 to gs-06 with sub-tasks). Scheduling the event itself is not detailed here: «See the Schedule flexibility events topic for more information.» (extractor; not extracted into this source).

## Ordering rule used on this page

The topic states no order between its sections (extractor open question: «the topic gives no explicit statement of order between its sections»). The task numbers below are **document order only**. Ordering is shown as stated only where the source gives a dependency sentence (column "Stated dependency"). Everything else: **not documented**.

## Tasks (16)

| Task | What | Path | Stated dependency (quote) | Outcome |
|---|---|---|---|---|
| gs-01 Check access | Log on as system administrator or application administrator | Flex UI log on | «log on to the Flex UI as a system administrator or application administrator» | none documented |
| gs-02 Create program | Programs tab > Create New Program; unique Program Name and unique alphanumeric Program UID; Program Type `DERMS - Aggregate Flexible Capacity - Energy Storage`; Save | Programs tab > Create New Program | administrator login (stated, high) | «A new page opens where you can specify program parameters» |
| gs-02a Generic Options | Optional Overview and Description; Status Enabled; Display on dashboard as needed; Display on engage left at No; Automatically assign contacts to service points and devices = Yes; Time Zone if multiple time zone property is configured | Program page > Generic Options | program created (implied, medium) | none documented |
| gs-02b Subscription Rules | Account level contracts = No; Service Point level = Yes; Device level = No; program compatibility optional (recommended blank); optional Eligible Device Models; Enrollment Confirmation Email = default | Program page > Subscriptions Rules | «Subscription rules of a program determine which types of resources can directly subscribe to the program via primary subscriptions.» | none documented |
| gs-02c Constraints | General (Dispatch Type None, Dispatch Granularity, multi-day No, Valid dates, Days of Week, canceled events count No, Event Rescheduling, Opt-Outs No, Blackout Dates, Event Window); Event Constraints (gap, min/max duration, consecutive days, min/max notification window); Periodic Constraints: delete defaults | Program page > Constraints | «Program constraints limit how and when to schedule events for a program.» | none documented |
| gs-02d Event template (optional) | 3 steps: Scheduling (specific/relative time, same/next day, start time, Default Duration, Storage Control, reason, Mandatory Event, Notifications); Select groups (if group dispatch enabled); Save and confirm | Program page > Event Templates | «Flex adds a default event template to each new program.» | «The template is now ready for use.» |
| gs-02e Analytics Options | Verify real-time baseline, baseline aggregation, Battery, PV, Gross load profiles Active with forecasting Enabled (PV training Enabled); Resource Capacity Option = Measured Asset Availability for typical programs | Program page > Analytics Options; Forecasting > View; Training > View | program created (implied) | Forecast Schedule window shows forecasting Enabled per profile |
| gs-02f Holidays, Utility user notification, Optimization | configure holidays; check notification users; optionally set dispatch optimizer frequency | Program page > Holidays / Utility user notification / Optimization | not documented | none documented |
| gs-02g Rate plans (optional) | Click Rate Plans, redirected to FlexPlus UI login; add rate plans and tiers there; skip if only dispatching flexibility | classic program page > Rate Plans then FlexPlus UI | «The Rate Plans feature helps you define electricity tariffs for the program participants.» | none documented |
| gs-03a Create account | Resources > Manage > Add Account; type Account ID; Save; complete required fields; Save | Flex home page > Resources > Manage > Add Account | «Make sure you know the unique identifier assigned to the account you are about to add.» | «The new account appears in the Accounts tab positioned in order by ID.» |
| gs-03b Create service points | Accounts tab > account link > Service Point tab > Add Service Point; service ID; zip or postal code | Accounts tab | account exists: «locate the account that will be associated with the new service point» | none documented |
| gs-03c Add devices | Add a smart meter; add battery, CHP, generators; set the meter as parent device of the others; optional custom attribute Dispatch Control Method (`dispatch_control_method`, String) = `POWER_SCHEDULE_CONTROL` | Device UI path not documented here (see Smart meters, Battery storage, CHP, Backup generators sections) | «To add devices under each service point that you created» | none documented |
| gs-04 Add resources to program | Programs tab > open program > Resources tab; select Service Points, enter unique ID, Unsubscribed, Search; select and Subscribe | Programs tab > program > Resources | «After you add the resources in Flex, configure your Flex program to subscribe to the resources.» | service points via primary subscription, underlying devices via secondary subscription |
| gs-05 Provide data sets | Upload telemetry with the telemetry API or Flex Message Bus; specify stream type in body or payload; real-time continuous data via the Flex Message Bus | API / message bus (no endpoint named) | service points and devices exist (implied, medium) | «To enable Flex to start calculating the available flexibility capacities» (Flex starts calculating) |
| gs-05a Default SoC (optional remedy) | System Administrator > Settings > Custom Attributes: create Default SoC Percentage for Flexibility / Full Discharge DR / Full Charge DR (String, Devices); then battery Device Overview > Edit Device, set integer %, Save | System Administrator page; Device Overview | battery exists (implied, medium) | none documented |
| gs-06 Next steps | Schedule an event in the FlexPlus UI or the classic Flex UI | FlexPlus UI or classic (not specified) | not documented | none documented |

Telemetry data sets named: Real-time and Historical device production; Historical and Continuous battery state-of-charge; Historical and Continuous site load; Historical and Real-time PV production; Weather forecasts (full requirement table condensed in extraction).

## Constraints (verbatim, with task)

- gs-02c: «Flex currently doesn’t support DER events that span multiple days.» and «You can’t schedule any events beyond the hours that define this window.»
- gs-02b: Device-level contracts = Yes only «only in such cases, after careful evaluation».
- gs-02d: Fully charge and Fully discharge are beta: «This is a beta feature.» Cannot switch a preconfigured target power to Fully charge or Fully discharge while rescheduling: «You cannot change a preconfigured target power setting to the Fully charge or Fully discharge mode while rescheduling an event.» Violating program constraints shows an error: «Flex displays an error message if you violate any constraints that apply to the program.»
- gs-02e: «contact Uplight Client Support Team to configure a static baseline» (static baseline only when continuous site load cannot be sent). No M&V or forecasting changes needed unless advanced use or tuning.
- gs-03a: duplicate Account ID in the tenant gives an error and blocks creation.
- gs-03c: do not set Dispatch Control Method where Flex cannot make power schedules: «Flex can create power schedules only for a subset of supported device types.» Which device types: not documented.
- gs-05: Telemetry APIs for small site counts and minute-level data: «Telemetry APIs may be used when the number of sites is small, and the granularity of data is in the range of minutes.»
- gs-05a: battery excluded from an event if SoC data is missing for about the last hour before start; default-SoC window x = 15 minutes by default, changeable by the Uplight Client Support Team.
- gs-06: «Don't use the Market VPP dashboard for demand response programs.»

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic (this topic) | FlexPlus (EVT-03 / S-03 / S-04, skimmed) |
|---|---|---|
| Program create | Programs tab > Create New Program (Name, UID, Type) | Programs > List > Add Program |
| Rate plans | Link on classic program page redirects to the FlexPlus UI login | FlexPlus UI native |
| Events | Next steps: FlexPlus UI or classic | FlexPlus schedule screens |
| Program type name | `DERMS - Aggregate Flexible Capacity - Energy Storage` | EVT-03 records three spellings across sources (Flexible Capacity, Flexibility Capacity, Flexibility Management); see EVT-03 page |
| API | Telemetry API and Flex Message Bus named, no endpoint | Not compared here |

## Conflicts (recorded, not resolved)

- **C1:** The intro says «Some of the follow-up procedures require the use of the FlexPlus UI.» while the next-steps section allows either UI. Which follow-up procedures need FlexPlus: not documented.
- **C2:** Dispatch Granularity options are called "Entire program" under Constraints but "Entire Program", "Individual Resources", "Non-overlapping Groups" under Select groups.
- **C3:** Event Rescheduling Yes/No both supported in event template text, while Opt-Outs and Mandatory Event settings have no effect for these programs (extractor note).
- **C4:** Top-level variant is classic, yet gs-02g is FlexPlus, gs-05 is API, gs-06 is either UI.

## Open questions

See CLQ-406 to CLQ-410 in [gaps-section-4.md](../gaps-section-4.md). Also not documented: actors for Create resources, Add resources and Provide data sets; whether Local Bill Optimization needs Demand Charge Management or Time-of-Use flags on service points; Time Zone values; ranges for event gap, duration, notification window and consecutive days.
