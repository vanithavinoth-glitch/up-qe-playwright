# EVT-03: Schedule a battery charging or discharging event

**Status:** proposed. **Variant:** FlexPlus UI; DERMS - Aggregate Flexible Capacity - Energy Storage program; charge or discharge. Reuses S-03 and S-04 for configured program resources.

**Stage 2c update (2026-11-30, repaired-topic re-check).** The repaired [franklinwh/onboarding.dita](../../../documentation/src/xmlsrc/devices/franklinwh/onboarding.dita) adds a device-specific dispatch-integrity constraint: after a FranklinWH device is subscribed to a Flex program, Flex auto-creates a logical smart meter (`<device_id>_smartmeter`) and a Solar PV device (`<device_id>_solar_pv`), and "Deleting this automatically created logical smart meter impacts the ability of Flex to successfully dispatch the device." Energy consumption data per device is required for optimization "while subscribed to a DERMS - Aggregate Flexibility Capacity - Energy Storage program". **Naming conflict (recorded, not resolved):** the FranklinWH topic says "Aggregate Flexibility Capacity", this journey's source [schedule_battery_fcfdc.dita](../../../documentation/src/xmlsrc/events/standard_events/schedule_battery_fcfdc.dita) itself uses both "DERMS - Aggregate Flexibility Management - Energy Storage" (twice) and "DERMS - Aggregate Flexible Capacity - Energy Storage" (once) — three program-type spellings across the two sources; see [gaps.md](../gaps.md). The FranklinWH onboarding path itself is recorded under [SET-02](set-02-onboard-device.md); the full franklinwh folder journey check (dispatch, datastreams) belongs to the battery sub-stage.

**Stage 2d update (2026-12-01, EV charging family).** [der-evse/_index.dita](../../../documentation/src/xmlsrc/devices/der-evse/_index.dita) states "The DERMS - Aggregate Flexible Capacity - Energy Storage programs are recommended for this device model." — the program type this journey schedules against — and that the model "is intended to work with the Flex Message Bus for sending dispatch signals to downstream devices." No UI dispatch topic exists for der-evse, so no step changes: this is an evidence note linking the generic-EVSE device model (SET-02 stage-2d variant) to EVT-03's program type. Charging session data can be ingested via the ev-charging-sessions API, named without a `METHOD /path` (gap). Whether an EVT-03 charge/discharge event is the documented way to dispatch der-evse devices is **not documented**.

## Ordered steps

1. Select the required energy-storage program.
2. Schedule a Standard event without a template; set event times and choose PROGRAM, RESOURCE, or GROUP dispatch.
3. Select Fully charge or Fully discharge, review the summary, and publish.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Schedule | Energy-storage program exists. | [schedule_battery_fcfdc.dita](../../../documentation/src/xmlsrc/events/standard_events/schedule_battery_fcfdc.dita), “make sure to select a DERMS - Aggregate Flexible Capacity - Energy Storage program.”; stated; high |
| GROUP target | Resources in group have active program subscriptions. | schedule_battery_fcfdc.dita, Group dispatch instruction; implied; medium |

**API operation:** No API operation is documented for this UI-specific charge/discharge procedure. Do not equate it with EVT-06 API creation.

**Outcome check:** Procedure documents Publish but not the final event stage, battery command acceptance, or charge/discharge completion. Those checks are undocumented.

## Flow

```mermaid
flowchart TD
  P[S-03: energy-storage program] --> E[Configure Standard event]
  R[S-04 and target resources as applicable] --> E
  E --> D[Choose charge or discharge]
  D --> U[Review and Publish]
  U -. final state and device response undocumented .-> C[Check]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| schedule-battery-event | UI schedules charge/discharge on an energy-storage program. | “select a DERMS - Aggregate Flexible Capacity - Energy Storage program”; schedule_battery_fcfdc.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES energy-storage program | Program type is an explicit prerequisite. | Same quote; schedule_battery_fcfdc.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| check-battery-published | Device command acceptance/completion is not an evidenced check. | Schedule topic outcome section is empty; schedule_battery_fcfdc.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | |
| CONSTRAINT franklinwh-smartmeter-intact | Deleting the auto-created FranklinWH logical smart meter breaks Flex's ability to dispatch the device. | “Deleting this automatically created logical smart meter impacts the ability of Flex to successfully dispatch the device.”; franklinwh/onboarding.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2c (repaired topic). Device-specific; applies when the event targets FranklinWH devices. |

## Open questions

- Which battery models and program constraints are supported for each action?
- What device telemetry or event state confirms that charge/discharge completed?
- Are there timing, safety, or state-of-charge prerequisites absent from the topic?
- *Stage 2c:* Which program-type name is correct for battery events — "DERMS - Aggregate Flexibility Management - Energy Storage", "DERMS - Aggregate Flexible Capacity - Energy Storage" (both in schedule_battery_fcfdc.dita), or "DERMS - Aggregate Flexibility Capacity - Energy Storage" (franklinwh/onboarding.dita)?
- *Stage 2d:* Is an EVT-03 charge/discharge event the mechanism that dispatches DER: Electric Vehicle Supply Equipment devices over the Flex Message Bus, and what payload do downstream devices receive? No dispatch topic exists for der-evse.
