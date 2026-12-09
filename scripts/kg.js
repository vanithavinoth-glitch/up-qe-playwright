
/**
 * Knowledge-graph lookup for agents backed by local Neo4j (via scripts/cypher.py).
 *   node scripts/kg.js journeys                      list journeys (id, title)
 *   node scripts/kg.js journey <ID>                  headings, ordered steps, SME-attention lines
 *   node scripts/kg.js find <word> [word...]         journey/gap lines mentioning all words
 *   node scripts/kg.js case <TC-id>                  case row, best-matching journeys, related gap lines, draft case-needs entry
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const P = require('./lib/product').load();

const args = process.argv.slice(2).filter((a, i, all) => a !== '--product' && all[i - 1] !== '--product');
const [cmd, ...rest] = args;

function cypher(query) {
  const script = path.join(__dirname, 'cypher.py');
  const venvPy = path.join(__dirname, '..', '.venv', 'bin', 'python');
  const py = fs.existsSync(venvPy) ? venvPy : 'python3';
  const out = execFileSync(py, [script, query], { encoding: 'utf8' });
  return JSON.parse(out);
}

function journeys() {
  const rows = cypher('MATCH (j:Journey) WHERE j.md_content IS NOT NULL RETURN j.id AS id, j.name AS title, j.md_content AS text, j.source_file AS file ORDER BY j.id');
  return rows.map((r) => ({ id: r.id, title: r.title || r.id, file: r.file || `neo4j://Journey/${r.id}`, text: r.text || '' }));
}

function docArtifact(id) {
  const rows = cypher(`MATCH (d:DocArtifact {id: "${id}"}) RETURN d.md_content AS text`);
  return rows.length && rows[0].text ? rows[0].text.split('\n') : [];
}

const lines = (file) => (fs.existsSync(file) ? fs.readFileSync(file, 'utf8').split('\n') : []);
const words = (s) => (s.toLowerCase().match(/[a-z0-9][a-z0-9-]{2,}/g) || []);
const STOP = new Set('the and for with that this from are was were not any all its has have into than then when where which verify event events across each only once also using use'.split(' '));

function section(text, heading) {
  const m = text.match(new RegExp(`^##\\s+${heading}[^\\n]*\\n([\\s\\S]*?)(?=^##\\s|$(?![\\s\\S]))`, 'm'));
  return m ? m[1].trim() : '';
}

if (cmd === 'journeys') {
  for (const j of journeys()) console.log(`${j.id.padEnd(8)} ${j.title}  (${j.file})`);
} else if (cmd === 'journey') {
  const id = (rest[0] || '').toUpperCase();
  const j = journeys().find((x) => x.id === id);
  if (!j) { console.error(`No journey ${id}. Try: node scripts/kg.js journeys`); process.exit(1); }
  console.log(`${j.id}: ${j.title}\nsource: ${j.file}\nheadings: ${(j.text.match(/^##+ .*/gm) || []).join(' | ')}`);
  for (const h of ['Needs SME attention', 'Ordered steps', 'Open questions']) {
    const s = section(j.text, h);
    if (s) console.log(`\n## ${h}\n${s.split('\n').slice(0, 14).join('\n')}${s.split('\n').length > 14 ? '\n...' : ''}`);
  }
} else if (cmd === 'find') {
  const ws = rest.map((w) => w.toLowerCase());
  if (!ws.length) { console.error('Usage: node scripts/kg.js find <word> [word...]'); process.exit(1); }
  let n = 0;
  const sources = [
    ...journeys().map((j) => ({ name: j.id, lines: j.text.split('\n') })),
    { name: 'gaps.md', lines: docArtifact('gaps.md') },
    { name: 'journey-catalog.md', lines: docArtifact('journey-catalog.md') },
  ];
  for (const src of sources) {
    src.lines.forEach((l, i) => {
      if (n < 40 && ws.every((w) => l.toLowerCase().includes(w))) {
        n++;
        console.log(`${src.name}:${i + 1}: ${l.trim().slice(0, 200)}`);
      }
    });
  }
  if (!n) console.log('no matches in Neo4j journeys, gaps, or catalog: the KG has no source for this; ask the user or explore');
} else if (cmd === 'case') {
  const id = (rest[0] || '').toUpperCase();
  const csv = lines(P.case_table);
  const head = (csv[0] || '').split(',');
  const rowLine = csv.findIndex((l) => l.startsWith(`${id},`));
  if (rowLine < 0) { console.error(`${id} not found in ${P.case_table}`); process.exit(1); }
  let row = csv[rowLine]; let k = rowLine + 1;
  while ((row.match(/"/g) || []).length % 2 && k < csv.length) row += ' ' + csv[k++];
  const cells = []; let cur = ''; let q = false;
  for (const ch of row) { if (ch === '"') q = !q; else if (ch === ',' && !q) { cells.push(cur); cur = ''; } else cur += ch; }
  cells.push(cur);
  const rec = Object.fromEntries(head.map((h, i) => [h, (cells[i] || '').trim()]));
  console.log(`CASE ${id}`); for (const [h, v] of Object.entries(rec)) if (v) console.log(`  ${h}: ${v.slice(0, 600)}`);
  const allJourneys = journeys();
  const caseWords = new Set(words(Object.values(rec).join(' ')).filter((w) => !STOP.has(w)));
  const scored = allJourneys.map((j) => {
    const jw = new Set(words(`${j.title} ${section(j.text, 'Ordered steps')} ${j.text.split('\n').slice(0, 6).join(' ')}`));
    let s = 0; for (const w of caseWords) if (jw.has(w)) s++;
    return { j, s };
  }).sort((a, b) => b.s - a.s).slice(0, 6);
  console.log('\nBEST-MATCHING JOURNEYS (queried from Neo4j):');
  scored.forEach(({ j, s }) => console.log(`  ${j.id.padEnd(7)} score ${String(s).padStart(2)}  ${j.title}`));
  const shared = P.shared_journeys || [];
  const isEventCase = /event|dispatch/i.test(`${rec.Title} ${rec.Evidence}`);
  const eventJ = isEventCase ? (P.event_journeys || []) : [];
  console.log(`\nSHARED PREREQUISITE JOURNEYS (profile shared_journeys): ${shared.join(', ') || 'none'}${eventJ.length ? `; event cases also: ${eventJ.join(', ')}` : ''}`);
  console.log('\nRELATED GAP / SME LINES (from Neo4j gaps.md):');
  let n = 0;
  docArtifact('gaps.md').forEach((l, i) => {
    if (n < 12 && (l.includes(id) || (rec.Scope && /group|individual/i.test(rec.Scope) && /resource_dispatch_type|target_dispatch/i.test(l)))) {
      n++;
      console.log(`  gaps.md:${i + 1}: ${l.trim().slice(0, 180)}`);
    }
  });
  if (!n) console.log('  none found');
  const draft = {
    journeys: [...new Set([...shared, ...eventJ, ...scored.filter((x) => x.s > 0 && /^[A-Z]+-\d+$/.test(x.j.id)).slice(0, 2).map((x) => x.j.id)])].sort(),
    capabilities: [],
    assertions: [],
    docs: [...new Set([...shared, ...eventJ].map((jid) => `neo4j://Journey/${jid}`))],
    open_items: [],
    _draft: 'drafted from Neo4j journeys plus keyword overlap (top 2); prune/extend journeys, fill capabilities and assertions, and add open_items before exploration',
  };
  console.log(`\nDRAFT ${P.case_needs} entry for ${id}:\n${JSON.stringify({ [id]: draft }, null, 2)}`);
} else {
  console.log('Usage: node scripts/kg.js journeys | journey <ID> | find <words...> | case <TC-id>   [--product <id>]');
  process.exit(cmd ? 1 : 0);
}

