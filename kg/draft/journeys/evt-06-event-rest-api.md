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

## Post-stage-8 step 1 (2026-12-04): legacy v3 event APIs (kept separate; not part of the steps above)

Graph nodes `api-legacy-v3-events` and `api-legacy-dr-events` (proposed; RELATED_TO EVT-06, implied, low: resource name only). **The ordered steps above are unchanged.**

- [events-v3.md](../../../documentation/src/docs/apis/events-v3.md): read, search, per-event accounts/service points/devices, `report`, `performance_report` and resource baselines (GET, PATCH), all under `/api/v3/events`. The page says the events API cannot create or update events and points to dr_events.
- [dr_events.md](../../../documentation/src/docs/apis/dr_events.md): `POST /api/v2/dr_events` (create), `GET /api/v2/dr_events`, `GET /api/v1/dr_events/{event_uid}`, `POST /api/v1/dr_events/cancel`, `PATCH /api/v2/dr_events/{utility_dr_event_ID}`, `POST /api/v1/dr_event_opts`.
- **Ordered call sequence?** Not written as one. The only sequence in the page is inside the create task: optionally look up the resource group ID (Flex UI: Resources > group > Edit > Identifier) and the event template ID (Programs > Schedule Event; the ID is read from the browser address bar), then POST. This is one topic, so it does not meet the journey bar and is recorded here, not as a new journey. The cancel example reuses the create example's event identifier, but the page does not say so.
- **Differences vs current (conflicts, not resolved):** create path `/api/v2/dr_events` vs `POST /api/operations/v1/events`; legacy cancel 201/400 vs events-v2 cancel 200/422/404; legacy GET operations documented with 201; `market_product_id` is "N" in the legacy table but required for absolute power commitment events in the current extraction; legacy `utility_program_uid` is described as "Unique ID of the event that you want to create or cancel." This bears on the open question below about what `utility_program_uid` references (not resolved).
- Whether legacy create/update/opt-out is deprecated or supported is not documented.

## Post-stage-8 step 3 (2026-12-04): Flex API authentication page (Engagement area folder; pointer, steps unchanged)

[authentication.md](../../../documentation/src/api-spec-intro/flex-api-ref/authentication.md) repeats the token procedure: obtain the authentication server FQDN and OAuth 2.0 client credentials, then `POST https://<Auth_Server_FQDN>/api/oauth2/token` (node `api-oauth2-token`, second evidence added). Differences recorded, not resolved: it names "Uplight Flex Client Success" where the Flex overview says "Uplight Client Support"; the request lists Basic authentication and `client_id`/`client_secret` in the body and does not say whether both are required; the Engagement APIs use a different Auth0-style token request, so their authentication does not apply to the Flex APIs. This token is the prerequisite of every API step in the Flex journeys (EVT-06, S-01, S-03, S-04, SET-02, S-06).

## Open questions

- Does `utility_program_uid` reference a program, and which earlier task creates the required identifier?
- Does API creation publish/dispatch immediately or create a scheduled event in a particular stage?
- Which tenant permissions, API scopes, and error responses apply?
