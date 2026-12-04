# CL-MM-01: Use the Monitoring tab in the classic UI

| Field | Value |
|---|---|
| ID | CL-MM-01 |
| Status | proposed |
| FlexPlus counterpart | [MM-01](../../journeys/mm-01-monitor.md) (read-only) |
| Variant | Classic Flex UI |
| Confidence | **Low**: one procedural topic ([monitoring_droms](../../../extracted/src/xmlsrc/monitor/monitoring_droms.dita.json)) plus the tab list in [navigate](../../../extracted/src/xmlsrc/navigate.dita.json). This is borderline under the journey rule (one topic = sub-journey). Kept as a page so the classic/FlexPlus path difference is not lost; the SME may downgrade it to a sub-journey |

## Purpose

Open classic Monitoring dashboards and review the Real-time Data dashboard for energy-storage programs.

## Preconditions

- Tab enabled: «Your Uplight Flex Customer Success team will enable and configure the Monitoring tab to suit your needs» (stated, high).
- Real-time Data dashboard: a program of type «select a DERMS - Aggregate Flexible Capacity - Energy Storage or VPP» (full type names in source).

## Ordered steps (stated)

| # | Step | UI path | Source |
|---|---|---|---|
| 1 | Log on, click Monitoring | Monitoring | [navigate](../../../extracted/src/xmlsrc/navigate.dita.json) lists Monitoring among main tabs |
| 2 | Open menu icon, Dashboards, select a dashboard | Monitoring > Open menu icon > Dashboards | monitoring_droms |
| 3 | Set date range via Quick ranges | date range button | «You can't, however, view any data older than 30 days in the Monitoring tab.» |
| 4 | Real-time Data dashboard: choose the program in the Program selector | Monitoring > Dashboards > Real-time Data | «By default, the dashboard shows only three service points at a time.» |

## Outcomes

Sections Planning Optimizer, Site Load, PV Generation, Battery Operation - SoC, Battery Operation - Power Output, Aggregate Capacity Commitment, Aggregate Capacity Call Performance. Metric definitions are the same as in `monitoring.dita` (not re-read). If a login prompt shows: clear browser cache or use another browser.

## API / CSV parallels

None named.

## Classic vs FlexPlus differences (not resolved)

| Aspect | Classic | FlexPlus |
|---|---|---|
| Path | `Monitoring > Open menu icon > Dashboards` | `Monitoring > Advanced Monitoring > Dashboards` (per classic extraction open question) |
| Dashboards identical? | Same graphs and charts stated only in monitoring.dita | MM-01 FlexPlus dashboard also shows Programs, Service points, Devices (per MM-01 page) |
| Refresh | Configurable intervals stated; interval and where to configure: not documented | — |

## Open questions

CLQ-144, CLQ-145.
