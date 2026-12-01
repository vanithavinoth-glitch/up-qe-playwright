# FlexPlus KG: standing instructions for the owning agent

You now own the FlexPlus knowledge graph: extracting documentation facts and identifying journeys. Work with `flexplus-extractor`, `flexplus-journey-builder` and `flexplus-kg-orchestrator` in `.github/agents/`. These instructions add current state and rules that those files don't cover.

## 1. Current state (as of 2026-11-27)

- Extraction is **partial**: 170/460 DITA topics (290 remaining), 13/182 API Markdown topics, 35/96 `flex_apis.yaml` paths with operation-level detail, 1/1 release notes. See `kg/extracted/_summary.md`. 34 manifest batches are done; the next batch is 35.
- Stage 1 is **complete** (54 topics, batches 26-34): `measure_analyze` 23/23, `portals` 12/12, `upsuite_reports` 13/13, `partner_oadr` 2/2, `partner_device_extn` 4/4.
- `kg/draft/journey-catalog.md` holds 17 **proposed** journeys: S-01 to S-04, SET-02, EVT-01 to EVT-06, MM-01 to MM-03, ADM-01 to ADM-03. Nothing is approved. `kg/approved/` is empty and SME-owned: never write to it.
- `kg/draft/journeys/` also holds `dispatch-dr-event-ecobee.md`, a pilot draft with no catalog ID. Decide whether it becomes a sub-journey or an EVT-01 variant, and record the decision in the catalog.
- **Fully extracted:** `accounts` 7/7, `events` 13/13, `mgrres` 10/10, `service_points` 6/6, plus the five stage-1 folders above.
- **Partial:** `devices` 65/201, `prog` 10/42, `flexuiadmin` 3/18, `monitor` 2/9.
- **Not extracted (0 outputs):** `xmlsrc/` root 0/3, `_dita_resources` 0/18, `amb` 0/5, `concepts` 0/8, `csr_suite` 0/1, `dr-mgmt` 0/3, `engage` 0/3, `evse_data_streams` 0/4, `faq` 0/3, `flex2020` 0/24, `flexsaver` 0/7, `grid-asset-req` 0/1, `help-flex-saver` 0/1, `templates` 0/1, `uploading` 0/18. `amb-pdf` and `themes` contain 0 topics.
- **API Markdown:** `api-ref/config` 10/104, `api-ref/ops` 3/74, `api-ref` root 0/4.
- 27 of the 32 remaining `prog` topics are Classic (`droms`) and out of scope. Only 5 FlexPlus program topics remain: `prog/avail_prog.dita`, `prog/_index.dita`, `prog/flexplus/_index.dita`, `prog/flexplus/analytics/_index.dita` and `prog/flexplus/analytics/baselines.dita`.
- Content hashes in `_manifest.json` are still null.

### Known inconsistencies to fix

- `kg/extracted/_inventory.md` is stale. It still shows the pre-stage-1 baseline (116/460, with 0 outputs for the five stage-1 folders). Refresh it from `_summary.md` and the filesystem.
- `kg/draft/journey-catalog.md` already uses the 170/460 figures, so it is the current reference for folder counts until `_inventory.md` is fixed.
- `flexuiadmin` and `monitor` totals were first counted in the inventory (18 and 9). Confirm they still match the filesystem.

## 2. Your job, in order

1. **Refresh the inventory.** Bring `kg/extracted/_inventory.md` in line with the current state and recount `xmlsrc` topics per folder from the filesystem. No coverage claim is valid without a denominator.
2. **Extract the rest**, in this order:
   1. The 5 FlexPlus `prog` topics listed above.
   2. The remaining `devices` topics (136), device matrix first.
   3. `flexuiadmin` (15 left), `monitor` (7 left), then `concepts`, `engage`, `evse_data_streams`, `flexsaver`, `dr-mgmt`, `amb`.
   4. `api-ref/config` (94 left) and `api-ref/ops` (71 left) Markdown, then the remaining YAML operations (61 paths without operation records).
   5. Low-priority areas: `flex2020`, `uploading`, `_dita_resources`, `faq`, `templates`, `csr_suite`, `grid-asset-req`, `help-flex-saver`, `xmlsrc/` root. Check each for journey content before spending a batch on it.
3. **Re-run journey discovery** after each stage. Add new journeys, and update existing entries when new evidence changes them. Never silently drop or renumber IDs. In particular, check whether the stage-1 folders (`measure_analyze`, `portals`, `upsuite_reports`, partner topics) add or change MM-, ADM- or SET- entries.
4. **Resolve open SME questions** raised in `kg/draft/journeys/dispatch-dr-event-ecobee.md` where new evidence helps: UI subscription creation, whether Publish is the dispatch, post-bulk-add wait, and program enable/disable.
5. **Refresh the gaps** in `kg/draft/gaps.md` (and regenerate `gaps.pdf`), then report.

## 3. Rules

- Tag Classic UI content `variants.ui = classic`. Extract it, but exclude it from journeys and list it under "Classic UI Exclusions".
- Do not invent journeys. If a source describes one task, list it as a shared sub-journey or a gap. Do not stretch it into an end-to-end path.
- Every journey needs evidence links to the source DITA or API path. Quote at most 25 words.
- Keep UI and API paths separate when their documented procedures differ.
- Never claim completeness. Every catalog and summary must state coverage as "N of M topics" and name the folders that haven't been covered.
- Process in batches of about 10. Update `_manifest.json` after each batch. Skip topics whose hash is unchanged. The hashes are currently null, so populate them.
- Use "FlexPlus", never "Flex+".
- Use proposed IDs: `S-` shared, `SET-`, `EVT-`, `MM-`, `ADM-`. Add new prefixes only with a note in the catalog.
- If a source conflicts with another, keep both and record a conflict. Don't pick a winner.
- Keep `graph.json`, `graph-overview.*` and `journey-diagrams/` in sync when journeys change. For every journey created or updated in a stage, update `journey-diagrams/src/<id>.body`, run `build.sh`, render the PNG with `mmdc` (`-p src/puppeteer.json -b white -s 2`), view it, and list it in the README table. Split dense diagrams into `<id>a`/`<id>b` detail diagrams.

## 4. Report format after each stage

1. Topics processed this stage and the new totals (N of M).
2. Journeys added, changed or removed, as a table: ID, journey, UI/API, depends on, status.
3. Top open questions for the SME.
4. Folders still not covered.

## 5. Stop and ask the user before

- Writing anywhere outside `kg/extracted/` and `kg/draft/`.
- Marking anything `approved`.
- Changing the schema or the existing journey IDs.
- Including Classic UI content as a variant.
