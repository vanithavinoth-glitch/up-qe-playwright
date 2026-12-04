# CL-EVT-05: Schedule a flexibility event for energy storage programs in the classic UI (flex2020)

| Field | Value |
|---|---|
| ID | CL-EVT-05 |
| Status | proposed |
| FlexPlus counterpart | Not verified. The FlexPlus journey pages were not compared for this page; the counterpart is not documented here (CLQ-611). Related classic page: [CL-EVT-01](cl-evt-01-create-schedule-event.md) (create and schedule an event; relationship not checked, CLQ-613). |
| Variant | Classic Flex UI (UI only; no API named in the source); DERMS and VPP energy storage programs |
| Confidence | Medium: nine numbered steps with quotes; the final dispatch action is not documented, and the source has unreconciled statements (see Conflicts) |

## Purpose

Schedule a flexibility event from the classic UI for energy storage programs. Source: [flex_event_classic](../../../extracted/src/xmlsrc/flex2020/flex_event/flex_event_classic.dita.json). Quote: «schedule flexibility events from the DERMS - Aggregate Flexible Capacity - Energy Storage programs»

## Preconditions

- A program of a supported type exists (stated, high). Quote: «You can use the classic Flex UI to schedule flexibility events from the DERMS - Aggregate Flexible Capacity - Energy Storage programs.» Other types: see Conflicts.
- At least one event template available (implied, medium). Quote: «Click one of the available templates.»
- The program's event window is configured on its Constraints page (implied, medium). Quote: «must remain within the event window defined on the Constraints page of the program»
- Role or permission to schedule events: not documented.
- Resources enrolled in the program: not documented in this source.
- Fields: event start time, end time, duration (required); notification time, reminder time (not required); Storage Control (required: Power, Fully charge, Fully discharge); Power kW target (not required). Program settings: Program type (required), Dispatch Granularity (not required).

## Ordered steps (numbered 1-9 in the source)

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Log on to the classic Flex UI | login | «Log on to the classic Flex UI.» |
| 2 | Click Programs | main menu | «Click Programs.» |
| 3 | Open the program and click Schedule Event; or click the program, open the Events tab and click Schedule Event. The Schedule Event - program name page appears | Programs > program > Schedule Event, or Programs > program > Events tab > Schedule Event | «navigate to the program for which you want to schedule an event, and then click Schedule Event.» |
| 4 | Click an available template; the Create Event from Templates - template name page opens (layout differs for DERMS and VPP storage programs) | Schedule Event page | «Click one of the available templates.» |
| 5 | Change event start time, end time, duration, notification time and reminder time as needed | event page | «Make necessary changes to the event start time, event end time, event duration» |
| 6 | Click Resources; expand the resource list; uncheck resources to exclude; click Select | event page | «Click Resources to select specific resources to include in your event.» |
| 7 | Storage programs only: in Storage Control choose Power (with a kW value), Fully charge or Fully discharge | event page | «Only for the DERMS - Aggregate Flexible Capacity - Energy Storage programs.» |
| 8 | Click Notifications to modify the default notification settings | event page | «Click Notifications to modify the default notification settings.» |
| 9 | Click Event Reason to change the dispatch reason | event page | «Click Event Reason to change the dispatch reason.» |

Ordering is as numbered in the source. Whether steps 5-9 may be done in any order: not documented. The final dispatch or submit action: not documented (CLQ-606). Reset is available during step 5 until dispatch: «You can click Reset at any point in this process until you dispatch the event»

### Step 5 behaviour

- Quote: «If you change the event start time at any point in the event set-up process, Flex automatically updates the notification time and event end time.»
- Duration change updates end time; end time change updates duration (extraction summary; no verbatim quote).
- Quote: «The event duration specified in this screen must remain within the event window defined on the Constraints page of the program»

### Step 7 Storage Control options (event types)

| Option | Behaviour | Quote |
|---|---|---|
| Power | Targets a power value; positive sends power to the grid (front-of-the-meter) or draws less (behind-the-meter); negative is the reverse | «Flex will attempt to draw power from the grid during the event in a front-of-the-meter scenario.» (negative case) |
| Fully charge | Flex attempts to charge all participating batteries | «Flex attempts to fully charge all the participating batteries during the event.» |
| Fully discharge | Flex attempts to discharge all participating batteries | «Flex attempts to fully discharge all the participating batteries during the event.» |

## Outcomes and checks

- The event page shows the number of affected resources, next available start and end times, and notification time. Quote: «the time at which Flex will send notifications to affected resources and contacts.» (step 4).
- Confirmation that the event was created and its resulting state after dispatch: not documented.

## Constraints

- Quote: «Flex supports events spanning a whole day (24 hours).»
- Resources link disabled when Dispatch Granularity is Entire Program. Quote: «This link is disabled if the Dispatch Granularity setting»
- Resource list size. Quote: «This section of the screen displays up to 1000 resources.»
- Rescheduling: Quote: «You cannot change a preconfigured target power setting to the Fully charge or Fully discharge mode while rescheduling an event.» Switching between Fully charge and Fully discharge, or changing the power value, is allowed (extraction summary). Reschedule steps: not documented.
- Market products (from mkt_concept, via the extraction). Quote: «Don't use the classic Flex UI for any market product operations, such as updating or deleting events that depend on market products.»

## API / CSV parallels

None named.

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic | FlexPlus |
|---|---|---|
| Scheduling events with market products | Not to be done in the classic UI (quote above) | Documented as FlexPlus-only per the extraction; FlexPlus steps not compared here |
| Storage Control (Power, Fully charge, Fully discharge) | Documented (step 7) | Not documented here (not compared) |
| Entry point | Programs > program > Schedule Event or Events tab | Not documented here (not compared) |

## Conflicts (recorded, not resolved)

1. Program types: the shortdesc names only DERMS - Aggregate Flexible Capacity - Energy Storage, while Storage Control is also described for VPP - Aggregate Bidding Capacity - Energy Storage and VPP - Aggregate Committed Capacity - Energy Storage. Quote: «the VPP - Direct Marketing - Renewables program doesn't present this field» (CLQ-607).
2. Notification count: the Notifications step refers to four configurable notifications, but step 5 names only notification time and reminder time (CLQ-608).
3. Power default: two different default-value statements (total calculated power; quantity in the event template) are not reconciled (CLQ-609).

## Open questions

CLQ-606 to CLQ-614 in [gaps-section-6.md](../gaps-section-6.md): final dispatch action; the three conflicts above; classic and market products; FlexPlus counterpart; duplicate list-item ids in the source; relation to CL-EVT-01; reschedule steps.
