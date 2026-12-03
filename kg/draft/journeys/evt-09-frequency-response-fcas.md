# EVT-09: Schedule a frequency response event (dynamic frequency response, FCAS)

**Status:** proposed (added stage 7b, 2026-12-03). **Confidence:** medium-low. **Variant:** FlexPlus UI; market product type DYNAMIC_FREQUENCY_RESPONSE; market AEMO-NEM for FCAS. **API:** none named in the dynamic_freq topics. The graph node `api-fam-frequency-response-events` documents a REST create; its relationship to this UI path is **not documented**, so the edge is `implied`, low, and the paths stay separate.

**Decision:** new journey. [manage.dita](../../../documentation/src/xmlsrc/flex2020/dynamic_freq/manage.dita) is a step-by-step configure-then-schedule procedure with stated prerequisites and an outcome; [fcas.dita](../../../documentation/src/xmlsrc/flex2020/dynamic_freq/fcas.dita) reuses its blocks by conref; [fcas_add_params.dita](../../../documentation/src/xmlsrc/flex2020/dynamic_freq/fcas_add_params.dita) and [fcas_flex_calc.dita](../../../documentation/src/xmlsrc/flex2020/dynamic_freq/fcas_flex_calc.dita) add parameter-set and flexibility-calculation content; droop curve and market-product steps are in [mkt_prod_create.dita](../../../documentation/src/xmlsrc/flex2020/mkt_prod_create.dita). Not an EVT-03 variant (different event type, market product required).

## Ordered steps

| # | Step | Prerequisite | Outcome / check | Evidence; basis |
|---|---|---|---|---|
| 1 | Create a droop curve (Energy Markets > Droop Curves) | none stated | not documented | `manage.dita` / `mkt_prod_create.dita`; stated |
| 2 | Create a DYNAMIC_FREQUENCY_RESPONSE market product ([S-09](s-09-market-product.md)); commitment type DROOP_CURVE_COMMITMENT; choose the droop curve | step 1 | product listed (not stated for this variant) | "Select the droop curve created in step 1"; stated |
| 3 | Add the product to the program (DERMS - Aggregate Flexible Capacity - Energy Storage recommended); review with Uplight Flex Client Success whether more parameter sets are needed | step 2; program from [S-03](s-03-create-program.md) | not documented | "review your use cases with Uplight Flex Client Success to determine if your market product needs additional parameter sets."; stated |
| 4 | Assign the product to each subscribed device; device-level parameter sets are required for FCAS | step 3; devices subscribed ([S-04](s-04-subscribe-resources.md)) | not documented | "DYNAMIC_FREQUENCY_RESPONSE market product that you assigned to the program."; stated |
| 5 | Contractual droop curves defined by Uplight (users cannot do this) | step 4 | verification not documented | "after completing the tasks listed in the sections above."; stated |
| 6 | Wait at least 24 hours for forecasts | steps 1 to 5 | none | "wait for at least 24 hours to allow Flex to generate all the necessary forecasts"; stated |
| 7 | Dashboard > Flexibility > Market Product selector > cell > Create Frequency Response Event | step 6 | "Flex creates a frequency response event for the selected time and duration." | `manage.dita`; stated, high |
| 8 | Optional: monitor `to.<TENANT_ID>.dispatch` / `.event` topics with a Kafka client (Flex Message Bus) | event scheduled | procedure to set up the Kafka client not documented | `manage.dita`, `fcas.dita` |

Available flexibility per program is the sum of eligible device flexibility ([fcas_flex_calc.dita](../../../documentation/src/xmlsrc/flex2020/dynamic_freq/fcas_flex_calc.dita)); no user steps. FCAS parameter sets can be created only by Uplight; `fcas_add_params` gives no UI path to edit values.

## Flow

```mermaid
flowchart TD
  C[Create droop curve] --> M[S-09: create DYNAMIC_FREQUENCY_RESPONSE market product]
  M --> A[Add product to program]
  A --> D[Assign product to devices + device parameter sets]
  D --> U[Uplight defines contractual droop curves]
  U --> W[Wait 24 hours for forecasts]
  W --> E[Dashboard > Flexibility > Create Frequency Response Event]
  E --> O[Event created]
  E -.-> K[Optional: Message Bus topics]
```

## Review table

| ID | Claim | Evidence | Basis | Conf. | Decision | Comment |
|---|---|---|---|---|---|---|
| EVT-09 | New journey | `manage.dita` and 3 linked topics | inferred (catalog reading) | medium | [ ] approve [ ] reject [ ] needs-info | |
| schedule-frequency-response-event REQUIRES fcas-forecast-wait-24h | 24 hour wait | quote in step 6 | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| schedule-frequency-response-event REQUIRES define-contractual-droop-curves | Uplight step before scheduling | "After you complete all the program configuration tasks" | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| EVT-09 RELATED_TO api-fam-frequency-response-events | API parallel | none cross-referenced | implied | low | [ ] approve [ ] reject [ ] needs-info | |

## Conflicts and open questions

- `manage.dita` names the program "DERMS - Aggregate Flexible Capacity - Energy Storage" but a note refers to "DERMS - Aggregate Capacity Commitment - Energy Storage" (not resolved).
- "Uplight Flex Client Success" (parameter sets) vs "Uplight Flex Client Service" (droop curves): same team? Not resolved.
- Step text "Log on to the new Flex UI" vs "FlexPlus UI" elsewhere (assumed same, not resolved).
- `fcas_add_params`: `assessment_period_sec` is described as "The ramp rate in kilowatts per second." (same wording as device-level `ramp_rate_sec`); contractual curve called single-sided yet lists high and low properties. Not resolved.
- How a device is subscribed in this flow; how contractual curves are verified: not documented.
- Diagram not yet generated (mmdc not installed). Pending.
