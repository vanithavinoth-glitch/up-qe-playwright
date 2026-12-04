# CL-ADM-01: Add, edit and delete a custom attribute in the classic UI

| Field | Value |
|---|---|
| ID | CL-ADM-01 |
| Status | proposed |
| FlexPlus counterpart | [ADM-01](../../journeys/adm-01-custom-attribute.md) (read-only) |
| Variant | Classic Flex UI (Settings). CSV upload path named but not detailed |
| Confidence | Low-Medium: one procedural topic ([custatt](../../../extracted/src/xmlsrc/flexuiadmin/setting/custatt.dita.json)) plus the group and CSV mentions; meets the "one topic plus a CSV path" rule only |

## Purpose

Define tenant-specific custom attributes that appear on Account, Service Point and Device pages and can be used in resource groups. Sources: [custatt](../../../extracted/src/xmlsrc/flexuiadmin/setting/custatt.dita.json), [grp_classic](../../../extracted/src/xmlsrc/mgrres/grp_res/grp_classic.dita.json), [view_droms](../../../extracted/src/xmlsrc/accounts/view_droms/_index.dita.json), [uploading/_index](../../../extracted/src/xmlsrc/uploading/_index.dita.json).

## Preconditions

- Attributes are «Are tenant-specific» (custatt).
- Edit: attribute exists (implied). Delete: «When deleting attributes that affect a group, edit the group definition before deleting the attribute.» (stated, high)
- Role: not documented (see CLQ-115).

## Ordered steps

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Open the Custom Attributes page; Add New | Settings > Custom Attributes > Add New | custatt (Custom Attribute Definition dialog) |
| 2 | Enter Name, a unique Key, Data Type (String), and Applies to resource types | same | «Later, you may add to this list as needed, but you may not deselect already selected resources.» |
| 3 | Edit: change name and/or reassign levels | Settings > Custom Attributes > Edit | «Clicking the Edit link opens the Custom Attribute Definition dialog box» |
| 4 | Delete: edit any group using it first; Delete; confirm | Settings > Custom Attributes > Delete | «Deleting a key in this menu removes the keys and values from all resources.» |

The topic does **not** describe the save action in step 2 or how a value is assigned to an individual account, service point or device (extractor open question).

## Outcomes and checks

- «Appear in the General section of the Account, Service Point, and Device pages in Flex where they apply.»
- Delete blocked while in use: «This attribute is currently used in groups (group names). Please edit the group definition before removing the attribute.»
- Attributes can be used among grouping attributes ([grp_classic](../../../extracted/src/xmlsrc/mgrres/grp_res/grp_classic.dita.json); extractor constraint).

## API / CSV parallels

CSV: «Can be uploaded as part of an Flex-standard CSV file or added in the classic Flex UI or the FlexPlus UI». The CSV column format is not documented in custatt. API: not documented.

## Classic vs FlexPlus differences (both kept; conflicts not resolved)

| Aspect | Classic | FlexPlus (ADM-01 page) |
|---|---|---|
| Procedure | Add / Edit / Delete steps in custatt | FlexPlus add procedure in custatt_fp (not read here); topic custatt says only «You can also use the FlexPlus UI (Settings menu item)» for add/change/delete |
| Data Type | Dialog has Data Type (String only) | custatt_fp lists Name, Key... (per ADM-01 page item 4) |
| Edit levels | Edit may reassign levels vs «you may not deselect already selected resources» — ambiguous | Same ambiguity noted on ADM-01 page item 3 |
| Roles | Not stated in custatt; user_permissions lists Application Administrator and Participant and Device Manager | ADM-01 page records role conflict |

## Open questions

CLQ-115 to CLQ-117 in [gaps-section-1.md](../gaps-section-1.md).
