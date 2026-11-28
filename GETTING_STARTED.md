# Getting Started

This guide takes you from a fresh checkout to a first reproducible evaluation. The repository uses NVIDIA SkillEvaluator **1.2.1**, pinned through `pyproject.toml` and `uv.lock`.

## 1. Clone the repository

```bash
git clone https://github.com/nipundavid/nvidia-skills-evaluator.git
cd nvidia-skills-evaluator
```

## 2. Prerequisites

For the repository's local workflow:

- macOS or Linux (the recorded experiment environment was macOS).
- Python 3.13.
- [`uv`](https://docs.astral.sh/uv/).
- An OpenAI API key for LLM-assisted Tier 1, Tier 2, and Tier 3 judge operations.
- Docker for the Harbor/Docker Tier 3 sandbox.
- A supported, authenticated agent runtime for Tier 3. The recorded run used the Codex agent runtime.
- Network access to the configured model provider.

Tier 1 static-only checks do not require an LLM API key. Tier 2 and Tier 3 model-backed operations do.

## 3. Create the environment

```bash
uv sync --locked
uv run skillevaluator --version
```

Expected CLI version:

```text
1.2.1
```

Use `uv run` for commands so they execute inside the locked project environment.

## 4. Configure model credentials

The recorded successful LLM-assisted runs use OpenAI:

```bash
export SKILL_EVAL_LLM_PROVIDER=openai
export OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
export SKILL_EVAL_LLM_MODEL=gpt-5.4-mini
```

Do not paste a real key into documentation, source control, screenshots, or reports. Prefer a local shell environment or a secret manager.

**Agent model and judge model are separate.** The environment variables configure SkillEvaluator's model-backed judge/provider path. The `--agent-model` argument selects the model used by the agent under evaluation. Setting one does not automatically configure the other.

For the recorded Tier 3 agent run, the command selected:

```text
codex=gpt-5.4-mini
```

The runtime must be installed and authenticated independently.

## 5. Run a static-only Tier 1 check

Start with the skill that has the Tier 3 dataset:

```bash
uv run skillevaluator tier1 ./skills/dev-documentation \
  --no-llm \
  -o reports/local/tier1/dev-documentation-static
```

`--no-llm` is important: when provider configuration is present, the CLI may otherwise enable LLM checks by default. Use `--no-llm` to guarantee static-only intent.

To request LLM-assisted Tier 1 explicitly:

```bash
uv run skillevaluator tier1 ./skills/dev-documentation \
  --llm \
  -o reports/local/tier1/dev-documentation-with-llm
```

Use distinct output paths so a later run does not overwrite earlier evidence.

## 6. Run Tier 2

Tier 2 has two distinct analyses:

- Context Deduplication: repeated or semantically redundant content within one skill.
- Similarity Check: similarity between the target skill and other entries in a saved catalog.

First build a full-body catalog from the repository's two skills:

```bash
mkdir -p reports/local/tier2/catalog

uv run skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --full-body \
  --save-catalog reports/local/tier2/full-body-skill-catalog.json \
  -r cli,json,html \
  -o reports/local/tier2/catalog
```

Then evaluate `dev-documentation` against that catalog:

```bash
uv run skillevaluator tier2 ./skills/dev-documentation \
  --catalog reports/local/tier2/full-body-skill-catalog.json \
  --full-body \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o reports/local/tier2/dev-documentation
```

The catalog contains both skills, but the target evaluation above is only `dev-documentation`. The catalog comparison excludes the target skill's own entry when comparing it against the other catalog entries.

## 7. Validate the Tier 3 dataset

```bash
uv run skillevaluator tier3 validate \
  skills/dev-documentation \
  --strict
```

Dataset validation checks structure and referenced resources. It does **not** execute the agent or establish task success.

The `dev-documentation` dataset contains 12 cases (DD-001 through DD-012): 11 positive trigger cases and one negative/non-trigger case. The cases include expected outcomes, assertions, and expected behaviors. Fixtures are stored under `skills/dev-documentation/evals/files/`.

The `github-repository-investigator` dataset is not populated for Tier 3 in this experiment.

## 8. Run a Tier 3 smoke test

Before paying for a full run, verify runtime wiring with a small sample:

```bash
uv run skillevaluator tier3 evaluate skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --max-cases 1 \
  --agent-runtime-preflight
```

A smoke test is not a benchmark. It only checks a small slice of the dataset and runtime path.

## 9. Run the full Tier 3 dataset

After the preflight and smoke test succeed:

```bash
uv run skillevaluator tier3 evaluate skills/dev-documentation \
  --agent-model codex=gpt-5.4-mini \
  --agent-runtime-preflight
```

Omitting `--max-cases` allows the full dataset to run. Tier 3 can incur model/runtime costs and take materially longer than Tier 1. The recorded full CI run took approximately 11–12 minutes.

## 10. Where to inspect results

- Tier 1 and Tier 2: inspect the output directory specified with `-o`.
- Tier 3: inspect the timestamped run directory under `artifacts/tier3/results/` in CI, or the configured local results directory.
- JSON is the machine-readable evidence.
- HTML is convenient for human review.
- GitHub Actions uploads run artifacts with a 14-day retention period in the current workflow.

## 11. Important interpretation rules

- A dataset validation pass is not an agent evaluation.
- A smoke test is not a full benchmark.
- A tier's `passed` status is not the same as publication completeness.
- A Tier 1 quality score is not the LLM rubric score.
- Tier 2 similarity candidates require human review; similar content can be intentionally shared.
- Tier 3 compares with-skill and baseline runs. A completed run can show no skill lift or even negative lift.
- A case can fail for environment/tooling reasons in both arms. Record the failure; do not silently remove the case or present it as a skill-only defect.
- Do not generalize `dev-documentation` Tier 3 results to `github-repository-investigator`.

## Next

- Read the [User Guide](USER_GUIDE.md) for detailed commands and terminology.
- Read the [Evaluation Pipeline](docs/evaluation-pipeline.md) for the actual CI workflow, branch/event conditions, job gates, artifacts, and measured Tier 3 results.
