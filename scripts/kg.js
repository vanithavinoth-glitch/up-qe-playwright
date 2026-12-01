#!/usr/bin/env node
/**
 * Knowledge-graph lookup for agents (product-agnostic; paths come from the product profile: kg_dir, case_table).
 * Saves credits: agents call this instead of scanning kg/ folders.
 *   node scripts/kg.js journeys                      list journeys (id, title, file)
 *   node scripts/kg.js journey <ID>                  path, headings, ordered steps, SME-attention lines
 *   node scripts/kg.js find <word> [word...]         journey/gap lines mentioning all words (file:line)
 *   node scripts/kg.js case <TC-id>                  case row, best-matching journeys, related gap lines, draft case-needs entry
 * Add --product <id> (or QA_PRODUCT) when several products exist. Read-only.
 */
const fs = require('fs');
const path = require('path');
const P = require('./lib/product').load();
const args = process.argv.slice(2).filter((a, i, all) => a !== '--product' && all[i - 1] !== '--product');
const [cmd, ...rest] = args;
const jdir = path.join(P.kg_dir, 'draft', 'journeys');
const gapsFile = path.join(P.kg_dir, 'draft', 'gaps.md');
const catalogFile = path.join(P.kg_dir, 'draft', 'journey-catalog.md');

function journeys() {
  if (!fs.existsSync(jdir)) return [];
  return fs.readdirSync(jdir).filter((f) => f.endsWith('.md')).map((f) => {
    const file = path.join(jdir, f);
    const text = fs.readFileSync(file, 'utf8');
    const m = text.split('\n')[0].match(/^#\s*([A-Za-z]+-\d+)\s*[:\-]\s*(.*)$/);
    return { id: m ? m[1].toUpperCase() : f.replace(/\.md$/, ''), title: m ? m[2].trim() : f, file, text };
  });
}
const lines = (file) => (fs.existsSync(file) ? fs.readFileSync(file, 'utf8').split('\n') : []);
const rel = (f) => path.relative(process.cwd(), f);
const words = (s) => (s.toLowerCase().match(/[a-z0-9][a-z0-9-]{2,}/g) || []);
const STOP = new Set('the and for with that this from are was were not any all its has have into than then when where which verify event events across each only once also using use'.split(' '));

function section(text, heading) {
  const m = text.match(new RegExp(`^##\\s+${heading}[^\\n]*\\n([\\s\\S]*?)(?=^##\\s|$(?![\\s\\S]))`, 'm'));
  return m ? m[1].trim() : '';
}

if (cmd === 'journeys') {
  for (const j of journeys()) console.log(`${j.id.padEnd(8)} ${j.title}  (${rel(j.file)})`);
} else if (cmd === 'journey') {
  const id = (rest[0] || '').toUpperCase();
  const j = journeys().find((x) => x.id === id);
  if (!j) { console.error(`No journey ${id}. Try: node scripts/kg.js journeys`); process.exit(1); }
  console.log(`${j.id}: ${j.title}\nfile: ${rel(j.file)}\nheadings: ${(j.text.match(/^##+ .*/gm) || []).join(' | ')}`);
  for (const h of ['Needs SME attention', 'Ordered steps', 'Open questions']) {
    const s = section(j.text, h);
    if (s) console.log(`\n## ${h}\n${s.split('\n').slice(0, 14).join('\n')}${s.split('\n').length > 14 ? '\n...' : ''}`);
  }
} else if (cmd === 'find') {
  const ws = rest.map((w) => w.toLowerCase());
  if (!ws.length) { console.error('Usage: node scripts/kg.js find <word> [word...]'); process.exit(1); }
  let n = 0;
  for (const f of [...journeys().map((j) => j.file), gapsFile, catalogFile]) {
    lines(f).forEach((l, i) => {
      if (n < 40 && ws.every((w) => l.toLowerCase().includes(w))) { n++; console.log(`${rel(f)}:${i + 1}: ${l.trim().slice(0, 200)}`); }
    });
  }
  // also report extracted documentation outputs (file names only) that mention all words
  const ex = path.join(P.kg_dir, 'extracted');
  const hits = [];
  const walk = (d) => { for (const e of fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }) : []) {
    const f = path.join(d, e.name);
    if (e.isDirectory()) walk(f); else if (e.name.endsWith('.json') && hits.length < 8) {
      const t = fs.readFileSync(f, 'utf8').toLowerCase(); if (ws.every((w) => t.includes(w))) hits.push(f);
    } } };
  walk(ex);
  if (hits.length) console.log(`extracted topics mentioning all words (first ${hits.length}):\n${hits.map((h) => `  ${rel(h)}`).join('\n')}`);
  if (!n && !hits.length) console.log('no matches in journeys, gaps, catalog or extracted topics: the KG has no source for this; ask the user or explore');
} else if (cmd === 'case') {
  const id = (rest[0] || '').toUpperCase();
  const csv = lines(P.case_table);
  const head = (csv[0] || '').split(',');
  // minimal CSV row finder (quoted fields); the row for this case starts with "<id>,"
  const rowLine = csv.findIndex((l) => l.startsWith(`${id},`));
  if (rowLine < 0) { console.error(`${id} not found in ${P.case_table}`); process.exit(1); }
  let row = csv[rowLine]; let k = rowLine + 1;
  while ((row.match(/"/g) || []).length % 2 && k < csv.length) row += ' ' + csv[k++];
  const cells = []; let cur = ''; let q = false;
  for (const ch of row) { if (ch === '"') q = !q; else if (ch === ',' && !q) { cells.push(cur); cur = ''; } else cur += ch; }
  cells.push(cur);
  const rec = Object.fromEntries(head.map((h, i) => [h, (cells[i] || '').trim()]));
  console.log(`CASE ${id}`); for (const [h, v] of Object.entries(rec)) if (v) console.log(`  ${h}: ${v.slice(0, 600)}`);
  const caseWords = new Set(words(Object.values(rec).join(' ')).filter((w) => !STOP.has(w)));
  const scored = journeys().map((j) => {
    const jw = new Set(words(`${j.title} ${section(j.text, 'Ordered steps')} ${j.text.split('\n').slice(0, 6).join(' ')}`));
    let s = 0; for (const w of caseWords) if (jw.has(w)) s++;
    return { j, s };
  }).sort((a, b) => b.s - a.s).slice(0, 6);
  console.log('\nBEST-MATCHING JOURNEYS (score = shared words; read these, not the whole KG):');
  scored.forEach(({ j, s }) => console.log(`  ${j.id.padEnd(7)} score ${String(s).padStart(2)}  ${j.title}  -> ${rel(j.file)}`));
  const shared = P.shared_journeys || [];
  const isEventCase = /event|dispatch/i.test(`${rec.Title} ${rec.Evidence}`);
  const eventJ = isEventCase ? (P.event_journeys || []) : [];
  console.log(`\nSHARED PREREQUISITE JOURNEYS (profile shared_journeys): ${shared.join(', ') || 'none'}${eventJ.length ? `; event cases also: ${eventJ.join(', ')}` : ''}`);
  console.log('\nRELATED GAP / SME LINES (mention this case id or its key terms):');
  let n = 0;
  lines(gapsFile).forEach((l, i) => { if (n < 12 && (l.includes(id) || (rec.Scope && /group|individual/i.test(rec.Scope) && /resource_dispatch_type|target_dispatch/i.test(l)))) { n++; console.log(`  ${rel(gapsFile)}:${i + 1}: ${l.trim().slice(0, 180)}`); } });
  if (!n) console.log('  none found');
  const draft = {
    journeys: [...new Set([...shared, ...eventJ, ...scored.filter((x) => x.s > 0 && /^[A-Z]+-\d+$/.test(x.j.id)).slice(0, 2).map((x) => x.j.id)])].sort(),
    capabilities: [],
    assertions: [],
    docs: [...new Set([...shared, ...eventJ].map((id) => journeys().find((x) => x.id === id)).filter(Boolean).map((x) => rel(x.file)))],
    open_items: [],
    _draft: 'drafted from the profile shared journeys plus keyword overlap (top 2); the memory-librarian must prune/extend journeys, fill capabilities and assertions from the case Title, add open_items from gaps, and a human approves before exploration',
  };
  console.log(`\nDRAFT ${P.case_needs} entry for ${id}:\n${JSON.stringify({ [id]: draft }, null, 2)}`);
} else {
  console.log('Usage: node scripts/kg.js journeys | journey <ID> | find <words...> | case <TC-id>   [--product <id>]');
  process.exit(cmd ? 1 : 0);
}
