#!/usr/bin/env node
/**
 * Keeps agent instructions product-agnostic: fails if any file in .github/agents/ names a product,
 * host or path taken from a product profile (each product.json: product_terms, spec_dir, playwright_project, allowed_hosts).
 * Usage: node scripts/lint-agents.js   (exit 1 on violations)
 */
const fs = require('fs');
const { profiles } = require('./lib/product');
const terms = new Set();
for (const id of profiles()) {
  const P = JSON.parse(fs.readFileSync(`products/${id}/product.json`, 'utf8'));
  [...(P.product_terms || []), P.data_prefix, P.spec_dir, P.playwright_project, ...(P.allowed_hosts || [])]
    .filter((t) => t && !String(t).startsWith('<')).forEach((t) => terms.add(t));
}
let bad = 0;
for (const f of fs.readdirSync('.github/agents').filter((n) => n.endsWith('.md'))) {
  fs.readFileSync(`.github/agents/${f}`, 'utf8').split('\n').forEach((line, i) => {
    for (const t of terms) {
      const re = new RegExp(/^[A-Za-z]{1,4}$/.test(t) ? `\\b${t}\\b` : t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
      if (re.test(line)) { bad++; console.error(`${f}:${i + 1}: product-specific term "${t}": use the product profile instead`); }
    }
  });
}
if (bad) { console.error(`agent lint FAILED: ${bad} violation(s)`); process.exit(1); }
console.log('agent lint OK');
