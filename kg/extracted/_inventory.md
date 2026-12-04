# DITA Topic Inventory

Filesystem inventory of `documentation/src/xmlsrc/`, re-enumerated on 2026-11-27 (stage 0 baseline reset) and refreshed on 2026-12-03 (stage 8 consolidation) from the filesystem. API Markdown and `docs/` counts are included below per the stage-0 scope.

## Counting Rules

- Count every `.dita` file recursively, including `_index.dita`, topic-shaped reusable snippets, and the sample topic template. These are valid DITA topic files even when their role is support material.
- Do not count `.ditamap` maps, media/assets, scripts, package/config/build files, generated output, or dependencies. They are not `.dita` topic files.
- Counts below are file counts, not counts of unique concepts after conref or map expansion. Nested rows are subsets of their immediate source-area totals.
- `N/M` means source-topic JSON outputs currently present under `kg/extracted/src/xmlsrc/` divided by the enumerated DITA topics in that source area. Two aggregate JSON outputs without a `.dita.json` source-topic suffix are not counted as extracted topics.

## Immediate Areas

| Source area | Extracted / topics (N/M) |
|---|---:|
| `xmlsrc/` root | 3/3 |
| `_dita_resources` | 17/18 (`sp_snippets` excluded: 0 citations) |
| `accounts` | 7/7 |
| `amb` | 5/5 |
| `amb-pdf` | 0/0 |
| `concepts` | 8/8 |
| `csr_suite` | 1/1 |
| `devices` | 201/201 |
| `dr-mgmt` | 3/3 |
| `engage` | 3/3 |
| `events` | 13/13 |
| `evse_data_streams` | 4/4 |
| `faq` | 3/3 |
| `flex2020` | 24/24 |
| `flexsaver` | 7/7 |
| `flexuiadmin` | 18/18 |
| `grid-asset-req` | 1/1 |
| `help-flex-saver` | 1/1 |
| `measure_analyze` | 23/23 |
| `mgrres` | 10/10 |
| `monitor` | 9/9 |
| `partner_device_extn` | 4/4 |
| `partner_oadr` | 2/2 |
| `portals` | 12/12 |
| `prog` | 42/42 (27 classic `droms` topics extracted 2026-12-04, tagged classic) |
| `service_points` | 6/6 |
| `templates` | 0/1 (excluded: authoring template) |
| `themes` | 0/0 |
| `uploading` | 18/18 |
| `upsuite_reports` | 13/13 |
| **Grand total** | **458/460** |

The 2 topics not extracted are deliberate exclusions: `templates/simple-topic.dita` and `_dita_resources/sp_snippets.dita`. (Until 2026-12-04 the 27 classic `prog/droms` topics were also excluded; they were extracted in post-stage-8 step 4.) Folders `.settings` and `node_modules` also exist under `xmlsrc/` but contain no `.dita` files.

`amb-pdf` and `themes` are present as source folders but contain no `.dita` files. `_dita_resources` has 18 reusable DITA topic files and `templates` has one DITA topic template; both are included rather than excluded by folder name.

## API Markdown, Specification, and Docs

Counted on the filesystem on 2026-12-03. `N/M` is extracted outputs / source files.

| Source area | Extracted / files (N/M) |
|---|---:|
| `api-ref/config/**/*.md` | 104/104 |
| `api-ref/ops/**/*.md` | 74/74 |
| `api-ref/*.md` (root, non-recursive) | 4/4 |
| `api-ref/**/*.md` total | 182/182 (evidence-verified by an independent validator) |
| `docs/**/*.md` | 55/453 (1 release notes + 54 Markdown-only pages extracted in post-stage-8 step 1; 398 are generated renditions of DITA topics already extracted; 1 nested DITA export excluded) |

`api-ref/specification/flex_apis.yaml` has one aggregate output (`flex_apis.yaml.json`, regenerated 2026-12-03 by deterministic parse): 96 path templates and 138 operation records; it is not a per-topic `.md.json` output and is excluded from the table above. The single `docs/` output is `docs/release_notes.md`; the other 452 `docs/` Markdown files are generated/support material that has not been inventoried for extraction scope beyond this count.

## Useful Nested Areas

| Source area | Nested area | Topics |
|---|---|---:|
| `devices` | Direct children of `devices/` | 5 |
| `devices` | Nested model/integration directories | 196 |
| `prog` | `flexplus/` | 11 |
| `prog` | `droms/` | 29 |
| `prog` | Direct children of `prog/` | 2 |
| `accounts` | Droms-named directories | 3 |
| `accounts` | Other/direct topics | 4 |
| `service_points` | Droms-named directories | 2 |
| `service_points` | Other/direct topics | 4 |
| `mgrres` | `del_res_droms/` | 1 |
| `mgrres` | Other areas | 9 |
| `flexuiadmin` | `flexplusadmin/` | 4 |
| `flexuiadmin` | Other areas | 14 |
| `events` | `standard_events/` | 7 |
| `events` | `pcd_events/` | 2 |
| `events` | `event_config/` | 2 |
| `events` | Direct children of `events/` | 2 |
| `measure_analyze` | `analytics_reports/` | 11 |
| `measure_analyze` | `event_reports/` | 8 |
| `measure_analyze` | `mnv-reports/` | 3 |
| `measure_analyze` | Direct children of `measure_analyze/` | 1 |
| `portals` | `widget_library/` | 11 |
| `portals` | Direct children of `portals/` | 1 |
| `flex2020` | `dynamic_freq/` | 5 |
| `flex2020` | `flex_event/` | 3 |
| `flex2020` | `adv_uc/` | 9 |
| `flex2020` | Direct children of `flex2020/` | 7 |
| `upsuite_reports` | `customer_intelligence_hub/` | 9 |
| `upsuite_reports` | `csv_reports/` | 2 |
| `upsuite_reports` | Direct children of `upsuite_reports/` | 2 |

## UI Variant Signals From Paths

These are structural/name signals only, not a content-based classification of all topics.

| Signal | Topics | Basis |
|---|---:|---|
| FlexPlus-marked branches | 15 | `prog/flexplus/` (11) and `flexuiadmin/flexplusadmin/` (4) |
| Droms-named branches | 35 | `prog/droms/` (29), accounts (3), service points (2), and manager resources (1) |
| Additional explicit classic filenames | 3 | `grp_classic.dita`, `monitoring_droms.dita`, and `flex_event_classic.dita` outside the branches above |
| Explicitly mixed filename | 1 | `devices/flexplus_classic_param_mapping.dita` |
| Mixed/unknown from structure alone | 406 | Remaining paths do not identify a single UI variant reliably |
| **Total** | **460** | |

The path markers are not a full variant audit: for example, neutral folder names may contain FlexPlus, classic, or shared material. No UI variant is inferred for those topics.

## Stage 0 Reconciliation (2026-11-27)

A fresh recursive filesystem enumeration finds **460 `.dita` files**, matching the prior inventory exactly; every per-folder topic count also matched, including `flexuiadmin` (18) and `monitor` (9), which were flagged for confirmation. Enumerating source-topic outputs matching `*.dita.json` under `kg/extracted/src/xmlsrc/` finds **170**, matching `_summary.md` and `journey-catalog.md` (116 pre-stage-1 outputs plus 54 stage-1 outputs). The three legacy/aggregate outputs `devices/ecobee.json`, `prog/flexplus.json`, and `api-ref/specification/flex_apis.yaml.json` are not counted as source-topic outputs.

Only `kg/extracted/` files were written for this step. `documentation/` was treated as read-only.

## Final Reconciliation (stage 8, 2026-12-03)

A fresh enumeration finds **460 `.dita` files** (unchanged) and **431 `*.dita.json` source-topic outputs** under `kg/extracted/src/xmlsrc/` (the legacy aggregates `devices/ecobee.json` and `prog/flexplus.json` are not counted). The 29 topics without an output are all deliberate exclusions: 27 classic `prog/droms` topics (out of scope by plan), `templates/simple-topic.dita` (authoring template) and `_dita_resources/sp_snippets.dita` (0 citations). API Markdown: 182 sources, 182 outputs. OpenAPI: `flex_apis.yaml` holds 96 paths and 138 operations, all recorded. Every folder is therefore either extracted N of N or listed above with a reason for exclusion. The in-table totals above match `_summary.md` and `journey-catalog.md`.
## DITA Maps (post-stage-8 step 2, 2026-12-04)

`documentation/` contains **31 `.ditamap` files** (excluding `node_modules` and `.git`): 20 source maps (7 in the `documentation/` root, 5 under `src/xmlsrc/`, 4 under `src/docs/`, 3 under `src/api-ref/`, 1 at `src/device_extn.ditamap`) and 11 generated-site copies under `ag-docs/help-center/`. All 31 are parsed and recorded in `kg/extracted/src/ditamaps/` (manifest batch 80). The source maps reference only 14 of the 460 `xmlsrc` DITA topics; see `kg/draft/ditamap-crosscheck.md`.

## Engagement area (post-stage-8 step 3, 2026-12-04)

`documentation/src/ce-docs/`, `api-spec-intro/`, `ul-api-ref/` and `ce-api-ref/` (73 files: 70 Markdown, 2 `.docx`, 1 empty `toc.yaml`) belong to the separate Engagement product area. They are extracted into `kg/extracted/engagement/` with their own manifest and inventory, and are not counted in the FlexPlus figures above. See `kg/extracted/engagement/_inventory.md`.
