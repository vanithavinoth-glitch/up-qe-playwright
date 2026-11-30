# EVT-01: Schedule and publish a standard DR event

**Status:** proposed. **Variant:** FlexPlus UI; with or without a template; PROGRAM, RESOURCE, or GROUP targeting. Reuses S-03 and S-04; setup/device prerequisites only when needed by the selected target. EcobeePlus may require S-02 and a bulk-add wait, whose duration is unresolved.

**Stage 2b update (2026-11-30, thermostats part 1).** The device-specific control-strategy branch now has four more documented FlexPlus Control Strategy screens: **Google Nest** (peak offset -4.0 to 4.0 °F; preconditioning offset -3.0 to 3.0 °F; duration 1-180 min; no preconditioning for Critical Rush Hour events), **Honeywell Home** and **Amazon Smart Thermostat** (event mode Cooling/Heating; peak offset -5 to +5; optional preconditioning and 0-10 s randomization), and **Honeywell TCC** (without a peak offset for the configured mode, "The event runs successfully without changing the thermostat temperature.", per [honeywelltherm/dispatch.dita](../../../documentation/src/xmlsrc/devices/honeywelltherm/dispatch.dita)). Model-specific dispatch constraints, cited on each source topic:

- Google Nest ([googlenest/dispatch.dita](../../../documentation/src/xmlsrc/devices/googlenest/dispatch.dita)): wait "at least 5 minutes between adding a new Google Nest device to a Flex program and dispatching"; lead time "must not exceed seven days (168 hours)"; a Nest group "must have at least 10 thermostats for the dispatch to be successful"; Critical Rush Hour events need Mandatory, ≥40 min lead, no preconditioning; late cancels may still count against the Google Nest daily event quota; lead times "may be configured with different minimum lead time requirements" per environment.
- Honeywell Home, Honeywell TCC, Amazon Smart Thermostat ([honeywellhome/dispatch.dita](../../../documentation/src/xmlsrc/devices/honeywellhome/dispatch.dita), honeywelltherm/dispatch.dita, [amazonsmart/dispatch.dita](../../../documentation/src/xmlsrc/devices/amazonsmart/dispatch.dita)): devices must be on the ACL, and "Always schedule only one event at a time while using this device model" — schedule a new event only when none is idle, pending, or active. The minimum interval between consecutive events is a conref (`#residio-cons-event-gap`) whose value is **not documented** in these topics.

These are EVT-01 branches per the ecobee precedent, not new journeys; the scheduling procedure itself is unchanged. The Amazon FlexPlus Control Strategy list shows no Precondition Duration field, unlike its classic screen — recorded as a conflict in [gaps.md](../gaps.md), not resolved.

**Stage 2c update (2026-11-30, thermostats part 2).** Four more documented FlexPlus Control Strategy branches: **Emerson Sensi** (Unit default Fahrenheit; mandatory Peak Period Offset 1–9; optional Precondition Offset 1–9 with Precondition Duration 1–240 min — "If either parameter is missing, no preconditioning action is done by Flex.", [emersonsensi/dispatch.dita](../../../documentation/src/xmlsrc/devices/emersonsensi/dispatch.dita)); **Sinopé** (Enable Rampup / Enable Recovery 15-minute intervals; optional Precondition Duration 30–180 min, [sinope/dispatch.dita](../../../documentation/src/xmlsrc/devices/sinope/dispatch.dita)); **Mysa** (Unit default Celsius; mandatory Event Mode Cooling (Summer)/Heating (Winter); mandatory Peak Period Offset −10 to +10; optional preconditioning offset −10 to +10 and duration 1–180 min, [mysa/dispatch.dita](../../../documentation/src/xmlsrc/devices/mysa/dispatch.dita)); and **Trane** (optional precondition duration only — "Flex doesn't collect any temperature offset inputs for Trane.", [trane/dispatch.dita](../../../documentation/src/xmlsrc/devices/trane/dispatch.dita)). Model-specific dispatch constraints:

- Sinopé: schedule, update, or cancel an event with Sinopé devices "at least 2.5 hours (150 minutes) prior to the event start time, inclusive of the preconditioning time" (sinope/dispatch.dita).
- Mysa: "Ensure a gap of 30 minutes between scheduling and canceling an event targeting Mysa devices." — deleting within 30 minutes "might fail to delete it, which can lead to unintended dispatch of devices" (mysa/dispatch.dita).
- Trane: valid range and default of the precondition duration are not documented.
- FlexPlus defaults for the Sinopé Enable Rampup/Recovery checkboxes and the Mysa Enable Preconditioning option are not stated (the classic screens state defaults); recorded in gaps.md.

These are EVT-01 branches per the same precedent, not new journeys. The repaired sonnenBatterie/Tesla Powerwall update topics change nothing in EVT-01.

## Ordered steps

1. Create/select a compatible DR program (S-03) and configure the required subscription/target resources (S-04 as applicable).
2. Choose the scheduling path: without a template, or with an existing event template. Select program, event type/times, target dispatch type, control strategy, and notifications.
3. Review the summary and publish.
4. For EcobeePlus bulk additions, observe the documented minimum waiting-time constraint before dispatch; the actual duration is not stated in this evidence set.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Schedule | Program exists. | [schedule_fp.dita](../../../documentation/src/xmlsrc/events/standard_events/schedule_fp.dita), “Select the required program”; implied; medium |
| Group target only | Group contains resources with active program subscriptions. This is not treated as a universal requirement for all dispatch types. | schedule_fp.dita, GROUP targeting instruction; inferred; low |
| Ecobee bulk path | Wait after bulk device add; duration/applicability unclear. | [dispatch.dita](../../../documentation/src/xmlsrc/devices/ecobee/dispatch.dita), minimum waiting time is mentioned without a resolved duration; inferred; low |

**API operation:** No API operation is linked to this UI scheduling wizard. API creation is separate under EVT-06.

**Outcome check:** Draft stage is documented. The stage after Publish and actual dispatch timing are not mapped by the source; explicitly undocumented.

## Flow

```mermaid
flowchart TD
  P[S-03: program] --> S[Select template or continue without one]
  R[S-04 / target resources as applicable] --> S
  E[S-02 and conditional Ecobee bulk wait] -. EcobeePlus only .-> S
  S --> D[Configure standard event and target]
  D --> U[Review and Publish]
  U -. final stage and dispatch timing undocumented .-> C[Check]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| schedule-standard-event | UI supports standard-event scheduling and publish. | “Review the details, and then click Publish.”; schedule_fp.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES schedule -> program | Select a required program before scheduling. | “Select the required program”; schedule_fp.dita | implied | medium | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES schedule -> S-04 | Active subscription is a conditional prerequisite for GROUP targeting only. | “resources with active subscriptions”; schedule_fp.dita | inferred | low | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES schedule -> Ecobee wait | Conditional bulk Ecobee dependency; weakly specified. | “minimum waiting time”; ecobee/dispatch.dita | inferred | low | [ ] approve [ ] reject [ ] needs-info | |
| check-event-published | Expected post-Publish stage/dispatch is unknown. | Event stage inventory lists stages but does not map Publish; event_snippets.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | |
| configure-nest-control-strategy | Google Nest events use a FlexPlus Control Strategy with peak/preconditioning offsets and duration. | “the preconditioning feature isn't supported for Critical Rush Hour events”; googlenest/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2b. |
| REQUIRES nest dispatch -> 5-min wait | Wait at least 5 minutes between adding a Nest device to a program and dispatching it. | “Wait at least 5 minutes between adding a new Google Nest device to a Flex program and dispatching”; googlenest/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2b. |
| REQUIRES nest dispatch -> group size | A Nest remote group needs at least 10 thermostats for a successful dispatch. | “must have at least 10 thermostats for the dispatch to be successful”; googlenest/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2b. |
| configure-honeywell-home-control-strategy | Honeywell Home events use a FlexPlus Control Strategy with event mode, peak offset, optional preconditioning and randomization. | “helps Flex dispatch devices randomly between an interval of 0 to 10 seconds”; honeywellhome/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2b. |
| configure-honeywell-tcc-control-strategy | Honeywell TCC events use a FlexPlus Control Strategy; without a peak offset the temperature doesn't change. | “The event runs successfully without changing the thermostat temperature.”; honeywelltherm/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2b. |
| configure-amazon-smart-control-strategy | Amazon Smart Thermostat events use a FlexPlus Control Strategy with event mode, peak offset, optional preconditioning and randomization. | Control Strategy screen in amazonsmart/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2b; FlexPlus Precondition Duration field absence is an open conflict. |
| CONSTRAINT one-event-at-a-time | Honeywell Home, Honeywell TCC, and Amazon models support only one event at a time (none idle, pending, or active). | “Always schedule only one event at a time while using this device model”; honeywellhome/dispatch.dita (same note in honeywelltherm and amazonsmart dispatch topics) | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2b; consecutive-event interval value not documented (conref). |
| configure-sensi-control-strategy | Emerson Sensi events use a FlexPlus Control Strategy with mandatory Peak Period Offset 1–9 and optional paired preconditioning. | “If either parameter is missing, no preconditioning action is done by Flex.”; emersonsensi/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2c. |
| configure-sinope-control-strategy | Sinopé events use a FlexPlus Control Strategy with Enable Rampup/Recovery and optional 30–180 min preconditioning. | “sets the ramp-up interval of the event to 15 minutes”; sinope/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2c; FlexPlus checkbox defaults not stated. |
| CONSTRAINT sinope-150-min-lead | Sinopé events must be scheduled, updated, or canceled at least 150 minutes before event start, inclusive of preconditioning. | “at least 2.5 hours (150 minutes) prior to the event start time, inclusive of the preconditioning time”; sinope/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2c. |
| configure-mysa-control-strategy | Mysa events use a FlexPlus Control Strategy with mandatory Event Mode and Peak Period Offset −10 to +10, optional preconditioning. | “When you schedule a Flex event with this device from a DR program”; mysa/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2c. |
| CONSTRAINT mysa-30-min-cancel-gap | Canceling a Mysa event within 30 minutes of scheduling may fail on the Mysa platform and cause unintended dispatch. | “Ensure a gap of 30 minutes between scheduling and canceling an event targeting Mysa devices.”; mysa/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2c. |
| configure-trane-control-strategy | Trane events collect only an optional precondition duration; no temperature offsets. | “Flex doesn't collect any temperature offset inputs for Trane.”; trane/dispatch.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Stage 2c; duration range/default not documented. |

## Open questions

- Is Publish the dispatch moment, or are signals sent at event start? Which stage follows Publish?
- Must all target types have active subscriptions, or only GROUP membership as stated?
- What is the Ecobee bulk-add wait duration, and does it apply to small or single-device additions?
- Which notification templates and program constraints are required?
- *Stage 2b:* What is the minimum interval between consecutive events for Honeywell Home, Honeywell TCC, and Amazon Smart Thermostat (`#residio-cons-event-gap` conref value not in these topics)?
- *Stage 2b:* Does the FlexPlus Amazon Control Strategy have a Precondition Duration field (classic has 1-180 minutes; the FlexPlus list omits it)?
- *Stage 2b:* How much buffer time should be added per device count when scheduling Google Nest events? A buffer is advised but no formula is documented.
- *Stage 2c:* What are the FlexPlus default states of the Sinopé Enable Rampup/Enable Recovery checkboxes and the Mysa Enable Preconditioning option? The classic screens state defaults (true, true, False); the FlexPlus sections don't.
- *Stage 2c:* What are the valid range and default of the Trane precondition duration? Not documented, unlike other thermostat models.
- *Stage 2c:* Does the Sinopé 150-minute rule apply to event updates made through the API as well as the UI? The topic states the rule without scoping it.
