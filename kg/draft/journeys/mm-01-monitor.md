# MM-01: Monitor program, device, and service-point data in FlexPlus

**Status:** proposed. **Variant:** FlexPlus UI; program, device, and service-point monitoring are distinct views, not model-specific dispatch paths. S-03 and S-04 are relevant only when selecting program membership.

**Stage 2f note (2026-12-01).** [pfdrive/monitoring.dita](../../../documentation/src/xmlsrc/devices/pfdrive/monitoring.dita) states "Flex doesn't provide a mechanism to dispatch the Power Factors-managed devices." and, per its shortdesc, custom dashboards can be created in the Flex UI to view device status. Dashboards require the user to "contact AutoGrid Customer Success" and the UI hosting them is not stated. This is **not** added as an MM-01 step or edge: MM-01 covers the standard program, device and service-point views, and no source links these custom dashboards to them. Relation to MM-01 is **not established**; recorded for SME review.

**Stage 3 note (2026-12-01).** Four more monitor topics, all FlexPlus unless stated:

- [mon_flexplus.dita](../../../documentation/src/xmlsrc/monitor/mon_flexplus.dita): the Monitoring dashboard shows Programs, Service points and Devices; "By default, the Monitoring dashboard shows the data of the current day." Date range options: One Month, Today, Custom (new task `change-monitoring-date-range`, PART_OF MM-01 step 3).
- [monitor_flexrsp.dita](../../../documentation/src/xmlsrc/monitor/monitor_flexrsp.dita): Monitoring > Resource > Service Points; select a program (optional Market Product), then a service point; graphs show real-time baseline, forecasted net load, forecasted gross load and DCM threshold (kW). "The real-time baseline shown on the graph is different from the M&V baselines" (so the real-time baseline is **not** an M&V baseline; edge RELATED_TO [MM-02](mm-02-baseline-mnv.md), a documented difference, not a dependency). A price forecast pane appears only if Wholesale Energy Cost Optimization is configured for the service point. DCM is not defined in the topic.
- [monitoring.dita](../../../documentation/src/xmlsrc/monitor/monitoring.dita) (Advanced monitoring): **decision: a documented variant of MM-01 ("Advanced Monitoring"), not a separate journey.** Path is Monitoring > Advanced Monitoring > Dashboards; [monitor/_index.dita](../../../documentation/src/xmlsrc/monitor/_index.dita) lists it with the other monitor topics. Prerequisites: "Your Uplight Flex Customer Success team will enable and configure the Monitoring tab to suit your needs" and, for the Real-time Data dashboard, a DERMS - Aggregate Flexible Capacity - Energy Storage or VPP - Aggregate Committed Capacity - Energy Storage program. Dashboards "vary from environment to environment". No data older than 30 days can be viewed. Task `view-realtime-data-dashboard` (PART_OF MM-01 step 4). Metric-to-API mappings (forecast/results, power-plans, flexibility-reservations) are by name only; no paths in the topic.
- [monitoring_droms.dita](../../../documentation/src/xmlsrc/monitor/monitoring_droms.dita): classic UI near-duplicate of monitoring.dita. **Excluded** (Classic UI Exclusions); the differences are recorded in gaps.md.
- [read-telemetry.dita](../../../documentation/src/xmlsrc/monitor/read-telemetry.dita) (Message Bus / REST API, no UI) is **not** an MM-01 step; it is proposed as shared sub-journey **S-06** ([page](s-06-read-telemetry.md)).
- [view-loadshed-forecast.dita](../../../documentation/src/xmlsrc/monitor/view-loadshed-forecast.dita) sits in the monitor folder, but its UI path is Dashboard > Market VPP, not Monitoring, and how it relates to Monitoring is not documented. It is **not** an MM-01 step; it is recorded as a shared sub-journey **candidate** (single topic plus a conref, no API path), see the [catalog](../journey-catalog.md).
- Date-range option sets differ between monitor topics (One Month / Today / Custom vs Next Three Days / Today / One Month / Three Months / Custom vs a 30-day Advanced limit): recorded as a conflict in gaps.md, not resolved. Roles that can open Monitoring are not documented (the Resource aggregator role lists a Monitoring tab in user_permissions.dita).

## Ordered steps

1. Open Monitoring and select the Program view; choose a program and time range, then review flexibility graphs/details/export.
2. Separately open the Device view to inspect documented device health/time-series indicators.
3. Separately open the Service Point view to inspect load and forecasts. These are separate resource views, not a single combined wizard. (Stage 3: Monitoring > Resource > Service Points; real-time baseline is not an M&V baseline.)
4. Optional, per-view date range (Stage 3): click the date above the graph, choose One Month, Today or Custom, click Set range.
5. **Variant, Advanced Monitoring (Stage 3):** Monitoring > Advanced Monitoring > Dashboards > Real-time Data; select an energy-storage program. Requires the Monitoring tab to be enabled by Customer Success.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Program view | A program to select. | [monitor_flex.dita](../../../documentation/src/xmlsrc/monitor/monitor_flex.dita), “Use the Program drop-down list to select a program”; implied; medium |
| Device/service-point views | Corresponding resource and data availability. | [monitor_flexdev.dita](../../../documentation/src/xmlsrc/monitor/monitor_flexdev.dita) and [monitor_flexrsp.dita](../../../documentation/src/xmlsrc/monitor/monitor_flexrsp.dita); implied; medium |

**API operation:** None documented for these UI monitoring views in the reviewed sources.

**Outcome check:** Program graphs and monitoring views describe displayed data. Expected freshness, missing-data behavior, and whether every metric is present are not fully documented.

## Flow

```mermaid
flowchart TD
  P[S-03: select program] --> A[Program flexibility view]
  D[Select device] --> B[Device health and time series]
  S[Select service point] --> C[Load and forecasts]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| monitor-program | Program view shows flexibility data. | “The second panel shows the following time-series graphs”; monitor_flex.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| monitor-device-service-point | Device and service-point views are separately documented. | monitor_flexdev.dita; monitor_flexrsp.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES program selection | Program must be selectable for program view. | “select a program of your choice”; monitor_flex.dita | implied | medium | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES monitoring-tab-enabled-by-client-success | Advanced Monitoring needs the Monitoring tab enabled. | "Your Uplight Flex Customer Success team will enable and configure the Monitoring tab"; monitoring.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| RELATED_TO MM-02 | Real-time baseline differs from M&V baselines. | "The real-time baseline shown on the graph is different from the M&V baselines"; monitor_flexrsp.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| view-realtime-data-dashboard | Advanced Monitoring is an MM-01 variant. | monitoring.dita; monitor/_index.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- Stage 3: is Advanced Monitoring an MM-01 variant (proposed) or a separate journey? Which roles can open Monitoring? What is DCM? Which date-range set is correct for which view?
- What data freshness and latency should reviewers expect for each panel?
- What are the exact device/service-point selectors and documented empty/error states?
- Does viewing require a subscription, or only program/resource access rights?
