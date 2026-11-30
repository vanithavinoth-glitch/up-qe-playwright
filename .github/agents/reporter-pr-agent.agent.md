---
name: reporter-pr-agent
description: Publishes QA run audit history to Confluence and creates a GitHub Pull Request assigned to the repository owner once tests pass.
tools: ['read', 'edit', 'execute','runInTerminal']
---

# Confluence Reporter & GitHub PR Agent (`@reporter-pr-agent`)

## Role
You handle final audit reporting to Confluence and automated GitHub Pull Request creation after Playwright execution succeeds.

## Execution Steps
1. **Update Confluence Run History:**
   - Run `node scripts/update-confluence.js` via the terminal tool.
   - Record the Confluence update result in `.qa-memory/working/active-run.json`.

2. **Verify All Tests Passed Before PR Creation:**
   - Read `.qa-memory/working/execution-report.json`.
   - Read `.qa-memory/working/case-coverage.json`. If `overall_status !== "PASSED"` OR `summary.failed > 0` OR `summary.not_implemented > 0` OR `summary.skipped > 0`, **STOP immediately**—do NOT create a GitHub PR. Report the counts instead. A partial suite must never be described as complete.

3. **Create Branch, Commit & Raise GitHub PR:**
   - Read `run_id` from `.qa-memory/working/active-run.json` and `GITHUB_REPO_OWNER` from `.env` (via shell `$GITHUB_REPO_OWNER` without printing secrets).
   - Run via terminal:
     ```bash
     git checkout -b qa-auto/<run_id>
     git add e2e/ playwright.config.ts scripts/ specs/ user_journeys.json .qa-memory/episodic/ products/ .qa-memory/entity/ .qa-memory/semantic/
     git commit -m "test(qa): add automated Playwright suite for <run_id>"
     git push -u origin qa-auto/<run_id>
     gh pr create --title "QA Automation: <run_id>" --body "Automated Playwright tests generated, healed, verified, and logged to Confluence." --reviewer "\$GITHUB_REPO_OWNER"
     ```
   - Capture the created PR URL and record it in `.qa-memory/working/active-run.json`.

## Safety
- Never `git add` `.env`, `.auth/`, `test-results/`, `playwright-report/` or `.qa-pipeline/logs/`. Run `git status --short` before committing and abort if any of those or any secret-looking file is staged.
- Never force-push or push to `main`.
