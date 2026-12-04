# CL-SET-02: Onboard a device under a service point in the classic UI

| Field | Value |
|---|---|
| ID | CL-SET-02 |
| Status | proposed |
| FlexPlus counterpart | [SET-02](../../journeys/set-02-onboard-device.md) (read-only) |
| Variant | Classic Flex UI manual add, and classic CSV upload. Model-specific detail stays in each device topic |
| Confidence | Medium for the common pattern; Low for any single model (only samples read: Google Nest, virtual devices) |

## Purpose

Describe the common classic pattern for adding and viewing devices, shared across many device-model onboarding topics, plus the generic CSV upload. Sources: [googlenest/onboarding](../../../extracted/src/xmlsrc/devices/googlenest/onboarding.dita.json) (read in detail), [virtual/onboarding](../../../extracted/src/xmlsrc/devices/virtual/onboarding.dita.json), [virtual/prereq](../../../extracted/src/xmlsrc/devices/virtual/prereq.dita.json), [view_devices](../../../extracted/src/xmlsrc/devices/view_devices.dita.json), [uploading/_index](../../../extracted/src/xmlsrc/uploading/_index.dita.json).

Classic onboarding tasks (task-level `variants.ui = classic`) exist in the following folders under `devices/` (from the extracted task list; per-model steps were not re-read for this page): addenergie, amazonsmart, aquanta, chargepoint, chp, der-evse, der_battery, derdlc, eaton, emersonsensi, enphase, first_alert, franklinwh, generac, generic-bess, googlenest, honeywellhome, honeywelltherm, jetcharge, meters, mysa, newmotion, openadr (price_sig_ob, simple_sig_ob), pfdrive, rheem, sinope, solaredge_pv, solaredge_storage, solarpv, trane, virtual, wallbox. Classic CSV **update** tasks exist for derdlc, emersonsensi, optiwatt, sinope, smartcars, sonnenBatterie, teslapowerwall, wallbox.

## Preconditions

- Service point exists: «select a service point to which you want to add a Google Nest device» (googlenest, stated). Account and service point for CSV: «Specify the unique ID of the account in Flex to which you want to add the device.»
- Model enrollment data from Uplight: «Use the Uplight-provided CSV file as the source of information» (googlenest).
- CSV upload role: «Flex users assigned the Flex Administrator or Participant and Device Manager role can upload Flex-standard CSV files» ([uploading/_index](../../../extracted/src/xmlsrc/uploading/_index.dita.json)). Upload prerequisites: 10 MB, standard format, .csv/.zip, correct order (extractor summary).

## Ordered steps (common pattern as stated in googlenest; other models follow the same UI path per their extracted `ui_path`)

| # | Step | UI path | Source |
|---|---|---|---|
| 1 | Log on and select a service point | Resources > Service Points > service point | googlenest |
| 2 | Add a device | Devices tab > Add Devices > Add Devices | googlenest |
| 3 | Enter a unique device ID, device model; the protocol is set by the model; model-specific identifiers | same | googlenest (Nest: Remote Group id and Thermostat Id from the Uplight-provided file) |
| 4 | Leave Plannable / Controllable at defaults unless the topic says otherwise | same | googlenest: defaults False |
| 5 | Save | same | googlenest |
| Alt | CSV: header `version:v3`, one row per device, type D_2, action add (edit to update); upload | Resources > Accounts > Manage > Import from CSV | googlenest: «To add devices, specify add.To edit devices, specify edit.» |

Virtual devices differ: placeholder service point, child program ID as identifier, Virtual model and protocol, pool tenant, pool ID, template ID ([virtual/onboarding](../../../extracted/src/xmlsrc/devices/virtual/onboarding.dita.json)). Template ID: Program > Options > Event Templates > open template > read `[event_id]=` in the address bar («This value is the template ID of the selected event template.», [virtual/prereq](../../../extracted/src/xmlsrc/devices/virtual/prereq.dita.json)). Virtual dispatch is covered by K2 (events), not here.

## Outcomes and checks

- CSV: «it sends an email to the user logged into Flex with CSV Upload Result in the subject line» (uploading/_index).
- View: Devices tab > search or select device ID; «Wildcard searches are not case sensitive.» (view_devices).
- Manage: Device Overview > Device Management > Deactivate or Transfer; caveat: deactivation for third-party-vendor devices «may not ensure that the device is excluded from a Flex event» (view_devices, quote as extracted).
- Per-device outcome statements: not re-read for each model.

## API / CSV parallels

- CSV path `Resources > Accounts > Manage > Import from CSV` (many models; `Resources > Manage > Import from CSV` in uploading/_index — both wordings kept).
- API: `POST /api/v1/custome...` is shown only as a truncated path in the franklinwh classic task ui_path (not re-read; not claimed).

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic | FlexPlus (SET-02 page) |
|---|---|---|
| Add path | `Resources > Service Points > service point > Devices > Add Devices > Add Devices` | FlexPlus UI per model (see SET-02 stages) |
| CSV roles | Flex Administrator or Participant and Device Manager | uploading section for FlexPlus: any role (conref) — conflict recorded |
| Protocol casing (Nest) | UI sets protocol to `nest`; API table and example say `Nest` | Not compared — open question in googlenest extraction |
| CSV path wording | `Resources > Accounts > Manage > Import from CSV` vs `Resources > Manage > Import from CSV` | FlexPlus CSV path not documented in googlenest topic |

## Open questions

CLQ-111 to CLQ-114. Per-model coverage is not exhaustive: the model list above is names only.
