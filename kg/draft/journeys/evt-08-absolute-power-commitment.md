# EVT-08: Schedule an absolute power commitment event (ABSOLUTE_POWER_DISPATCH)

**Status:** proposed (added stage 7b, 2026-12-03). **Confidence:** low. **Variant:** FlexPlus UI. **API path:** the topic says absolute power dispatch is available "only with the FlexPlus UI or REST APIs" but names **no API operation** (not documented); the UI path is the only path described here. Keep UI and API separate; no USES_API edge is made. The events-v1 create operation documents `absolute_power_commitments` (see graph node `api-fam-events-v1-other`), but no source links it to this UI journey.

**Decision:** new journey. [abs_power_commit.dita](../../../documentation/src/xmlsrc/flex2020/abs_power_commit.dita) has prerequisites, ordered steps and an outcome, and links 2 other topics: it defers program creation to "Get started with flexibility management" (`gsflex2020.dita`) and reuses market-product blocks from [mkt_prod_create.dita](../../../documentation/src/xmlsrc/flex2020/mkt_prod_create.dita) (extractor-recorded conref ids `mkt_fcr_create_flexevent2`, `mkt_prod_to_prog1`). Market-product steps are the shared sub-journey [S-09](s-09-market-product.md). It is not an EVT-03 variant: EVT-03 uses a Standard event with Fully charge / Fully discharge; this journey uses a market product and dashboard cell, and "Dispatch is independent of baseline power" (extracted constraint).

## Ordered steps

| # | Step | Prerequisite | Outcome / check | Evidence; basis |
|---|---|---|---|---|
| 1 | Configure a DERMS - Aggregate Flexible Capacity - Energy Storage program | ([S-03](s-03-create-program.md); topic points to classic-tagged `gsflex2020`) | not documented | "by following the instructions in the Get started with flexibility management topic"; stated, medium |
| 2 | Create an ABSOLUTE_POWER_DISPATCH market product ([S-09](s-09-market-product.md)) | step 1 | product appears in Market Products (shared steps) | `abs_power_commit.dita`; stated |
| 3 | Add the product to the program and to each subscribed device (S-09) | step 2 | not documented | "After creating a market product, add the product to the program of your interest."; stated, high |
| 4 | Dashboard > Market Product selector > choose the product > click a cell > Create Absolute Power Commitment; choose Absolute Power Dispatch (kW), Maximum Power Consumption or Maximum Power Production | step 3 | event appears on the dashboard; value, downwards arrow or upwards arrow shown | "select the market product that you created in the previous procedure."; stated, high |

Batteries: Maximum Power Production is described as Flex commanding "all batteries under the program" to discharge; that batteries are required for the event is **implied**, low (device requirements beyond market-product eligibility: not documented). Field label for entering the kW value: not documented.

## Related use (not part of the path)

- [precharge_battery.dita](../../../documentation/src/xmlsrc/flex2020/adv_uc/precharge_battery.dita) Option 2 reuses steps 2 to 4 to pre-charge batteries; Option 1 (Fully Charge, classic UI) is excluded. The pre-charge duration calculation and Option 2 are a use-case variant (sub-journey), not a separate journey.

## Flow

```mermaid
flowchart TD
  P[Program: DERMS - Aggregate Flexible Capacity - Energy Storage] --> M[S-09: create ABSOLUTE_POWER_DISPATCH market product]
  M --> A[Add product to program and subscribed devices]
  A --> E[Dashboard > Market Product selector > cell > Create Absolute Power Commitment]
  E --> O[Event on dashboard: power value or arrow]
```

## Review table

| ID | Claim | Evidence | Basis | Conf. | Decision | Comment |
|---|---|---|---|---|---|---|
| EVT-08 | New journey (UI only) | `abs_power_commit.dita` | inferred (catalog reading) | low | [ ] approve [ ] reject [ ] needs-info | |
| schedule-absolute-power-commitment-event REQUIRES add-market-product-to-program | Product must be added first | "select the market product that you created in the previous procedure." | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| EVT-08 RELATED_TO api-fam-events-v1-other | API has `absolute_power_commitments`; no source links them | node note | implied | low | [ ] approve [ ] reject [ ] needs-info | |

## Conflicts and open questions

- Capability sentence "FlexPlus UI or REST APIs" vs market products "only with the FlexPlus UI" ([mkt_concept.dita](../../../documentation/src/xmlsrc/flex2020/mkt_concept.dita)); no REST operation named. Not resolved.
- Dashboard navigation differs from `flex_event/_index.dita` (Dashboard > Market VPP > Flexibility) ([EVT-07](evt-07-flexibility-commitment.md)).
- "Absolute Power Dispatch" is both a dispatch type in the window and a market-product commitment type.
- Program-type naming differs across topics (gaps.md).
- Diagram not yet generated (mmdc not installed). Pending.
