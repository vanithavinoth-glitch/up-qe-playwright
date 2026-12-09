// Publishes execution results (plus evidence screenshots) for already-uploaded TestRail cases.
// Usage: node scripts/upload-testrail-results.js [--upload]   (default is a dry run that sends nothing)
// Input: .qa-memory/working/tc01-results.json  { run_name, results: [{ case_id, status, comment, elapsed, evidence: [paths] }] }
require('dotenv').config();
const fs = require('fs');
const path = require('path');

const STATUS = { passed: 1, blocked: 2, retest: 4, failed: 5 };
const upload = process.argv.includes('--upload');

async function main() {
  const { TESTRAIL_URL, TESTRAIL_USER, TESTRAIL_KEY, TESTRAIL_PROJECT_ID } = process.env;
  if (!TESTRAIL_URL || !TESTRAIL_USER || !TESTRAIL_KEY || !TESTRAIL_PROJECT_ID) {
    console.error('Missing TESTRAIL_* variable names in .env: need TESTRAIL_URL, TESTRAIL_USER, TESTRAIL_KEY, TESTRAIL_PROJECT_ID');
    process.exit(1);
  }
  const input = JSON.parse(fs.readFileSync(path.join('.qa-memory', 'working', 'tc01-results.json'), 'utf8'));
  const results = input.results.map((r) => {
    if (!(r.status in STATUS)) throw new Error(`Unknown status ${r.status} for ${r.case_id}`);
    const evidence = (r.evidence || []).filter((p) => fs.existsSync(p));
    const missing = (r.evidence || []).filter((p) => !fs.existsSync(p));
    return { ...r, status_id: STATUS[r.status], evidence, missing };
  });
  const caseIds = results.map((r) => Number(String(r.case_id).replace(/^C/i, '')));

  const preview = {
    mode: upload ? 'UPLOAD' : 'DRY_RUN',
    host: new URL(TESTRAIL_URL.includes('://') ? TESTRAIL_URL : `https://${TESTRAIL_URL}`).host,
    project_id: TESTRAIL_PROJECT_ID,
    add_run: { name: input.run_name, include_all: false, case_ids: caseIds },
    add_results_for_cases: results.map((r) => ({
      case_id: Number(String(r.case_id).replace(/^C/i, '')),
      status_id: r.status_id,
      elapsed: r.elapsed,
      comment: r.comment,
    })),
    attachments: results.flatMap((r) => r.evidence.map((p) => ({ case_id: r.case_id, file: p, bytes: fs.statSync(p).size }))),
    missing_evidence: results.flatMap((r) => r.missing),
  };
  console.log(JSON.stringify(preview, null, 2));
  if (!upload) {
    console.log('\nDRY_RUN: nothing was sent. Re-run with --upload after approval.');
    return;
  }

  const baseUrl = TESTRAIL_URL.replace(/\/$/, '');
  const headers = {
    'Content-Type': 'application/json',
    Authorization: 'Basic ' + Buffer.from(`${TESTRAIL_USER}:${TESTRAIL_KEY}`).toString('base64'),
  };
  const call = async (endpoint, body) => {
    const res = await fetch(`${baseUrl}/index.php?/api/v2/${endpoint}`, { method: 'POST', headers, body: JSON.stringify(body) });
    if (!res.ok) throw new Error(`TestRail API error (${res.status}) on ${endpoint}: ${await res.text()}`);
    return res.json();
  };

  const run = await call(`add_run/${TESTRAIL_PROJECT_ID}`, preview.add_run);
  console.log(`Created TestRail run R${run.id}`);
  const added = await call(`add_results_for_cases/${run.id}`, { results: preview.add_results_for_cases });
  for (const row of preview.attachments) {
    const result = added.find((a) => `C${a.case_id}` === String(row.case_id)) || added[0];
    const form = new FormData();
    form.append('attachment', new Blob([fs.readFileSync(row.file)]), path.basename(row.file));
    const res = await fetch(`${baseUrl}/index.php?/api/v2/add_attachment_to_result/${result.id}`, {
      method: 'POST',
      headers: { Authorization: headers.Authorization },
      body: form,
    });
    if (!res.ok) throw new Error(`Attachment ${row.file} failed (${res.status}): ${await res.text()}`);
    console.log(`Attached ${path.basename(row.file)}`);
  }
  fs.writeFileSync(path.join('.qa-memory', 'working', 'testrail-run.json'), JSON.stringify({ run_id: run.id, results: added.length }, null, 2));
}

main().catch((err) => {
  console.error('TestRail results upload failed:', err.message);
  process.exit(1);
});
