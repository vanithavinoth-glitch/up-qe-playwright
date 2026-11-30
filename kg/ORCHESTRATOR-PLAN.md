# FlexPlus KG: staged plan for the orchestrator

Read `kg/AGENT-HANDOFF.md` first. It holds the rules and the current state. This file only says **what to do in which order, and when to stop**.

## How this plan works

- You run **one stage at a time**. When a stage's exit checks pass, write the stage report and **stop**. Do not start the next stage until the user says "go stage N".
- Inside a stage, work in batches of about 10 topics. After each batch, update `kg/extracted/_manifest.json` and `kg/extracted/_summary.md`.
- Only the topic list named in the stage is in scope. If you find something outside it, add it to `kg/draft/gaps.md` and keep going.

## Anti-hallucination controls (apply in every stage)

1. **Read the source file before writing about it.** Every fact in an extracted JSON must come from that file. If the file doesn't say it, leave the field empty or add an open question.
2. **Denominators come from the filesystem.** Before you report N of M, run a count of `.dita` or `.md` files and use that number. Never copy a total from a previous report.
3. **Journeys need evidence.** A journey needs at least two linked source topics, or one topic plus an API path, and each step must cite a file. One task in one topic is a sub-journey or a gap, never a journey.
4. **Record conflicts, don't resolve them.** If two sources disagree, keep both and log a conflict.
5. **Say "not documented" when it isn't.** Don't fill a missing step from general knowledge of demand response, Ecobee, OpenADR and so on.
6. **No silent changes.** Journey IDs are never renumbered or dropped. Changes go in a "Changes this stage" table in the catalog.
7. **Self-check at the end of each batch.** Pick 3 extracted files at random and re-read them against their sources. Report any mismatch and fix it before continuing.

## Stage 0: Reset the baseline (no new extraction)

Scope: housekeeping only.

- Refresh `kg/extracted/_inventory.md` from the filesystem. Recount every `xmlsrc` folder, plus `api-ref/config`, `api-ref/ops`, the `api-ref` root, and `docs/`.
- Populate the content hash for every topic already extracted. Write it to `_manifest.json`. This enables skipping unchanged files later.
- Decide what to do with `kg/draft/journeys/dispatch-dr-event-ecobee.md`: give it a catalog ID or mark it as an EVT-01 variant. Ask the user if unsure.
- Check that `journey-catalog.md`, `_summary.md` and `_inventory.md` agree on every count.

Exit checks: the three files agree. No topic has a null hash. Report totals as N of M.

## Stage 1: FlexPlus program topics (5 topics)

Scope: `prog/avail_prog.dita`, `prog/_index.dita`, `prog/flexplus/_index.dita`, `prog/flexplus/analytics/_index.dita`, `prog/flexplus/analytics/baselines.dita`. The other 27 `prog` topics are Classic and stay out. Tag them `variants.ui = classic` only if you extract them.

Journey check: does `baselines.dita` change MM-02 (baseline and M&V)? Does `avail_prog.dita` change S-03 or S-04?

## Stage 2: Devices (136 topics, split into sub-stages)

Do not treat this as one stage. First list the 136 remaining topics grouped by device folder, and show the user the grouping. Then run **one sub-stage per group**: 2a device matrix and overview topics, then 2b, 2c and so on, one per vendor or device family.

Journey check after each sub-stage: update SET-02 (onboard a device) with the new model-specific paths. Add a new journey only if a device folder documents prerequisites, onboarding and a way to dispatch or control the device. Everything else is a shared sub-journey or a gap.

## Stage 3: Admin and monitoring UI (22 topics)

Scope: `flexuiadmin` (15 left) and `monitor` (7 left).

Journey check: ADM-01 to ADM-03 and MM-01.

## Stage 4: Product areas with few topics (30 topics)

Scope, in this order, one sub-stage each: `concepts` (8), `flexsaver` (7), `amb` (5), `evse_data_streams` (4), `dr-mgmt` (3), `engage` (3).

Journey check: concepts topics explain terms and usually produce no journeys. Use them to correct entity definitions. `flexsaver` and `engage` are the most likely to hold a new end-to-end journey. If `evse_data_streams` is API-only, keep it as an API path.

## Stage 5: API Markdown (169 topics)

Scope: `api-ref/config` (94 left), `api-ref/ops` (71 left), `api-ref` root (4).

Work one resource at a time (programs, subscriptions, devices, events and so on). Link each API operation to the UI journey it parallels. Keep UI and API paths separate.

Journey check: add API-only journeys only where the docs describe an ordered sequence of calls. Otherwise record the operations as API steps inside existing journeys.

## Stage 6: OpenAPI YAML (61 paths without operation records)

Scope: `flex_apis.yaml`. Add operation-level records for the paths that don't have one. Cross-check each against the Markdown from stage 5 and log conflicts.

## Stage 7: Low-priority areas (70 topics)

Scope: `flex2020` (24), `uploading` (18), `_dita_resources` (18), `faq` (3), `xmlsrc/` root (3), `templates`, `csr_suite`, `grid-asset-req`, `help-flex-saver` (1 each).

Before extracting, skim each folder's titles and tell the user which look relevant. `_dita_resources` is reusable snippets, so extract only the ones that other journeys already cite. `uploading` may hold the bulk CSV/upload paths that S-04 and SET-02 need, so look there first.

## Stage 8: Consolidation

- Re-read the whole catalog against all extracted output. Add, merge or flag journeys, with a changes table.
- Rebuild `graph.json`, `graph-overview.*` and `journey-diagrams/` for every journey.
- Refresh `gaps.md` and `gaps.pdf`. Group the open questions into one SME review list.
- Confirm that every folder is either extracted N of N or listed with a reason for exclusion (Classic, no topics, support material).
- Report final coverage. Journeys remain `proposed` until SMEs approve them.

## Stage report (write this at the end of every stage, then stop)

1. Stage and sub-stage, topics processed, and new totals (N of M, with the file count you checked).
2. Journey changes as a table: ID, journey, UI/API, depends on, status, what changed.
3. New conflicts and top SME questions.
4. Self-check result (the 3 spot-checked files).
5. Folders still not covered.
6. "Ready for stage N+1. Waiting for go."

## Prompt to give the orchestrator for each stage

> Read `kg/AGENT-HANDOFF.md` and `kg/ORCHESTRATOR-PLAN.md`. Run **stage N only**, as written in the plan. Follow the anti-hallucination controls. When the stage's exit checks pass, write the stage report and stop. Do not begin stage N+1.
