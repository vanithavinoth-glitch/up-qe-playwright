# S-10: Simulate site operation with forecast and Planning Optimizer APIs (API-only candidate)

**Status:** proposed (added stage 7b, 2026-12-03). **Confidence:** low. **Variant:** REST API only (topic `ui = api`). No UI path exists in the source.

**Decision (assessed against the plan's API-only rule and the earlier Plan Flex question):** [site_sim_yearly.dita](../../../documentation/src/xmlsrc/flex2020/adv_uc/site_sim_yearly.dita) is the first topic that describes an **ordered** sequence of Plan Flex and forecast calls, with explicit "after the previous request" dependencies for four of the links and its own prerequisites list. It is one topic plus API paths (the plan's second route to a journey), so it is added as a **candidate**, not a confirmed journey. The earlier gaps row ("Is Plan Flex a planning journey?") stays open. Order is taken **only** as stated: the topic's section order, plus explicit "previous task / previous request" sentences. Nothing is inferred beyond that.

## Prerequisites (stated, names no other topic)

"Set up accounts, service points, and devices in Flex."; "Create a DER program in Flex."; "Add rate plan details to the program for DCM charge and TOU cost."; API authentication details from Uplight Flex Client Success; CHP contrived power values uploaded by Uplight (only if CHP is used). How to do these: not documented in the topic (see [S-01](s-01-resource-hierarchy.md), [S-03](s-03-create-program.md), [S-04](s-04-subscribe-resources.md), [SET-02](set-02-onboard-device.md) for FlexPlus paths; mapping is a catalog reading, not stated).

## Ordered steps

| # | Step | Operation as written in the topic | Dependency; basis |
|---|---|---|---|
| 1 | Post gross site load forecast | POST /api/operations/v1/forecast/results | prerequisites; implied |
| 2 | Trigger PV forecasting | POST /api/operations/v1/forecast | program subscribes the site service point ("configured to subscribe to the service point that represents the site"); implied |
| 3 | Retrieve PV forecast (wait half an hour after 201) | GET /api/operations/v2/forecast/results | "The previous task triggers PV forecast calculation in Flex."; stated |
| 4 | Calculate real-time baseline outside Flex (gross load minus PV; sample Python script) | none (offline) | needs steps 1 and 3; stated by the extractor, quote not re-verified here, so recorded as implied |
| 5 | Post real-time baseline | POST /api/operations/v1/forecast/results | "obtained in the previous task"; stated |
| 6 | Run Planning Optimizer | POST /api/operations/v1/optimize | needs gross load, baseline, PV forecast; implied ("calculate power plans") |
| 7 | Retrieve planned net load (after 201) | GET /api/operations/v1/timeseries/ | "After the previous request shows a success message (response code 201)"; stated |
| 8 | Retrieve thresholds for each controllable device | GET /api/operations/v1/thresholds/{resource_uid} | no order stated; last in document order; implied, low |

Outcome (step 7): planned net load per resource; the topic's next step is to compare it with site load to calculate savings (not documented how). Step 6 outcome: Flex prepares power plans "for all controllable devices like CHP units and batteries". Wait time after the optimizer: not documented.

## Mapping to graph API families (conflicts recorded, not resolved)

- `api-fam-forecasting` covers POST/GET `/api/operations/v1/forecast/results` and GET v2. `POST /api/operations/v1/forecast` (step 2) is in **neither** the graph family nor `flex_apis.yaml` (searched for the path; not found). New ApiOp node `api-forecast-trigger-pv` added, low.
- `flex_apis.yaml` has `/api/operations/v1/timeseries/{resource_uid}`; the topic writes `/api/operations/v1/timeseries/` and says "{site_uid}" without that placeholder in the URL. The thresholds spec path is `/api/operations/v1/thresholds/{resource_uid}` (matches).
- Program id: `pool_uid` in the optimizer body vs `program_uid` in the PV trigger. PV retrieve URL partly garbled; `start_utc` listed required but not in the URL. Not resolved.

## Flow

```mermaid
flowchart TD
  PRE[Prerequisites: site, devices, DER program, rate plan, API credentials] --> G[Post gross site load forecast]
  PRE --> T[Trigger PV forecast]
  T --> R[Retrieve PV forecast after 30 min]
  G --> B[Calculate baseline offline]
  R --> B
  B --> PB[Post real-time baseline]
  PB --> O[Run Planning Optimizer]
  O --> N[Retrieve planned net load]
  O --> TH[Retrieve thresholds]
```

## Review table

| ID | Claim | Evidence | Basis | Conf. | Decision | Comment |
|---|---|---|---|---|---|---|
| S-10 | API-only candidate journey | `site_sim_yearly.dita` | inferred (catalog reading) | low | [ ] approve [ ] reject [ ] needs-info | |
| retrieve-pv-forecast REQUIRES trigger-pv-forecast | PV retrieve after trigger | "The previous task triggers PV forecast calculation in Flex." | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| retrieve-planned-net-load REQUIRES run-planning-optimizer | Net load after optimizer 201 | "After the previous request shows a success message (response code 201)" | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| post-real-time-baseline REQUIRES calculate-real-time-baseline | Post what was calculated | "obtained in the previous task" | stated | high | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- Is this a "planning journey" (earlier SME question on Plan Flex)? Does it belong beside EVT- journeys or as an M&V/forecast area?
- Which upload endpoint is preferred: Flex API server `/forecasting/api/v1/result` ([energy_cost.dita](../../../documentation/src/xmlsrc/flex2020/adv_uc/energy_cost.dita)) or gateway `/api/operations/v1/forecast/results`? Not documented.
- Diagram not yet generated (mmdc not installed). Pending.
