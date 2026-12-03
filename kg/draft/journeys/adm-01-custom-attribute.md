# ADM-01: Create and apply a custom attribute

**Status:** proposed. **Variant:** FlexPlus UI; attributes may apply to accounts, service points, or devices. Reuses S-01 and SET-02 only for the resource types being populated.

**Stage 2f note (2026-12-01).** [solarpv/onboarding.dita](../../../documentation/src/xmlsrc/devices/solarpv/onboarding.dita) and [solarpv/dispatch.dita](../../../documentation/src/xmlsrc/devices/solarpv/dispatch.dita) name a device **custom attribute**, Dispatch Control Method (`dispatch_control_method`), that must be `POWER_SCHEDULE_CONTROL` for Autogrid Message bus devices or unset for SCADA ("Flex fails to produce any messages related to the dispatch of solar PV systems." if missing). The solarpv topics never link to the custom-attribute procedure or say where to create it, so the link to this journey is an **inferred, low-confidence** `REUSES` edge (SME to confirm). ADM-01's steps are unchanged.

## Needs SME attention (stage 3, 2026-12-01)

1. **Role conflict (recorded, not resolved).** [user_permissions.dita](../../../documentation/src/xmlsrc/flexuiadmin/user/user_permissions.dita) lists "Create, modify, and delete custom attributes" under Application Administrator, and lets Participant and device manager create attributes. The same topic's FlexPlus note says "All users except those with the read only or resource aggregator roles have full access to all actions in the FlexPlus UI." Who may create attributes is therefore **unresolved** (edge confidence low).
2. **FlexPlus edit and delete are not documented.** [setting/custatt.dita](../../../documentation/src/xmlsrc/flexuiadmin/setting/custatt.dita) says the FlexPlus UI (Settings menu item) can "add, change, or delete" attributes but gives steps only for the classic UI. The classic delete steps (edit any group that uses the attribute first; the "currently used in groups" message; "removes the keys and values from all resources") are **not** carried into this journey. Whether they apply in FlexPlus is not documented.
3. **Edit conflict.** Classic Edit "reassign it to one or more of these levels"; the Add procedure says "you may not deselect already selected resources." Whether Edit can remove a level is unclear.
4. **Data Type.** The classic dialog has a Data Type field (String only). The FlexPlus procedure in [custatt_fp.dita](../../../documentation/src/xmlsrc/flexuiadmin/flexplusadmin/custatt_fp.dita) lists Name, Key and Applies to (Accounts / Service points / Devices) with no Data Type field. Recorded as a UI difference; the FlexPlus data type is not documented.

**Stage 3 evidence added.** [flexplusadmin/_index.dita](../../../documentation/src/xmlsrc/flexuiadmin/flexplusadmin/_index.dita): "go to the Settings section (under your profiile name in the top right corner) to perform administrative tasks." (typo as written). It names custom attributes, so step 1 now starts at that Settings section (new task `open-flexplus-settings`, stated/medium). [setting/custatt.dita](../../../documentation/src/xmlsrc/flexuiadmin/setting/custatt.dita) adds: attributes are tenant-specific; can be uploaded in a Flex-standard CSV (column format not documented); attributes "can be used to group resources for dispatch and reporting" ([setting/_index.dita](../../../documentation/src/xmlsrc/flexuiadmin/setting/_index.dita)). How a value is assigned to an individual resource is still **not documented** in these topics.

## Ordered steps

0. Open Settings under your profile name (top right) in the FlexPlus UI.
1. Create a custom attribute in the FlexPlus admin workflow.
2. Populate its value on the relevant account, service point, or device using that resource's documented creation/edit path. Do not assume one population procedure covers every resource.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Open Settings | FlexPlus UI user who can see Settings (roles not documented). | [flexplusadmin/_index.dita](../../../documentation/src/xmlsrc/flexuiadmin/flexplusadmin/_index.dita); stated; medium |
| Create attribute | Role: Application Administrator or Participant and device manager per role list; conflicts with FlexPlus full-access note (see above). | [user_permissions.dita](../../../documentation/src/xmlsrc/flexuiadmin/user/user_permissions.dita); stated; **low (conflict)** |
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

| REQUIRES open-flexplus-settings | Start at Settings under the profile name. | "Use the FlexPlus UI to perform administration tasks like managing custom attributes"; flexplusadmin/_index.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES role-custom-attribute-create | A permitted role is needed; sources conflict. | "Create, modify, and delete custom attributes"; user_permissions.dita | stated | low | [ ] approve [ ] reject [ ] needs-info | |

## Stage 7c pointer (2026-12-03): security snippet

The FlexPlus full-access note cited above is a conref from [_dita_resources/security.dita](../../../documentation/src/xmlsrc/_dita_resources/security.dita): "All users except those with the read only or resource aggregator roles have full access to all actions in the FlexPlus UI." The same snippet says users "with any role" can add, update and delete resources through Upload CSV, so the role conflict above now has a second statement against the two-role list. The snippet names no other role and no role creation or assignment. Conflict recorded, not resolved (see gaps.md).

## Open questions

- Stage 3: which role may create, edit or delete attributes in FlexPlus (role list vs "full access" note)? Is Application Administrator the same as "Flex administrator" (flexuiadmin/_index.dita)? Not documented.
- Stage 3: FlexPlus steps for edit/delete, delete-while-used-in-group behaviour, Data Type, CSV column format: not documented.
- What roles can define attributes and which data types/constraints are supported?
- How is an attribute applied to existing resources versus during resource creation?
- Is there an API for creating attributes or validating propagation?
