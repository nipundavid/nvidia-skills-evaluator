# Agent Skill Evaluation Starter Kit

A practical starting point for evaluating AI agent skills with [NVIDIA SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator).

Use this repository to validate a skill, look for redundant or overlapping instructions, and test whether the skill helps an agent complete real tasks. It includes example skills, evaluation datasets, reusable commands, CI automation, and sample reports so you can adapt the workflow to your own skills.

> **This project builds on NVIDIA SkillEvaluator; it is not a replacement or fork of the evaluator.** The repository provides a working starter structure, examples, and an evaluation workflow that you can extend for your own agent skills.

**[Motivation](https://www.linkedin.com/pulse/how-evaluate-agent-skills-yours-passes-every-check-does-nipun-david-elu2c)** · **[View the evaluation reports](https://nvidia-skills-evaluator.nipun19david.workers.dev/)** · **[Get started](GETTING_STARTED.md)** · **[Read the user guide](USER_GUIDE.md)**

---

## Why evaluate agent skills?

A skill can have a well-written `SKILL.md`, clear instructions, and a valid structure—and still fail to help an agent perform a task.

For example, instructions may be ambiguous, duplicated, difficult to discover, or too broad. A skill may pass static checks but add no measurable improvement when an agent uses it.

A useful evaluation process should therefore look beyond whether a skill is valid. It should help answer three questions:

1. **Is the skill well-formed?** Does it pass configured quality, security, and compatibility checks?
2. **Is the skill focused?** Does it contain unnecessary repetition or overlap with other skills?
3. **Does the skill help at runtime?** Can an agent use it to complete representative tasks, and does it improve outcomes compared with a baseline?

This starter kit provides an example workflow for exploring all three.

## What you get

- **A ready-to-adapt project structure** for organizing skills, evaluation datasets, fixtures, reports, and documentation.
- **Two example agent skills** demonstrating different use cases and operating boundaries.
- **Three-tier evaluation commands** using NVIDIA SkillEvaluator 1.2.1.
- **Example Tier 3 evaluation dataset** with 12 cases for the `dev-documentation` skill.
- **Sample JSON and HTML reports** for inspecting evaluation output.
- **GitHub Actions workflow** showing how to run evaluation checks in CI.
- **Guides and contribution instructions** to help you adapt the setup to your own skills.

## Evaluation approach

The project uses the three evaluation tiers provided by NVIDIA SkillEvaluator.

| Tier | What it checks | What you learn |
|---|---|---|
| **Tier 1 — Validation** | Skill structure and configured quality, security, and compatibility checks. Optional LLM-assisted assessment can provide additional rubric-based feedback. | Whether the skill meets the configured validation criteria and where it may need improvement. |
| **Tier 2 — Deduplication and similarity** | Repeated or semantically redundant content within a skill, and similarity between skills in a catalog. | Whether instructions can be simplified and whether skills have clear boundaries. |
| **Tier 3 — Runtime evaluation** | An agent performs representative tasks with the skill and against a baseline without the skill. | Whether the skill changes task outcomes and measured quality under the tested setup. |

**The tiers answer different questions.** Passing Tier 1 does not establish runtime effectiveness. A Tier 2 similarity finding is not automatically a defect; review the passages and context. A completed Tier 3 run does not necessarily mean the skill improved performance: measured skill lift can be positive, neutral, or negative.

### How the Tier 3 comparison works

Tier 3 uses an evaluation dataset containing representative tasks and expected outcomes. The agent is evaluated in two conditions:

- **With skill:** the skill is available to the agent.
- **Baseline:** the agent performs the task without that skill.

The results are compared using the evaluator's configured scoring and judging process. For a meaningful comparison, keep the task dataset, agent model, judge configuration, runtime, and other relevant settings consistent between runs.

A dataset, a rubric, and assertions are related but different:

- **Dataset:** the collection of evaluation cases.
- **Rubric:** the criteria used to judge the quality of an outcome.
- **Assertions:** explicit, case-specific checks or expectations.

See the [User Guide](USER_GUIDE.md) for terminology and interpretation details.

## Quick start

### Prerequisites

For the repository's example workflow, you need:

- Python **3.13**
- [`uv`](https://docs.astral.sh/uv/)
- Docker for the Tier 3 Docker/Harbor sandbox
- An OpenAI API key for model-backed evaluation and judging
- A supported, installed, and authenticated agent runtime for Tier 3

You can run static-only Tier 1 checks without an LLM API key. Tier 2 and Tier 3 model-backed operations require provider configuration. Tier 3 additionally requires a working agent runtime and sandbox. See [Getting Started](GETTING_STARTED.md) for the complete prerequisites and setup.

### 1. Clone and install

```bash
git clone https://github.com/nipundavid/nvidia-skills-evaluator.git
cd nvidia-skills-evaluator

uv sync --locked
uv run skillevaluator --version
```

This repository pins NVIDIA SkillEvaluator **1.2.1** in `pyproject.toml` and `uv.lock`.

### 2. Run your first check

Start with static-only Tier 1 validation against the included `dev-documentation` skill:

```bash
uv run skillevaluator tier1 ./skills/dev-documentation \
  --no-llm \
  -o reports/local/tier1/dev-documentation
```

The `--no-llm` flag makes the intent explicit: run the static checks without LLM-assisted assessment.

### 3. Evaluate your own skill

1. Add your skill directory under `skills/` (or use another path supported by the evaluator).
2. Run Tier 1 against that directory.
3. Build a Tier 2 catalog if you want to compare it with other skills.
4. Create a representative Tier 3 dataset for the tasks your skill is intended to handle.
5. Configure the judge/provider, agent runtime, and sandbox before running Tier 3.
6. Review the reports, including baseline and with-skill outcomes, before drawing conclusions.

For exact commands, environment variables, smoke-test guidance, and troubleshooting, follow [GETTING_STARTED.md](GETTING_STARTED.md).

## Included example skills

The repository includes two skills that demonstrate how the starter workflow can be applied to different responsibilities.

| Skill | Purpose | Operating boundary |
|---|---|---|
| [`dev-documentation`](skills/dev-documentation/SKILL.md) | Creates repository-grounded developer documentation, including setup guides, architecture, workflows, code walkthroughs, interfaces, testing, and troubleshooting. | Uses repository evidence to produce documentation; it should not modify application code unless explicitly requested. |
| [`github-repository-investigator`](skills/github-repository-investigator/SKILL.md) | Investigates GitHub repositories using files, commits, diffs, dependencies, branches, pull requests, and CI evidence. | Read-only investigation; it must not execute repository code or perform GitHub write actions. |

The `dev-documentation` skill includes a 12-case Tier 3 dataset and supporting fixtures. The `github-repository-investigator` skill is included as a second example and is covered by the committed Tier 1 and Tier 2 reports; it does not currently have a populated Tier 3 dataset in this project.

## Reports and example results

Pre-generated reports are included so you can inspect the output before running the workflow yourself. The hosted dashboard provides a convenient view of the published report bundle:

**[Open the Agent Skill Evaluation Dashboard](https://nvidia-skills-evaluator.nipun19david.workers.dev/)**

- [Tier 1 — Validation](https://nvidia-skills-evaluator.nipun19david.workers.dev/tier1/report)
- [Tier 2 — Deduplication and similarity](https://nvidia-skills-evaluator.nipun19david.workers.dev/tier2/dev-documentation/report)
- [Tier 2 — Skill catalog similarity](https://nvidia-skills-evaluator.nipun19david.workers.dev/tier2/catalog/similarity)
- [Tier 3 — Runtime evaluation](https://nvidia-skills-evaluator.nipun19david.workers.dev/tier3/report)

The repository also contains committed Tier 1 and Tier 2 JSON/HTML reports under `reports/`. Tier 3 run outputs are retained as GitHub Actions artifacts rather than committed wholesale.

### Example report snapshot

The committed local reports for the included skills show the following Tier 1 and Tier 2 results:

| Evaluation | `dev-documentation` | `github-repository-investigator` |
|---|---:|---:|
| Tier 1 static quality | 94.0/100 | 92.5/100 |
| Tier 1 LLM-assisted rubric | 89.1/100 | 84.5/100 |
| Tier 2 full-body findings after remediation | 0 | 0 |

The full 12-case Tier 3 CI evaluation currently covers `dev-documentation` only. In the recorded run, Pass@1 was 91.7% both with and without the skill, producing **0 percentage points of measured skill lift**. This is an example of why runtime evaluation matters: a skill can pass validation without demonstrating an improvement over the baseline.

These results are snapshots from the included reports, not guarantees for other skills, models, runtimes, or datasets. See the [evaluation pipeline report](docs/evaluation-pipeline.md) for CI scope, run details, and limitations.

## Continuous evaluation with GitHub Actions

The repository includes a custom workflow at `.github/workflows/dev-documentation-evaluation.yml`. It demonstrates one way to integrate skill evaluation into a pull-request and CI process.

| Event | Tier 1 | Tier 2 | Tier 3 |
|---|---:|---:|---:|
| Same-repository pull request matching path filters | Run | Run | Run |
| Fork pull request matching path filters | Run | Skip | Skip |
| Push to `main` matching path filters | Run | Skip | Skip |
| Manual `workflow_dispatch` | Run | Run | Run |

- Tier 1 is configured as the required validation gate.
- Tier 2 and Tier 3 are advisory jobs.
- Tier 2 builds a full-body catalog from both example skills but evaluates `dev-documentation` as the target.
- Tier 3 currently evaluates `dev-documentation` only.
- Jobs requiring secrets are skipped for fork pull requests.

This workflow is an example to adapt, not a universal CI configuration. Review its path filters, permissions, secrets, costs, and target skill before using it in your own repository. See [Evaluation Pipeline](docs/evaluation-pipeline.md) for the exact behavior.

## Repository structure

```text
.
├── .github/
│   └── workflows/
│       └── dev-documentation-evaluation.yml
├── skills/
│   ├── dev-documentation/
│   │   ├── SKILL.md
│   │   └── evals/
│   │       ├── evals.json
│   │       └── files/
│   └── github-repository-investigator/
│       ├── SKILL.md
│       ├── assets/
│       ├── references/
│       └── evals/
├── reports/
│   ├── tier1/
│   └── tier2/
├── docs/
│   └── evaluation-pipeline.md
├── GETTING_STARTED.md
├── USER_GUIDE.md
├── CONTRIBUTING.md
├── pyproject.toml
└── uv.lock
```

## Documentation

| Guide | Description |
|---|---|
| [Getting Started](GETTING_STARTED.md) | Install dependencies, configure providers and runtimes, and run the first evaluation. |
| [User Guide](USER_GUIDE.md) | Understand tiers, datasets, rubrics, commands, reports, and result interpretation. |
| [Evaluation Pipeline](docs/evaluation-pipeline.md) | Inspect GitHub Actions triggers, job conditions, gates, secrets, artifacts, and CI results. |
| [Contributing](CONTRIBUTING.md) | Guidelines for changing skills, datasets, evaluation configuration, and documentation. |

## Contributing

Contributions are welcome. You can help by adding representative evaluation cases, improving example skills, extending CI coverage, clarifying documentation, or sharing reproducible findings.

Before contributing, please read [CONTRIBUTING.md](CONTRIBUTING.md). In particular:

- Keep claims tied to reproducible reports or a clearly identified run.
- Preserve baseline results when comparing changes.
- Distinguish environment failures from skill-specific failures.
- Do not publish API keys, private repository content, or sensitive traces.
- Do not generalize results beyond the evaluated skill, dataset, model, and runtime.

## A note on interpretation

This project is intended to help make agent skill evaluation more systematic—not to certify that a skill is universally correct, safe, or effective. Results depend on the skill version, dataset coverage, evaluator version, model, judge, agent harness, tools, and execution environment. Treat reports as evidence for engineering decisions, inspect individual cases, and rerun evaluations after meaningful changes.

## References

- [NVIDIA SkillEvaluator — GitHub](https://github.com/NVIDIA/SkillEvaluator)
- [NVIDIA SkillEvaluator documentation](https://docs.nvidia.com/skills/skillevaluator/)
- [NVIDIA SkillEvaluator package version 1.2.1](https://pypi.org/project/skillevaluator/)
