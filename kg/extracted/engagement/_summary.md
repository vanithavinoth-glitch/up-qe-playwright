# Engagement extraction summary

This folder holds the extraction of the **Engagement** product area (Uplight Customer Engagement and Enrollment, and the Uplight platform API introductions). It is kept separate from the Flex/FlexPlus extraction: its outputs are not counted in the FlexPlus N-of-M figures, no journey was built from it, and nothing in it is approved. Created 2026-12-04 (post-stage-8 step 3, at the user's request).

- Outputs: `engagement/src/<path>.json`, one per source file, mirroring `documentation/src/`.
- Bookkeeping: [_manifest.json](_manifest.json) (batches ENG-1 to ENG-9, sha256 per source), [_inventory.md](_inventory.md).
- Every output carries `variants.area = "engagement"`.

## Coverage

| Source | Files | Outputs |
|---|---:|---:|
| `ce-docs/` Markdown | 46 | 46 |
| `ce-docs/` other (`toc.yaml`, 2 `.docx`) | 3 | 3 |
| `api-spec-intro/` | 11 | 11 |
| `ul-api-ref/` | 9 | 9 |
| `ce-api-ref/` | 4 | 4 |
| **Total** | **73** | **73** |

## Quality

Checked by an independent script, not by agent reports: for the 70 Markdown outputs, all 1,558 evidence quotes are exact substrings of their declared source (markdown links, formatting and entities normalised; base64 image lines removed from the two large files), none exceeds 25 words, none is empty, and every output has the six base keys. They hold 38 tasks, 225 entities and 29 parameters.

How the files were produced:
- 69 Markdown files: extraction agents (batches ENG-1 and ENG-3 to ENG-8). Seven agent attempts on one large file (the BCS document below) and one on a group of small files hung or were cancelled without writing anything; the small files were re-run in smaller pieces and the large file was done by script.
- `External BCS Portal Tech Doc  V1.3.md` (895 KB, mostly embedded base64 images; 53 KB of text): **deterministic structural extraction by script** after seven agent attempts hung. It records 49 sections, 254 labelled-block items (verbatim 25-word fragments), 12 glossary terms, 4 version-history rows and 4 Flex/Engage mentions. Prose outside the labelled blocks is not extracted (see its `open_questions`).
- `HER Dynamic Content.md` (419 KB, mostly images): extracted by an agent from an image-stripped copy; 63 message rows were not individually extracted (the selection rules and structure are captured; see its `open_questions`).
- The two `.docx` files and `toc.yaml`: deterministic text extraction. `her/eher/global-config.docx` has 31 paragraphs of which only 16 appear in its Markdown twin, so it carries text the Markdown does not. `toc.yaml` is a 1-byte empty file.

## Notes that touch the Flex/FlexPlus material

None of these changed a FlexPlus journey; they are recorded for review.

- **Overlap with already-extracted DITA twins.** `portals`, `upsuite_reports` and `csr_suite` also exist as DITA topics in the Flex extraction. The agents found the Markdown matches those twins for the upsuite root pages (apart from whitespace and a "Flex" metadata label); for the Customer Intelligence Hub pages and the CSR Suite they compared quote sets or keywords only and found no contradiction, without a field-by-field diff.
- **Release notes.** `ce-docs/release_notes.md` lists three October 2026 changes: the Demand Stack Dashboard, a simpler enrollment journey on the landing page, and a simpler My Wallet design. Both enrollment-related items link to `src/xmlsrc/flexsaver/overview.dita`. The Marketplace page never names FlexSaver or Flex enrollment.
- **API authentication differs from Flex.** The Flex API overview documents `POST /api/oauth2/token` with a form-encoded body; the Engagement and Uplight platform pages describe an Auth0-style token request with a JSON body and an `audience`. The Flex page in `api-spec-intro/flex-api-ref/authentication.md` names "Uplight Flex Client Success" where the Flex overview says "Uplight Client Support". Recorded, not resolved.
- **The three data APIs are thin.** `ce-api-ref/bill_compare.md`, `bill_forecast.md` and `interval-usage.md` document no endpoint path, request parameters or response fields.
- **Empty or stub sources.** Three Markdown files are 0 bytes (`her/paper-her/_index.md`, `cust_portal_widget/bcs/customization/_index.md`, `ul-api-ref/_index.md`), `ce-api-ref/_index.md` is a 115-byte stub, and `toc.yaml` is 1 byte.

## Not done

- Screenshots and embedded images are not read (about 40 in the BCS document, 6 in HER Dynamic Content, 3 media files in `global-config.docx`).
- No journeys, graph nodes, gaps rows or SME questions were created from this material.
