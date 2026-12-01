# MM-01: Monitor program, device, and service-point data in FlexPlus

**Status:** proposed. **Variant:** FlexPlus UI; program, device, and service-point monitoring are distinct views, not model-specific dispatch paths. S-03 and S-04 are relevant only when selecting program membership.

**Stage 2f note (2026-12-01).** [pfdrive/monitoring.dita](../../../documentation/src/xmlsrc/devices/pfdrive/monitoring.dita) states "Flex doesn't provide a mechanism to dispatch the Power Factors-managed devices." and, per its shortdesc, custom dashboards can be created in the Flex UI to view device status. Dashboards require the user to "contact AutoGrid Customer Success" and the UI hosting them is not stated. This is **not** added as an MM-01 step or edge: MM-01 covers the standard program, device and service-point views, and no source links these custom dashboards to them. Relation to MM-01 is **not established**; recorded for SME review.

## Ordered steps

1. Open Monitoring and select the Program view; choose a program and time range, then review flexibility graphs/details/export.
2. Separately open the Device view to inspect documented device health/time-series indicators.
3. Separately open the Service Point view to inspect load and forecasts. These are separate resource views, not a single combined wizard.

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

## Open questions

- What data freshness and latency should reviewers expect for each panel?
- What are the exact device/service-point selectors and documented empty/error states?
- Does viewing require a subscription, or only program/resource access rights?
