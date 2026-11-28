# Evaluation Pipeline and CI/CD

This document describes the **actual** GitHub Actions workflow and the evidence collected by the repository as of 28 November 2026. It distinguishes configured behavior from observed run results.

## 1. Scope and design

Workflow: `.github/workflows/dev-documentation-evaluation.yml`

The workflow is intentionally asymmetric:

| Tier | Target scope | Why |
|---|---|---|
| Tier 1 | `skills/dev-documentation` | Required static validation gate for the skill currently wired into CI. |
| Tier 2 | Full-body catalog built from `./skills` (both skills); evaluate `dev-documentation` only | The investigator skill is retained as a comparison reference; the CI target remains `dev-documentation`. |
| Tier 3 | `skills/dev-documentation` only | This is the skill with a populated native dataset and current live-agent evaluation coverage. |

`github-repository-investigator` is not evaluated as a Tier 3 target. Its dataset is not populated. Do not describe this workflow as a three-tier evaluation of both skills.

## 2. Trigger filters

The workflow runs for:

```yaml
on:
  pull_request:
    paths:
      - "skills/dev-documentation/**"
      - "skills/github-repository-investigator/**"
      - "pyproject.toml"
      - "uv.lock"
      - ".github/workflows/dev-documentation-evaluation.yml"
  push:
    branches:
      - main
    paths:
      - "skills/dev-documentation/**"
      - "skills/github-repository-investigator/**"
      - "pyproject.toml"
      - "uv.lock"
      - ".github/workflows/dev-documentation-evaluation.yml"
  workflow_dispatch:
```

A change to either skill can trigger the workflow. This is deliberate: changes to `github-repository-investigator` can affect the Tier 2 comparison catalog, even though it is not the Tier 2 target. Changes outside the listed paths do not trigger the workflow automatically. A manual dispatch is available.

## 3. Event-to-job matrix

Tier 1 has no job-level condition. Tier 2 and Tier 3 use a condition that allows only same-repository pull requests or manual dispatch.

| Event | Tier 1 | Tier 2 | Tier 3 |
|---|---:|---:|---:|
| Same-repository PR matching path filters | Run | Run | Run |
| Fork PR matching path filters | Run | Skip | Skip |
| Push to `main` matching path filters | Run | Skip | Skip |
| `workflow_dispatch` | Run | Run | Run |

The relevant condition on Tier 2 and Tier 3 is equivalent to:

```yaml
if: (github.event_name == 'pull_request' &&
     github.event.pull_request.head.repo.full_name == github.repository) ||
    github.event_name == 'workflow_dispatch'
```

This design avoids spending on model-backed jobs again after a PR is merged to `main`. It also avoids exposing repository secrets to fork PR jobs. The workflow does not use `pull_request_target`.

## 4. Job behavior and gates

### Tier 1 — required static validation

- Runner: `ubuntu-latest`.
- Python: `3.13`.
- Dependency install: `uv sync --locked`.
- Command:

```bash
uv run skillevaluator tier1 ./skills/dev-documentation \
  --no-llm \
  -o artifacts/tier1
```

- No LLM provider is required for this static-only job.
- Job name/status context: `Tier 1 - static validation (required gate)`.
- This is the only required status check in the current workflow.
- Tier 1 artifact upload runs with `if: always()` and retains artifacts for 14 days.

### Tier 2 — advisory full-body analysis

- Runner: `ubuntu-latest`.
- Python: `3.13`.
- Dependency install: `uv sync --locked`.
- Provider: OpenAI.
- Judge/model configuration: `gpt-5.4-mini`.
- Embedding provider: OpenAI.
- Embedding model: `text-embedding-3-small`.
- Secret: `OPENAI_API_KEY`.
- Timeout: 40 minutes.
- Job name: `Tier 2 - full-body deduplication and skill overlap (advisory)`.

The job first builds a full-body catalog from both skills:

```bash
uv run skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --full-body \
  --save-catalog artifacts/tier2/skill-catalog.json \
  -r cli,json,html \
  -o artifacts/tier2/catalog
```

It then evaluates only `dev-documentation` against that catalog:

```bash
uv run skillevaluator tier2 ./skills/dev-documentation \
  --catalog artifacts/tier2/skill-catalog.json \
  --full-body \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o artifacts/tier2/dev-documentation
```

The target skill's own catalog entry is excluded from inter-skill comparison. `github-repository-investigator` therefore serves as the comparison reference for this CI target.

Tier 2 is advisory. Its job condition skips it on fork PRs and on pushes to `main`; it runs on same-repository PRs and manual dispatches. The artifact upload runs even when earlier steps fail and retains artifacts for 14 days.

### Tier 3 — advisory live agent evaluation

- Runner: `ubuntu-latest`.
- Python: `3.13`.
- Dependency install: `uv sync --locked`.
- Judge/provider: OpenAI.
- Judge model: `gpt-5.4-mini`.
- Agent model: `codex=gpt-5.4-mini`.
- Sandbox: Docker/Harbor.
- Secret: `OPENAI_API_KEY`.
- Results directory: `artifacts/tier3/results`.
- Timeout: 120 minutes.
- Job name: `Tier 3 - live agent evaluation (advisory)`.

The workflow verifies credentials and Docker availability, then runs the full dataset:

```bash
uv run skillevaluator tier3 evaluate ./skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --agent-runtime-preflight
```

There is no `--max-cases` argument, so the workflow does not limit the run to a smoke-test subset. Tier 3 artifact upload uses `if: always()` and 14-day retention.

Tier 3 is advisory. It runs on same-repository PRs and manual dispatches, but skips fork PRs and pushes to `main`.

## 5. Secrets and trust boundary

The workflow expects `OPENAI_API_KEY` to be configured as a GitHub Actions repository secret.

- Never hardcode credentials in YAML.
- Do not print credentials in logs.
- Fork PRs do not run the secret-dependent Tier 2/Tier 3 jobs.
- Do not replace this design with `pull_request_target` for untrusted PR code.
- Tier 1 is static-only and does not need the model secret.

The agent runtime and judge/provider are distinct components. The agent model is selected with `--agent-model`; the judge/provider is configured through the SkillEvaluator environment variables. A working judge key does not, by itself, prove that the agent runtime is installed and authenticated.

## 6. Required versus advisory status

| Job | Gate behavior | Rationale |
|---|---|---|
| Tier 1 | Required | Fast, deterministic/static validation suitable as the merge gate. |
| Tier 2 | Advisory | Model-backed semantic analysis; findings need human review and incur model cost. |
| Tier 3 | Advisory | Live agent evaluation is slower, costs more, and the dataset/runtime are still being refined. |

Do not make Tier 2 or Tier 3 required without a deliberate decision about stability, cost, acceptable failure behavior, and dataset coverage.

## 7. Observed CI runs

### Full Tier 3 pull-request run

- Workflow run ID: `46169489626`.
- Tier 3 job ID: `141054430045`.
- Event: pull request.
- Tier 1 and Tier 2 passed.
- Tier 3 completed successfully and evaluated all 12 `dev-documentation` cases.
- Attempts: 12 scored attempts per arm (with-skill and baseline).
- Aggregate execution failures: 0.
- Aggregate judge failures: 0.
- Run duration: approximately 11–12 minutes.
- Tier 3 artifact: [Download/view run artifact](https://github.com/nipundavid/nvidia-skills-evaluator/actions/runs/46169489626/artifacts/15273691688).
- Artifact name: `dev-documentation-tier3-46169489626`.
- Artifact ID: `15273691688`.
- Artifact contents: 314 files, approximately 1.9 MB.
- Retention: 14 days.
- Report path inside the artifact:
  `artifacts/tier3/results/dev-documentation/20261128_171539_2498_d26629cc2cea/report.html`.

### Tier 3 aggregate results

| Measure | With skill | Baseline (without skill) |
|---|---:|---:|
| Success rate | 92% | 92% |
| Quality score | 0.92 | 0.95 |
| Pass@1 | 91.7% | 91.7% |

Reported Skill Lift: **0 percentage points**.

This means the experiment completed and generated paired task evidence, but did not show measurable incremental improvement from adding the skill under this dataset/model/runtime combination. The with-skill quality score was slightly lower than baseline. This is not evidence that the skill is universally useless; it is evidence that this run did not demonstrate a positive lift.

### DD-003 sandbox dependency issue

DD-003 failed in both arms because the isolated agent sandbox could not find `pytest`:

```text
pytest: command not found
No module named pytest
```

This is an environment/dependency issue observed in both arms. Installing `pytest` on the GitHub-hosted runner does not necessarily install it inside the isolated Harbor agent sandbox. If DD-003 is expected to execute pytest, add the dependency to the sandbox environment/image used by the agent, then rerun the benchmark. Do not present this as a skill-only failure.

Other case-level expected-step misses were recorded in the report (including DD-001, DD-004, DD-010, and DD-012). Review the per-case traces and expectations before changing the skill or dataset. Do not tune the skill merely to maximize a score without establishing that the behavior is genuinely better.

### Main-branch push run

- Workflow run ID: `46172284960` (run number 8).
- Event: push to `main`.
- Commit: `48613bae6cd8780e64907b69bd1443bc1b2190bb`.
- Overall workflow conclusion: success.
- Under the current conditions, Tier 1 ran; Tier 2 and Tier 3 were skipped on this push event by design.

A green workflow summary on a main push must not be interpreted as a fresh Tier 2 or Tier 3 evaluation.

## 8. Artifact and report policy

- Tier 1, Tier 2, and Tier 3 upload steps use `if: always()` so diagnostic outputs can be retained when a job fails.
- Current workflow retention is 14 days.
- Tier 1/Tier 2 JSON and HTML reports from local experiment runs are committed under `reports/`.
- Tier 3 run-specific output is stored in the GitHub Actions artifact rather than committed wholesale.
- JSON is the machine-readable source; HTML is a human-friendly view.
- Preserve baseline and remediation outputs separately.

The environment variable `SKILLEVALUATOR_RESULTS_DIR=artifacts/tier3/results` is configured in the Tier 3 job and was observed to place the run output under that directory.


### Hosted reports

The current evaluation reports are published at the
[SkillEvaluator Report Dashboard](https://nvidia-skills-evaluator.nipun19david.workers.dev/).

The hosted copy is separate from GitHub Actions artifacts and is not subject to their 14-day retention period. The dashboard must be redeployed when reports are refreshed.

## 9. Path filters and future scope

The workflow path filters include both skill directories, `pyproject.toml`, `uv.lock`, and the workflow YAML itself.

This is intentional:
- A change to `dev-documentation` should trigger evaluation.
- A change to `github-repository-investigator` should also rebuild the Tier 2 catalog and re-evaluate `dev-documentation` against the changed reference.
- Dependency/lockfile changes can affect the evaluator environment.
- Workflow changes should be tested.

The workflow currently does not evaluate `github-repository-investigator` as a Tier 1 or Tier 3 target. Local Tier 1 and Tier 2 evidence exists for that skill, but CI scope should not be overstated.

## 10. Main branch protection

The active `main-branch-protection` ruleset was inspected. It targets the default branch and includes:
- prevention of branch deletion;
- prevention of non-fast-forward updates;
- a required status check named `Tier 1 - static validation (required gate)`;
- strict required status checks.

The ruleset inspection did not establish that a pull request is explicitly required by a separate rule. If a direct push is rejected, use the exact GitHub error response to diagnose the cause; do not assume the rejection was specifically due to a PR-only rule. In practice, make changes through a PR so the required Tier 1 status can be satisfied against the current base.

## 11. Operational recommendations

1. Fix the DD-003 sandbox dependency if the test is intended to run pytest.
2. Inspect the four case-level expected-step misses and decide whether they reflect real skill gaps, over-prescriptive expectations, or environment behavior.
3. Rerun the full Tier 3 dataset after any meaningful skill, dataset, or sandbox change.
4. Keep Tier 2/Tier 3 advisory until the evidence and runtime are stable.
5. Add Tier 3 coverage for `github-repository-investigator` only after a meaningful native dataset and safe fixtures are prepared.
6. Update this report and README whenever workflow conditions, job scope, evaluator version, or measured results change.
