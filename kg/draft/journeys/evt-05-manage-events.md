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

## Stage 7c pointer (2026-12-03): Flex 4.17 release notes and event snippets

- [release_notes.dita](../../../documentation/src/xmlsrc/release_notes.dita) (Flex 4.17, FlexPlus): rescheduling is done with "Use the pencil icon under Action to change start, end, and notification times of the event." on idle or pending events, and the program setting is named: "enable the Allow event rescheduling constraint under the program settings". This names the constraint the Modify row above leaves generic. An Event Rescheduled notification is sent only if notifications were already sent and "the event was configured to send the Event Rescheduled notification". Whether the constraint is new in 4.17 is not documented.
- The same notes add historical events (created from the Event Type screen of the DR Management dashboard wizard; they "appear as regular past events and provide for a complete record"). This bears on EVT-01 scheduling (not edited this stage). The OpenADR reporting enhancement entry is incomplete in the source: nothing documented.
- [flexibility_event_update.dita](../../../documentation/src/xmlsrc/_dita_resources/flexibility_event_update.dita) documents an Update Flex Commitment window (flexibility commitment events, EVT-07); its save action is not documented. [event_snippets.dita](../../../documentation/src/xmlsrc/_dita_resources/event_snippets.dita) lists event stages including Deleted and Canceled; the relationship of Idle cancellation to Deleted is not explicit. No step above changed.

## Post-stage-8 step 1 (2026-12-04): Markdown inventory and Events dashboard pages (conflicts, not resolutions)

- [events_inv.md](../../../documentation/src/docs/prog/dr_event_flexplus/events_inv.md) (`Dashboard > DR Management > Events`) documents viewing the table only: no edit, targeted resources, notification, clone or columns. Status list on that page: completed, canceled, deleted, idle, pending, active. Node `fp-events-inventory-md`.
- [event_dashboard_newui.md](../../../documentation/src/docs/prog/flexplus/event_dashboard_newui.md) documents an **Events dashboard** at `Reports > Events` with a table, date range, Programs filter, per-event **Download CSV** and **Dispatch Feedback**. Status list on that page: past, canceled, pending, idle, active (no "deleted"). The Aggregated Device Participation report is available only on request ("contact your Uplight Flex Client Success representative"). Node `fp-events-dashboard-md` (RELATED_TO EVT-05 and MM-03, implied, low).
- **Conflicts (not resolved):** (a) path `Reports > Events` vs `Dashboard > DR Management > Events`: whether they are the same view is not documented; (b) status lists differ (completed/deleted vs past); whether "past" equals "completed" is not documented; (c) the page says the dashboard "presents the following two options" but describes only Events. No step above changed. See [gaps.md](../gaps.md), SME-109.

## Open questions

- What is the supported clone procedure? The source lists Clone without procedural content.
- Which event stages and fields are editable per event type, including PCD and battery events?
- What is the expected notification-report readiness delay?
