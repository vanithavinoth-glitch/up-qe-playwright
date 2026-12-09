# Product profiles

Agents in `.github/agents/` are product-agnostic. Everything specific to a product lives in `products/<id>/`:

| File | Purpose |
|---|---|
| `product.json` | Environment name, env var NAMES (never values), allowed and forbidden hosts, spec and helper dirs, Playwright project, data prefix, TestRail title pattern, layer rules, paths to the files below |
| `standards.md` | Spec-generation rules for this product (extends `.qa-memory/procedural/qa-standards.md`) |
| `helper-catalog.md` | Reuse catalog: READY or MISSING helpers |
| `case-needs.json` | Per-test-case needs (journeys, capabilities, assertions, docs) |
| `memory/` | App knowledge and entity notes |

Select a product with `QA_PRODUCT=<id>` or `--product <id>` on any script. The orchestrator reads the profile once and passes the values to each subagent.

Add a product: copy `_template/`, fill every `<fill>`, add the four files above and a seed spec, and point `kg_dir` at its knowledge graph. No agent file changes.

Check: `npm run qa:lint-agents` fails if an agent file names a product, host, path or data prefix from any profile.
