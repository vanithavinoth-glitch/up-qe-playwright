# CL-S-03: Create a program in the classic UI

| Field | Value |
|---|---|
| ID | CL-S-03 |
| Status | proposed |
| FlexPlus counterpart | [S-03](../../journeys/s-03-create-program.md) (read-only) |
| Variant | Classic Flex UI (UI only; no API named in the sources) |
| Confidence | Medium (create steps stated; next-step ordering stated only as a banner) |

## Purpose

Create a program in the Programs tab and open its Options. Sources: [new_prog](../../../extracted/src/xmlsrc/prog/droms/new_prog.dita.json), [prog/droms/_index](../../../extracted/src/xmlsrc/prog/droms/_index.dita.json), [options_access](../../../extracted/src/xmlsrc/prog/droms/options/options_access.dita.json). Configuration of the Options pages is in [CL-01](cl-01-configure-program-options.md).

## Preconditions

- Classic UI access with a role permitting program management (implied, medium). Quote: «Depending on your Flex user role, you can add new resources, edit information about existing resources» — [prog/droms/_index](../../../extracted/src/xmlsrc/prog/droms/_index.dita.json). The exact role: not documented.
- A program type chosen up front: «The selection of program types impacts the overall scheme of program configuration» — [new_prog](../../../extracted/src/xmlsrc/prog/droms/new_prog.dita.json).
- Fields: Program Name (required; alphanumeric, hyphens, underscores), Program UID (required; unique, no spaces), Program Type (required), Program to clone (optional) — new_prog entity.

## Ordered steps (stated in new_prog)

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Open Programs, click Create New Program | Programs > Create New Program | [new_prog](../../../extracted/src/xmlsrc/prog/droms/new_prog.dita.json) |
| 2 | Enter program name and unique UID; select program type | same | same |
| 3 | Optionally select a source program of the same type to clone | same | «Flex doesn't support cloning programs across program types.» |
| 4 | Save. A banner appears and the Resources tab opens | same | «Program created. Now you can change the program options.» |
| 5 | Open Options (either route) | Programs > (tools menu) > Options, or Programs > program > Options tab | [options_access](../../../extracted/src/xmlsrc/prog/droms/options/options_access.dita.json): «Access the Options tab in one of two ways:» |

## Outcomes and checks

- Program created; the Resources tab opens (new_prog quote above).
- Options tab opens with the option pages in a right-hand menu: «the menu on the right provides access to the pages on which you define or edit parameters» (options_access).
- Program UID cannot be edited later: «All fields on the Options pages are editable except the Program UID.»

## Constraints

- Program type cannot be changed after creation (extracted constraint, new_prog).
- Review cloned event templates after cloning and after Flex upgrades (extracted constraint, new_prog; quote seen: «The selection of program types impacts the overall scheme of program configuration»).
- Delete: «The Delete function in the tools menu only works for inactive programs.» ([prog/droms/_index](../../../extracted/src/xmlsrc/prog/droms/_index.dita.json))

## API / CSV parallels

None named in the classic program topics. FlexPlus S-03 names `POST /api/configuration/v1/programs`; the classic topics do not say whether it applies.

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic | FlexPlus (S-03 page) |
|---|---|---|
| Path | `Programs > Create New Program` | `Programs > List > Add Program` |
| Fields | Program Name, Program UID, Program Type, optional clone source | Identifier, Name, Program Type |
| Cloning | Supported within the same type only | Not mentioned on the S-03 page |
| Next step | Resources tab opens; «Now you can change the program options» | Not stated on S-03 page |
| Program types | «Program type determines available configuration, especially analytics» (extractor summary) | 12 types listed in avail_prog (per S-03 page) |

The `prog/droms/_index` extraction notes: equivalence of classic tab navigation with FlexPlus navigation is not resolved.

## Open questions

See CLQ-105, CLQ-106 in [gaps-section-1.md](../gaps-section-1.md). Also: what "inactive" means for a program is not documented; whether tools menu and gear button are the same control is not documented.
