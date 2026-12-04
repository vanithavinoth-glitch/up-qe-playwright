# CL-EVT-07: Get started with a direct load control (DLC) program in the classic UI

| Field | Value |
|---|---|
| ID | CL-EVT-07 |
| Status | proposed |
| FlexPlus counterpart | [S-03](../../journeys/s-03-create-program.md) for program creation; [EVT-01](../../journeys/evt-01-standard-dr.md) for later event scheduling (read-only, skimmed) |
| Variant | Classic Flex UI (create steps); FlexPlus create steps documented side by side in the same topic. API: none named. |
| Confidence | Medium (classic create steps and outcome stated; parameter configuration step is generic) |

## Purpose

Create a DR - Direct Load Control program in the classic UI and open its parameter tabs. Source: [gs-dlc](../../../extracted/src/xmlsrc/dr-mgmt/gs-dlc.dita.json). Same classic create procedure as [CL-S-03](cl-s-03-create-program.md), specialised with the DLC program type; this page does not duplicate CL-S-03's options details. No event scheduling or dispatch step is in this source.

## Preconditions

- Permission: «To create and configure programs in Flex, you need the program manager or application administrator permission.» (stated, high; gs-dlc "Check privileges")
- Recommendation: «it's recommended that the classic Flex UI be used for DR management.»
- Time zone, contacts, administration-panel setup: not documented for classic.

## Ordered steps (classic create; order stated in gs-dlc)

| # | Step | Path | Evidence |
|---|---|---|---|
| 1 | Go to the Programs tab, click Create New Program | Programs > Create New Program | gs-dlc "Create a new program (classic)" |
| 2 | Type a program name in Specify Program Name | same | «Program name may contain only alphanumeric characters (numbers, upper-and lower-case letters, hyphens (-), and underscores (_)).» |
| 3 | Type a unique program UID in Specify Program UID | same | constraint: alphanumeric, hyphens, underscores; no spaces |
| 4 | Select `DR - Direct Load Control` from the program type drop-down | same | «Once you select a program type and create your new program, you can't change the program type.» |
| 5 | Optional: choose a program in Select program to clone | same | «Flex doesn't support cloning programs across program types.» |
| 6 | Click Save | same | outcome below |
| 7 | Navigate to the program just created and view its parameter tabs | classic Resources tab / Options (extractor path "Programs > Program Details or classic UI Resources tab") | «navigate to the program that you created in the previous procedure.» |
| 8 | Modify desired parameters | tabs under the program | «Multiple tabs under the program present a set of parameters that can be configured to control how the program works.» |

Which parameters exist per tab, and any required order between them: not documented in gs-dlc.

## Outcomes and checks

- «Program created. Now you can change the program options.» The Resources tab opens (gs-dlc, step 7 of the classic procedure).
- FlexPlus path outcome: «The program appears in the list of existing programs under the Programs tab.»
- Outcome of parameter configuration: not documented.

## Constraints

- Program type cannot be changed after creation (quote above).
- No cross-type cloning (quote above). Post-cloning review steps are mentioned in the source only generally (extractor open question); the content is not documented.

## Classic vs FlexPlus differences (both kept, both from gs-dlc)

| Aspect | Classic | FlexPlus |
|---|---|---|
| Path | `Programs tab > Create New Program` | `Programs > List >` plus (+) icon `> Add Program` |
| Fields | Program name, Program UID, program type, optional clone source | Identifier, Name, Program Type, Time Zone (required); Description, Overview, Display On Engage, Auto Assign Contacts at SP/Device (optional) |
| Save | Save | Submit |
| After create | Resources tab opens with banner | Program appears in the Programs list |
| Clone | Supported within same type | Not offered in documented fields |
| Time Zone | Not documented in the classic steps | Required |

## Conflicts (recorded, not resolved)

- The topic documents both UIs but recommends classic; whether programs created either way are interchangeable is not stated (extractor open question).
- The extractor tagged the whole topic classic; the FlexPlus create task in it is therefore excluded from this page's ordered steps and kept only in the comparison table.

## Open questions

See CLQ-404, CLQ-405 in [gaps-section-4.md](../gaps-section-4.md).
