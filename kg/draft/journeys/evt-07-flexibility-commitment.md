# EVT-07: Schedule a flexibility commitment event (DERMS flexibility management)

**Status:** proposed (added stage 7b, 2026-12-03). **Confidence:** low (setup half rests on a classic-tagged topic; order between setup sections is not stated). **Variant:** FlexPlus UI, Market VPP dashboard; two documented sub-variants: tenant **without** market products and tenant **with** market products (reuses [S-09](s-09-market-product.md)). **API:** none documented.

**Decision (honest):** the sources give two halves that are only loosely linked. [gsflex2020.dita](../../../documentation/src/xmlsrc/flex2020/gsflex2020.dita) (top-level `ui = classic`) documents setup and ends with a pointer to scheduling. [flex_event/_index.dita](../../../documentation/src/xmlsrc/flex2020/flex_event/_index.dita) (FlexPlus) documents check, reserve and schedule. Together they meet the evidence bar (2 linked topics, each step cites a file), so this is added as a **new journey, not a variant of EVT-03**: EVT-03 uses a Standard event in the Events area ([schedule_battery_fcfdc.dita](../../../documentation/src/xmlsrc/events/standard_events/schedule_battery_fcfdc.dita)); EVT-07 uses the Flexibility dashboard "Create Flex Commitment" window. Both use the same program type. The classic setup steps are **not** part of the journey (see Classic UI Exclusions); the FlexPlus equivalents are taken from [S-03](s-03-create-program.md) and [S-04](s-04-subscribe-resources.md) and that equivalence is **not stated by the docs** (open question 1).

## Needs SME attention (riskiest first)

1. Program creation and subscription are documented for the FlexPlus UI in S-03/S-04, but gsflex2020 documents them only for the classic UI. Does the FlexPlus path satisfy "Get started with flexibility management"? Not documented. Edges to S-03/S-04: `implied`, low.
2. The order between "Add resources to the program" and "Provide data sets" is document order only. The topic says: "The next steps include scheduling an event for dispatching flexibility capacities." (end marker only).
3. Whether a tenant "contains market products" has no rule beyond that sentence; the two schedule procedures are near-duplicates.
4. `flex_event/_index` says the Market VPP dashboard is only for VPP or DERMS - Aggregate Flexible Capacity - Energy Storage programs; `gsflex2020` names the program type differently in places (see gaps.md). Not resolved.
5. Fields of the Create Flex Commitment window ("Specify the flexibility values") are not documented. Time to calculate available flexibility after data is provided: not documented.

## Ordered steps

| # | Step | Prerequisite | API / check | Evidence; basis |
|---|---|---|---|---|
| 1 | Program exists, type DERMS - Aggregate Flexible Capacity - Energy Storage ([S-03](s-03-create-program.md)) | none stated in flex_event | none | `flex_event/_index.dita`: "The FlexPlus UI enables you to create flexibility commitment events from the DERMS - Aggregate Flexible Capacity - Energy Storage programs."; stated, high |
| 2 | Subscribe resources to the program ([S-04](s-04-subscribe-resources.md)) | step 1 | none | `gsflex2020.dita`: "After you add the resources in Flex, configure your Flex program to subscribe to the resources."; stated (classic procedure); the S-04 mapping is implied, low |
| 3 | Provide data sets (telemetry API or Flex Message Bus) | service points and devices exist | no `METHOD /path` named in the topic | `gsflex2020.dita`: "To enable Flex to start calculating the available flexibility capacities"; basis implied (order), medium |
| 4 | Check the available flexibility (Dashboard > Market VPP > Flexibility) | step 3 | outcome: available flexibility shown with a light blue background | `flex_event/_index.dita`: "Check the available flexibility." (listed under Prerequisites); stated, high |
| 5 | Optional: reserve flexibility (View > Show Reservation > Create Reservation) | step 4 | outcome: warning if the amount exceeds available flexibility | `flex_event/_index.dita`: "Optional. Reserve flexibility."; stated; also on the Flexibility dashboard topic [flexibility.dita](../../../documentation/src/xmlsrc/flex2020/flexibility.dita) |
| 6 | Create Flex Commitment (click the top half of a cell) | steps 1 and 4; with market products also [S-09](s-09-market-product.md) | outcome: "The scheduled event appears on the dashboard." Update or delete by clicking the highlighted region | `flex_event/_index.dita`; stated, high |

**Dispatch behavior, not a step:** when one DERMS program is used for flexibility delivery plus TOU and DCM optimization, the topic says flexibility delivery is prioritized over other goals (extracted constraint; full conref wording not re-quoted here).

## Flow

```mermaid
flowchart TD
  P[S-03 program: DERMS - Aggregate Flexible Capacity - Energy Storage] --> S[S-04 subscribe resources]
  S --> D[Provide data sets: telemetry API or Message Bus]
  D --> C[Check available flexibility: Dashboard > Market VPP > Flexibility]
  C --> R[Optional: Reserve flexibility]
  C --> E[Create Flex Commitment]
  R --> E
  M[S-09 market product, only if tenant has market products] --> E
  E --> O[Event appears on dashboard]
```

## Review table

| ID | Claim | Evidence | Basis | Conf. | Decision | Comment |
|---|---|---|---|---|---|---|
| EVT-07 | New journey, not an EVT-03 variant | `gsflex2020.dita`, `flex_event/_index.dita` | inferred (catalog reading) | low | [ ] approve [ ] reject [ ] needs-info | |
| schedule-flex-commitment-event REQUIRES check-available-flexibility | Check flexibility before scheduling | "Check the available flexibility." | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| check-available-flexibility REQUIRES provide-flex-data-sets | Data sets let Flex calculate flexibility | gs-05 quote above | implied | medium | [ ] approve [ ] reject [ ] needs-info | |
| EVT-07 REUSES S-03, S-04 | FlexPlus S-03/S-04 stand in for classic setup | not stated | implied | low | [ ] approve [ ] reject [ ] needs-info | |
| reserve-flexibility RELATED_TO schedule | Reservation optional | "Optional. Reserve flexibility." | stated | high | [ ] approve [ ] reject [ ] needs-info | |

## Conflicts and open questions

- Intro of `gsflex2020` says some follow-up procedures need the FlexPlus UI; its Next steps allows either UI. Which procedures: not documented.
- Dashboard path: `flex_event/_index` says Dashboard > Market VPP > Flexibility; [abs_power_commit.dita](../../../documentation/src/xmlsrc/flex2020/abs_power_commit.dita) says click Dashboard then use the Market Product selector. Not reconciled (see [EVT-08](evt-08-absolute-power-commitment.md)).
- Classic scheduling ([flex_event_classic.dita](../../../documentation/src/xmlsrc/flex2020/flex_event/flex_event_classic.dita)) is excluded; its final dispatch action is also not documented.
- Setup and dashboard topics do not link to [MM-01](mm-01-monitor.md); no edge is made.
- Diagram: `.body`/`.mmd`/`.png` **not yet generated** (mmdc not installed). Pending.
