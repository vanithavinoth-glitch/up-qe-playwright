# S-06: Read ingested device telemetry (Flex Message Bus or telemetry REST API)

**Status:** proposed. **Added in stage 3 (2026-12-01)** as the next free S- number; no ID was renumbered. **Variant:** API / Message Bus only; no UI procedure is documented. Shared sub-journey candidate, not an end-to-end journey.

## Needs SME attention

1. The REST path is **mapped by name only**: [read-telemetry.dita](../../../documentation/src/xmlsrc/monitor/read-telemetry.dita) says to use the telemetry API without a path. Candidate: `GET /api/operations/v1/telemetry/{resource_uid}/` (from the existing `flex_apis.yaml` extraction). Edge confidence: implied / low.
2. No outcome, authentication, Message Bus connection or subscription format is documented. The short description promises "read and export", but no export procedure is documented.
3. Why a sub-journey: three topics state the same two options. [read-telemetry.dita](../../../documentation/src/xmlsrc/monitor/read-telemetry.dita), [wallbox/datastreams.dita](../../../documentation/src/xmlsrc/devices/wallbox/datastreams.dita) and [optiwatt/data_streams.dita](../../../documentation/src/xmlsrc/devices/optiwatt/data_streams.dita) ("Use the telemetry API to query the device telemetry data that has been ingested into Flex."). At least 15 further device datastreams topics conref `concepts/telemetry.dita#read-telemetry` (the `concepts` folder is now extracted, 8/8, stage 4). Whether this meets your bar for a sub-journey is an SME call.

## Ordered steps

1. Telemetry must already be ingested into Flex (how is not documented here).
2. Either subscribe to the `to.<TENANT_ID>.telemetry` topic of the Flex Message Bus, or use the telemetry REST API.

**Outcome check:** not documented.

**Telemetry API operations (stage 5 redo, mapped by resource name, low):** `POST /api/operations/v1/telemetry/`, `GET /api/operations/v1/telemetry/{resource_uid}/`, `GET /api/operations/v1/stream-types/`. The `GET .../telemetry/{resource_uid}/` operation matches the candidate path named above; the DITA topic still does not name a path, so the link remains implied. No step change.

## Flow

```mermaid
flowchart TD
  I[Telemetry ingested into Flex] --> A[Subscribe to to.TENANT_ID.telemetry on Message Bus]
  I --> B[Telemetry REST API, path mapped by name only]
  A -. outcome undocumented .-> C[Check]
  B -. outcome undocumented .-> C
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| read-device-telemetry | Telemetry can be read by Message Bus or REST API. | "Use one of the following mechanisms to read telemetry data that has been ingested into Flex:"; read-telemetry.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES telemetry-ingested-into-flex | Data must already be ingested. | Same quote; read-telemetry.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| USES_API api-telemetry-read | The REST option is `GET /api/operations/v1/telemetry/{resource_uid}/`. | "Use the telemetry API"; matched by name | implied | low | [ ] approve [ ] reject [ ] needs-info | |
| RELATED_TO SET-02 | Wallbox and Optiwatt datastreams topics repeat the options; device onboarding order not stated. | wallbox/datastreams.dita; optiwatt/data_streams.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | |
| check-telemetry-read | No outcome documented. | none | implied | low | [ ] approve [ ] reject [ ] needs-info | |

## Stage 7c pointer (2026-12-03): telemetry stream types

[_dita_resources/telemetry-streams.dita](../../../documentation/src/xmlsrc/_dita_resources/telemetry-streams.dita) lists 19 reserved stream types ("This section lists all the reserved telemetry streams."). It does not say how streams are assigned to device models or how they are created or sent, so the read and send options above are unchanged. Conflicts recorded, not resolved: INTERVAL_ENERGY_ACTUAL is "a measured value of power" but has a kWh unit; CLEAN_KWH_STREAM and RAW_KWH_STREAM are described identically (gaps.md).

## Open questions

- Is the REST path above correct, and how is it authenticated?
- What is the Message Bus message format, and where is export documented?
- Should S-06 stay a sub-journey, or be folded into SET-02 device onboarding notes once `concepts` is extracted?
