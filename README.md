# NVIDIA SkillEvaluator Experiments

An evidence-driven experiment repository evaluating two agent skills with **NVIDIA SkillEvaluator 1.2.1**.

This is an experiment and evidence repository—not a fork or reimplementation of NVIDIA SkillEvaluator. It records the skills, datasets, evaluation commands, reports, CI workflow, findings, remediation, and limitations.

> **Evidence snapshot: 28 November 2026.** Tier 1 and Tier 2 have been run locally for both skills. A full 12-case Tier 3 CI evaluation has completed for `dev-documentation`. The Tier 3 run completed technically, but it did **not** demonstrate incremental skill lift: both arms had a 91.7% Pass@1 rate and the reported Skill Lift was 0 percentage points. One case failed in both arms because `pytest` was unavailable inside the isolated agent sandbox. See the [evaluation pipeline report](docs/evaluation-pipeline.md).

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

## References

- [NVIDIA SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator)
- [NVIDIA SkillEvaluator documentation](https://docs.nvidia.com/skills/skillevaluator/)
- [Repository User Guide](USER_GUIDE.md)
- [Evaluation Pipeline and CI report](docs/evaluation-pipeline.md)
