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

2. **Verify the current run's cases passed before committing:**
   - Read the case ids of this run from `.qa-memory/working/active-run.json`, then `.qa-memory/working/execution-report.json` and `.qa-memory/working/case-coverage.json`.
   - Runs are one case at a time on one shared branch, so cases that are not part of this run stay `NOT_IMPLEMENTED` by design. Gate on THIS run only: `overall_status` must be `PASSED` with `failed === 0` in `execution-report.json`, and every case id of this run must be `PASSED` (none `FAILED`, `SKIPPED` or fixme) in `case-coverage.json`. If not, **STOP immediately** and report the counts instead of committing.
   - Always put the full `case-coverage.json` counts (`passed`, `failed`, `not_implemented`, `skipped`) in the commit body and the PR description. A partial suite must never be described as complete.

3. **Commit to the run branch & raise or update the GitHub PR:**
   - All runs of a product go on ONE branch: `pr_branch` in the product profile. **Never create a new branch per run or per case.** Read `run_id` from `.qa-memory/working/active-run.json` and `GITHUB_REPO_OWNER` from `.env` (via shell `$GITHUB_REPO_OWNER` without printing secrets).
   - If `git branch --show-current` is not `pr_branch`, run `git checkout <pr_branch>` (working-tree changes carry over); if that fails, stop and ask the user. If `pr_branch` is missing, stop and ask.
   - Before committing: run `git fetch origin`. If `origin/<pr_branch>` has commits that the local branch lacks, stop and ask the user (do not rebase or merge a shared branch automatically; the working tree may hold uncommitted files). Run `node scripts/lint-specs.js` and `node scripts/lint-agents.js`; abort if either fails.
   - Run via terminal:
     ```bash
     git add <each path in products/<product>/product.json pr_stage_paths that has changes>
     git commit -m "test(qa): <case ids> automated Playwright test, <run_id>"
     git push origin <pr_branch>
     # only if `command -v gh` succeeds:
     gh pr list --head <pr_branch> --state open   # if one is open, the push already updated it: report its URL
     gh pr create --head <pr_branch> --title "QA Automation: <product> <case ids>" --body "Automated Playwright tests generated, healed, verified, and logged." --reviewer "\$GITHUB_REPO_OWNER"   # only if none is open
     ```
   - If `command -v gh` finds nothing, skip both `gh` commands, push, and give the user the GitHub compare link and a ready PR description instead of failing.
   - **Staging rule:** stage only the paths in `pr_stage_paths` of the product profile. For each path in `pr_stage_confirm_paths` that has changes, show `git diff --stat` to the user and stage it only if the user confirms it belongs to this case; an agent-rewritten file from an earlier run is not part of this case. Never stage anything in `pr_never_stage`. Never stage untracked files you did not create in this run: list them to the user instead.
   - Capture the created PR URL and record it in `.qa-memory/working/active-run.json`.

## Safety
- Never `git add` `.env`, `.auth/`, `test-results/`, `playwright-report/` or `.qa-pipeline/logs/`. Run `git status --short` before committing and abort if any of those or any secret-looking file is staged.
- Never force-push or push to `main`.
