# ADM-01: Create and apply a custom attribute

**Status:** proposed. **Variant:** FlexPlus UI; attributes may apply to accounts, service points, or devices. Reuses S-01 and SET-02 only for the resource types being populated.

**Stage 2f note (2026-12-01).** [solarpv/onboarding.dita](../../../documentation/src/xmlsrc/devices/solarpv/onboarding.dita) and [solarpv/dispatch.dita](../../../documentation/src/xmlsrc/devices/solarpv/dispatch.dita) name a device **custom attribute**, Dispatch Control Method (`dispatch_control_method`), that must be `POWER_SCHEDULE_CONTROL` for Autogrid Message bus devices or unset for SCADA ("Flex fails to produce any messages related to the dispatch of solar PV systems." if missing). The solarpv topics never link to the custom-attribute procedure or say where to create it, so the link to this journey is an **inferred, low-confidence** `REUSES` edge (SME to confirm). ADM-01's steps are unchanged.

## Ordered steps

1. Create a custom attribute in the FlexPlus admin workflow.
2. Populate its value on the relevant account, service point, or device using that resource's documented creation/edit path. Do not assume one population procedure covers every resource.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Create attribute | Admin access; exact role is not established. | [custatt_fp.dita](../../../documentation/src/xmlsrc/flexuiadmin/flexplusadmin/custatt_fp.dita); implied; medium |
| Populate value | Target resource exists or is being created. | [create_accounts.dita](../../../documentation/src/xmlsrc/accounts/create_accounts.dita), custom values use attribute ID; stated; medium |

**API operation:** None documented for custom-attribute definition in the reviewed evidence.

**Outcome check:** The cited admin topic supports attribute creation, but resource-by-resource propagation and display validation are not established; flag as undocumented.

## Flow

```mermaid
flowchart TD
  A[Create custom attribute] --> B[Select account, service point, or device path]
  R[Create resource through S-01 or SET-02 as needed] --> B
  B --> C[Populate using attribute ID where specified]
  C -. visibility/propagation check undocumented .-> D[Check]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| create-custom-attribute | Admin UI creates a custom attribute. | Add a custom attribute topic; custatt_fp.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| REUSES S-01 / SET-02 | Target resource setup is shared, not repeated here. | Account, service-point, device creation sources | implied | medium | [ ] approve [ ] reject [ ] needs-info | |
| check-custom-attribute | End-to-end population/visibility assertion is not documented. | Resource-specific sources are partial | implied | low | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- What roles can define attributes and which data types/constraints are supported?
- How is an attribute applied to existing resources versus during resource creation?
- Is there an API for creating attributes or validating propagation?
