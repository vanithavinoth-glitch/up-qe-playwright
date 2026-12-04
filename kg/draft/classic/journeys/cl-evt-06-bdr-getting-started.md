# CL-EVT-06: Get started with a behavioral demand response (BDR) program (classic-recommended topic)

| Field | Value |
|---|---|
| ID | CL-EVT-06 |
| Status | proposed |
| FlexPlus counterpart | [S-03](../../journeys/s-03-create-program.md) for program creation; [EVT-01](../../journeys/evt-01-standard-dr.md) for the later event scheduling (read-only, skimmed) |
| Variant | Topic tagged classic; **the documented click paths are FlexPlus UI paths** (see Conflict C1). API: none named. |
| Confidence | Low-Medium (steps stated, but UI of the steps contradicts the topic's own recommendation; no classic click path for BDR in this source) |

## Purpose

Create a DR - Behavioral Demand Response program and set up its holidays and program constraints. Source: [gs-bdr](../../../extracted/src/xmlsrc/dr-mgmt/gs-bdr.dita.json). The topic is tagged `variants.ui = classic` by the extractor only because it recommends classic for DR management: «it's recommended that the classic Flex UI be used for DR management.»

**Decision on this page:** kept as a page because the source documents a procedure (create, holidays, constraints). It does **not** document any step for scheduling or dispatching an event, so this is a program-setup page, not an event page. The classic-UI way of creating a program of this type is not in this source; for the generic classic create steps see [CL-S-03](cl-s-03-create-program.md) (applying them to BDR is not stated in gs-bdr).

## Preconditions

- Permission: «To create and configure programs in Flex, you need the Program Manager or Application Administrator permission.» (stated, high; gs-bdr, "Check privileges")
- Holidays default source: «The default holiday configuration for programs depend on the configuration under the Holidays and Country settings in the Flex administration panel» (gs-bdr). Whether the administration panel must be configured first: not documented.
- Other tenant, role or feature-flag setup: not documented.

## Ordered steps (order stated within each task only; order between tasks not documented)

### Task A: Create the program (as written in gs-bdr)

| # | Step | Path as written | Notes |
|---|---|---|---|
| 1 | Log on to the FlexPlus UI | FlexPlus UI | the topic names FlexPlus here, not classic |
| 2 | Click Programs > List, then the plus (+) icon | Programs > List | |
| 3 | In Add Program: enter Identifier (alphanumeric, hyphens, underscores; no spaces), Name | Add Program window | both required |
| 4 | Select Program Type `DR - Behavioral Demand Response`; select Time Zone | same | both required |
| 5 | Optional: Program Description, Program Overview, Display On Engage, Auto Assign Contacts at SP/Device | same | |
| 6 | Click Submit | same | |

Outcome: «The program appears in the list of existing programs under the Programs tab.»

### Task B: Configure holidays (requires program: implied, medium)

1. In Program Details, click Holidays.
2. Click Regenerate to generate default holidays from the Flex administration panel; the add button adds more; the pencil icon on a row edits day or name; the Active checkbox enables or disables a holiday.

Outcome: «A list of holidays appears on the pane.» Fields: Holiday name (required), Holiday date (required), Active (optional).

### Task C: Configure program constraints (requires program: implied, medium)

1. In Program Details, click Program Constraints, then Edit.
2. Configure General, Subscription and Dispatch constraints as needed; click Update.

Quote: «Program constraints limit how and when to schedule events for a program.» Outcome check: none documented beyond the validation rule below.

## Constraints

- «If at least one validation check fails, all changes are rejected by Flex.» (constraints save)
- FlexPlus Program Details cannot set everything: «some program parameters such as dispatch granularity and event templates can't be configured under the Program details section in the FlexPlus UI» (gs-bdr). Which classic page does set them: not documented.
- Details of the General, Subscription and Dispatch constraints: not documented (category names only).

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic (per this topic) | FlexPlus |
|---|---|---|
| Recommended UI for DR management | «it's recommended that the classic Flex UI be used for DR management.» | The same topic documents FlexPlus steps for create, holidays, constraints |
| Create path | Not documented in gs-bdr (compare CL-S-03: `Programs > Create New Program`) | `Programs > List > Add Program` |
| Event parameters (dispatch granularity, event templates) | Implied classic/DR Management dashboard (extractor reading, not a quote) | Not configurable in Program Details |
| Event scheduling | Not documented here | See EVT-01 |

## Conflicts (recorded, not resolved)

- **C1:** The topic is tagged classic and recommends classic, but every documented click path is FlexPlus (`Programs > List > Add Program`, Program Details, Submit). It is unknown whether the classic UI has equivalent holidays/constraints pages or whether the steps apply to classic at all.

## Open questions

See CLQ-401, CLQ-402, CLQ-403 in [gaps-section-4.md](../gaps-section-4.md).
