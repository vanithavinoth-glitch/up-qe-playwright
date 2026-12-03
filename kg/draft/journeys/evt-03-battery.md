# EVT-03: Schedule a battery charging or discharging event

**Status:** proposed. **Variant:** FlexPlus UI; DERMS - Aggregate Flexible Capacity - Energy Storage program; charge or discharge. Reuses S-03 and S-04 for configured program resources.

**Stage 2c update (2026-11-30, repaired-topic re-check).** The repaired [franklinwh/onboarding.dita](../../../documentation/src/xmlsrc/devices/franklinwh/onboarding.dita) adds a device-specific dispatch-integrity constraint: after a FranklinWH device is subscribed to a Flex program, Flex auto-creates a logical smart meter (`<device_id>_smartmeter`) and a Solar PV device (`<device_id>_solar_pv`), and "Deleting this automatically created logical smart meter impacts the ability of Flex to successfully dispatch the device." Energy consumption data per device is required for optimization "while subscribed to a DERMS - Aggregate Flexibility Capacity - Energy Storage program". **Naming conflict (recorded, not resolved):** the FranklinWH topic says "Aggregate Flexibility Capacity", this journey's source [schedule_battery_fcfdc.dita](../../../documentation/src/xmlsrc/events/standard_events/schedule_battery_fcfdc.dita) itself uses both "DERMS - Aggregate Flexibility Management - Energy Storage" (twice) and "DERMS - Aggregate Flexible Capacity - Energy Storage" (once) — three program-type spellings across the two sources; see [gaps.md](../gaps.md). The FranklinWH onboarding path itself is recorded under [SET-02](set-02-onboard-device.md); the full franklinwh folder journey check (dispatch, datastreams) belongs to the battery sub-stage.

**Stage 2d update (2026-12-01, EV charging family).** [der-evse/_index.dita](../../../documentation/src/xmlsrc/devices/der-evse/_index.dita) states "The DERMS - Aggregate Flexible Capacity - Energy Storage programs are recommended for this device model." — the program type this journey schedules against — and that the model "is intended to work with the Flex Message Bus for sending dispatch signals to downstream devices." No UI dispatch topic exists for der-evse, so no step changes: this is an evidence note linking the generic-EVSE device model (SET-02 stage-2d variant) to EVT-03's program type. Charging session data can be ingested via the ev-charging-sessions API, named without a `METHOD /path` (gap). Whether an EVT-03 charge/discharge event is the documented way to dispatch der-evse devices is **not documented**.

**Stage 2f update (2026-12-01, solar / DER / storage).** Two 2f folders document battery-style dispatch limited to **fully charge / fully discharge**, matching this journey's options; neither documents the scheduling steps, so no step changes. **Enphase** ([enphase/dispatch.dita](../../../documentation/src/xmlsrc/devices/enphase/dispatch.dita), FlexPlus-tagged subsection): "Dispatch Enphase devices with a DERMS - Aggregate Flexible Capacity - Energy Storage program like any other energy storage asset through flexibility events."; "The current release of Flex supports only the fully charge and fully discharge events for the Enphase devices."; "Flex doesn't provide any device-specific input forms to specify a load reduction strategy." The FlexPlus screen is shown only as an image (no step text, no navigation path, no event-creation method) — recorded as a conditional branch with `implied`/`low` (inferred) basis. **SolarEdge Storage** ([solaredge_storage/dispatch.dita](../../../documentation/src/xmlsrc/devices/solaredge_storage/dispatch.dita), UI not stated): "You can dispatch SolarEdge storage devices with the DERMS - Aggregate Flexible Capacity - Energy Storage programs."; "Flex currently doesn't support specifying target power values with the SolarEdge events."; "Flex sends control signals to each logical storage entity and not to individual batteries." No procedure; evidence note only. **Not mapped to EVT-03:** the SolarEdge Inverter dispatch (classic-only Storage Control / DLC event-template screens — excluded), Generac and CHP (behavioural description only: marginal-cost ordering and ramp rates, no steps), Solar PV (message-bus/SCADA behaviour), Power Factors (monitoring-only), and meters, DER: Battery Storage, DER: DLC (no dispatch topic). `der_battery/_index.dita` says the model is used to "onboard and dispatch generic batteries" but the folder has no dispatch topic — whether EVT-03 applies to DER: Battery Storage is **not documented**. Program-type spelling: `enphase/dispatch.dita` uses "Aggregate Flexible Capacity", `enphase/_index.dita` and `der_battery/_index.dita` use "Aggregate Flexibility Capacity" (conflict recorded in [gaps.md](../gaps.md)).

## Ordered steps

**Stage 7b pointer (2026-12-03).** Related but separate journeys from `flex2020`: [EVT-07](evt-07-flexibility-commitment.md) (flexibility commitment event on the Market VPP dashboard, same program type), [EVT-08](evt-08-absolute-power-commitment.md), [EVT-09](evt-09-frequency-response-fcas.md) and the shared [S-09](s-09-market-product.md). `flex2020/flex_event/flex_event_classic.dita` also mentions Fully charge / Fully discharge in the classic UI (excluded; its final dispatch action is not documented). No step on this page changed.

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
| dispatch-enphase-events | Enphase devices are dispatched through flexibility events on a DERMS energy-storage program, fully charge / fully discharge only; the FlexPlus screen is an image only. | “Dispatch Enphase devices with a DERMS - Aggregate Flexible Capacity - Energy Storage program like any other energy storage asset through flexibility events.”; enphase/dispatch.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | Stage 2f. No steps documented; that this is the EVT-03 procedure is an inference. **Needs SME attention.** |
| REQUIRES dispatch-enphase-events -> S-04 | The Enphase device must be subscribed to the DERMS program before dispatch. | Same quote; enphase/dispatch.dita | implied | medium | [ ] approve [ ] reject [ ] needs-info | Stage 2f. Stated for the program/devices only implicitly. |
| CONSTRAINT solaredge-storage-charge-discharge-only | SolarEdge storage events offer only fully charge or fully discharge; no target power values. | “Flex currently doesn't support specifying target power values with the SolarEdge events.”; solaredge_storage/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2f. Evidence note only (no graph node); no dispatch procedure documented. |

## Open questions

- Which battery models and program constraints are supported for each action?
- What device telemetry or event state confirms that charge/discharge completed?
- Are there timing, safety, or state-of-charge prerequisites absent from the topic?
- *Stage 2c:* Which program-type name is correct for battery events — "DERMS - Aggregate Flexibility Management - Energy Storage", "DERMS - Aggregate Flexible Capacity - Energy Storage" (both in schedule_battery_fcfdc.dita), or "DERMS - Aggregate Flexibility Capacity - Energy Storage" (franklinwh/onboarding.dita)?
- *Stage 2d:* Is an EVT-03 charge/discharge event the mechanism that dispatches DER: Electric Vehicle Supply Equipment devices over the Flex Message Bus, and what payload do downstream devices receive? No dispatch topic exists for der-evse.
- *Stage 2f:* Is the Enphase FlexPlus dispatch (screenshot-only) the same Standard-event-without-template procedure as EVT-03, and how are the SolarEdge Storage fully charge/discharge events created? Neither topic documents steps, UI path, or event creation.
- *Stage 2f:* Does DER: Battery Storage have a dispatch procedure? Its `_index` says "onboard and dispatch generic batteries" but the folder has no dispatch topic.
