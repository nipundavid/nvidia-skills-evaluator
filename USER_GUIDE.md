# NVIDIA SkillEvaluator — User Guide

This guide explains the evaluation concepts and commands used in this repository. The evaluator is NVIDIA SkillEvaluator **1.2.1**. This repository does not reimplement the evaluator or add a custom evaluation harness.

- New setup? Start with [Getting Started](GETTING_STARTED.md).
- Interested in CI behavior and the actual full Tier 3 run? See [Evaluation Pipeline](docs/evaluation-pipeline.md).
- Proposing a change? See [Contributing](CONTRIBUTING.md).

## 1. Skills and evaluation scope

| Skill | Purpose | Tier 1 | Tier 2 | Tier 3 |
|---|---|---:|---:|---:|
| `dev-documentation` | Repository-grounded developer documentation | Evaluated | Evaluated | Evaluated with 12-case dataset |
| `github-repository-investigator` | Read-only GitHub repository investigation | Evaluated | Evaluated; also used as catalog comparison reference | Not evaluated; dataset not populated |

This is an intentionally asymmetric scope. Do not describe both skills as having completed all three tiers.

## 2. The three tiers

### Tier 1 — Validation and quality evidence

Tier 1 asks whether a skill passes configured structural, quality, security, and compatibility checks.

The recorded static quality model uses four weighted dimensions:

| Dimension | Weight |
|---|---:|
| Correctness | 35% |
| Discoverability | 25% |
| Reliability | 25% |
| Efficiency | 15% |

\[
Q = 0.35C + 0.25D + 0.25R + 0.15E
\]

The static quality score, validator pass/fail status, and LLM rubric score are distinct outputs. A run can pass while emitting warnings. Warnings should be inspected by severity and content rather than treated as failures automatically.

With a provider configured, the CLI may enable LLM checks by default. Use `--no-llm` to guarantee static-only behavior and `--llm` to request model-assisted checks explicitly.

### Tier 2 — Context deduplication and catalog similarity

Tier 2 asks two different questions:

1. **Context Deduplication:** does one skill contain repeated or semantically redundant content across its collected files?
2. **Similarity Check:** does a target skill overlap with other skills represented in a catalog?

Catalog modes:

| Mode | Compared content | Interpretation |
|---|---|---|
| Description-level | Skill descriptions | Lightweight comparison of declared purpose and routing language. |
| Full-body | Full skill bodies/content included by the evaluator | Deeper comparison of detailed instructions and workflows. |

Full-body is not a separate tier or a third validator. It is a content mode for the catalog-based Similarity Check. A similarity finding is a candidate for human review—not proof of harmful duplication. Shared safety rules or common procedures can be intentional.

The experiment used `0.8` for intra-skill deduplication and `0.75` for inter-skill similarity.

When evaluating a skill against a catalog containing itself, the evaluator excludes the target's own catalog entry from the inter-skill comparison. In this repository, the catalog contains both skills.

### Tier 3 — Live agent evaluation

Tier 3 asks whether an agent completes representative tasks and whether enabling the skill changes outcomes.

The evaluation is paired:
- **With-skill arm:** agent receives the skill.
- **Baseline arm:** agent runs without the skill.

The dataset defines tasks and expected outcomes; the agent runtime performs them; the judge/rubric assesses results. The two arms must be interpreted together. A skill can have zero or negative measured lift even when both arms perform well.

## 3. Dataset, golden cases, rubric, and assertions

These terms are related but not interchangeable:

- **Evaluation dataset:** the collection of test cases in `skills/<skill-name>/evals/evals.json`.
- **Golden case:** one representative task/example in that dataset, with its expected outcome and evaluation signals.
- **Rubric:** the criteria used to judge the agent's response or execution; it defines what good performance looks like.
- **Assertions:** explicit checks or expectations attached to a case. They are concrete signals, but they are not necessarily the entire rubric.

In short: the dataset supplies test cases; the rubric defines quality criteria; assertions provide case-specific checks. A rubric is not itself a golden dataset.

A useful dataset covers distinct realistic tasks, positive triggers, negative/non-trigger boundaries, incomplete-information cases, and relevant fixture references. Avoid near-duplicate prompts.

### Current `dev-documentation` dataset

- 12 cases: DD-001 through DD-012.
- 11 positive trigger cases.
- 1 negative/non-trigger case (DD-011).
- Expected outcomes, expected behaviors, and assertions are represented in the cases.
- Fixtures are stored under `skills/dev-documentation/evals/files/`.

Dataset validation checks schema and references. It does not execute the agent.

The `github-repository-investigator` dataset is not populated for Tier 3 in this experiment.

## 4. Environment and configuration

The project pins SkillEvaluator `1.2.1`. The recorded local environment is macOS with Python 3.13 and `uv`.

Verify:

```bash
uv sync --locked
uv run skillevaluator --version
```

OpenAI judge/provider configuration used for successful model-backed runs:

```bash
export SKILL_EVAL_LLM_PROVIDER=openai
export OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
export SKILL_EVAL_LLM_MODEL=gpt-5.4-mini
```

Never commit credentials.

**Agent model and judge model are separate.** The provider environment configures SkillEvaluator's model-backed judge path; `--agent-model` selects the evaluated agent. Tier 3 also needs a supported, authenticated agent runtime and a working sandbox (Docker/Harbor in the recorded setup).

## 5. Tier 1 commands

Static-only:

```bash
uv run skillevaluator tier1 ./skills/dev-documentation \
  --no-llm \
  -o reports/tier1/dev-documentation
```

LLM-assisted:

```bash
uv run skillevaluator tier1 ./skills/dev-documentation \
  --llm \
  -o reports/tier1/dev-documentation/with-llm
```

Repeat for `./skills/github-repository-investigator` when evaluating that skill. Keep output directories separate. Inspect JSON findings and severities; do not compare warning totals alone.

## 6. Tier 2 commands

### Build a description-level catalog

```bash
uv run skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --save-catalog reports/tier2/skill-catalog.json \
  -r cli,json,html \
  -o reports/tier2/catalog
```

Evaluate `dev-documentation`:

```bash
uv run skillevaluator tier2 ./skills/dev-documentation \
  --catalog reports/tier2/skill-catalog.json \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o reports/tier2/dev-documentation
```

### Build a full-body catalog

Keep this separate from the description-level catalog:

```bash
uv run skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --full-body \
  --save-catalog reports/tier2/full-body-skill-catalog.json \
  -r cli,json,html \
  -o reports/tier2/full-body-catalog
```

Evaluate `dev-documentation` against it:

```bash
uv run skillevaluator tier2 ./skills/dev-documentation \
  --catalog reports/tier2/full-body-skill-catalog.json \
  --full-body \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o reports/tier2/dev-documentation-full-body
```

To evaluate the investigator skill locally, change the target path to `./skills/github-repository-investigator`. The CI workflow's Tier 2 target remains `dev-documentation` only.

### Recorded Tier 2 outcomes

Both skills passed description-level and full-body Tier 2 evaluations after remediation. The full-body context-deduplication runs recorded 35 chunks for `dev-documentation` and 42 for `github-repository-investigator`; both reported zero findings after remediation.

The investigator skill had two rounds of repeated README/introduction content identified and fixed. The remediation was verified with reruns. See the root README's experiment history and committed reports for the detailed evidence.

## 7. Tier 3 commands

Validate the dataset:

```bash
uv run skillevaluator tier3 validate skills/dev-documentation --strict
```

Run a one-case smoke test:

```bash
uv run skillevaluator tier3 evaluate skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --max-cases 1 \
  --agent-runtime-preflight
```

Run all cases:

```bash
uv run skillevaluator tier3 evaluate skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --agent-runtime-preflight
```

The full command omits `--max-cases`. Tier 3 is slower and can incur model/runtime costs.

## 8. Interpreting the full CI Tier 3 run

The full CI run evaluated all 12 `dev-documentation` dataset cases, with one attempt per case in each arm.

| Measure | With skill | Baseline (without skill) |
|---|---:|---:|
| Success rate | 92% | 92% |
| Quality score | 0.92 | 0.95 |
| Pass@1 | 91.7% | 91.7% |

Reported Skill Lift: **0 percentage points**.

The run completed with 12 cases and 12 scored attempts per arm, with no execution failures or judge failures reported by the aggregate run. However, DD-003 failed in both arms because `pytest` was unavailable inside the isolated agent sandbox (`pytest: command not found` / `No module named pytest`). This is an environment/dependency issue observed in both arms, not evidence that the skill alone caused the failure. The sandbox environment needs to be corrected and the benchmark rerun if that case is expected to execute pytest.

The result demonstrates that the pipeline can run the dataset and produce paired evidence. It does **not** demonstrate that the skill improved outcomes. Other case-level expected-step misses are recorded in the detailed run artifact and should be reviewed before drawing stronger conclusions.

## 9. Reports and publication status

- JSON is machine-readable evidence.
- HTML is useful for human inspection.
- Tier 1 and Tier 2 reports are committed under `reports/`.
- Tier 3 run outputs are uploaded as GitHub Actions artifacts.
- Tier 3 timestamped result directories preserve an individual run; a `latest` pointer, where produced, is only a convenience pointer.
- A tier's validator/evaluation status is distinct from publication readiness. A Tier 2 run can pass while publication status remains incomplete because recognized evidence from other tiers is missing.
- A completed Tier 3 execution does not automatically imply positive lift or publication completeness.

## 10. CI scope

The current custom workflow evaluates only `dev-documentation` as the target skill.

- Tier 1: `skills/dev-documentation` only.
- Tier 2: catalog built from `./skills` (both skills); target evaluation is `dev-documentation` only.
- Tier 3: `skills/dev-documentation` only.
- `github-repository-investigator` is not a Tier 3 target.

See [Evaluation Pipeline](docs/evaluation-pipeline.md) for the exact event/job conditions, required versus advisory checks, secrets behavior, artifacts, and run IDs.

## 11. Troubleshooting

| Symptom | What to check |
|---|---|
| CLI version differs | Run `uv sync --locked`, then `uv run skillevaluator --version`. |
| LLM checks run unexpectedly | Add `--no-llm` for static-only Tier 1. |
| Provider authentication/model error | Check provider, secret availability, and model name. Never print the key. |
| Tier 3 preflight fails | Check Docker, Harbor runtime, agent installation/authentication, agent model, and judge credentials. |
| Dataset validation fails | Check case schema, unique IDs, and fixture paths. |
| `pytest` missing in sandbox | Install it in the Tier 3 sandbox image/environment; host-runner installation alone does not guarantee sandbox availability. |
| Tier 2 reports overlap | Inspect the actual passages; decide whether repetition is harmful or intentional before editing. |
| Tier 2 passed but publication incomplete | Treat validator status and publication readiness as separate results. |
| Smoke test passes but benchmark is incomplete | Remove `--max-cases 1` and run the full dataset. |
| Main push only runs Tier 1 | This is intentional in the current workflow; Tier 2/Tier 3 are restricted to same-repository PRs and manual dispatch. |

CLI help:

```bash
uv run skillevaluator --help
uv run skillevaluator tier1 --help
uv run skillevaluator tier2 --help
uv run skillevaluator tier3 --help
```

## 12. Reproducibility checklist

Before comparing or publishing runs, record:

- [ ] SkillEvaluator version.
- [ ] Commit SHA and exact skill snapshot.
- [ ] Tier and exact command.
- [ ] Static-only or LLM-assisted mode.
- [ ] Provider and effective judge model (never credentials).
- [ ] Tier 2 catalog mode and thresholds.
- [ ] Tier 3 dataset version, agent model, judge model, and runtime.
- [ ] Number of cases and attempts per arm.
- [ ] Whether the run was a smoke test or full dataset.
- [ ] JSON/HTML reports and run-specific output directory.
- [ ] Failed cases and whether failures were environment-related.
- [ ] Remediation and the rerun verifying it.

Do not attribute score changes solely to a model change if the skill, dataset, evaluator version, thresholds, or runtime also changed.
