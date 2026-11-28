# GitHub Repository Investigator

A read-only skill for investigating GitHub repository history and implementation through the connected GitHub MCP server.

## Contents

- `SKILL.md` — the skill instructions and investigation workflow.
- `assets/commit-investigation-template.md` — structure for commit and file-change reports.
- `assets/dependency-report-template.md` — structure for dependency delta analysis.
- `assets/script-review-template.md` — structure for Python, shell, CLI, and task-runner review.
- `assets/asset-inventory-template.md` — structure for repository asset/resource review.

## Install

Place the entire `github-repository-investigator` folder in the skills directory supported by your agent. Keep `SKILL.md` at the skill folder root and preserve the `assets/` directory alongside it.

## Trigger examples

- What was the latest commit in `owner/repo`?
- Explain what changed in `src/xyz.py` and `src/abc.py` last week.
- Review dependency changes and explain why each package was added.
- Inspect the repository assets and tell me which scripts are executable and how to run them.

## Safety

This skill reads GitHub content and metadata. It does not execute repository scripts, install dependencies, run tests, deploy, or perform GitHub write operations.
