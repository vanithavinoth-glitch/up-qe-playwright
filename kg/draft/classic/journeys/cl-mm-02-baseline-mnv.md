# CL-MM-02: Configure baselines, forecasts and M&V in the classic UI

| Field | Value |
|---|---|
| ID | CL-MM-02 |
| Status | proposed |
| FlexPlus counterpart | [MM-02](../../journeys/mm-02-baseline-mnv.md) (read-only) |
| Variant | Classic Flex UI (Program > Options > Analytics Options; M&V portal) |
| Confidence | Medium (6 linked topics; no explicit order across sections) |

## Purpose

Choose and create baseline profiles and forecast profiles, schedule M&V jobs and meter data availability, and run or review M&V in the M&V portal. Sources: [analytics/_index](../../../extracted/src/xmlsrc/prog/droms/options/analytics/_index.dita.json), [baselines](../../../extracted/src/xmlsrc/prog/droms/options/analytics/baselines.dita.json), [forecast-baseline](../../../extracted/src/xmlsrc/prog/droms/options/analytics/forecast-baseline.dita.json), [mnv_data](../../../extracted/src/xmlsrc/prog/droms/options/analytics/mnv_data.dita.json), [resource_capacity](../../../extracted/src/xmlsrc/prog/droms/options/analytics/resource_capacity.dita.json), [mnv (M&V Portal)](../../../extracted/src/xmlsrc/measure_analyze/mnv-reports/mnv.dita.json), [navigate](../../../extracted/src/xmlsrc/navigate.dita.json).

## Preconditions

- Program exists; program type determines analytics configuration ([new_prog](../../../extracted/src/xmlsrc/prog/droms/new_prog.dita.json): «The selection of program types impacts the overall scheme of program configuration»).
- Baseline configured before running M&V: «Before running the M&V jobs, you must make sure that the baseline method is configured.» (mnv, stated, high)
- M&V Administrator user: see [CL-04](cl-04-classic-administration-users.md).
- Navigation path to the Analytics Options page: not documented in analytics/_index.

## Steps (sections are independent; no order is stated)

| # | Task | UI path | Quote |
|---|---|---|---|
| 1 | Choose a baseline profile as primary | Program > Options > Analytics Options > M&V baseline > Primary column | «You can also create a new profile and set that as primary.» ([baselines](../../../extracted/src/xmlsrc/prog/droms/options/analytics/baselines.dita.json)) |
| 2 | Change profile status | ... > Status column | «By default, all primary and non-primary profiles are set to active.» |
| 3 | Modify a default profile | ... > profile > Profile Method Settings > Edit | «For default profiles, you can modify only a subset of parameters.» |
| 4 | Create a baseline profile | ... > Add Analytics Profile > Add Analytics Profile | «Weather-based Regression is not configurable on Flex pages.» |
| 5 | Assign a baseline to a contract | Program > Resources > Contract Details > View > Contract Baseline tab | «If the contract baseline functionality is enabled for your Flex deployment» |
| 6 | Choose forecast profiles (battery, gross load, others) | Analytics Options > Battery / Gross load section > Primary column | [forecast-baseline](../../../extracted/src/xmlsrc/prog/droms/options/analytics/forecast-baseline.dita.json): «create a new battery profile with the SoC Averaging By Time-of-Day methodology, and then make it the primary» (for older programs) |
| 7 | Set Resource Capacity Option (forecast method) | Analytics Options > Resource Capacity Option | [resource_capacity](../../../extracted/src/xmlsrc/prog/droms/options/analytics/resource_capacity.dita.json): «Flex calculates forecasts for the current and next day, and re-calculates them every 15 minutes.» |
| 8 | Schedule daily M&V jobs; schedule data availability | Analytics Options > M&V Schedule > Add M&V Schedule; Data Availability > Add Data Availability | [mnv_data](../../../extracted/src/xmlsrc/prog/droms/options/analytics/mnv_data.dita.json): «Make sure that the M&V jobs and data availability calculation for a program do not run concurrently.» |
| 9 | M&V portal: view events, review performance, run jobs, change/lock baselines | Flex UI > M&V | [mnv](../../../extracted/src/xmlsrc/measure_analyze/mnv-reports/mnv.dita.json): «Only one M&V workflow per event can run at a time.» |
| 10 | Create a custom baseline | Program > Options > Analytics Options > Add Analytics Profile (Custom) | «You are required to provide your own input for a custom baseline method.» |

Scheduling effect: «Flex finds events falling within the look-back window and triggers an M&V workflow for each.» (mnv).

## Outcomes and checks

- Portal default: «By default, the M&V portal shows completed events that occurred on the current day.»
- Job status cells: «Green: Successfully completed» (others: progress, failure).
- Custom baseline: «the custom baseline will be shown and editable in the M&V portal.»

## API / CSV parallels

None named in the classic analytics or M&V topics.

## Classic vs FlexPlus differences (from the extraction's open questions; not resolved)

| Aspect | Classic | FlexPlus counterpart extract |
|---|---|---|
| UI path | Program > Options > Analytics Options (Add Analytics Profile > Add Analytics Profile) | Program > Analytics Profiles > M&V |
| Primary selection | Primary column toggle Yes, then OK icon | Star icon |
| Scheduling | Add M&V Schedule > Add M&V Schedule, Save | FlexPlus extract records an enable step and an 'Enabled' field |
| Baseline method list | six default profiles listed, five methods; Custom unmapped | Same patterns noted (High 8 of 10 vs X Value) |
| Doc inconsistencies (classic) | «Analytics Options» page vs tab; lookback start/end wording | — |
| Forecast profiles | forecast-baseline documents 8 tasks (battery, gross load...) | FlexPlus equivalent: not documented in the extract |

## Open questions

CLQ-139 to CLQ-143. Also: roles allowed to view/select baselines: not documented (navigate).
