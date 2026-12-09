#!/usr/bin/env node
/**
 * Rebuilds .qa-memory/working/case-coverage.json and execution-report.json from
 * .qa-pipeline/logs/playwright-results.json (the config's JSON reporter) + approved-testrail-cases.json.
 * Usage: node scripts/update-coverage.js
 */
const fs = require('fs');
const P = require('./lib/product').load();
const PY = P.language === 'python' && !process.argv.includes('--ts'); // --ts: read a Playwright (TypeScript) JSON report even when the profile says python
const W = '.qa-memory/working/';
const cases = JSON.parse(fs.readFileSync(W + 'approved-testrail-cases.json', 'utf8')).uploaded_cases;
const RESULTS = (PY && P.results_file) || '.qa-pipeline/logs/playwright-results.json';
if (!fs.existsSync(RESULTS)) { console.error(`${RESULTS} is missing: run the suite first (the runner writes it)`); process.exit(1); }
const res = JSON.parse(fs.readFileSync(RESULTS, 'utf8'));
const status = {};
const projectNames = new Set();
if (PY) {
  // pytest-json-report: tests[] with nodeid, outcome and metadata.testrail (ids from @pytest.mark.testrail).
  // A TestRail id can appear on several tests (stages); a case is PASSED only if all its tests passed.
  const rank = { FAILED: 3, SKIPPED: 2, PASSED: 1 };
  for (const t of res.tests || []) {
    const ids = ((t.metadata && t.metadata.testrail) || []).map(String);
    const fallback = /::test_c(\d+)_/i.exec(t.nodeid);
    if (!ids.length && fallback) ids.push('C' + fallback[1]);
    const st = t.outcome === 'passed' ? 'PASSED' : t.outcome === 'skipped' ? 'SKIPPED' : 'FAILED';
    const phase = ['setup', 'call', 'teardown'].map((k) => t[k]).find((x) => x && x.outcome === 'failed') || {};
    const msg = ((phase.crash && phase.crash.message) || phase.longrepr || '').split('\n')[0].slice(0, 300);
    for (const id of ids) {
      if (!status[id] || rank[st] > rank[status[id].status]) status[id] = { status: st, spec_file: (P.pr_spec_root || '') + t.nodeid.split('::')[0], error: st === 'FAILED' ? msg : null };
    }
  }
  projectNames.add('flexplus-py');
}
(function walk(suites) {
  for (const s of suites || []) {
    for (const sp of s.specs || []) {
      const m = /^(C\d+)/.exec(sp.title);
      if (!m) continue;
      const t = (sp.tests || [])[0] || {};
      if (t.projectName) projectNames.add(t.projectName);
      const st = t.status === 'skipped' ? 'SKIPPED' : sp.ok ? 'PASSED' : 'FAILED';
      status[m[1]] = { status: st, spec_file: 'e2e/' + sp.file, error: st === 'FAILED' ? ((t.results || []).map((r) => r.error && r.error.message).find(Boolean) || '').split('\n')[0].slice(0, 300) : null };
    }
    walk(s.suites);
  }
})(PY ? [] : res.suites);
const cov = cases.map((c) => {
  const s = status[c.testrail_id];
  return { testrail_id: c.testrail_id, temp_id: c.temp_id, module: c.module, title: c.title, status: s ? s.status : 'NOT_IMPLEMENTED', spec_file: s ? s.spec_file : null, error: s ? s.error : null };
});
const n = (k) => cov.filter((x) => x.status === k).length;
const summary = { total: cov.length, passed: n('PASSED'), failed: n('FAILED'), skipped: n('SKIPPED'), not_implemented: n('NOT_IMPLEMENTED') };
const prev = fs.existsSync(W + 'case-coverage.json') ? JSON.parse(fs.readFileSync(W + 'case-coverage.json', 'utf8')) : {};
fs.writeFileSync(W + 'case-coverage.json', JSON.stringify({ ...prev, generated_at: new Date().toISOString(), summary, cases: cov }, null, 2));
const overall = summary.passed === summary.total ? 'PASSED' : summary.failed ? 'FAILED' : 'PARTIAL_COVERAGE';
const suite = projectNames.size === 1 ? [...projectNames][0] : projectNames.size ? 'mixed' : 'unknown';
fs.writeFileSync(W + 'execution-report.json', JSON.stringify({
  timestamp: new Date().toISOString(), suite, overall_status: overall, ...summary,
  failed_tests: cov.filter((x) => x.status === 'FAILED').map((x) => ({ test_title: `${x.testrail_id} - ${x.title}`, spec_file: x.spec_file, error_summary: x.error })),
  coverage: W + 'case-coverage.json',
}, null, 2));
console.log(JSON.stringify(summary), 'overall:', overall);
