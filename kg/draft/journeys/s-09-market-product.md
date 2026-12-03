# S-09: Create a market product and make a program and its devices eligible (shared sub-journey)

**Status:** proposed (added stage 7b, 2026-12-03). **Confidence:** medium. **Variant:** FlexPlus UI only (the topics say market products are "only with the FlexPlus UI"; classic UI not to be used). **API:** none named (not documented), except one device PATCH for discrete power values (below).

**Why a shared sub-journey:** four topics cite each other's steps. [mkt_prod_create.dita](../../../documentation/src/xmlsrc/flex2020/mkt_prod_create.dita) holds the procedures; [abs_power_commit.dita](../../../documentation/src/xmlsrc/flex2020/abs_power_commit.dita) and [fcas.dita](../../../documentation/src/xmlsrc/flex2020/dynamic_freq/fcas.dita) reuse its blocks; [manage.dita](../../../documentation/src/xmlsrc/flex2020/dynamic_freq/manage.dita) and [discrete_power.dita](../../../documentation/src/xmlsrc/flex2020/flex_event/discrete_power.dita) restate them. [mkt_concept.dita](../../../documentation/src/xmlsrc/flex2020/mkt_concept.dita) defines the terms (no procedures). It is reused by [EVT-07](evt-07-flexibility-commitment.md) (when the tenant has market products), [EVT-08](evt-08-absolute-power-commitment.md) and [EVT-09](evt-09-frequency-response-fcas.md).

## Ordered steps (common spine)

1. Create the market product (Energy Markets > Market Products > plus icon). Variants by product type and commitment type, kept separate:
   - **EVENT_BASED + FLEXIBILITY_BASED** (flexibility relative to a baseline; also in `discrete_power.dita`, where the generated product ID must be noted).
   - **EVENT_BASED + ABSOLUTE_POWER_DISPATCH** (no baseline).
   - **DYNAMIC_FREQUENCY_RESPONSE + DROOP_CURVE_COMMITMENT**: first create a droop curve (Energy Markets > Droop Curves); market AEMO-NEM prompts FCAS-tailored optimization.
2. Optional, outside the UI: create product parameters / the parameter set by contacting Uplight (Client Success). "Flex does not allow creating parameters without Uplight Flex Client Success" (extracted constraint). No UI/API mechanism or turnaround documented.
3. Add the product to the program (Programs > program > Market Products > plus icon). Hard-wired to DERMS - Aggregate Flexible Capacity - Energy Storage in the topic.
4. Assign the product to each device subscribed to the program (device > Market Products > plus icon). Rule: each device must be associated with at least one of the program's market products.

Order stated: step 3 after 1 ("After creating a market product, add the product to the program of your interest." in `abs_power_commit.dita`); step 4 after 3 and after devices subscribe ("open each device that has subscribed to the program.").

**Discrete power values (battery, sub-variant, not a journey):** [discrete_power.dita](../../../documentation/src/xmlsrc/flex2020/flex_event/discrete_power.dita) adds: Uplight creates the parameter set; add market-product eligibility to the battery; set `discrete_power_values` in the UI (P button > Edit Parameter Set) or by `PATCH https://<flex_gateway_fqdn>/api/configuration/v1/devices/{device_id}`. Scheduling afterwards is **not documented** ("Event scheduling after configuration is not documented"), so it is a sub-journey with a gap, not a journey. The path `.../devices/{device_id}` differs from graph node `api-devices-update` (`PATCH /api/configuration/v1/devices`, id in body); conflict recorded, not resolved.

**Constraint (stated):** "Flex does not support controllable service points with market products" (`mkt_prod_create.dita`, topic-level constraint).

## Flow

```mermaid
flowchart TD
  DC[FCAS only: create droop curve] --> MP[Create market product]
  MP --> PS[Optional: parameter set via Uplight Client Success]
  MP --> AP[Add product to program]
  AP --> AD[Assign product to subscribed devices]
  S4[S-04 devices subscribed] --> AD
```

## Review table

| ID | Claim | Evidence | Basis | Conf. | Decision | Comment |
|---|---|---|---|---|---|---|
| add-market-product-to-program REQUIRES create-market-product | Product before program assignment | "After creating a market product, add the product to the program of your interest." | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| assign-market-product-to-devices REQUIRES add-market-product-to-program | Device assignment after program | "the market product that you assigned to the program." | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| assign-market-product-to-devices REQUIRES S-04 | Devices must be subscribed | "open each device that has subscribed to the program." | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| create-market-product (DFR) REQUIRES create-droop-curve | Droop curve first | "Select the droop curve created in step 1" | stated | high | [ ] approve [ ] reject [ ] needs-info | |

## Conflicts and open questions

- Which markets exist: only "AEMO-NEM" named. The "tenant contains market products" rule: not documented.
- "Uplight Client Success" ([discrete_power.dita](../../../documentation/src/xmlsrc/flex2020/flex_event/discrete_power.dita)) vs "Uplight Flex Client Success" ([mkt_prod_create.dita](../../../documentation/src/xmlsrc/flex2020/mkt_prod_create.dita)) vs "Uplight Flex Client Service" ([manage.dita](../../../documentation/src/xmlsrc/flex2020/dynamic_freq/manage.dita)): not resolved.
- Product-to-program step is tied to one program type; other types not documented. `hierarchical*.dita` say not to use market products with hierarchical dispatch.
- The `market-prod-param` source mentioned in the stage brief was not located in this pass (Pending).
- Diagram not yet generated (mmdc not installed). Pending.
