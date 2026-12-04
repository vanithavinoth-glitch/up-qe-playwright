#!/usr/bin/env node
/**
 * Lints generated specs against the common and product standards (product profile).
 * Usage: node scripts/lint-specs.js [dir]   (default e2e/flexplus)  exit 1 on violations.
 */
const fs = require('fs');
const P = require('./lib/product').load();
const path = require('path');
const dir = process.argv.slice(2).find((a, i, v) => !a.startsWith('--') && v[i - 1] !== '--product') || P.spec_dir;
const RULES = [
  [/from\s+['"]@playwright\/test['"]/, "import { test, expect } from '../helpers/fixtures' instead of '@playwright/test'"],
  [/expect\(.*\.count\(\)/, 'count() inside expect does not auto-wait: use toBeVisible/toHaveCount/expectAnyVisible'],
  [/await\s+[\w.]*locator\([^)]*\)\.count\(\)\s*;?[\s\S]{0,80}expect\(/, 'count() snapshot followed by expect: use a retrying assertion'],
  [/waitForTimeout\s*\(/, 'no fixed sleeps: use web-first assertions'],
  [/test\.skip\s*\(\s*true/, "test.skip(true, ...) is banned: implement the case or use test.fixme with a reason"],
  [/if\s*\(\s*id\s*===/, 'no per-case if (id === ...) dispatcher: one test() per case'],
  [/['"`]\/#\/pages/, "hand-built hash routes are banned: use openRoute(page, '/pages/...')"],
  [/storageState(?!\s*:\s*\{\s*cookies:\s*\[\])/, 'storageState does not work on this tenant: use the fixtures login (an EMPTY state for an unauthenticated context is allowed)'],
  [/\.goto\(\s*(process\.env\.APP_URL|appUrl)/, 'do not navigate to APP_URL directly in tests: use openRoute (login-page tests may use appUrl() in a fresh context)', (f, src) => !/fresh|newContext/.test(src)],
  [/APP_PASSWORD\s*[:=]\s*['"][^'"]+['"]/, 'hardcoded password'],
  [/process\.env\.APP_(USER|USERNAME|PASSWORD)/, 'do not read login credentials in a spec: the fixtures login signs in (login/authentication specs excepted)', (f) => !/(login|authentication)\.spec\.ts$/.test(f)],
];
const PY = P.language === 'python';
const PY_RULES = [
  [/\btime\.sleep\s*\(/, 'no fixed sleeps: use web-first assertions (expect(locator)...)'],
  [/wait_for_timeout\s*\(/, 'no fixed sleeps: use web-first assertions'],
  [/networkidle/, 'networkidle is banned: wait for a landmark with expect(...)'],
  [/pytest\.mark\.(skip|skipif|xfail)\b/, 'skip/xfail are banned: implement the case or mark it blocked with a reason in the case brief'],
  [/pytest\.skip\s*\(/, 'pytest.skip() is banned in a spec'],
  [/expect\(.*\.count\(\)/, 'count() inside expect does not auto-wait: use to_be_visible/to_have_count/expect_any_visible'],
  [/storage_state\s*=/, 'storage_state does not work on this tenant: conftest.py keeps one anchor tab open (an unauthenticated context is the fresh_page fixture)'],
  [/\.goto\(\s*(app_url\(\)|os\.environ)/, 'do not navigate to APP_URL directly in tests: use open_route (login-page tests use the fresh_page fixture)', (f, src) => !/fresh_page/.test(src)],
  [/open_route\(\s*page\s*,\s*['"]\/?#/, "hand-built hash routes are banned: open_route(page, '/pages/...')"],
  [/APP_PASSWORD\s*[:=]\s*['"][^'"]+['"]/, 'hardcoded password'],
  [/os\.environ(\.get\(|\[)\s*['"]APP_(USER|USERNAME|PASSWORD)/, 'do not read login credentials in a spec: conftest.py signs in (login/authentication specs excepted)', (f) => !/(login|authentication)/.test(f)],
  [/playwright\.sync_api|^\s+def\s+test_/, 'this framework is asynchronous: use playwright.async_api and async def test_ (see the existing framework/ page objects)'],
];
const files = [];
(function walk(d) {
  if (!fs.existsSync(d)) return;
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name);
    e.isDirectory() ? (e.name !== '__pycache__' && walk(p)) : (PY ? /^test_.*\.py$/ : /\.spec\.ts$/).test(e.name) && files.push(p);
  }
})(dir);
let bad = 0;
const catalogPath = P.helper_catalog;
const catalog = fs.existsSync(catalogPath) ? fs.readFileSync(catalogPath, 'utf8') : '';
if (!catalog) { bad++; console.error(`${catalogPath} is missing: create it (reuse-first rule)`); }
for (const f of files) {
  const src = fs.readFileSync(f, 'utf8');
  const rules = PY ? PY_RULES : RULES;
  src.split('\n').forEach((line, i) => {
    if (/^\s*(\/\/|\*|\/\*|#)/.test(line)) return; // ignore comments
    for (const [re, msg, applies] of rules) {
      if (re.test(line) && (!applies || applies(f, src))) { bad++; console.error(`${f}:${i + 1}: ${msg}`); }
    }
  });
  if (PY) {
    // Every test carries its TestRail id as @pytest.mark.testrail("C<id>"); every imported framework name is in the catalog.
    const lines = src.split('\n');
    lines.forEach((line, i) => {
      if (!/^\s*async\s+def\s+test_/.test(line)) return;
      const above = lines.slice(Math.max(0, i - 8), i).join('\n');
      if (!/@pytest\.mark\.testrail\(\s*['"]C\d+['"]/.test(above)) { bad++; console.error(`${f}:${i + 1}: test needs @pytest.mark.testrail("C<TestRail id>") on the lines above it`); }
    });
    if (!/pytest\.mark\.asyncio\(\s*loop_scope\s*=\s*['"]session['"]\s*\)/.test(src)) { bad++; console.error(`${f}:1: add pytestmark = pytest.mark.asyncio(loop_scope="session") (the logged-in session lives on the session event loop)`); }
    for (const m of src.matchAll(/^from\s+framework[\w.]*\s+import\s+(\([^)]*\)|[^\n]+)/gm)) {
      for (const n of m[1].replace(/[()]/g, '').split(',').map((x) => x.trim().split(/\s+as\s+/)[0]).filter(Boolean)) {
        if (catalog && !catalog.includes(n)) { bad++; console.error(`${f}: imported name "${n}" is not in ${catalogPath}`); }
      }
    }
    continue;
  }
  if (!/from\s+['"]\.\.\/helpers\/fixtures['"]/.test(src)) { bad++; console.error(`${f}:1: must import { test, expect } from '../helpers/fixtures'`); }
  const titles = [...src.matchAll(/\btest(?:\.fixme)?\(\s*[`'"](.+?)[`'"]/g)].map((m) => m[1]);
  titles.filter((t) => !new RegExp(P.testrail_title_pattern).test(t)).forEach((t) => { bad++; console.error(`${f}: test title must match the TestRail pattern ${P.testrail_title_pattern} (e.g. \"C123 - ...\"): "${t}"`); });
}
// Reuse-first: every public helper function / method / class must be listed in the helper catalog.
const helperDir = P.helpers_dir;
const helperFiles = [];
(function walk(x) {
  if (!fs.existsSync(x)) return;
  for (const e of fs.readdirSync(x, { withFileTypes: true })) {
    const q = path.join(x, e.name);
    if (e.isDirectory()) { if (e.name !== '__pycache__') walk(q); }
    else if ((PY ? /\.py$/ : /\.ts$/).test(e.name) && e.name !== '__init__.py' && (!P.helper_files || P.helper_files.includes(q))) helperFiles.push(q);
  }
})(helperDir);
if (catalog) {
  for (const hf of helperFiles) {
    const hsrc = fs.readFileSync(hf, 'utf8');
    const re = PY ? /^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z]\w*)/gm : /^export\s+(?:async\s+)?function\s+(\w+)/gm;
    for (const m of hsrc.matchAll(re)) {
      if (!catalog.includes(m[1])) { bad++; console.error(`${hf}: helper "${m[1]}" is not in ${catalogPath}: add a row in the same change`); }
    }
  }
}
// A Python suite must not grow TypeScript or JavaScript specs or helpers.
if (PY) for (const d of [P.spec_dir]) {
  (function walk(x) {
    if (!fs.existsSync(x)) return;
    for (const e of fs.readdirSync(x, { withFileTypes: true })) {
      const q = path.join(x, e.name);
      e.isDirectory() ? (e.name !== '__pycache__' && walk(q)) : /\.(ts|js)$/.test(e.name) && (bad++, console.error(`${q}: language is python; no .ts/.js files in ${d}`));
    }
  })(d);
}
if (!files.length) { console.error(`no specs found in ${dir}`); process.exit(1); }
if (bad) { console.error(`lint FAILED: ${bad} violation(s) in ${files.length} file(s)`); process.exit(1); }
console.log(`lint OK (${files.length} spec file(s))`);
