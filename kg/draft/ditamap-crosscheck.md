# DITA map cross-check (post-stage-8 step 2, 2026-12-04)

**Status:** findings only. Nothing here is approved, no journey step was changed, and no journey ID was added. Conflicts are recorded, not resolved.

## What was done

All 31 `.ditamap` files under `documentation/` (excluding `node_modules` and `.git`) were parsed with a deterministic XML parser (no model pass). Each map is recorded in `kg/extracted/src/ditamaps/<path>.json`: every structural node (`topicref`, `mapref`, `topichead`, chapters, keydefs, reltables), its depth, parent, line number, navigation title, sort data, attributes, and the resolved target file with an exists flag.

Verification: for every map the number of parsed `href` attributes equals an independent regex count (485 of 485 across all maps). One map (`src/xmlsrc/convert.ditamap`) is not well-formed XML (junk after the root element) and was parsed inside a synthetic wrapper; its record says so.

Two groups of maps:

- **20 source maps** (263 `href` references, 32 broken): listed below. These are the basis of the cross-check.
- **11 generated-site maps** under `ag-docs/help-center/` (222 `href` references, 66 broken): build output of the Hugo help-center site. They are recorded for completeness and excluded from the checks.

## Source maps

| Map | Title | Root | Hrefs | Broken |
|---|---|---|---:|---:|
| `flex.ditamap` | Help Center | map | 6 | 0 |
| `flex_api_book.ditamap` | Flex REST API Reference Guide | bookmap | 3 | 3 |
| `flex_book.ditamap` | Flex and Engage User Guide | bookmap | 14 | 11 |
| `legacy_api.ditamap` | Flex Legacy REST API Reference Guide | map | 3 | 0 |
| `legacy_flex_api_book.ditamap` | Flex Legacy REST API Reference Guide | bookmap | 14 | 4 |
| `openadr.ditamap` | Getting Started with OpenADR Compatibility Testing | map | 2 | 2 |
| `site_sim.ditamap` | Simulated site operation | map | 1 | 1 |
| `src/api-ref/mapjs-1.ditamap` | Flex REST API Reference Guide | map | 169 | 1 |
| `src/api-ref/mapjs.ditamap` | Flex REST API Preview - Resource Transfer and Relationships | map | 6 | 0 |
| `src/api-ref/single_accounts_create.ditamap` | single_accounts_create.ditamap | map | 1 | 0 |
| `src/device_extn.ditamap` | Flex Partner Integration SDK | map | 4 | 4 |
| `src/docs/apis/legacy_flex_api.ditamap` | Flex Legacy REST API Reference Guide | map | 10 | 0 |
| `src/docs/apis/ndita/src/docs/apis/ndita_exp.ditamap` | Flex Legacy REST API Reference Guide | map | 5 | 0 |
| `src/docs/apis/ndita_exp.ditamap` | Flex Legacy REST API Reference Guide | map | 5 | 0 |
| `src/docs/convert.ditamap` | convert.ditamap | map | 1 | 1 |
| `src/xmlsrc/_dita_resources/evse_timeseries_streams.ditamap` | evse_timeseries_streams.ditamap | map | 1 | 1 |
| `src/xmlsrc/amb.ditamap` | Flex Message Bus | map | 5 | 0 |
| `src/xmlsrc/convert.ditamap` | convert.ditamap | map (malformed XML) | 3 | 2 |
| `src/xmlsrc/help.ditamap` | help.ditamap | map | 6 | 2 |
| `src/xmlsrc/pdf.ditamap` | Flex Partner Integration SDK | map | 4 | 0 |

## Findings

1. **The maps are per-guide publishing configurations, not one book.** The titles show separate guides: Flex and Engage User Guide, Flex REST API Reference Guide, Flex REST API **Preview** - Resource Transfer and Relationships, Flex Legacy REST API Reference Guide, Flex Message Bus, Flex Partner Integration SDK, OpenADR Compatibility Testing, Simulated site operation, and a Help Center map.

2. **The maps cannot tell us which DITA topics are published.** The source maps reference only 14 distinct topics of the 460 in `src/xmlsrc/`. The maps that would cover the rest are not in the tree: `flex_book.ditamap` points at `src/docs/flexuiadmin/flexuiadmmin.ditamap`, `src/docs/prog/programstab.ditamap`, `src/docs/mgrres/mgrres.ditamap`, `src/docs/monitor/ref_topics.ditamap` and `src/docs/ref_topics/ref_topics.ditamap`, and none exists at those paths. (Copies of some of these exist only inside the generated `ag-docs/help-center/` site, and 66 of their 222 references are themselves broken.) So "is this topic in the official guide?" cannot be answered for most DITA topics.

3. **Many references are stale (32 broken references in source maps).** Examples:
   - Moved files: `intro/data_model.dita` now lives at `concepts/data_model.dita`; `partner_docs/device_extn/*.dita` now live under `src/xmlsrc/partner_device_extn/`; `src/docs/site_sim_yearly.md` is at `src/docs/flex2020/adv_uc/site_sim_yearly.md`; `src/partner_docs/...` vs the real folder `src/partner-docs/`; `src/docs/messaging_tab.md`, `move_res.md`, `dev_avail.md` and `mnv.md` sit in sub-folders.
   - Missing files: `src/docs/mkt_prod.md` and `src/docs/reports.md` (both are `flex_book.ditamap` chapters), the legacy API pages `rate_tier.md`, `forecasting.md` and `flexibility_APIs.md`, and `src/partner_docs/oadr_setup.md`.
   - Typos: `mapjs-1.ditamap` references `config/accounts/accounts_contact_pair.md` but the file is `account_contact_pair.md`; `src/xmlsrc/convert.ditamap` has the truncated reference `amb/_index.`.
   - `evse_timeseries_streams.ditamap` points at `evse_timeseries_streams.dita#session_id`, which does not exist.

4. **API book coverage.** `mapjs-1.ditamap` references 168 of the 182 API Markdown topics. The 14 not referenced by any source map are: all six `ops/ev-charging-sessions/` pages, the duplicate pair `ops/openadr_comm.md` and `ops/opnadr_comm.md`, `config/subscriptions/subscriptions_search_el.md`, `config/service-points/service-points_events.md`, `config/accounts/account_contact_pair.md` (typo in the map, see above), and the root `_index.md`, `cover.md` and `toc.md`. This supports the stage 6 finding that the `ev-charging-sessions` operations are documented in Markdown but absent from `flex_apis.yaml`: they are also absent from the book map. It does not prove they are unpublished.

5. **Some APIs are labelled "Preview".** `src/api-ref/mapjs.ditamap` is titled "Flex REST API Preview - Resource Transfer and Relationships" and references only the `config` index, the service-points transfer page, the devices transfer page and the relationships page. Those three pages are therefore presented as a separate Preview guide, apart from the main reference guide.

6. **Structure signals for journeys.**
   - `amb.ditamap` (Flex Message Bus) orders `_index`, prerequisites, produce telemetry, produce meter data, consume. This is relevant to S-06 (read telemetry), which our journey describes at a single step.
   - `pdf.ditamap` (Partner SDK) orders `_index`, config, consume, publish.
   - `site_sim.ditamap` makes "Simulated site operation" its own guide (our S-10), but its only reference is broken.
   - `help.ditamap`/`flex.ditamap` list `flex2020/gsflex2020.dita` as a top-level Help Center entry beside the Message Bus guide.
   - `flex_book.ditamap` (Flex and Engage User Guide) orders chapters: administration, navigation, dashboard, Programs tab, manage resources, messaging tab, move resources, device availability, market products, alerts dashboard, reports, M&V, monitor reference, reference topics.

## Journey-order check

- **API reference order vs journey dependencies.** In `mapjs-1.ditamap` the resource groups appear as: accounts, service points, devices, programs, holidays, contacts, contract commitments, subscriptions, rate plans, rate tier sets, service-point rate plans, groups, relationships, events v1, events v2, frequency response, forecasting, telemetry, participation reports, energy constraints, power constraints. The three `REQUIRES` edges between legacy API nodes in `graph.json` (devices requires service points, service points requires accounts, subscriptions requires programs) all point to a group that appears earlier in the book: 3 checked, 0 contradictions. The book order is also consistent with the journey composition S-01 (resource hierarchy) before SET-02 (devices) before S-03/S-04 (programs and subscriptions).
- **Limits.** Only these 3 API-to-API edges exist to test. UI journey step order cannot be compared: the maps that would give the UI topic order are missing (finding 2). The user-guide chapter order puts Programs before Manage resources; that is a guide layout and not a documented procedure order, so no contradiction is recorded.

## Not done

- Generated `ag-docs/help-center` maps were not used for the checks.
- No relationship tables (`reltable`) exist in the maps, so no topic-to-topic relationships were available to import.
- Journey pages and `graph.json` were not changed.
