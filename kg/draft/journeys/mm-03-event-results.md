# MM-03: Review completed-event load-shed and energy-savings results

**Status:** proposed. **Variants:** FlexPlus UI program-level report and separate Events V2 REST report. Reuses a completed event from EVT-01, EVT-02, EVT-03, or EVT-04 and MM-02 calculations.

## Ordered steps

1. Select a completed event and ensure required M&V calculations have run.
2. UI path: open the program-level event report and review the documented load-shed/energy-savings results.
3. API path: retrieve `GET /api/operations/v2/events/{event_id}/report`. This separate API operation does not establish UI/API parity.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| UI report | Event completed and M&V calculations run. | [events_inv.dita](../../../documentation/src/xmlsrc/events/standard_events/events_inv.dita), “The report is generated only after running the M&V calculations for the report.”; stated; high |
| API report | Event ID. | [flex_apis.yaml](../../../documentation/src/api-ref/specification/flex_apis.yaml), report path parameter; stated; high |
| Result readiness | Data readiness/timing not fully established. | [mnv_data.dita](../../../documentation/src/xmlsrc/prog/flexplus/analytics/mnv_data.dita); implied; low |

**API operation:** `GET /api/operations/v2/events/{event_id}/report`.

**Other result-related API operations (stage 5 redo, mapped by resource name, low):** Events V2 `GET .../events/{event_id}/performance_report`, `GET .../{event_id}/accounts`, `/devices`, `/service_points`, `GET`/`PATCH .../{event_id}/resources/{resource_id}/baselines`, and `GET /api/operations/v1/aggregate_participation_report/{event_id}`. No source states that these match what the UI results show; no step change.

**Outcome check:** API specifies a report data response; UI report generation depends on M&V. Availability timing, partial data, and stale report behavior are undocumented.

## Flow

```mermaid
flowchart TD
  E[Completed event from EVT-01/02/03/04] --> M[MM-02: run M&V calculations]
  M --> U[Review program-level UI report]
  E --> A[Events V2 report API]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| review-event-results-ui | UI event report follows completed M&V calculations. | “only after running the M&V calculations”; events_inv.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| review-event-results-api | API exposes per-event report retrieval. | “View event reports”; flex_apis.yaml | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES report -> MM-02 | M&V run is required for UI report generation. | Same quote; events_inv.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| check-event-report | Timing/readiness assertion remains open. | M&V job inputs and report response docs | implied | low | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- What event stage qualifies as completed for the UI and API report?
- How long after M&V execution does a report become available, and how are partial results identified?
- Does the API report require M&V completion or return a different readiness response?
