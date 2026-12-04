# Classic catalog: section 4 (DR management, dispatch, flex2020)

All entries `proposed`. Classic-only material; FlexPlus files untouched. Rules in [README.md](README.md).

| ID | Title | FlexPlus counterpart | Confidence | Sources |
|---|---|---|---|---|
| CL-EVT-06 | Get started with a behavioral demand response program | S-03 (create), EVT-01 (events, not covered by the source) | Low-Medium: topic tagged classic but all click paths are FlexPlus | `dr-mgmt/gs-bdr` |
| CL-EVT-07 | Get started with a direct load control program (classic create) | S-03, EVT-01 | Medium | `dr-mgmt/gs-dlc` |
| CL-EVT-08 | Get started with flexibility management (flex2020, 16 tasks) | EVT-03, S-03, S-04 | Medium per task; Low for ordering between tasks | `flex2020/gsflex2020` |
| CL-EVT-09 | Device dispatch pattern (Eaton, JET Charge, Optiwatt, Smartcar, SolarEdge PV) | None (classic-only) | Medium for the pattern, Low after Save | `devices/{eaton,jetcharge,optiwatt,smartcars,solaredge_pv}/dispatch` |

Pages are in [journeys/](journeys/).

## Not made into journeys

- No source in this section was declined whole. Not made into separate pages:
  - Scheduling and publishing a classic DR event for BDR/DLC: not documented in gs-bdr or gs-dlc (EVT-01 counterpart has no classic procedure here).
  - The FlexPlus create-program tasks inside gs-bdr and gs-dlc: kept only as side-by-side comparison (FlexPlus procedure, already covered by S-03).
  - The other 27 `devices/*/dispatch` topics: outside the requested scope; not read.
  - gs-05 Provide data sets, gs-02g Rate plans (CL-EVT-08): kept as tasks in CL-EVT-08, not split, because they are not classic-UI procedures and name no endpoint.
