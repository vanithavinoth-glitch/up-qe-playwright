# FlexPlus Extraction Summary

## Status

Extraction remains **partial, not complete**. The manifest now records 81 batches (DITA batches 1-59, 62-69 and 81, API batches 24-25, 60 and 61, docs Markdown batches 73-79, maps batch 80, plus exclusions record 70). There are 458 DITA topic outputs out of 460 topics (2 not extracted, both deliberate exclusions: see the Grand total row; both figures filesystem-verified, 2026-12-04). Stage 7 (batches 62-69) extracted 68 topics (`uploading` 18, `flex2020` 24, `faq` 3, `help-flex-saver`, `grid-asset-req`, `csr_suite`, 3 root topics and 17 cited `_dita_resources` snippets) and passed an independent evidence check (2,199 quotes verbatim, 0 empty). Note: 32 of those 68 outputs store task steps as objects with evidence rather than plain strings; the shape differs from the reference but the evidence is verified. Composition of the outputs before stage 7: comprising the 116 previously recorded outputs, 59 completed topics from stage-1 folders, 2 stage-2a device topics from batch 36, 23 stage-2b thermostat topics from batches 37-39 (`googlenest`, `honeywellhome`, `honeywelltherm`, `amazonsmart`), 17 stage-2c thermostat topics from batches 41-42 (`emersonsensi`, `sinope`, `mysa`, `trane`), 33 stage-2d EV-charging topics from batches 43-46 (`jetcharge`, `der-evse`, `wallbox`, `newmotion`, `smartcars`, `optiwatt`), and 20 stage-2e water-heating/home-device topics from batches 47-48 (`aquanta`, `rheem`, `eaton`, `first_alert`), and 41 stage-2f remaining device topics from batches 49-52 (`solaredge_pv`, `solaredge_storage`, `generac`, `pfdrive`, `enphase`, `solarpv`, `chp`, `der_battery`, `derdlc`, `meters`), and stage-4 product-area topics from batches 56- (see the Stage 4 paragraph below; `concepts` 8). Batch 40 was a repair batch: it re-extracted 3 earlier outputs that were malformed JSON (`franklinwh/onboarding`, `sonnenBatterie/update`, `teslapowerwall/update`); these replace broken files and do **not** increase totals. Additional extracted sources include 182 API Markdown topics (batch 60), one release-notes file, and one API YAML specification; two legacy aggregate JSON files are not counted as source-topic outputs. The API YAML output (regenerated in stage 6, batch 61, by deterministic parse) holds 96 path templates and 138 operation-level records. **Quality (batch 60, re-extracted 2026-12-03):** the 182 API Markdown outputs were re-extracted in 15 resource-group batches after the first mechanical pass was rejected. An independent validator confirmed that all 182 pass: 4,041 evidence quotes are verbatim in their declared source files, there are no empty evidence objects, and the outputs hold 160 tasks and 1,187 parameters. One DITA source was empty. No journey files were created.

The API reference has 182 Markdown files, of which 182 have outputs (batch 60: all extracted). YAML operation extraction is partial: 35 operation records have been added, but the specification contains more methods and details than those records cover. Content hashes were populated on 2026-11-27 (stage 0): all 191 manifest topic entries carry a `sha256:` hash of the source file bytes (batch 35's five entries were hashed at extraction time), enabling unchanged-topic skipping in later stages. Batches 36-39 were also hashed at extraction time, so every manifest topic entry carries a hash. No topics have yet been skipped by hash.

**Stage 8 consolidation (2026-12-03).** Every extraction output was re-validated by independent scripts, not by agent self-reports: all 431 DITA outputs (4,186 evidence quotes) and all 182 API Markdown outputs (4,041 quotes) pass, with 0 unmatched quotes and 0 empty evidence (see `final_validation` in `_manifest.json`). This validation found and fixed three earlier problems: (1) the first stage-5 API Markdown pass was mechanical and was redone (batch 60); (2) the `amb` and `evse_data_streams` outputs (batch 58) were non-conforming and were re-extracted (batch 71); (3) 52 quotes in 26 older outputs were not verbatim and were corrected (batch 72). Known shape deviation: 32 stage-7 outputs and the re-extracted `amb`/`evse_data_streams` outputs store task steps as objects or add a parallel `steps_evidence` array instead of plain strings; evidence in all of them is verified.

**Post-stage-8 step 1 (2026-12-04).** At the user's direction, coverage was extended beyond the 460 xmlsrc topics: 54 Markdown-only pages under `src/docs/` (batches 73-78): FlexPlus events and dashboards, data model, FAQ, troubleshooting, SMS, Planning Optimizer tenant settings, grid-asset matrix and the legacy v3 REST API pages (accounts, contacts, devices, programs, subscriptions, service points, events v3, `customer_data`, `dr_events`). Outputs are under `kg/extracted/src/docs/`. All 54 pass the independent evidence check (1,708 quotes verbatim, 0 unmatched, 0 empty). The nested DITA-export duplicate `apis/ndita/.../dr_events.md` was skipped by approval (batch 79). Not yet extracted: `.ditamap` files, `ce-docs` and the Uplight API intros, the 27 classic `prog/droms` topics (each a separate approved step), and images.

**Post-stage-8 step 2 (2026-12-04).** All 31 `.ditamap` files were parsed deterministically (manifest batch 80; outputs under `kg/extracted/src/ditamaps/`, one JSON per map with every node, its line number and its resolved target). Verification: parsed `href` attributes equal an independent regex count for every map (485 of 485). 20 maps are source maps and 11 are generated-site copies (`ag-docs/help-center`, excluded from checks); 98 references are broken (32 in source maps). The source maps reference only 14 of the 460 `xmlsrc` DITA topics, so they cannot show which topics are published. Findings and the journey-order check are in `kg/draft/ditamap-crosscheck.md`. Not yet extracted: `ce-docs` and the Uplight API intros, the 27 classic `prog/droms` topics (each a separate approved step), and images.

**Post-stage-8 step 3 (2026-12-04).** The Engagement product area (`ce-docs`, `api-spec-intro`, `ul-api-ref`, `ce-api-ref`; 73 files) was extracted into its own folder, `kg/extracted/engagement/`, with its own manifest, inventory and summary. It is not part of the FlexPlus N-of-M figures above, no journey was built from it, and its 70 Markdown outputs pass the same independent evidence check (1,558 quotes verbatim). See `kg/extracted/engagement/_summary.md`. Still not extracted (each a separate approved step): the 27 classic `prog/droms` topics and images.

**Post-stage-8 step 4 (2026-12-04).** The 27 classic `prog/droms` DITA topics (options, events, program resources, classic Programs overview) were extracted (manifest batch 81) and tagged `variants.ui = classic`; DITA coverage is now **458/460**, with only `templates/simple-topic.dita` and `_dita_resources/sp_snippets.dita` left out. All 27 pass the independent evidence check (1,253 quotes verbatim, 88 tasks, 67 entities). At the user's direction, journey information derived from classic content is kept **separately** in `kg/draft/classic/` (20 proposed pages, 94 gap rows; see `classic-catalog.md`) and is not merged into the FlexPlus journeys, graph, catalog or SME list. Still not extracted: images.

## Batch Counts

| Batch | New outputs | Entities | Tasks | Inferred preconditions | Explicit open questions |
|---|---:|---:|---:|---:|---:|
| 1 | 8 | 7 | 12 | 0 | 0 |
| 2 | 8 | 5 | 7 | 0 | 4 |
| 3 | 8 | 8 | 10 | 0 | 1 |
| 4 | 6 | 6 | 6 | 0 | 1 |
| 5 | 4 | 4 | 4 | 0 | 0 |
| 6 | 2 | 0 | 0 | 0 | 0 |
| 7 | 7 | 5 | 8 | 0 | 0 |
| 8 | 1 | 1 | 1 | 0 | 3 |
| 9 | 6 | 6 | 3 | 0 | 6 |
| 10 | 6 | 11 | 4 | 0 | 6 |
| 11 | 5 | 5 | 14 | 0 | 5 |
| 12 | 6 | 7 | 5 | 0 | 4 |
| 13 | 4 | 5 | 5 | 0 | 3 |
| 14 | 6 | 7 | 12 | 0 | 1 |
| 15 | 8 | 7 | 11 | 0 | 5 |
| 16 | 7 | 7 | 7 | 0 | 2 |
| 17 | 7 | 8 | 10 | 0 | 3 |
| 18 | 5 | 8 | 11 | 0 | 1 |
| 19 | 4 | 6 | 7 | 0 | 2 |
| 20 | 6 | 6 | 11 | 0 | 0 |
| 21 | 7 | 13 | 5 | 0 | 5 |
| 22 | 5 | 5 | 4 | 0 | 1 |
| 23 | 3 | 3 | 3 | 0 | 2 |
| 24-25 | 0 new (existing YAML output enriched) | 0 | 0 | 0 | 0 |
| **Total** | **129** | **140** | **160** | **0** | **55** |

Batches 24-25 added 35 operation-level records to the existing YAML output; these updates are not counted as new output files.

The table above is the historical report for batches 1-25. Stage-1 batches 26-35 complete 59 additional DITA topics without reprocessing earlier outputs:

| Folder | Batch IDs | Topics processed | Topics / inventory |
|---|---:|---:|---:|
| `measure_analyze` | 26-28 | 23 | 23/23 |
| `portals` | 29-30 | 12 | 12/12 |
| `upsuite_reports` | 31-32 | 13 | 13/13 |
| `partner_oadr` | 33 | 2 | 2/2 |
| `partner_device_extn` | 34 | 4 | 4/4 |
| `prog` | 35 | 5 | 15/42 |
| **Stage 1 total** | **26-35** | **59** | **59/59** |
| `devices` (stage 2a) | 36 | 2 | 67/201 |
| `devices` (stage 2b, thermostats part 1) | 37-39 | 23 | 90/201 |
| `devices` (repair, no new topics) | 40 | 0 (3 re-extracted) | 90/201 |
| `devices` (stage 2c, thermostats part 2) | 41-42 | 17 | 107/201 |
| `devices` (stage 2d, EV charging) | 43-46 | 33 | 140/201 |
| `devices` (stage 2e, water heating / home devices) | 47-48 | 20 | 160/201 |
| `devices` (stage 2f, remaining devices: SolarEdge, Generac, Power Factors, Enphase, solar PV, CHP, DER battery, DER: DLC, meters) | 49-52 | 41 | 201/201 |
| `flexuiadmin` (stage 3, overview/settings/profile) | 53 | 8 | 11/18 |
| `flexuiadmin` (stage 3, time zones/system info/users) | 54 | 7 | 18/18 |
| `monitor` (stage 3) | 55 | 7 | 9/9 |

Stage 3 (batches 53-55, 22 topics; filesystem-verified: 333 of 460 outputs, `flexuiadmin` 18/18, `monitor` 9/9): batch 53 (8 topics; 10 entities, 19 tasks, 3 conflicts, 29 open questions), batch 54 (7 topics; 7 entities, 14 tasks, 7 conflicts, 25 open questions), batch 55 (7 topics; 10 entities, 11 tasks, 4 conflicts, 30 open questions). No `inferred` preconditions were used. UI tags: `classic` for `flexuiadmin/_index`, `access`, `setting/custatt`, `user/create_users` and `monitor/monitoring_droms`; `flexplus` for `flexplusadmin/_index`, `monitor/mon_flexplus`, `monitor_flexrsp`, `monitoring` and `view-loadshed-forecast`; `api` for `monitor/read-telemetry`; `unknown` for the remaining topics (the Settings, Profile, System info and Users pages name no UI; `user_permissions` and `monitor/_index` mix both UIs). Conflicts recorded (not resolved): tenant time-zone change limit (setting/_index vs timezones), password-history owner and policy (user/_index vs manage_users), role permission lists vs the FlexPlus full-access note (user_permissions vs `_dita_resources/security.dita`), classic Data Type/Applies-to differences vs custatt_fp, monitoring date-range option sets, and the duplicated monitoring/monitoring_droms topics. `view-loadshed-forecast.dita` conrefs use a relative path that does not resolve from `monitor/`; facts were taken from `xmlsrc/_dita_resources/load_shed_forecast.dita`.

Stage 4 (product areas with few topics; batches 56-59, 30 topics planned). **Batch 56 (`concepts`, 8 topics; 31 entity records, 2 tasks, 13 conflicts, 41 open questions; 0 inferred preconditions).** A prior run was interrupted by a network error and left 8 `concepts/*.dita.json` files that were not in the manifest and had not been checked; they were deleted and all 8 topics were re-extracted fresh from the DITA sources, then recorded as batch 56 (the manifest and filesystem now agree at 341 outputs after adding them; before, the filesystem showed 341 files against 333 recorded in the manifest's coverage). All 8 are `unknown` UI (concept topics; none names a UI); the two tasks in `telemetry` (ingest, read) are tagged `api`. Concept definitions captured faithfully and flagged against earlier usage (not rewritten): `program types` (data_model: gas/electricity x Residential/C&I vs dr-der-vpp: DR/DER/VPP), `contract` (three framings across flex_commitments, glossary, data_model), `baseline` (contract-level 'not available universally' vs program-level primary profile applied by default), `subscription` (resource subscribes to a program vs earlier 'a program subscribes to ... service point'), `service point` (residence/facility vs 'placeholder resources' in virtual-device topics), `contact` (many-to-many vs glossary), `controllable` (glossary on/off only vs Smartcar dispatch flag), `M&V` (broad capability vs a specific workflow), plus source defects (`telemetry` AMPERAGE_ACTUAL conrefs the VOLTAGE_ACTUAL block; glossary 'Capacity' duplicates 'Base load'). The glossary has only 15 entries (A-L) and defines no program, service point, device, subscription, baseline, telemetry or M&V; FlexSaver 'embedded' and 'link-out' enrollment are defined there (no vendor mapping). `telemetry` lists 19 reserved streams whose descriptions come from `_dita_resources/telemetry-streams.dita`; the REST path is not named in the topic (candidates `POST /api/operations/v1/telemetry/` and `GET /api/operations/v1/telemetry/{resource_uid}/` mapped by name only).

Stage-2b batches 37-39 processed 23 thermostat topics: batch 37 (`googlenest` 6 topics + `honeywellhome` 4 topics; 8 entities, 13 tasks, 0 inferred preconditions, 16 open questions), batch 38 (`honeywellhome` 2 + `honeywelltherm` 5 + `amazonsmart` 3; 6 entities, 12 tasks, 0 inferred, 13 open questions), and batch 39 (`amazonsmart` 3; 2 entities, 7 tasks, 0 inferred, 8 open questions). All classic Flex UI procedures are tagged `classic`; FlexPlus procedures are tagged `flexplus`; API procedures `api`; overview/prereq/datastreams topics that don't name a UI carry `unknown` at topic level.

Repair batch 40 re-extracted 3 malformed earlier outputs from their source DITA (`franklinwh/onboarding.dita`, `sonnenBatterie/update.dita`, `teslapowerwall/update.dita`); the new files replace the broken ones and the totals above are unchanged by this batch. Stage-2c batches 41-42 processed 17 thermostat topics: batch 41 (`emersonsensi` 5 + `sinope` 5; 11 entity records, 16 tasks, 0 inferred preconditions, 6 open questions) and batch 42 (`mysa` 4 + `trane` 3; 9 entity records, 13 tasks, 0 inferred preconditions, 7 open questions). Notable stage-2c facts: Sinopé requires a Neviweb by Sinopé account registered with the program and a 150-minute lead time for scheduling/updating/canceling events; Mysa requires a 30-minute gap between scheduling and canceling an event; Trane collects no temperature offsets (only optional precondition duration); the mysa and trane CSV procedures omit the `version:v3,,,` first line that sibling topics require; the mysa classic-UI step contains an Emerson Sensi copy-over error; devices-API headers differ across topics (`application/json` for mysa/trane/teslapowerwall vs `application/vnd.api+json` for emersonsensi/sinope/sonnenBatterie) — all recorded as conflicts, not resolved.

Stage-2d batch 43 processed 10 EV-charging topics (`jetcharge` 7 + `der-evse` 3; 13 entity records, 13 tasks, 0 inferred preconditions, 13 open questions). Batch 44 processed 11 topics (`wallbox` 6 + `newmotion` 5; 11 entity records, 13 tasks, 0 inferred preconditions, 13 open questions). Batch 45 processed 6 topics (`smartcars`; 6 entity records, 6 tasks, 0 inferred preconditions, 11 open questions). Batch 46 processed 6 topics (`optiwatt`; 4 entity records, 5 tasks, 0 inferred preconditions, 11 open questions). Batch 45-46 highlights: Smartcar EVs dispatch only when Controllable is true (default true for enrolled Smartcar devices, unlike the false default elsewhere), the EV must stay within 50 meters of home coordinates, Stop Charging signals are sent only at SOC >= 30%, SOC Curtailment supports a 50-90% upper limit (default 50%), and events may take up to 5 minutes to take effect; Smartcar/Optiwatt onboarding is only via FlexSaver and/or Engage (no manual/CSV/API add). Copy-over errors recorded: smartcars and optiwatt update CSV examples reuse the JET Charge device ID `JC_02_D002`; the smartcars API example uses model/protocol `Smartcars`/`smartcars` against the documented `Smartcar`/`smartcar`; smartcars home_latitude/home_longitude examples appear swapped; the smartcars datastreams table maps both percentRemaining and isPluggedIn to `ev_state_of_charge`. Notable stage-2d facts so far: JET Charge devices require pre-validation through Uplight (charger ID, owner email/phone, utility account ID) and must not be added before Uplight's confirmation; each charger port is a separate Flex device (connector_id 1/2); after program subscription Flex auto-creates a `<JET_Charge_ID>_SubMeter` logical smart meter that must be subscribed to the same program (primary submeter / secondary EVSE) for M&V; JET Charge events must be scheduled at least 10 minutes before start and only the end time can change afterwards; dispatch strategy caps Maximum Allowable Load at 22 kW with Maximum Allowable Generation 0. `der-evse` (generic EVSE on Autogrid Message Bus) must not be used for Flex-supported vendors (ChargePoint, NewMotion, JET Charge); its CSV method is classic-UI-only; one FlexPlus step contains a 'Autogrid Messdage Bus' typo and its API example discharge rates disagree with the parameter-table examples (recorded, not resolved). Both vendors' devices-API topics use `application/vnd.api+json` headers and both CSV procedures include the `version:v3,,,` first line. Batch-44 additions: Wallbox requires owners registered in the Wallbox app and signed up for a DR program, supports only the `Wallbox V1G` model (V2G explicitly unsupported), needs device-level **primary** subscription (secondary risks inaccurate M&V), auto-creates a `<WallboxID>_SubMeter`, and its control strategy offers Start/Stop Charging or a Charging Power Limit of 1.44-9.6 kW; its CSV example uses undocumented action `add_or_update` and its update topic tells users to edit `vendor_identifier`, a field the Wallbox CSV doesn't have (copy-over error). NewMotion needs only portal registration (my.newmotion.com) and a charger_id obtained from NewMotion; it has no dispatch topic, no FlexPlus manual path, and no submeter section. Wallbox and NewMotion devices-API and update topics also use `application/vnd.api+json` and their CSV procedures include `version:v3,,,`.

Stage-2f batches 49-52 processed the last 41 device topics (devices now 201/201). Batch 49: `solaredge_pv` 6 + `solaredge_storage` 5 (11 topics; 18 entity records, 16 tasks, 0 inferred preconditions, 47 open questions). Batch 50: `generac` 5 + `pfdrive` 5 (10 topics; 10 entity records, 12 tasks, 0 inferred, 34 open questions). Batch 51: `enphase` 4 + `solarpv` 4 + `chp` 4 (12 topics; 18 entity records, 20 tasks, 0 inferred, 52 open questions). Batch 52: `der_battery` 3 + `derdlc` 3 + `meters` 2 (8 topics; 10 entity records, 15 tasks, 0 inferred, 36 open questions). Unlike earlier sub-stages, no source in 2f was empty. Dispatch: only `enphase/dispatch` carries labelled FlexPlus and classic screenshots (no step text); `solaredge_pv/dispatch` is a classic event-template procedure (tagged classic; no FlexPlus procedure); `solaredge_storage`, `generac`, `chp` and `solarpv` dispatch topics hold behaviour only (no steps); `pfdrive` states Flex has no dispatch mechanism; `der_battery`, `derdlc` and `meters` have no dispatch topic. FlexPlus onboarding procedures exist only in `enphase`, `solarpv` and `meters`; `der_battery` has an empty FlexPlus section. Recurring conflicts recorded (not resolved): Controllable default differs between UI, CSV and API tables (`solaredge_pv`, `solaredge_storage`, `solarpv`); model-name differences between UI, CSV and API (`generac` Gennerac / DER: Backup Generator / Generac; `chp`, `der_battery`, `meters`); CSV example-vs-table mismatches (`enphase` serial_id vs enrollment_id, `solaredge_pv` duplicate der_id, `meters` `version:v3,,,,,`); copy-over residue (`generac`/`solaredge_storage` 'add a generator', `chp` 'Nest device', `solarpv` update conrefs a nonexistent `onboarding/_index.dita`, `solarpv` API example id `der_dlc_device_21`, `solaredge_storage` CSV link to Tesla Powerwall table); `enphase/onboarding` lists a devices-API procedure that is absent. Devices-API media type is `application/vnd.api+json` in every 2f topic that states headers (none state `application/json`); CSV `version:v3,,,` header appears in every CSV procedure except `derdlc` (not in its steps). No FlexSaver/Engage enrollment is documented in any 2f topic. Classic-only: all 2f CSV upload paths and non-FlexPlus manual paths are tagged classic by path (Resources > Service Points > Devices > Add Devices; Accounts > Manage > Import from CSV) because the sources say only 'Flex UI' in most topics.

Stage-2e batch 47 processed 10 water-heating topics (`aquanta` 5 + `rheem` 5; 11 entity records, 13 tasks, 0 inferred preconditions, 23 open questions). Batch 48 processed 10 topics (`eaton` 5 + `first_alert` 5; 12 entity records, 13 tasks, 0 inferred preconditions, 24 open questions). The aquanta and rheem key-details tables name **FlexSaver** as the primary enrollment method (Flex UI/CSV/API as alternatives), and eaton's prereq topic says its prerequisites apply when using Flex "(and not FlexSaver)" even though eaton's own key-details table omits FlexSaver — recorded as a conflict; no folder documents the FlexSaver flow. Two source files are **empty (0 bytes)**: `rheem/update.dita` and `first_alert/update.dita` — those updates are not documented; the outputs record only the gaps. Notable facts: Aquanta needs only a vendor `pairing_code`; its dispatch offers Temperature Setpoint (Celsius) or Turn Off Water Heater in both FlexPlus and classic sections, and its CSV task omits the upload step (Task 2) that sibling topics have. Rheem needs `device_mac_address` and `product_type` (Heat Pump Water Heater Gen 4/Gen 5, Electric Resistance Water Heater); its dispatch is a full event-template walkthrough in both UIs with a 110-140 °F set point, and the FlexPlus flow requires at least one subscribed Rheem device in the program. Eaton requires customers signed up for a DR program and a vendor device ID from an Eaton representative (>=32 digits, 8-4-4-4-12 UUID format); its dispatch is **classic-UI-only** (no FlexPlus section) with 15/30-minute cycle periods (event duration must be divisible by the cycle period and span at least two cycles or dispatch fails) and criticality 0-255; its classic UI states Plannable/Controllable default false and its CSV method is classic-UI-only. First Alert dispatch (FlexPlus `flexplus` + classic `classic` sections) uses Event Mode Cooling/Heating, mandatory Peak Period Offset -5 to +5, optional preconditioning (offset -5 to +5, duration 1-180 min) and randomization (0-10 s); only one event may exist at a time (no idle/pending/active events when scheduling). Copy-over errors recorded: Rheem onboarding steps say "Amazon Smart Thermostat" (FlexPlus service-point path and classic UI); eaton CSV example identifiers (`4_2_AST_*`, `AST1_*`) look copied from an Amazon Smart Thermostat topic and differ from its own field-table examples; first_alert datastreams maps sessionID to `chargepoint_sessionID` "ID of the charging session" (ChargePoint copy-over suspect) and duplicates the HeatSetpointStatus description for HeatHoldUntilLocal; first_alert's randomization text says "Honeywell can control the randomization". Version-header mismatches: aquanta and eaton CSV examples start with `version:v3` but their steps never instruct adding it; rheem instructs `version:v3,,,` but its example shows `version:v3,,,,,,,,,`; first_alert has no version line in steps or example. Media types: all four vendors' inline devices-API topics use `application/vnd.api+json` (first_alert conrefs device-add-api rather than stating headers inline). The first_alert example passes `device_user_id`/`vendor_device_id` as JSON numbers against a string schema (example-vs-table mismatch); the Rheem CSV data-rows table lacks the Required? column.

Batch 34 extracted 6 tasks and recorded 8 open questions across its four topics; no inferred preconditions were used in that batch. The prior 50-topic sub-batches remain as recorded in manifest batches 26-33. Batch 35 processed the five remaining non-droms program topics (11 entities, 5 tasks, 11 open questions); no `inferred` preconditions were used, and two of its topics (`avail_prog.dita` and `prog/_index.dita`) carry `unknown` UI variants because their content is not specific to one UI. Stage-2a batch 36 processed 2 device residual topics (`dev_avail.dita`, 2 entities and 1 task, `flexplus` UI; `flexplus_classic_param_mapping.dita`, 20 entities with 137 label mappings, `unknown` UI because it maps FlexPlus and classic labels equally); no `inferred` preconditions were used, and 9 open questions were recorded.

## Folder Coverage

`N/M` is extracted topic outputs / inventoried DITA topics. These counts retain every immediate source area from `_inventory.md` and include the completed 54-topic stage-1 batch.

| Source area | Extracted / topics (N/M) |
|---|---:|
| `xmlsrc/` root | 3/3 |
| `_dita_resources` | 17/18 (`sp_snippets` excluded: 0 citations) |
| `accounts` | 7/7 |
| `amb` | 0/5 |
| `amb-pdf` | 0/0 |
| `concepts` | 8/8 (complete; filesystem-verified; batch 56) |
| `csr_suite` | 1/1 |
| `devices` | 201/201 (complete; filesystem-verified) |
| `dr-mgmt` | 0/3 |
| `engage` | 0/3 |
| `events` | 13/13 |
| `evse_data_streams` | 0/4 |
| `faq` | 3/3 |
| `flex2020` | 24/24 |
| `flexsaver` | 0/7 |
| `flexuiadmin` | 18/18 (complete; filesystem-verified) |
| `grid-asset-req` | 1/1 |
| `help-flex-saver` | 1/1 |
| `measure_analyze` | 23/23 |
| `mgrres` | 10/10 |
| `monitor` | 9/9 (complete; filesystem-verified) |
| `partner_device_extn` | 4/4 |
| `partner_oadr` | 2/2 |
| `portals` | 12/12 |
| `prog` | 42/42 (27 classic `droms` topics extracted 2026-12-04, tagged classic) |
| `service_points` | 6/6 |
| `templates` | 0/1 (excluded: authoring template) |
| `themes` | 0/0 |
| `uploading` | 18/18 |
| `upsuite_reports` | 13/13 |
| **Grand total** | **458/460** (filesystem-verified count of `.dita.json` outputs after batch 81, 2026-12-04; excludes the legacy `devices/ecobee.json` and `prog/flexplus.json` aggregates). The 2 not extracted are `templates/simple-topic.dita` (authoring template) and `_dita_resources/sp_snippets.dita` (0 citations). The 27 classic `prog/droms` topics were extracted on 2026-12-04 (see the step 4 paragraph above). |

| Additional source | Extracted | Inventory | Remaining |
|---|---:|---:|---:|
| `api-ref/config/**/*.md` | 104 (evidence-verified) | 104 | 0 |
| `api-ref/ops/**/*.md` | 74 (evidence-verified) | 74 | 0 |
| `api-ref/*.md` | 4 | 4 | 0 |
| `api-ref/**/*.md` | 182 | 182 | 0 |
| `api-ref/specification/flex_apis.yaml` | 96 paths; 138 operation records (batch 61) | 96 paths / 138 operations | None. Cross-check vs Markdown (re-run against the evidence-verified outputs): 129 in both, 29 Markdown-only, 9 spec-only (recorded as conflicts in the JSON) |
| `docs/release_notes.md` | 1 | 1 | 0 |

Stage 3 (batches 53-55, 22 topics) completed `flexuiadmin` (18/18) and `monitor` (9/9). Inventories were counted from the filesystem (`flexuiadmin` 18, `monitor` 9) and match the earlier inventory figures.

### Exact Program DITA Residuals

The following 27 program topics (all Classic/droms) remain without individual outputs:

`src/xmlsrc/prog/droms/_index.dita`, `src/xmlsrc/prog/droms/program_resources/_index.dita`, `src/xmlsrc/prog/droms/program_resources/download_progdata.dita`, `src/xmlsrc/prog/droms/program_resources/contract_info.dita`, `src/xmlsrc/prog/droms/program_resources/prog-res-mgmt.dita`, `src/xmlsrc/prog/droms/program_resources/contactinfo.dita`.

`src/xmlsrc/prog/droms/events/_index.dita`, `src/xmlsrc/prog/droms/events/adhoc.dita`, `src/xmlsrc/prog/droms/events/events_droms.dita`, `src/xmlsrc/prog/droms/events/event_reporting.dita`, `src/xmlsrc/prog/droms/events/postevent.dita`.

`src/xmlsrc/prog/droms/options/_index.dita`, `src/xmlsrc/prog/droms/options/options_access.dita`, `src/xmlsrc/prog/droms/options/analytics/_index.dita`, `src/xmlsrc/prog/droms/options/analytics/forecast-baseline.dita`, `src/xmlsrc/prog/droms/options/analytics/mnv_data.dita`, `src/xmlsrc/prog/droms/options/analytics/baselines.dita`, `src/xmlsrc/prog/droms/options/analytics/resource_capacity.dita`, `src/xmlsrc/prog/droms/options/gen_options.dita`, `src/xmlsrc/prog/droms/options/rate_planpage.dita`, `src/xmlsrc/prog/droms/options/event_template.dita`, `src/xmlsrc/prog/droms/options/util_user.dita`, `src/xmlsrc/prog/droms/options/holidays.dita`, `src/xmlsrc/prog/droms/options/settle_det.dita`, `src/xmlsrc/prog/droms/options/opt.dita`, `src/xmlsrc/prog/droms/options/subs_rule.dita`, `src/xmlsrc/prog/droms/options/prog_constr.dita`.

### Other Residual Scope

API Markdown: every source file has an output (182/182), and all outputs passed independent evidence validation (batch 60).

The DITA inventory has 127 topics without outputs (filesystem-verified: 460 - 333): 0 device topics (devices 201/201), 27 program topics (all Classic/droms), and the remaining unprocessed areas shown as zero-output rows in the folder table. Stage-1 areas `measure_analyze`, `portals`, `upsuite_reports`, `partner_oadr`, and `partner_device_extn`, and stage-3 areas `flexuiadmin` and `monitor`, are complete, and all non-droms `prog` topics now have outputs. Applicable `src/docs/**/*.md` files without DITA counterparts were not fully inventoried; only `src/docs/release_notes.md` was processed.

## Validation And Gaps

- `.github/agents/kg-schema.md` was reviewed. It is a documented contract, not a machine-readable validator; editor diagnostics found no errors in the four new JSON files. This is not a full schema-conformance check.
- The manifest retains null content hashes. Hash-based unchanged-topic detection was unavailable, so no sources were skipped based on content hashes.
- No `inferred` preconditions were used in batch 34. Its four partner SDK topics have `unknown` UI variants; no classic-UI path or FlexPlus UI is identified in those sources. The topic-specific unknowns and ambiguities are listed in each extracted JSON file.
- Historical batches 1-25 recorded 55 open questions. Batch 34 adds 8; the question total for batches 26-33 is not recalculated here. The config topic references Kafka client setup through an unresolved conref, and the publishing topic lists opt-out information without specifying its message contract.
- API YAML: all 138 operations across 96 paths are recorded in `api_operations` in `src/api-ref/specification/flex_apis.yaml.json` (schema-level only: parameters, request/response schema names; no examples).
- The manifest and this summary were updated; all writes were under `kg/extracted/`. `_inventory.md` and `kg/draft/` were not modified. `documentation/` remained read-only.