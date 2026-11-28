# Contributing

Thank you for contributing to this experiment repository. Contributions should improve the quality, reproducibility, interpretability, or documentation of the skill-evaluation work.

This repository consumes NVIDIA SkillEvaluator; it does not develop or modify the evaluator itself.

## 1. Contribution principles

- Keep claims tied to evidence in the repository, committed reports, or a referenced CI run.
- Distinguish measured results from interpretation, hypotheses, and planned work.
- Do not claim a skill is universally safe, correct, or effective based on a finite evaluation.
- Preserve baseline evidence when making changes. Do not overwrite the only copy of a report.
- Treat model-generated findings as evidence for human review, not unquestionable ground truth.
- Never commit API keys, tokens, credentials, private repository data, or unredacted sensitive traces.
- Keep the scope of each skill explicit. Do not silently broaden permissions or operating boundaries.

## 2. Repository areas

| Path | Purpose |
|---|---|
| `skills/dev-documentation/` | Documentation skill and its Tier 3 dataset/fixtures. |
| `skills/github-repository-investigator/` | Read-only GitHub investigation skill, references, and supporting assets. |
| `reports/tier1/` | Committed Tier 1 JSON/HTML evidence. |
| `reports/tier2/` | Committed Tier 2 reports and catalogs. |
| `.github/workflows/dev-documentation-evaluation.yml` | Custom CI workflow. |
| `USER_GUIDE.md` | Evaluation terminology and local execution guide. |
| `docs/evaluation-pipeline.md` | Actual CI configuration and run evidence. |

Tier 3 CI output is uploaded as a workflow artifact rather than committed wholesale.

## 3. Set up locally

```bash
git clone https://github.com/nipundavid/nvidia-skills-evaluator.git
cd nvidia-skills-evaluator
uv sync --locked
uv run skillevaluator --version
```

The expected CLI version is `1.2.1`.

For static-only work, no model key is needed. For LLM-assisted Tier 1, Tier 2, or Tier 3, configure the provider and credentials in your local environment. Never put credentials in a committed `.env` file.

## 4. Before changing a skill

1. Read the target skill's complete `SKILL.md`.
2. Inspect its supporting references/assets and evaluation dataset.
3. Identify the intended trigger, non-trigger boundaries, and safety/permission boundaries.
4. Determine whether the change affects discoverability, task behavior, dataset expectations, or comparison with another skill.
5. Capture the current commit SHA and preserve the baseline reports.

For `dev-documentation`, review all 12 cases in `skills/dev-documentation/evals/evals.json` and any referenced fixture files before changing behavior. The dataset has 11 positive trigger cases and one negative/non-trigger case.

For `github-repository-investigator`, preserve the read-only operating boundary. Do not add code execution or GitHub write actions without an explicit project-level decision and a corresponding safety redesign.

## 5. Validate changes

At minimum, run the checks relevant to the change.

### Static-only Tier 1

```bash
uv run skillevaluator tier1 ./skills/dev-documentation \
  --no-llm \
  -o reports/contributions/tier1/dev-documentation
```

For the investigator skill, change the path accordingly.

### LLM-assisted Tier 1

```bash
uv run skillevaluator tier1 ./skills/dev-documentation \
  --llm \
  -o reports/contributions/tier1/dev-documentation-with-llm
```

Record the provider and effective model in the contribution notes, but never the credential.

### Tier 2

If skill content changes, check both intra-skill redundancy and cross-skill overlap. Use a catalog that includes both skills:

```bash
uv run skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --full-body \
  --save-catalog reports/contributions/tier2/full-body-skill-catalog.json \
  -r cli,json,html \
  -o reports/contributions/tier2/catalog
```

Then evaluate the changed skill against the catalog, using `--full-body` and the experiment thresholds (`0.8` for intra-skill context deduplication and `0.75` for inter-skill similarity). Keep the target evaluation path explicit.

A similarity finding is not automatically a defect. Include the passages and explain why content is genuinely redundant before removing it. Rerun after remediation and preserve the before/after reports separately.

### Tier 3

For changes to `dev-documentation`, validate the dataset:

```bash
uv run skillevaluator tier3 validate skills/dev-documentation --strict
```

Then run a smoke test:

```bash
uv run skillevaluator tier3 evaluate skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --max-cases 1 \
  --agent-runtime-preflight
```

Run the full dataset when the change affects behavior or when a full evaluation is required:

```bash
uv run skillevaluator tier3 evaluate skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --agent-runtime-preflight
```

Tier 3 is costlier and slower. Explain why it was run or not run. Do not describe a smoke test as a full benchmark.

The investigator skill is not currently part of the Tier 3 workflow because its native dataset is not populated. Do not imply that it has passed Tier 3.

## 6. Dataset contribution guidance

A useful evaluation dataset should contain distinct, realistic tasks and meaningful boundaries.

- Include positive trigger cases for the skill's intended tasks.
- Include negative/non-trigger cases to test when the skill should not activate.
- Include difficult or incomplete-information cases.
- State expected outcomes and assertions clearly enough to judge.
- Reference fixtures that exist in the repository and are safe to distribute.
- Avoid near-duplicate prompts that inflate case counts without adding coverage.
- Keep case IDs unique and stable.
- Do not encode an implementation detail as a universal expected answer unless the task requires it.

For `dev-documentation`, preserve the distinction between:
- a positive trigger where the repository is available;
- a positive trigger where repository evidence is unavailable and the skill must communicate that limitation;
- a negative/non-trigger request where documentation work is not appropriate.

Do not remove a difficult case solely because it lowers a score. Investigate whether the case is invalid, environment-dependent, ambiguous, or a real skill weakness.

## 7. Pull requests

Use a focused branch and PR:

```bash
git checkout -b docs/update-evaluation-guides
# make changes
git diff --check
git status --short
```

Before opening the PR:

- [ ] Explain the problem and the intended change.
- [ ] Identify affected skills, datasets, workflow paths, and docs.
- [ ] Include relevant Tier 1/Tier 2/Tier 3 commands and results.
- [ ] State which checks were not run and why.
- [ ] Preserve baseline and remediation evidence separately.
- [ ] Check for secrets and sensitive data.
- [ ] Update README status and documentation links when the project state changes.
- [ ] Verify Markdown links and Mermaid diagrams.

The repository's `main` branch has an active ruleset with a required Tier 1 status check and strict status-check freshness. Use a pull request rather than assuming a direct push will be accepted. The exact GitHub rejection reason should be read from the actual push response; do not infer it from the ruleset alone.

## 8. CI expectations

The current workflow is intentionally asymmetric:

| Event | Tier 1 | Tier 2 | Tier 3 |
|---|---:|---:|---:|
| Same-repository PR matching path filters | Run | Run | Run |
| Fork PR matching path filters | Run | Skip | Skip |
| Push to `main` matching path filters | Run | Skip | Skip |
| Manual dispatch | Run | Run | Run |

- Tier 1 is required.
- Tier 2 and Tier 3 are advisory.
- Tier 2 creates a full-body catalog from both skills, then evaluates `dev-documentation` against it.
- Tier 3 evaluates only `dev-documentation`.
- Fork PRs skip secret-dependent jobs.
- A push to `main` does not repeat the expensive Tier 2/Tier 3 jobs.
- `workflow_dispatch` runs all three jobs.

Do not make Tier 2 or Tier 3 required until runtime stability, dataset coverage, and cost/latency expectations are deliberately reviewed.

## 9. Reporting results responsibly

When describing an evaluation, include:

- Evaluator version and skill commit/snapshot.
- Tier, command, and run mode.
- Effective provider/model identifiers (no credentials).
- Dataset and case count for Tier 3.
- Whether the run was a smoke test or full dataset.
- With-skill and baseline outcomes, not only the aggregate lift.
- Failed cases and whether failures were skill-specific or environment/tooling-related.
- Thresholds and catalog mode for Tier 2.
- Limitations and unrun scope.

A zero Skill Lift result is still useful evidence. It means the evaluated setup did not show an incremental improvement under that dataset/model/runtime combination; it does not prove the skill has no value in every context.

## 10. Security

- Never commit API keys or access tokens.
- Do not publish private repository contents or customer data as fixtures.
- Do not include raw environment dumps in reports.
- Redact sensitive paths, usernames, and tokens from logs before committing.
- Keep the investigator skill read-only.
- Review workflow permission changes carefully. Do not introduce `pull_request_target` for untrusted code.

## 11. Documentation changes

Keep the documentation hierarchy clear:

- `README.md`: project overview, current evidence summary, navigation.
- `GETTING_STARTED.md`: first setup and first run.
- `USER_GUIDE.md`: concepts, detailed evaluation commands, dataset/rubric terminology, interpretation.
- `docs/evaluation-pipeline.md`: actual workflow behavior and CI evidence.
- `CONTRIBUTING.md`: change and validation process.

Avoid duplicating the full same explanation in multiple documents. Link to the canonical guide instead.
