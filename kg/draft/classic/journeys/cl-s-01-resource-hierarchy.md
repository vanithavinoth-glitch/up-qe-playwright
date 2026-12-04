# CL-S-01: Create the resource hierarchy in the classic UI

| Field | Value |
|---|---|
| ID | CL-S-01 |
| Status | proposed (nothing approved) |
| FlexPlus counterpart | [S-01](../../journeys/s-01-resource-hierarchy.md) (read-only reference; not changed) |
| Variant | Classic Flex UI ("droms"). UI only; no REST API is named for create/view in these topics |
| Confidence | Medium (steps and ordering for account → service point are stated; device level comes from the CL-SET-02 sources) |

## Purpose

Build the account → service point (→ device) resource hierarchy in the classic UI, and view, group, move or delete those resources. Sources: [create_accounts_droms](../../../extracted/src/xmlsrc/accounts/create_accounts_droms/_index.dita.json), [create_sps_droms](../../../extracted/src/xmlsrc/service_points/create_sps_droms/_index.dita.json), [view_droms](../../../extracted/src/xmlsrc/accounts/view_droms/_index.dita.json), [view_sps_droms](../../../extracted/src/xmlsrc/service_points/view_sps_droms/_index.dita.json), [contacts_droms](../../../extracted/src/xmlsrc/accounts/contacts_droms/_index.dita.json), [grp_classic](../../../extracted/src/xmlsrc/mgrres/grp_res/grp_classic.dita.json), [move_res](../../../extracted/src/xmlsrc/mgrres/move_res.dita.json), [del_res_droms](../../../extracted/src/xmlsrc/mgrres/del_res_droms/_index.dita.json).

## Preconditions (stated or implied only)

- A logged-in classic UI user. Role required to create resources: **not documented** in these topics.
- For a child account: the parent account exists first. Quote: «You must create the parent account before you can link child accounts to it.» (stated, high) — [create_accounts_droms](../../../extracted/src/xmlsrc/accounts/create_accounts_droms/_index.dita.json)
- For a service point: the account exists (implied, medium). Quote: «search the account under which you want to create the service point» — [create_sps_droms](../../../extracted/src/xmlsrc/service_points/create_sps_droms/_index.dita.json)

## Ordered steps

The sources state: account before service points; contacts "at any time". They do not state an order for grouping, moving or deleting. Those are listed as independent sub-procedures (B–E), not as ordered steps.

### A. Core creation order (stated)

| # | Step | UI path | Source and quote |
|---|---|---|---|
| A1 | Create an account with a user-supplied Account ID, then search for it and open its overview to set optional details | Resources > Manage > Add Account | [create_accounts_droms](../../../extracted/src/xmlsrc/accounts/create_accounts_droms/_index.dita.json): «Flex doesn't create IDs for you» |
| A2 | (Optional) Link a child account to a parent by editing Parent Account on the child | Resources > Accounts > Account Overview > Parent Account | same file: «Accounts can have multiple levels of parent > child relationships.» |
| A3 | Create a service point under the account: unique Service ID, optional Time Zone, Save, then open it to edit optional details | Resources > Accounts > Account > Service Points > Add Service Point | [create_sps_droms](../../../extracted/src/xmlsrc/service_points/create_sps_droms/_index.dita.json): «The newly created service point appears in the Service Points section.» |
| A4 | (Any time) Add contacts to the account | Account > Contact Information > Add New Contact | [contacts_droms](../../../extracted/src/xmlsrc/accounts/contacts_droms/_index.dita.json): «Click Save.» ; ordering note «contacts can be added at any time» is the extractor's paraphrase of create_accounts_droms |
| A5 | Devices are added under a service point | see [CL-SET-02](cl-set-02-onboard-device.md) | — |

### B. View accounts and service points
[view_droms](../../../extracted/src/xmlsrc/accounts/view_droms/_index.dita.json): Resources > Accounts, list or map; «The resource overview page opens.» Manage primary contact: «The Engage customer portal reflects changes made here». [view_sps_droms](../../../extracted/src/xmlsrc/service_points/view_sps_droms/_index.dita.json): Resources > Service Points; «Click the Service ID link to open the Service Point Overview page». Edit: Service Point Overview > Edit Service Point.

### C. Group resources (grp_classic)
Create Group: Resources > Accounts / Service Points / Devices > Groups > Create Group; enter Group Name, grouping attributes, account types, device types, optional postal codes/zones and substations, Save. Quote: «Flex assigns the value in the Identifier field automatically.» Refresh before scheduling events. Quote: «a UI message will pop up with the status of the refresh operation as started.» — [grp_classic](../../../extracted/src/xmlsrc/mgrres/grp_res/grp_classic.dita.json)

### D. Move (transfer) resources (move_res)
Service point → another account: Resources > Service Points > Service Point Overview > Transfer Service Point. Device → another service point or parent device: Device Overview > Transfer Device. Precondition quote: «Make sure the new parent resource already exists in Flex.» Quote: «Flex automatically adjusts the subscriptions.» — [move_res](../../../extracted/src/xmlsrc/mgrres/move_res.dita.json)

### E. Delete a resource (del_res_droms)
Resources > Search > Resource > Delete. Check the Subscriptions section is empty first. Quote: «make sure that no programs are listed in the Subscriptions section». Quote: «This action deletes the resource, including all the other underlying resources» — [del_res_droms](../../../extracted/src/xmlsrc/mgrres/del_res_droms/_index.dita.json)

## Outcomes and checks

- Account: «The account appears below the Search box.» (create_accounts_droms)
- Service point: appears in the account's Service Points section (create_sps_droms).
- Transfer: «The service point now appears under the account that you chose» (move_res).
- Historical graphs: «The time span for the graph cannot exceed a week (seven days).» (view_droms, view_sps_droms)

## API / CSV parallels named in the sources

- Transfer: `POST /api/configuration/v1/service-points/{service_point_id}/transfer` and `POST /api/configuration/v1/devices/{device_id}/transfer` are named in [move_res](../../../extracted/src/xmlsrc/mgrres/move_res.dita.json) (extracted `api_ops`; no request fields recorded here).
- Account/service-point create via API: not named in the classic topics. The FlexPlus page S-01 names `POST /api/configuration/v1/accounts` and `.../service-points`; no classic claim is made about them.
- CSV: not named in these eight topics. See [uploading/_index](../../../extracted/src/xmlsrc/uploading/_index.dita.json) in CL-SET-02.

## Classic vs FlexPlus differences (both kept; not resolved)

| Aspect | Classic wording (source) | FlexPlus wording (S-01 page) | Note |
|---|---|---|---|
| Create account path | `Resources > Manage > Add Account`; «Flex doesn't create IDs for you» | `Resources > Accounts > Add Account` | Different menu path; both kept |
| Identifier label | Account ID / Service ID | "Identifier" / "Account Id" in the UI | Label difference |
| Service point create | `Resources > Accounts > Account > Service Points > Add Service Point` | `Resources > Service Points`; supply Identifier and Account Id | Different entry point |
| API | none named for create | `POST /api/configuration/v1/accounts`, `.../service-points` | Classic topics silent on API |
| Group management | `grp_classic` Resources > … > Groups > Create Group | FlexPlus group topics (see ADM-02 / FlexPlus pages) | Not compared here: the FlexPlus group topics were not re-read; extraction open questions only |

## Open questions

See [gaps-section-1.md](../gaps-section-1.md): CLQ-101, CLQ-102, CLQ-103, CLQ-104.
- Which roles may create accounts, service points and groups: not documented.
- Whether Delete (del_res_droms) works from the account list or only via Search: wording gives only «Search for the resource again».
- Refresh status: no completed-status message is shown (grp_classic).
