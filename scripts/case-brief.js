#!/usr/bin/env node
/**
 * Builds a small case brief for one test case, so agents read this instead of the whole KG.
 * Usage: node scripts/case-brief.js TC-03 [--product <id>]     -> writes .qa-memory/working/case-brief-TC-03.json, prints a summary
 * Inputs (paths from the product profile): case_table, helper_catalog, case_needs. Exit 0 = PROCEED, 2 = STOP (layer gate), 3 = NEEDS_BRIEF.
 */
const fs = require('fs');
const P = require('./lib/product').load();
const id = (process.argv.slice(2).find((a) => /^tc-\d+$/i.test(a)) || '').toUpperCase();
if (!/^TC-\d+$/.test(id)) { console.error('usage: node scripts/case-brief.js TC-<number>'); process.exit(1); }

function parseCsv(t) {
  const rows = []; let row = [], f = '', q = false;
  for (let i = 0; i < t.length; i++) {
    const c = t[i];
    if (q) { if (c === '"' && t[i + 1] === '"') { f += '"'; i++; } else if (c === '"') q = false; else f += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(f); f = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && t[i + 1] === '\n') i++; row.push(f); f = ''; if (row.length > 1) rows.push(row); row = []; }
    else f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  return rows;
}
const [head, ...data] = parseCsv(fs.readFileSync(P.case_table, 'utf8'));
const rows = data.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]]))).filter((r) => r.TC === id);
if (!rows.length) { console.error(`${id} is not in test-case-detail.csv (the sheet has gaps in IDs). STOP.`); process.exit(2); }

const catalog = fs.readFileSync(P.helper_catalog, 'utf8').split('\n')
  .filter((l) => l.startsWith('|') && !/^\|\s*(-|Capability)/.test(l))
  .map((l) => l.split('|').map((s) => s.trim())).map((c) => ({ capability: c[1], helper: c[2], status: c[3], notes: c[4] }));

const needsAll = JSON.parse(fs.readFileSync(P.case_needs, 'utf8'));
const needs = needsAll[id];

const layers = [...new Set(rows.map((r) => r.Layer))];
let verdict;
if (layers.some((l) => P.stop_layers.includes(l))) verdict = 'STOP';
else if (!needs) verdict = 'NEEDS_BRIEF';
else verdict = 'PROCEED';
const reason = {
  STOP: 'Layer gate: needs a connector/simulator or is out of scope. Do not generate a spec; report the dependency.',
  NEEDS_BRIEF: `No entry for ${id} in ${P.case_needs}. memory-librarian BRIEF must draft it from the KG; a human confirms before exploration.`,
  PROCEED: layers.includes('L1+') ? 'L1+ : proceed only after the listed dependency is resolved.' : 'L1: proceed.',
}[verdict];

const resolved = (needs ? needs.capabilities : []).map((cap) => {
  const hit = catalog.find((c) => c.capability.toLowerCase().includes(cap.toLowerCase()));
  return { need: cap, status: hit ? (/MISSING/i.test(hit.status) ? 'MISSING' : 'READY') : 'MISSING', helper: hit ? hit.helper : 'not in catalog' };
});

const brief = {
  case: id, generated_at: new Date().toISOString(), verdict, reason,
  rows: rows.map((r) => ({ priority: r.Priority, program_type: r['Program type'], timing: r.Timing, scope: r.Scope, platform: r.Platform, layer: r.Layer, evidence: r.Evidence, dependency: r['Dependency / notes'], title: r.Title })),
  journeys: needs ? needs.journeys : [], assertions: needs ? needs.assertions : [], docs: needs ? needs.docs : [], open_items: needs ? needs.open_items : [],
  helpers: { reuse: resolved.filter((x) => x.status === 'READY'), build: resolved.filter((x) => x.status === 'MISSING') },
  product: P.id, spec_dir: P.spec_dir, playwright_project: P.playwright_project, data_prefix: P.data_prefix, forbidden_hosts: P.forbidden_hosts, standards: P.standards,
  rules: [`Run only on ${P.environment} (${P.display_name})`, `${P.data_prefix} data only; delete only what created_entities lists`, 'Never read or print credential values', 'Explore only the helpers.build items'],
};
fs.mkdirSync('.qa-memory/working', { recursive: true });
fs.writeFileSync(`.qa-memory/working/case-brief-${id}.json`, JSON.stringify(brief, null, 2));
console.log(`${id}: ${verdict} (${layers.join(', ')}) - ${reason}`);
console.log(`  reuse ${brief.helpers.reuse.length}, build ${brief.helpers.build.length}`);
process.exit({ PROCEED: 0, STOP: 2, NEEDS_BRIEF: 3 }[verdict]);
