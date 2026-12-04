# CL-EVT-09: Device dispatch pattern in the classic UI (Eaton, JET Charge, Optiwatt, Smartcar, SolarEdge PV)

| Field | Value |
|---|---|
| ID | CL-EVT-09 |
| Status | proposed |
| FlexPlus counterpart | None (classic-only). FlexPlus device control strategies are covered in [EVT-01](../../journeys/evt-01-standard-dr.md) (thermostats) and [EVT-03](../../journeys/evt-03-battery.md) (batteries); none of these five devices has a FlexPlus dispatch section in the sources |
| Variant | Classic Flex UI, classic-only. No API named. |
| Confidence | Medium for the shared pattern (five topics agree on its first steps); Low for what happens after Save (not documented) |

## Purpose

One shared pattern: the topic's own precondition is that an event template defines the dispatch strategy before dispatching. Sources: [eaton](../../../extracted/src/xmlsrc/devices/eaton/dispatch.dita.json), [jetcharge](../../../extracted/src/xmlsrc/devices/jetcharge/dispatch.dita.json), [optiwatt](../../../extracted/src/xmlsrc/devices/optiwatt/dispatch.dita.json), [smartcars](../../../extracted/src/xmlsrc/devices/smartcars/dispatch.dita.json), [solaredge_pv](../../../extracted/src/xmlsrc/devices/solaredge_pv/dispatch.dita.json). Quote (same sentence shape in each, device name varies): «Before dispatching JET Charge devices with events, configure an event template to define the dispatch strategy.» Only these five topics were read; the other 27 `devices/*/dispatch` extractions are out of scope.

## Preconditions

- The program exists and the device is in it. Eaton: «go to the program where you want to add the Eaton LCR switches» (implied, medium). SolarEdge: «go to the program where SolarEdge inverters are subscribed» (stated, high). JET Charge, Optiwatt, Smartcar: the program where the devices are to be added (implied). How the device is onboarded or subscribed: not documented in these topics (see [CL-SET-02](cl-set-02-onboard-device.md), [CL-S-04](cl-s-04-subscribe-resources.md)).
- Role needed: not documented.
- Smartcar only: «it's essential to set the Smartcar device's Controllable parameter to true».

## Shared ordered steps (stated order within each topic)

1. In the Flex UI, open the program, then Options > Event Templates.
2. Click the default event template; the `Create Event Template - <Program_Name>` wizard opens.
3. Click Next (Optiwatt and Smartcar: adjust the times if required first, then choose in Target Groups if that section appears; Eaton: provide the necessary details first). The `Dispatch Strategy - <Program_Name>` screen appears.
4. Enter the device-specific dispatch strategy fields (table below).
5. Click Next, then **Save** (Eaton, JET Charge, Smartcar, SolarEdge: Save). **Optiwatt differs**: after Target Groups, Next opens `Confirmation - <Program_Name>` with all dispatch information, then **Dispatch**.

Not documented in any of the five: how an event is scheduled and published from the saved template, any outcome message after Save, and the check that an event ran (except Smartcar's EV status list below).

## Per-device differences

| Device | Dispatch-strategy fields | Device-specific constraints (quote) | Ends with |
|---|---|---|---|
| Eaton LCR switches | Cycle Period In Minutes (30 or 15, drop-down); Criticality 0 to 255 | «Flex doesn't round up the event duration with cycle counts if the event duration isn't completely divisible by the provided cycle period.» At least two cycles must complete or dispatch fails (extractor reading); higher criticality wins on overlap: «if two events overlap, the event with the higher criticality value is given priority» | Save |
| JET Charge | Maximum Allowable Load kW (positive, 0 to 22); Maximum Allowable Generation kW = 0 | «Always schedule an event at least 10 minutes prior to the event start time.» «You can only change the event end time after scheduling an event.» Mid-event plug-in still gets the same maximum rate | Save |
| Optiwatt | None documented (flow goes Target Groups to Confirmation) | Target Groups «may appear» depending on program constraints | Dispatch (not Save) |
| Smartcar | Control Type: Start Charging, Stop Charging, SOC Curtailment (SOC Curtailment only where the manufacturer supports charge control); Upper Charge Limit in Percentage 50 to 90, default 50 | «An EV targeted by an event must remain within a 50-meter radius of the defined home coordinates.» Stop Charging sent only at SOC 30% or above. «An event may take effect on an EV with a delay of up to 5 minutes.» Controllable false means monitor only; user notified and controls participation manually | Save |
| SolarEdge PV, DERMS program | Storage Control (options not listed in this topic) | none stated | Save in Save & Confirm |
| SolarEdge PV, DLC program | Reduce to Power Percent (no import/export meter); Site Export Power Limit kW and/or Allow Battery To Export (with meter; default true) | «Use this field if your site has only a unidirectional production meter and doesn't have a bidirectional solar import/export meter.» | Save |

Smartcar EV status outcomes (stated): not plugged in or away from home: no action for all three control types; plugged in, not charging: Start acts, Stop succeeds without action, SOC Curtailment acts; plugged in and charging: Stop and SOC Curtailment act, Start succeeds without action; fully charged: only SOC Curtailment acts.

## Constraints

See table. Default values for Eaton cycle period and criticality: not documented.

## Conflicts (recorded, not resolved)

- **C1 Controllable default:** Smartcar dispatch says «The Controllable parameter is automatically set to true by default for all the enrolled Smartcar devices.» The extractor notes most sibling device topics state a false default. Not resolved.
- **C2 Optiwatt ends with Dispatch; the others end with Save.** Whether Optiwatt dispatches immediately or saves a template is not clarified.
- **C3 SolarEdge UI tag:** the topic never names the classic UI; it is tagged classic by wizard wording and image names (extractor note).
- **C4 Pattern merge:** the common steps are my reading across five topics; each topic documents only its own steps.

## Open questions

See CLQ-411 to CLQ-415 in [gaps-section-4.md](../gaps-section-4.md).
