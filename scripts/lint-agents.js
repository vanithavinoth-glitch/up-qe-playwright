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
for (const id of profiles()) {
  const P = JSON.parse(fs.readFileSync(`products/${id}/product.json`, 'utf8'));
  if (id.startsWith('_')) continue;
  for (const key of ['standards', 'helper_catalog', 'lessons']) {
    if (!P[key] || !fs.existsSync(P[key]) || fs.statSync(P[key]).size < 200) { bad++; console.error(`products/${id}: ${key} file missing or empty (${P[key]})`); }
  }
  if (P.standards && fs.existsSync(P.standards) && !/Scheduling, timing and result-view/i.test(fs.readFileSync(P.standards, 'utf8'))) {
    bad++; console.error(`products/${id}: standards must have a "Scheduling, timing and result-view facts" section (agents read it before planning timed cases)`);
  }
  if (!P.pr_branch || String(P.pr_branch).startsWith('<')) { bad++; console.error(`products/${id}: product.json needs "pr_branch" (the one branch all runs use)`); }
  for (const key of ['pr_stage_paths', 'pr_stage_confirm_paths', 'pr_never_stage']) {
    if (!Array.isArray(P[key])) { bad++; console.error(`products/${id}: product.json needs "${key}" (array)`); }
  }
}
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
