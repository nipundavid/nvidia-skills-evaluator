# NVIDIA SkillEvaluator Experiments

An evidence-driven experiment repository evaluating two agent skills with **NVIDIA SkillEvaluator 1.2.1**.

This is an experiment and evidence repository—not a fork or reimplementation of NVIDIA SkillEvaluator. It records the skills, datasets, evaluation commands, reports, CI workflow, findings, remediation, and limitations.

> **Evidence snapshot: 28 November 2026.** Tier 1 and Tier 2 have been run locally for both skills. A full 12-case Tier 3 CI evaluation has completed for `dev-documentation`. The Tier 3 run completed technically, but it did **not** demonstrate incremental skill lift: both arms had a 91.7% Pass@1 rate and the reported Skill Lift was 0 percentage points. One case failed in both arms because `pytest` was unavailable inside the isolated agent sandbox. See the [evaluation pipeline report](docs/evaluation-pipeline.md).

## Background and objectives

### Why evaluate agent skills?

AI agent skills provide a way to extend the capabilities of coding agents and other AI assistants through reusable instructions, workflows, scripts, and supporting resources.

A skill can look well-written and follow the expected structure, but that does not necessarily mean it will work reliably when an agent uses it.

For example:

- Instructions may be ambiguous, incomplete, or difficult for an agent to discover.
- A skill may contain duplicated or conflicting guidance.
- Its description may overlap with other skills, creating ambiguity during skill selection.
- It may pass structural and quality checks but fail when an agent attempts a real task.
- Its effectiveness may vary depending on the model, agent harness, available tools, and execution environment.

This raises a fundamental question:

**How do we move from simply checking whether a skill is well-written to measuring whether it actually helps an AI agent perform better?**

This repository explores that question using [NVIDIA SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator), a multi-tier framework for evaluating AI agent skills across quality, security, compatibility, semantic overlap, and runtime effectiveness.

### What does this project do?

This project uses NVIDIA SkillEvaluator to evaluate two purpose-built agent skills:

| Skill | What it does |
|---|---|
| `dev-documentation` | Generates repository-grounded technical documentation using source code, configuration, and project structure. It covers setup guides, architecture, workflows, code walkthroughs, interfaces, testing, and troubleshooting. |
| `github-repository-investigator` | Investigates GitHub repositories using commits, diffs, file changes, dependencies, branches, pull requests, CI evidence, and repository history. |

The two skills have different responsibilities: one produces technical documentation, while the other investigates repository evidence.

The experiment evaluates them across three dimensions:

1. **Quality and safety:** Are the skills structurally sound, discoverable, reliable, and compliant with configured checks?
2. **Redundancy and overlap:** Do they contain unnecessary repetition internally, or overlap with other skills?
3. **Runtime effectiveness:** Can an AI agent use the skills to complete representative tasks, and do the skills improve its outcomes compared with a baseline?

### What powers the evaluation?

The repository combines several technologies and evaluation components:

| Component | Technology / Tool | Purpose |
|---|---|---|
| Evaluation framework | NVIDIA SkillEvaluator 1.2.1 | Orchestrates the three evaluation tiers and generates evaluation reports. |
| Static validation | SkillEvaluator validators and configured security/code scanners | Checks skill structure, quality, security, scripts, dependencies, and compatibility. |
| LLM-assisted evaluation | OpenAI (`gpt-5.4-mini`) | Performs rubric-based assessment and assists with contextual evaluation. |
| Semantic analysis | Embeddings and similarity analysis | Identifies repeated content within a skill and semantic overlap across skills. |
| Runtime evaluation | Tier 3 agent evaluation harness | Executes representative tasks with and without the skill and compares outcomes. |
| Agent execution | Codex runtime | Runs the agent being evaluated in the recorded Tier 3 experiment. |
| Execution isolation | Docker / Harbor sandbox | Provides an isolated environment for runtime task execution. |
| Automation | GitHub Actions | Runs the evaluation pipeline and preserves reports as workflow artifacts. |

Not every component is used in every tier. The exact configuration and execution behavior are documented in the [Getting Started guide](GETTING_STARTED.md) and [Evaluation Pipeline report](docs/evaluation-pipeline.md).

### What are we trying to achieve?

The broader objective is to move from subjective skill reviews to **repeatable, evidence-driven evaluation of AI agent skills**.

We want to understand not just whether a skill passes a validator, but whether it is clear, maintainable, non-redundant, compatible with an agent harness, and effective when used to perform real work.

Ultimately, the project aims to establish an evaluation workflow that can:

- Detect quality and safety issues early.
- Identify redundant instructions before they accumulate.
- Evaluate skills against representative task datasets.
- Compare agent performance with and without a skill.
- Preserve reproducible reports and evaluation evidence.
- Integrate evaluation into CI so changes to skills can be assessed continuously.

An important distinction: **passing an evaluation does not automatically mean a skill improves agent performance.** That requires runtime evidence and a meaningful comparison against a baseline.

This repository documents the experiments, configurations, findings, remediation steps, and CI implementation used to investigate that distinction.

## Start here

| If you want to… | Read |
|---|---|
| Set up the repository and run your first check | [Getting Started](GETTING_STARTED.md) |
| Understand the tiers, datasets, rubrics, results, and commands | [User Guide](USER_GUIDE.md) |
| Understand the actual GitHub Actions workflow, gates, costs, and CI evidence | [Evaluation Pipeline](docs/evaluation-pipeline.md) |
| Propose changes or contribute evidence | [Contributing](CONTRIBUTING.md) |

## Skills in scope

| Skill | Purpose | Boundary |
|---|---|---|
| `dev-documentation` | Creates repository-grounded developer documentation: setup, architecture, workflows, code walkthroughs, interfaces, testing, and troubleshooting. | Reads repository evidence and writes documentation. It should not change application code unless explicitly requested. |
| `github-repository-investigator` | Investigates GitHub repositories, commits, diffs, files, dependencies, branches, pull requests, and CI evidence. | Read-only investigation. It must not execute repository code or perform GitHub write actions. |

These skills have different purposes. One produces documentation; the other investigates GitHub evidence.

## Evaluation model

| Tier | Question | What it provides |
|---|---|---|
| Tier 1 — Validation | Is the skill structurally valid and does it pass configured quality, safety, and compatibility checks? | Static validators and optional LLM-assisted rubric/review evidence. |
| Tier 2 — Deduplication and similarity | Is content repeated within a skill, or similar across skills in a catalog? | Intra-skill context deduplication and catalog-based inter-skill similarity. |
| Tier 3 — Live agent evaluation | Does an agent complete representative tasks, and does the skill improve results compared with a baseline? | Paired with-skill/without-skill task execution and judged outcomes. |

**Do not conflate the measurements.** A validator pass is not a quality score; a static quality score is not a rubric score; a Tier 2 similarity finding is not automatically harmful duplication; and a Tier 3 run completing is not evidence of positive skill lift.

## Published Evaluation Reports

The evaluation reports are hosted separately from GitHub Actions artifacts.

**[Open the SkillEvaluator Report Dashboard](https://nvidia-skills-evaluator.nipun19david.workers.dev/)**

| Tier | Report |
|---|---|
| Tier 1 — Validation | [View Tier 1 report](https://nvidia-skills-evaluator.nipun19david.workers.dev/tier1/report) |
| Tier 2 — Deduplication and similarity | [View Tier 2 Deduplication report](https://nvidia-skills-evaluator.nipun19david.workers.dev/tier2/dev-documentation/report) , [View Tier 2 similarity report](https://nvidia-skills-evaluator.nipun19david.workers.dev/tier2/catalog/similarity)|
| Tier 3 — Live agent evaluation | [View Tier 3 report](https://nvidia-skills-evaluator.nipun19david.workers.dev/tier3/report) |

The dashboard currently contains the published report bundle for the recorded evaluation run. GitHub Actions artifacts are retained separately for 14 days.


## Current evidence at a glance

| Evidence | `dev-documentation` | `github-repository-investigator` |
|---|---|---|
| Tier 1 static-only | Passed; quality 94.0/100 (A) | Passed; quality 92.5/100 (A) |
| Tier 1 LLM-assisted | Passed; rubric 89.1/100 | Passed; rubric 84.5/100 |
| Tier 2 description-level | Passed; no findings | Passed after remediation; no findings |
| Tier 2 full-body | Passed; 35 chunks; no findings | Passed after remediation; 42 chunks; no findings |
| Tier 3 | Full 12-case CI evaluation completed; Skill Lift 0 pp | Dataset not populated; not evaluated in Tier 3 |

The Tier 1 and Tier 2 numbers describe the committed local reports for the evaluated snapshots. The Tier 3 numbers describe a separate CI run and must not be combined into a single score.

## CI behavior

The custom workflow is `.github/workflows/dev-documentation-evaluation.yml`.

| Event | Tier 1 | Tier 2 | Tier 3 |
|---|---:|---:|---:|
| Same-repository pull request matching path filters | Run | Run | Run |
| Fork pull request matching path filters | Run | Skip | Skip |
| Push to `main` matching path filters | Run | Skip | Skip |
| Manual `workflow_dispatch` | Run | Run | Run |

- **Tier 1** is the required static validation gate.
- **Tier 2 and Tier 3** are advisory jobs.
- Tier 2 builds a full-body catalog from both skills but evaluates `dev-documentation` as the target skill.
- Tier 3 evaluates only `dev-documentation`.
- Fork PRs skip jobs requiring secrets. The workflow does not use `pull_request_target`.
- The main-branch push workflow run #8 completed successfully; because of the conditions above, that push run executes Tier 1 while Tier 2 and Tier 3 are skipped.

See [CI details and the Tier 3 run analysis](docs/evaluation-pipeline.md).

## Repository layout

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

Tier 3 CI outputs are retained as GitHub Actions artifacts rather than being committed as ordinary report files.

## Reproducibility principles

1. Record the evaluator version and commit/skill snapshot.
2. Preserve JSON and HTML reports; JSON is the machine-readable evidence.
3. Keep description-level and full-body catalogs separate.
4. Keep baseline and remediation runs in separate output directories.
5. Record provider/model identifiers, thresholds, dataset version, agent runtime, and judge configuration—never credentials.
6. Report smoke tests and full benchmarks distinctly.
7. Interpret findings in context and rerun after remediation.
8. State what was not evaluated. In particular, Tier 3 evidence for `dev-documentation` is not evidence for `github-repository-investigator`.

## Roadmap

This checklist tracks completed work and the remaining steps toward a broader, repeatable skill-evaluation workflow.

### Tier 1 — Validation and quality

- [x] Run static-only validation for both skills.
- [x] Run LLM-assisted rubric evaluation for both skills.
- [x] Review quality scores, validator findings, warnings, and rubric feedback.
- [x] Preserve the JSON and HTML reports for reproducibility.

### Tier 2 — Deduplication and similarity

- [x] Generate a description-level skill catalog.
- [x] Evaluate both skills against the description-level catalog.
- [x] Generate a full-body skill catalog.
- [x] Evaluate both skills against the full-body catalog.
- [x] Review duplicate-content findings in `github-repository-investigator`.
- [x] Remediate repeated README sections and the duplicated introduction.
- [x] Rerun Tier 2 after remediation and verify clean results.
- [x] Preserve reports and catalogs for both comparison modes.

### Tier 3 — Runtime task evaluation

- [x] Define and validate the 12-case `dev-documentation` evaluation dataset.
- [x] Complete a one-case runtime smoke test.
- [x] Execute the full 12-case Tier 3 evaluation in CI.
- [x] Capture paired with-skill and baseline results.
- [x] Review task outcomes, Pass@1, Skill Lift, and execution failures.
- [ ] Fix the Tier 3 sandbox environment so `pytest` is available for DD-003.
- [ ] Rerun the affected case and then rerun the full benchmark to produce a clean comparable result.
- [ ] Investigate why the current run shows 0 percentage-point Skill Lift.
- [ ] Refine the skill and/or evaluation cases based on evidence, then rerun to test whether changes improve outcomes.
- [ ] Define and populate a representative Tier 3 dataset for `github-repository-investigator`.
- [ ] Evaluate `github-repository-investigator` at Tier 3 once its dataset is ready.

**Current interpretation:** the full `dev-documentation` benchmark executed, but the measured Pass@1 was 91.7% both with and without the skill. The experiment therefore has runtime evidence, but has not yet demonstrated that the skill improves agent performance.

### Evaluation CI pipeline

- [x] Inspect NVIDIA SkillEvaluator managed all-tier CI onboarding and preview.
- [x] Implement a custom GitHub Actions workflow scoped to the repository's skills and evaluation configuration.
- [x] Configure Tier 1 as the required static validation gate.
- [x] Configure Tier 2 and Tier 3 as advisory jobs.
- [x] Restrict model-backed jobs to same-repository pull requests and manual dispatch.
- [x] Avoid exposing repository secrets to fork pull requests.
- [x] Configure report/artifact retention for evaluation runs.
- [x] Verify the workflow through actual GitHub Actions runs.
- [x] Preserve the full Tier 3 run as a GitHub Actions artifact and document its results.
- [ ] Revisit which Tier 2 and Tier 3 findings should become merge-blocking gates as the evaluation matures.
- [ ] Extend Tier 3 CI coverage to `github-repository-investigator` after its dataset is ready.

### Longer-term direction

- [ ] Expand the evaluation datasets with representative tasks and meaningful negative/non-trigger cases.
- [ ] Repeat runtime evaluations across controlled skill/model/harness versions to assess result stability.
- [ ] Establish a documented process for comparing baseline and with-skill performance across revisions.
- [ ] Define evidence-based acceptance criteria for deciding when a skill is ready for wider use.

## References

- [NVIDIA SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator)
- [NVIDIA SkillEvaluator documentation](https://docs.nvidia.com/skills/skillevaluator/)
- [Repository User Guide](USER_GUIDE.md)
- [Evaluation Pipeline and CI report](docs/evaluation-pipeline.md)
