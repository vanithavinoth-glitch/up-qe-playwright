# EVT-06: Create and inspect an event through the REST API

**Status:** proposed. **Variant:** REST API only. Events V1 create and Events V2 list/details/report are separate documented operations; this is not parity with the FlexPlus scheduling wizard or a complete event lifecycle.

## Ordered steps

1. Prepare a request with the schema-required `utility_program_uid`, `start_time`, and `end_time`. The field description does not establish whether `utility_program_uid` is the program identifier, so its entity mapping needs SME confirmation.
2. Create the event with `POST /api/operations/v1/events`.
3. Inspect events with `GET /api/operations/v2/events` and retrieve a specific event with `GET /api/operations/v2/events/{event_id}`. Retrieve a report separately where available.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Create event | Required request fields are `utility_program_uid`, `start_time`, and `end_time`; mapping of `utility_program_uid` to an entity is unresolved. | [flex_apis.yaml](../../../documentation/src/api-ref/specification/flex_apis.yaml), CreateEvent schema; stated; high for field list |
| Inspect event | Event ID for detail/report calls. | flex_apis.yaml, Events V2 path parameter `event_id`; stated; high |

**API operations:** `POST /api/operations/v1/events`; `GET /api/operations/v2/events`; `GET /api/operations/v2/events/{event_id}`; report operation is also documented at `GET /api/operations/v2/events/{event_id}/report` and reviewed in MM-03.

**Further event API operations (stage 5 redo, mapped by resource name, medium):** `PATCH /api/operations/v1/events/{utility_dr_event_ID}`, `POST /api/operations/v1/events/cancel`, `POST /api/operations/v2/events/search`, `PATCH /api/operations/v2/events/{event_id}/cancel`, plus Events V1 `GET /api/operations/v1/events`, `GET .../events/{event_uid}`, `POST /api/operations/v1/opt-outs`, and Events V2 `GET .../{event_id}/accounts`, `/devices`, `/service_points`, `/performance_report` and the resource baselines. They are placed here, not on EVT-01, because the EVT-01 page states that no API operation is linked to its UI scheduling wizard. No step or prerequisite change; the ordered steps above are unchanged.

**Outcome check:** Specification documents successful responses and report data. It does not establish lifecycle parity, dispatch timing, or tenant enablement for every operation; those checks remain open.

## Flow

```mermaid
flowchart TD
  P[Program and request identifiers] --> C[Events V1 create]
  C --> L[Events V2 list]
  C --> D[Events V2 details]
  D --> R[Optional Events V2 report]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| create-event-api | Events V1 exposes event creation. | “Create events”; flex_apis.yaml | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| inspect-event-api | Events V2 exposes list and event details. | “View all events” and “View the details of a specific event”; flex_apis.yaml | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| create-event-api request fields | Required fields are `utility_program_uid`, `start_time`, and `end_time`; identifier mapping is unresolved. | CreateEvent `required` list; flex_apis.yaml | stated | high | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- Does `utility_program_uid` reference a program, and which earlier task creates the required identifier?
- Does API creation publish/dispatch immediately or create a scheduled event in a particular stage?
- Which tenant permissions, API scopes, and error responses apply?
