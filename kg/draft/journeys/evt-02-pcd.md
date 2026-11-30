# EVT-02: Schedule and publish a Predictive Capacity Dispatch event

**Status:** proposed. **Variant:** FlexPlus UI; PCD capability enabled; PROGRAM or GROUP dispatch only. Reuses S-03 and S-04 only where the chosen program/group target requires them.

## Ordered steps

1. Confirm PCD capability is enabled and select the intended program.
2. Start Schedule Event, continue without a template, choose Predictive Capacity Dispatch, set event times, and choose PROGRAM or eligible GROUP dispatch.
3. Configure capacity strategy and notifications, review the summary, then publish. Schedule at least six hours before event start.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| PCD scheduling | PCD capability enabled. | [schedule_pcd.dita](../../../documentation/src/xmlsrc/events/pcd_events/schedule_pcd.dita), “If the PCD capability is enabled in your environment”; stated; high |
| Choose program | Program exists. | schedule_pcd.dita, “Select the required program”; implied; medium |
| GROUP targeting | Eligible group has supported types and active subscriptions. | schedule_pcd.dita, Resources screen; stated; medium |
| Timing | At least six hours of scheduling buffer. | schedule_pcd.dita, “Schedule PCD events at least six hours before the event start time.”; stated; high |

**API operation:** No API operation documented for this FlexPlus PCD procedure.

**Outcome check:** Summary/Publish is documented. Final event stage, optimization result, and dispatch completion check are not documented here; flag them.

## Flow

```mermaid
flowchart TD
  F[PCD capability enabled] --> P[Select existing program]
  P --> T[Schedule at least 6 hours ahead]
  G[Eligible group and active subscriptions, if GROUP] --> T
  T --> C[Configure capacity and notifications]
  C --> U[Review and Publish]
  U -. outcome state undocumented .-> V[Check]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| schedule-pcd-event | PCD event can be configured and published in UI. | “Review the details, and then click Publish.”; schedule_pcd.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES PCD capability | Tenant/environment capability must be on. | “If the PCD capability is enabled”; schedule_pcd.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES program | Select a required program. | “Select the required program”; schedule_pcd.dita | implied | medium | [ ] approve [ ] reject [ ] needs-info | |
| check-pcd-published | Final state and dispatch result lack a documented assertion. | Schedule procedure and event stage reference; schedule_pcd.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- Which device types and OEMs are supported in this tenant, and how is eligibility verified?
- The topic conflicts on whether the Mandatory event option is supported; which instruction is authoritative?
- What event stage and measurable completion signal follow Publish?
