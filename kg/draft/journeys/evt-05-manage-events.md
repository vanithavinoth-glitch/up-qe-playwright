# EVT-05: Manage scheduled and past events

**Status:** proposed. **Variant:** FlexPlus UI. Reuses a relevant event-creation journey (EVT-01, EVT-02, EVT-03, or EVT-04); M&V-dependent reports also reuse MM-02.

## Ordered steps

1. Open `Dashboard > DR Management > Events` and browse/filter/search the event inventory; optionally export it.
2. For eligible scheduled events, edit supported fields subject to stage and program constraints. The source also lists cloning, but provides no clone procedure.
3. Manage notifications and notification reports where the event state permits. Program-level event reports require M&V calculations (MM-02).

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| View inventory | No event-specific prerequisite to view is stated. | [events_inv.dita](../../../documentation/src/xmlsrc/events/standard_events/events_inv.dita), tracks scheduled and past events; stated; medium |
| Modify event | Program constraints allow rescheduling; permitted fields vary by stage. | events_inv.dita, “check program constraints to see whether event rescheduling is enabled”; stated; high |
| Event report | M&V calculations have run. | events_inv.dita, “The report is generated only after running the M&V calculations for the report.”; stated; high |

**API operation:** None for these FlexPlus UI inventory/management steps. API event operations are separately scoped under EVT-06.

**Outcome check:** Inventory rows and CSV export are documented. Exact clone procedure is absent; report and notification readiness checks are partly described, but stage timing is not complete.

## Flow

```mermaid
flowchart TD
  E[EVT-01 / EVT-02 / EVT-03 / EVT-04 event] --> I[View and filter event inventory]
  I --> M[Edit eligible event or manage notifications]
  I --> R[Review reports]
  V[MM-02 calculations] --> R
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| manage-events-ui | Inventory covers scheduled and past events. | “track and manage all scheduled and past events”; events_inv.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES modify | Program constraints determine whether rescheduling is enabled. | “check program constraints”; events_inv.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES report -> MM-02 | M&V calculations precede report generation. | “only after running the M&V calculations”; events_inv.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- What is the supported clone procedure? The source lists Clone without procedural content.
- Which event stages and fields are editable per event type, including PCD and battery events?
- What is the expected notification-report readiness delay?
