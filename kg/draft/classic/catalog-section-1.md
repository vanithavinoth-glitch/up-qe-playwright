# Classic catalog: section 1 (setup, resources, admin, program options, M&V)

All rows are `proposed`. Pages live in `journeys/`. Counterpart links are read-only references to FlexPlus pages. Paths: UI = classic Flex UI; CSV = Flex-standard CSV; API = REST path named in the classic sources.

| ID | Title | FlexPlus counterpart | UI / API / CSV paths | Evidence topics (under `kg/extracted/src/xmlsrc/`) | Status | Confidence |
|---|---|---|---|---|---|---|
| [CL-S-01](journeys/cl-s-01-resource-hierarchy.md) | Create the resource hierarchy | S-01 | UI `Resources > Manage > Add Account`; `Resources > Accounts > Account > Service Points > Add Service Point`; API: transfer endpoints only (move_res) | accounts/create_accounts_droms, accounts/view_droms, accounts/contacts_droms, service_points/create_sps_droms, service_points/view_sps_droms, mgrres/grp_res/grp_classic, mgrres/move_res, mgrres/del_res_droms | proposed | Medium |
| [CL-S-03](journeys/cl-s-03-create-program.md) | Create a program | S-03 | UI `Programs > Create New Program`; no API named | prog/droms/new_prog, prog/droms/_index, prog/droms/options/options_access | proposed | Medium |
| [CL-S-04](journeys/cl-s-04-subscribe-resources.md) | Subscribe resources to a program | S-04 | UI program Resources tab > Subscribe; CSV `Resources > Manage > Import from CSV` (layout not in classic topics) | prog/droms/program_resources/prog-res-mgmt, prog/droms/options/subs_rule, accounts/create_accounts_droms, uploading/_index | proposed | Medium |
| [CL-SET-02](journeys/cl-set-02-onboard-device.md) | Onboard a device under a service point | SET-02 | UI `Resources > Service Points > service point > Devices > Add Devices`; CSV `Resources > Accounts > Manage > Import from CSV` | devices/googlenest/onboarding (read in detail), devices/virtual/onboarding, devices/virtual/prereq, devices/view_devices, uploading/_index; about 33 further device folders listed by name only | proposed | Medium (pattern) / Low (per model) |
| [CL-ADM-01](journeys/cl-adm-01-custom-attribute.md) | Add, edit and delete a custom attribute | ADM-01 | UI `Settings > Custom Attributes`; CSV named, layout not documented | flexuiadmin/setting/custatt, mgrres/grp_res/grp_classic, accounts/view_droms, uploading/_index | proposed | Low-Medium |
| [CL-MM-01](journeys/cl-mm-01-monitor.md) | Use the Monitoring tab | MM-01 | UI `Monitoring > Open menu icon > Dashboards` | monitor/monitoring_droms, navigate | proposed | Low (one procedural topic; may be a sub-journey) |
| [CL-MM-02](journeys/cl-mm-02-baseline-mnv.md) | Configure baselines, forecasts and M&V | MM-02 | UI `Program > Options > Analytics Options`; M&V portal | prog/droms/options/analytics/{_index,baselines,forecast-baseline,mnv_data,resource_capacity}, measure_analyze/mnv-reports/mnv, navigate | proposed | Medium |
| [CL-01](journeys/cl-01-configure-program-options.md) | Configure a program in the classic Options tab (no stated page order) | none | UI `Programs > Options > <page>`; no API | prog/droms/options/{_index,options_access,gen_options,opt,settle_det,util_user,holidays,prog_constr,subs_rule,rate_planpage}, analytics/_index | proposed | Medium per page; Low for order |
| [CL-02](journeys/cl-02-program-resources-contacts-downloads.md) | Manage program resources, contacts and data downloads | none | UI program Resources subtab; CSV downloads | prog/droms/program_resources/{_index,prog-res-mgmt,contactinfo,download_progdata} | proposed | Medium |
| [CL-03](journeys/cl-03-contracts-and-unavailability.md) | Contracts, commitments and unavailability | none (pair topic `prog/flexplus/contracts` not re-read) | UI Contract Overview, Constraints, Commitments, Unavailable Periods, Baseline | prog/droms/program_resources/contract_info, plus links to contactinfo, subs_rule, baselines | proposed | Low-Medium (one large topic) |
| [CL-04](journeys/cl-04-classic-administration-users.md) | Classic Flex Administrator page, users and roles | none | UI `Welcome <name> > Users > Create New User`; SSO via Uplight Client Support | flexuiadmin/_index, flexuiadmin/access, flexuiadmin/user/create_users, flexuiadmin/user/user_permissions, navigate, measure_analyze/mnv-reports/mnv | proposed | Medium |

## Not made into journeys

| FlexPlus ID | Reason |
|---|---|
| S-02 (Ecobee enrollment data) | No classic topic in the source set |
| ADM-03 (notification languages) | No classic topic in the source set; user_permissions extraction only lists it as an open question |
| ADM-02 | Not in the assigned list; not attempted |
| Event templates, scheduling, dispatch | Assigned to agent K2 |
