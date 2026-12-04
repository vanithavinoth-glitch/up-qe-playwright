# Engagement inventory

Source: `documentation/src/ce-docs/`, `api-spec-intro/`, `ul-api-ref/`, `ce-api-ref/`, enumerated 2026-12-04. Outputs are under `engagement/src/`. Counts are source files; `N/M` is outputs over source files.

| Source area | Files (md) | Outputs | Entities | Tasks | Source size (KB) |
|---|---:|---:|---:|---:|---:|
| `api-spec-intro` | 11 | 11 | 13 | 11 | 9 |
| `ce-api-ref` | 4 | 4 | 5 | 4 | 5 |
| `ce-docs/_index.md` | 1 | 1 | 6 | 0 | 0 |
| `ce-docs/csr_suite` | 1 | 1 | 12 | 4 | 9 |
| `ce-docs/cust_portal_widget` | 6 | 6 | 56 | 0 | 897 |
| `ce-docs/her` | 11 | 11 | 34 | 0 | 463 |
| `ce-docs/marketplace` | 1 | 1 | 10 | 0 | 11 |
| `ce-docs/portals` | 12 | 12 | 28 | 0 | 29 |
| `ce-docs/release_notes.md` | 1 | 1 | 4 | 0 | 1 |
| `ce-docs/upsuite_reports` | 13 | 13 | 48 | 11 | 82 |
| `ul-api-ref` | 9 | 9 | 9 | 8 | 5 |
| **Markdown total** | **70** | **70** | **225** | **38** | |

Non-Markdown files in `ce-docs/`: `toc.yaml` (1 byte, empty), `her/_index.docx` and `her/eher/global-config.docx`; all three have a deterministic record (3 of 3).

Two large files are mostly embedded base64 images: `cust_portal_widget/bcs/External BCS Portal Tech Doc  V1.3.md` (895 KB, 53 KB of text) and `her/HER Dynamic Content.md` (419 KB, 37 KB of text). Agents read image-stripped copies; quotes are verified against the original files with the image lines removed.

Not inventoried or extracted: images, `ag-docs/` (generated site), and the Flex/FlexPlus material (see `kg/extracted/_inventory.md`).
