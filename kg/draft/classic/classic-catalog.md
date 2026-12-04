# Classic UI journey catalog (proposed, kept separate from FlexPlus)

Journey information derived from the Classic Flex UI ("droms") documentation. It is separate from `../journey-catalog.md`, `../graph.json`, `../gaps.md` and the FlexPlus SME list, and nothing here is merged into them. Everything is `proposed`; `kg/approved/` is untouched. Rules and the CL- ID scheme: [README.md](README.md). Gaps: [classic-gaps.md](classic-gaps.md).

**Coverage:** 20 pages in `journeys/`: 7 classic variants of FlexPlus journeys (CL-S-01, S-03, S-04, SET-02, ADM-01, MM-01, MM-02), 4 classic-only pages (CL-01 to CL-04) and 9 event, dispatch and DR pages (CL-EVT-01 to 09). 94 gap rows (CLQ). All 27 `prog/droms` topics and the other classic-tagged topics were extracted (DITA coverage 458/460). The graph has no classic nodes.

The catalog is assembled from six sections; each keeps the column layout its author used.

## Classic catalog: section 1 (setup, resources, admin, program options, M&V)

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
| Event templates, scheduling, dispatch | Covered in sections 3 to 6 (CL-EVT-01 to 09) |

## Classic catalog, section 3 (event scheduling and ad hoc notification)

| ID | Title | FlexPlus counterpart | Confidence | Sources |
|---|---|---|---|---|
| [CL-EVT-01](journeys/cl-evt-01-create-schedule-event.md) | Schedule an event (with or without a template) and view the Events tab in the classic UI | [EVT-01](../journeys/evt-01-standard-dr.md) | Medium (step lists are summaries; field-level screens not in the extractions) | `kg/extracted/src/xmlsrc/prog/droms/events/events_droms.dita.json`; `kg/extracted/src/xmlsrc/prog/droms/events/schedule.dita.json` |
| [CL-EVT-02](journeys/cl-evt-02-ad-hoc-event.md) | Schedule, reschedule or delete an ad hoc notification for an event | None found (nearest EVT-05, not equivalent) | High for create steps; Low for reschedule/delete | `kg/extracted/src/xmlsrc/prog/droms/events/adhoc.dita.json` |

## Not made into journeys

- An "ad hoc event" (an event created outside the normal schedule): the source documents only an ad hoc notification (CLQ-307).
- `prog/droms/events/_index`: an index topic with no tasks.

## Classic catalog: section 4 (DR management, dispatch, flex2020)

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

## Classic catalog, section 5 (post-event and reporting)

| ID | Title | FlexPlus counterpart | Confidence | Sources |
|---|---|---|---|---|
| [CL-EVT-03](journeys/cl-evt-03-post-event-reporting.md) | Post-event tasks and event reporting in the classic UI | [EVT-05](../journeys/evt-05-manage-events.md) (partial; post-event notification and past-event resource changes have no FlexPlus match: not documented) | Medium (High for numbered UI steps and Notification Status Report; Low for report contents shown only in images and for canceled events) | `kg/extracted/src/xmlsrc/prog/droms/events/postevent.dita.json`; `kg/extracted/src/xmlsrc/prog/droms/events/event_reporting.dita.json` |

## Classic catalog: section 6 (events: Messaging tab, flex2020 classic event)

All rows are `proposed`. Classic content only; no FlexPlus file is changed.

| ID | Title | FlexPlus counterpart | Confidence | Sources |
|---|---|---|---|---|
| [CL-EVT-04](journeys/cl-evt-04-messaging-tab.md) | Create, edit or delete a messaging template on the Messaging tab | None found; EVT-04 (portfolio) is not equivalent (CLQ-601) | Medium | kg/extracted/src/xmlsrc/events/event_config/messaging_tab.dita.json |
| [CL-EVT-05](journeys/cl-evt-05-flex2020-classic-event.md) | Schedule a flexibility event for energy storage programs in the classic UI | Not verified (CLQ-611) | Medium | kg/extracted/src/xmlsrc/flex2020/flex_event/flex_event_classic.dita.json |

No page was merged or declined: both sources give numbered procedures.
