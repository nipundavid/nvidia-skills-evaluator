# NVIDIA SkillEvaluator — User Guide

This guide explains how to evaluate the skills in this repository with the pinned NVIDIA SkillEvaluator CLI (`1.2.1`). NVIDIA SkillEvaluator is the evaluation engine; this repository does not reimplement it or add a custom harness.

## 1. Skills and readiness

| Skill | Purpose | Current Tier 3 readiness |
|---|---|---|
| `dev-documentation` | Produces repository-grounded developer documentation | Dataset validation passed; one-case smoke test completed; full benchmark outstanding |
| `github-repository-investigator` | Performs read-only GitHub repository investigations | Tier 3 dataset is not yet populated |

## 2. Evaluation architecture

```mermaid
flowchart TD
    A[Skill directory] --> B[SKILL.md]
    A --> C[evals/evals.json]
    C --> D[Referenced fixture files]
    B --> E[SkillEvaluator CLI]
    C --> E
    D --> E
    E --> F[Tier 1: Static and optional LLM review]
    E --> G[Tier 2: Deduplication and catalog similarity]
    E --> H[Tier 3: Agent task execution]
    F --> I[Reports]
    G --> I
    H --> I
    J[Agent runtime and model] --> H
    K[Judge provider and model] --> H
```

| Tier | Question | Evidence |
|---|---|---|
| Tier 1 | Is the skill structurally valid and of acceptable quality? | Static validators, quality dimensions, optional LLM rubric/security review |
| Tier 2 | Is content redundant within a skill or similar across skills? | Context deduplication and catalog similarity |
| Tier 3 | Can an agent perform representative tasks using the skill? | Agent execution, task outcomes, judged results |

### Tier 3 execution flow

```mermaid
flowchart LR
    A[Skill + evaluation cases] --> B[Agent runtime]
    B --> C[Agent output and execution trace]
    C --> D[Judge / rubric]
    E[Expected outcomes and assertions] --> D
    D --> F[Per-case results]
    F --> G[Aggregate report]
```

Tier 3 is a paired evaluation: the skill-enabled run is compared with a baseline run without the skill. A one-case smoke test checks runtime wiring; it is not a full benchmark.

## 3. Prerequisites and setup

Required for the current setup:

- Python 3.13 or later.
- `uv`.
- Docker for the Harbor/Docker Tier 3 runtime.
- Judge-provider credentials.
- A supported, authenticated agent runtime for Tier 3.

The project pins SkillEvaluator `1.2.1` in `pyproject.toml`.

Install and verify:

```bash
uv sync
uv run skillevaluator --version
```

The expected CLI version is `1.2.1`.

### Judge provider configuration

The recorded experiment uses OpenAI:

```bash
export SKILL_EVAL_LLM_PROVIDER=openai
export OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
export SKILL_EVAL_LLM_MODEL=gpt-5.4-mini
```

Replace the placeholder locally. Never commit credentials or include them in reports.

**Agent model and judge model are separate.** `--agent-model` selects the agent model; the evaluator provider environment configures the judge. One does not configure the other.

Check the Harbor runtime:

```bash
uv run skillevaluator tier3 doctor --backend harbor
```

Confirm Docker, provider configuration, agent runtime installation/authentication, and model availability before a full run.

## 4. Tier 1 — Static quality and LLM-assisted review

Static-only:

```bash
uv run skillevaluator tier1 ./skills/dev-documentation --no-llm \
  -o reports/tier1/dev-documentation
```

LLM-assisted:

```bash
uv run skillevaluator tier1 ./skills/dev-documentation --llm \
  -o reports/tier1/dev-documentation/with-llm
```

Replace the skill path to evaluate `github-repository-investigator`.

**Nuance:** when a provider is configured, CLI defaults may enable LLM checks. Use `--no-llm` to guarantee static-only evaluation and `--llm` to explicitly request model-assisted checks. Keep output directories separate to preserve evidence.

The static quality score, validator pass/fail status, and LLM rubric score are different measurements. A passing validator can still emit warnings. Model-generated rubric findings require human interpretation and do not prove correctness or security.

## 5. Tier 2 — Redundancy and similarity

Tier 2 includes:

1. **Context Deduplication:** finds repeated or semantically redundant content within one skill.
2. **Similarity Check:** compares a skill with other entries in a catalog.

Description-level comparison uses skill descriptions. Full-body comparison uses more of the skill content. Full-body is a comparison mode, not a separate tier.

### Build a description-level catalog

```bash
mkdir -p reports/tier2/catalog

uv run skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --save-catalog reports/tier2/skill-catalog.json \
  -r cli,json,html \
  -o reports/tier2/catalog
```

Evaluate a skill:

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
mkdir -p reports/tier2/full-body-catalog

uv run skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --full-body \
  --save-catalog reports/tier2/full-body-skill-catalog.json \
  -r cli,json,html \
  -o reports/tier2/full-body-catalog
```

Evaluate against it:

```bash
uv run skillevaluator tier2 ./skills/dev-documentation \
  --catalog reports/tier2/full-body-skill-catalog.json \
  --full-body \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o reports/tier2/dev-documentation-full-body
```

Repeat the per-skill evaluation for `github-repository-investigator` when needed.

**Interpreting findings:** similarity is a candidate for human review, not automatic proof of harmful duplication. Shared safety instructions may be intentional. Inspect passages, remediate only genuine duplication, rerun the same mode, and preserve baseline and remediation reports separately.

## 6. Tier 3 — Task execution

Tier 3 requires native evaluation cases, referenced fixture files (when needed), an agent runtime/model, and a judge provider/model.

### Validate the dataset

```bash
uv run skillevaluator tier3 validate skills/dev-documentation --strict
```

Validation checks dataset structure and references. It does not execute the agent.

### One-case smoke test

```bash
uv run skillevaluator tier3 evaluate skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --max-cases 1 \
  --agent-runtime-preflight
```

This is a runtime smoke test only.

### Full dataset run

After preflight and smoke test succeed, run without `--max-cases`:

```bash
uv run skillevaluator tier3 evaluate skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --agent-runtime-preflight
```

The current Tier 3 setup is scoped to `skills/dev-documentation`. The `github-repository-investigator/evals/evals.json` dataset is not populated yet.

## 7. Dataset, golden cases, rubric, and assertions

These terms are related but distinct:

- **Evaluation/golden dataset:** the collection of test cases in `skills/<skill-name>/evals/evals.json`.
- **Golden case:** one representative task example in that dataset.
- **Rubric:** criteria used to judge the agent's response or execution; it defines what good performance looks like.
- **Assertions:** explicit checks or expectations associated with a case. They are concrete signals, not necessarily the entire rubric.

In short: the dataset supplies examples, the rubric supplies judging criteria, and assertions supply specific checks. A rubric is not itself a golden dataset.

Good datasets cover distinct realistic tasks, important negative boundaries, and fixture references where repository evidence is needed. Avoid many near-duplicate prompts.

## 8. Reports and status interpretation

- Tier 1 and Tier 2 support explicit output directories using `-o`.
- Tier 3 creates run-specific result directories. A timestamped directory preserves an individual run; `latest` is a convenience pointer to the newest run.
- Use timestamped directories for historical comparisons; later runs can move `latest`.
- JSON is machine-readable evidence; HTML is convenient for human inspection.
- Dataset validation is not task evaluation.
- A tier's evaluation status is separate from publication eligibility. A Tier 3 run can complete while publication eligibility remains `Not assessed` because the separate publication assessment requires evidence across tiers.
- A one-case smoke test must not be reported as a full benchmark.

## 9. CI/CD scope

The initial intended CI scope is only:

```text
skills/dev-documentation
```

The NVIDIA managed all-tier preview selected the parent `skills` collection, which currently contains both skills. Do not assume the managed `--paths skills/dev-documentation` argument scopes selection to that nested skill. The intended initial setup is a custom GitHub Actions workflow explicitly targeting `skills/dev-documentation`.

### Intended workflow

```mermaid
flowchart TD
    A[Pull request or push to main] --> B[Filter changed paths]
    B --> C[Run Tier 1]
    C --> D[Run Tier 2]
    D --> E[Run Tier 3]
    E --> F[Upload evaluation artifacts]
    C --> G[Required quality gate]
    D --> H[Advisory result]
    E --> I[Advisory result]
```

Tier 1 is intended as the quality gate. Tier 2 and Tier 3 should initially be advisory while datasets and runtime are stabilized.

Store credentials in GitHub Actions Secrets, never workflow YAML. Tier 3 needs both judge credentials and a working authenticated agent runtime.

**This is the intended design, not a claim that CI is active.** CI is active only after the workflow is committed and an actual GitHub Actions run has completed.

## 10. Troubleshooting

| Symptom | What to check |
|---|---|
| CLI version differs from pinned version | Run `uv sync`, then `uv run skillevaluator --version`. |
| LLM checks run unexpectedly | Add `--no-llm` for static-only evaluation. |
| Provider authentication/model error | Check `SKILL_EVAL_LLM_PROVIDER`, secret availability, and `SKILL_EVAL_LLM_MODEL`. Never print the key. |
| Tier 3 preflight fails | Run `uv run skillevaluator tier3 doctor --backend harbor`; check Docker, agent runtime/authentication, agent model, and judge credentials. |
| Dataset validation fails | Inspect case schema, unique IDs, and fixture paths. |
| Publication says `Not assessed` | This is not necessarily task-evaluation failure; publication is a separate assessment. |
| Timestamped result and `latest` both appear | Timestamped directory preserves that run; `latest` points to the newest run. |
| Smoke test passes but benchmark is incomplete | Remove `--max-cases 1` to run the full dataset. |
| Tier 2 reports overlap | Inspect the passages and determine whether repetition is intentional before editing. |
| Managed CI preview includes both skills | It selected the parent `skills` collection; use an explicitly scoped custom workflow for one skill. |

CLI help:

```bash
uv run skillevaluator --help
uv run skillevaluator tier1 --help
uv run skillevaluator tier2 --help
uv run skillevaluator tier3 --help
uv run skillevaluator ci init --help
```

## 11. Current status

| Item | Status |
|---|---|
| SkillEvaluator pinned to 1.2.1 | Complete |
| Tier 1 for both skills | Complete |
| Tier 2 description-level and full-body for both skills | Complete |
| `dev-documentation` Tier 3 dataset validation | Passed |
| `dev-documentation` one-case smoke test | Completed |
| `dev-documentation` full Tier 3 benchmark | Outstanding |
| `github-repository-investigator` Tier 3 dataset | Not populated |
| Custom CI workflow scoped to `dev-documentation` | Planned; not yet verified by GitHub Actions |

## 12. Reproducibility checklist

Before comparing or publishing a run, record:

- [ ] SkillEvaluator version.
- [ ] Commit SHA / exact skill snapshot.
- [ ] Tier and command.
- [ ] Static-only or LLM-assisted mode.
- [ ] Provider and effective model names (never credentials).
- [ ] Tier 2 catalog mode and thresholds.
- [ ] Tier 3 dataset version, agent model, judge model, and runtime.
- [ ] Whether Tier 3 was a smoke test or full dataset.
- [ ] JSON/HTML reports and run-specific output directory.
- [ ] Remediation and the rerun verifying it.

Do not attribute score changes solely to a model change if the skill, dataset, thresholds, runtime, or evaluator version also changed.
