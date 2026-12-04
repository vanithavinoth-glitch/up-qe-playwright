# CL-01: Configure a program in the classic UI Options tab

| Field | Value |
|---|---|
| ID | CL-01 |
| Status | proposed |
| FlexPlus counterpart | none (classic-only procedure; FlexPlus program configuration is not compared except where noted) |
| Variant | Classic Flex UI only |
| Confidence | Medium for each page individually; **Low for any ordering**: the sources do not state one |

## Purpose

Collect, in one place, the classic program Options pages and what each one lets a user define. **The sources do not state an order for the Options pages.** The only structure stated is that the Options tab has a menu on the right listing the pages. The sections below are therefore an unordered set, listed in the order of the extracted topic set, not a sequence to follow.

Sources (all `prog/droms/options/`): [_index](../../../extracted/src/xmlsrc/prog/droms/options/_index.dita.json), [options_access](../../../extracted/src/xmlsrc/prog/droms/options/options_access.dita.json), [gen_options](../../../extracted/src/xmlsrc/prog/droms/options/gen_options.dita.json), [opt](../../../extracted/src/xmlsrc/prog/droms/options/opt.dita.json), [settle_det](../../../extracted/src/xmlsrc/prog/droms/options/settle_det.dita.json), [util_user](../../../extracted/src/xmlsrc/prog/droms/options/util_user.dita.json), [holidays](../../../extracted/src/xmlsrc/prog/droms/options/holidays.dita.json), [prog_constr](../../../extracted/src/xmlsrc/prog/droms/options/prog_constr.dita.json), [subs_rule](../../../extracted/src/xmlsrc/prog/droms/options/subs_rule.dita.json), [rate_planpage](../../../extracted/src/xmlsrc/prog/droms/options/rate_planpage.dita.json), [analytics/_index](../../../extracted/src/xmlsrc/prog/droms/options/analytics/_index.dita.json).

## Preconditions

- Program exists ([CL-S-03](cl-s-03-create-program.md)). Quote: «Click the desired program in the Programs tab» (options_access, implied, medium).
- Role required to edit options: not documented ([options_access](../../../extracted/src/xmlsrc/prog/droms/options/options_access.dita.json) open question).

## Common step: open the Options tab and edit a field (options_access)

| # | Step | UI path | Quote |
|---|---|---|---|
| 1 | Open Options (tools menu, or program > Options tab) | Programs > (tools menu) > Options / Programs > program > Options tab | «Access the Options tab in one of two ways:» |
| 2 | Click a value to edit it; type, or pick from the drop-down | Options > option page > field | «All fields on the Options pages are editable except the Program UID.» |
| 3 | Click the green check mark | same | Whether this saves immediately: not documented |

## Option pages (unordered)

| Page | What the source says it contains | Key quote | UI path stated? |
|---|---|---|---|
| Generic Options ([gen_options](../../../extracted/src/xmlsrc/prog/droms/options/gen_options.dita.json)) | Program Name, Program UID, Program Overview, Program Description, Status, Display on dashboard, Display on engage, Automatically assign contacts to service points and devices | no procedure documented; shortdesc mentions dispatch defaults but no such field is listed | No |
| Optimization ([opt](../../../extracted/src/xmlsrc/prog/droms/options/opt.dita.json)) | A dispatch optimizer run frequency parameter | name, unit, range not documented; no steps | No |
| Settlement Determinants ([settle_det](../../../extracted/src/xmlsrc/prog/droms/options/settle_det.dita.json)) | Capacity Price, Energy Payment, max monthly/yearly payment per participant, payment reduction for non-performance | «Flex doesn't use settlement determinants» (values stored for settlement calculations/custom scripts) | Menu path not documented |
| Utility User Notification ([util_user](../../../extracted/src/xmlsrc/prog/droms/options/util_user.dita.json)) | Subscribe to Notifications per Flex user | «Your Flex Administrator can add or remove users in the Users tab of the Flex Administrator settings.» (users are created in [CL-04](cl-04-classic-administration-users.md)) | Menu path not documented |
| Holidays ([holidays](../../../extracted/src/xmlsrc/prog/droms/options/holidays.dita.json)) | Activate/deactivate, edit date, create, regenerate for coming year | «Red dots next to holiday listings mean that those holidays are deactivated»; «Flex does not support Lunar calendars.»; dates typed as «MM/DD/YYYY (two-digit month, two-digit day, four-digit year)» | Menu path not documented |
| Constraints ([prog_constr](../../../extracted/src/xmlsrc/prog/droms/options/prog_constr.dita.json)) | General, Event, Periodic constraint sections; Add Event/Periodic Constraint; Monitored on Dashboard checkbox | «Once set, Flex only allows Flex users to schedule events that adhere to the program constraints.»; «You must provide at least one Event Window to allow event scheduling.» | Not stated |
| Subscription Rules ([subs_rule](../../../extracted/src/xmlsrc/prog/droms/options/subs_rule.dita.json)) | Service point-/device-level subscription enablement, Enrollment Confirmation Email, account type and rate class eligibility | see [CL-S-04](cl-s-04-subscribe-resources.md) | Not stated |
| Rate Plans ([rate_planpage](../../../extracted/src/xmlsrc/prog/droms/options/rate_planpage.dita.json)) | Section redirects to the FlexPlus UI | «Rate plans and rate tiers can't be configured in the classic Flex UI.» | `Programs > Options > Rate Plans` |
| Analytics Options ([analytics/_index](../../../extracted/src/xmlsrc/prog/droms/options/analytics/_index.dita.json)) | Baselines, forecast profiles, M&V schedule, data availability, resource capacity | See [CL-MM-02](cl-mm-02-baseline-mnv.md) | Not documented in the index |
| Event Templates | Covered by agent K2 (events). Not described here | — | — |
| Contracts / Resource Capacity Option | Contract Commitments page appears only for Commitment-Based Shed; see [CL-03](cl-03-contracts-and-unavailability.md) | — | — |

### Constraints page details (single page worth a sub-section)

- Preconditions: «Your Flex Program Manager sets up the constraints displayed in the drop-down lists at the program and contract level.» Add Event Constraint button disabled when «If you have defined a value for each available event constraint, Flex disables the Add Event Constraint button.»
- Multi-day events: «Flex displays error messages asking you to remove all event window constraints before allowing multi-day events.»
- Rolling 24-hour: «To apply the Event Hours per Rolling 24 Hour Range constraint, you must set this constraint to Yes.»
- Validity: «You cannot schedule an event if the current date is outside the range defined in the Valid Dates field.»
- Result after saving: not documented. Which of 24 constraints belong to General/Event/Periodic: not documented (images only).

## Outcomes and checks

Only per-page outcomes are stated (e.g. holiday status dot, constraint on Dashboard). No end-to-end "program configured" check is documented.

## API / CSV parallels

None named in these Options topics. Rate Plans topic mentions rate-plan and rate-tier-set APIs, operations not named (FlexPlus, see rate_planpage).

## Classic vs FlexPlus differences

| Aspect | Classic | FlexPlus |
|---|---|---|
| Rate plans | Classic UI cannot manage them; redirect | FlexPlus UI: `Resources > Rate Plans > +` (steps in the same source file, conref'd into FlexPlus topics) |
| Other option pages | Described above | No FlexPlus counterpart page in the extracted set for Generic/Optimization/Settlement/Utility User/Holidays: **not documented** |

## Open questions

CLQ-118 to CLQ-125 in [gaps-section-1.md](../gaps-section-1.md).
