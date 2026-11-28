# NVIDIA SkillEvaluator Experiments

An evidence-driven experiment repository for evaluating agent skills with **NVIDIA SkillEvaluator**.

This repository records the skills under test, the evaluation setup, the commands used, the reports produced, the issues encountered, and the changes made in response to those findings. The goal is not simply to publish scores; it is to understand what each evaluation tier measures, what it misses, and how to make the evaluation process repeatable.

> **Project status (28 November 2026):** Tier 1 has been run for two skills, with and without LLM-assisted analysis. Tier 2 has been run for both skills, and one detected duplication issue has been fixed and verified by a clean rerun. A full-body inter-skill comparison and Tier 3 execution evaluation remain planned work.

---

## Contents

- [Project scope](#project-scope)
- [Skills under evaluation](#skills-under-evaluation)
- [Evaluation model](#evaluation-model)
- [Environment and configuration](#environment-and-configuration)
- [Tier 1 -- Static quality and LLM-assisted review](#tier-1----static-quality-and-llm-assisted-review)
- [Tier 2 -- Semantic redundancy and skill overlap](#tier-2----semantic-redundancy-and-skill-overlap)
- [Experiment results](#experiment-results)
- [Issues encountered and resolutions](#issues-encountered-and-resolutions)
- [Reproducibility protocol](#reproducibility-protocol)
- [Current limitations](#current-limitations)
- [Roadmap](#roadmap)
- [Repository structure](#repository-structure)
- [References](#references)

## Project scope

This is an experiment and evidence repository. It is **not** the source code for NVIDIA SkillEvaluator and does not attempt to reimplement the evaluator.

The experiment is designed to answer four questions:

1. **Can a skill pass structural, safety, quality, and compatibility checks?**
2. **Does LLM-assisted review add useful evidence beyond static validation?**
3. **Can semantic analysis identify redundant instructions within a skill or overlap between skills?**
4. **Can the evaluation process eventually be made repeatable in CI, with runtime task evidence as well as static checks?**

The distinction between evaluator output and conclusions drawn from it matters throughout this repository. A passing validator is evidence that a particular check passed for a particular skill snapshot and evaluator configuration. It is not proof that the skill is universally safe, correct, or effective.

## Skills under evaluation

Two skills are currently included.

| Skill | Purpose | Operating boundary |
|---|---|---|
| `dev-documentation` | Produces repository-grounded developer documentation: setup guides, architecture and workflow explanations, code walkthroughs, API/interface references, testing guidance, and troubleshooting. | Inspects a repository and creates or updates documentation. It should not modify application code unless separately requested. |
| `github-repository-investigator` | Investigates GitHub commits, diffs, file changes, dependencies, branches, pull requests, CI evidence, and repository history through the connected GitHub integration. | Read-only investigation. It must not execute repository code or perform GitHub write actions. |

The two skills are intentionally related but not interchangeable. Both inspect repositories, but their intended outputs and operating boundaries differ:

- `dev-documentation` turns inspected implementation evidence into durable developer documentation.
- `github-repository-investigator` answers investigative questions using repository and commit evidence.

This distinction is important when interpreting Tier 2 similarity results: shared repository terminology or common inspection steps do not automatically make two skills duplicates.

## Evaluation model

The experiment uses three tiers. Each tier answers a different question.

| Tier | Evaluation question | Evidence produced | Current status |
|---|---|---|---|
| **Tier 1** | Is the skill structurally sound, discoverable, safe enough under configured checks, and compatible with supported harnesses? | Static validators, quality dimensions, and optional LLM rubric/security review. | Run for both skills. |
| **Tier 2** | Does the skill contain redundant content, or overlap semantically with other skills? | Intra-skill deduplication and catalog-based inter-skill similarity. | Run for both skills; one remediation verified. |
| **Tier 3** | Does the skill actually perform representative tasks to an acceptable standard? | Runtime/task execution evidence, task outcomes, and evaluation results. | Not yet completed. |

### What the tiers do not establish

- Tier 1 does not prove that an agent will follow the skill correctly in every conversation.
- Tier 2 does not prove that similar content is harmful; human review is needed to distinguish duplication from intentional shared guidance.
- Tier 3 results, when added, will still be limited to the tasks, harness, model, tools, and evaluation criteria used.
- A tier-level `passed` status and the evaluator's overall publication/evidence status are separate fields. A Tier 2 run can pass while publication remains incomplete because other required evidence has not been supplied.

---

## Environment and configuration

### Tested environment

The recorded experiment was run on macOS in a Python virtual environment named `nvidia-skill-evaluator`.

| Item | Recorded value |
|---|---|
| Operating system | macOS |
| Python environment | `nvidia-skill-evaluator` virtual environment |
| SkillEvaluator CLI | `1.2.1` |
| LLM provider used for successful LLM-assisted runs | OpenAI |
| LLM model recorded in Tier 1/Tier 2 JSON | `gpt-5.4-mini` |
| Skills evaluated | `dev-documentation`, `github-repository-investigator` |

The exact Python patch version, scanner versions, embedding model identifier, and complete machine configuration are not recorded in the published report metadata. They should be captured in future runs rather than inferred.

### Verify the local CLI

Run these commands from the activated environment:

```bash
skillevaluator --version
skillevaluator tier1 --help
skillevaluator tier2 --help
skillevaluator tier2 similarity-check --help
```

The experiment used SkillEvaluator `1.2.1`. CLI options can change between releases, so the installed CLI help should be treated as authoritative for the environment being tested.

### LLM provider configuration

The successful LLM-assisted runs used OpenAI. The environment was configured as follows:

```bash
export SKILL_EVAL_LLM_PROVIDER=openai
export OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
```

The API key must remain local or be supplied through an approved secret manager. Do not commit it, place it in the README, or include it in evaluation artifacts.

The successful reports identify `gpt-5.4-mini` as the model used. Always inspect the generated JSON report for the actual provider and model; do not assume a configured model was used merely because an environment variable was set.

### Static-only versus LLM-assisted Tier 1

The Tier 1 CLI can enable LLM checks automatically when a provider is configured. Therefore, a command without `--no-llm` is not necessarily a static-only run.

Use explicit intent:

```bash
# LLM-assisted run
skillevaluator tier1 ./skills/dev-documentation --llm \
  -o reports/tier1/dev-documentation/with-llm

# Static-only run
skillevaluator tier1 ./skills/dev-documentation --no-llm \
  -o reports/tier1/dev-documentation
```

Repeat with `./skills/github-repository-investigator` to evaluate the second skill.

The original experiment commands omitted `--llm` for the LLM-enabled run because the provider was configured. For reproducibility, the examples above make the intended mode explicit.

---

## Tier 1 -- Static quality and LLM-assisted review

### Static validation

The recorded Tier 1 run used 13 validators:

1. Schema & Repository Governance
2. Semantic Version Validation
3. Security Scan
4. PII Scan
5. License Compliance
6. Code Risk Analysis
7. Secrets Detection
8. Code Integrity & Hygiene
9. Dependency Vulnerability Audit
10. Unicode Smuggling Detection
11. QUALITY
12. SCRIPT_LINT
13. Harness Compatibility

The exact checks performed by each validator depend on the skill contents and the installed evaluator version. A validator can pass while emitting warnings; warnings are not the same as errors or a failed overall validation.

### Static quality dimensions

The SkillEvaluator quality summary in the recorded reports uses four weighted dimensions:

| Dimension | Weight | What it represents |
|---|---:|---|
| Correctness | 35% | Whether the skill's instructions and declared behavior are internally sound. |
| Discoverability | 25% | Whether the skill can be identified and selected for the intended user request. |
| Reliability | 25% | Whether the instructions support dependable, complete behavior and address failure cases. |
| Efficiency | 15% | Whether the skill is appropriately scoped and avoids unnecessary instruction/token overhead. |

The weighted score is:

\[
Q = 0.35C + 0.25D + 0.25R + 0.15E
\]

where `C`, `D`, `R`, and `E` are the dimension scores.

**Important:** the static quality score is not the same as the validator pass/fail status. It is also not a measure of task success or runtime agent performance.

### LLM-assisted stages

With an LLM provider configured and LLM checks enabled, the recorded Tier 1 workflow included:

- Static validation.
- Rubric evaluation of the skill's clarity, scope, examples, workflow, completeness, and error handling.
- LLM-assisted security/finding review and verification.

The rubric score is a separate assessment from the static quality score. The LLM review can add context to static findings, including identifying possible false positives, but it does not replace deterministic checks or establish that a skill is secure.

### Tier 1 results

The following values are taken from the committed Tier 1 JSON reports in this repository. They describe the specific skill snapshots evaluated on 28 November 2026.

| Skill | Run mode | Static quality | LLM rubric | Overall validator status | Validators | Errors | Warnings |
|---|---|---:|---:|---|---:|---:|---:|
| `dev-documentation` | Static only | 94.0 / 100 (A) | Not run | Passed | 13 | 0 | 11 |
| `dev-documentation` | With LLM | 94.0 / 100 (A) | 89.1 / 100 | Passed | 14 | 0 | 20 |
| `github-repository-investigator` | Static only | 92.5 / 100 (A) | Not run | Passed | 13 | 0 | 10 |
| `github-repository-investigator` | With LLM | 92.5 / 100 (A) | 84.5 / 100 | Passed | 14 | 0 | 25 |

The 14th validator in the LLM-enabled reports is `RUBRIC_EVAL`. The extra warnings in LLM-enabled runs include informational/low-severity rubric findings and LLM-related review output; they should not be interpreted as new critical or high-severity defects. Inspect the JSON findings and severities rather than comparing warning totals alone.

### What the Tier 1 results told us

**`dev-documentation`**

- Static quality: 94.0 (Grade A).
- Correctness and reliability scored 100.
- Discoverability scored 85 because the description was flagged for vague wording.
- Efficiency scored 85 because the skill was estimated at approximately 5,111 tokens, slightly above the evaluator's recommended 5,000-token target.
- LLM rubric: 89.1. The rubric judged the workflow and documentation completeness strongly; example variation and concision left room for improvement.

**`github-repository-investigator`**

- Static quality: 92.5 (Grade A).
- Correctness scored 100 and efficiency scored 100.
- Discoverability scored 80 due to vague description wording and the absence of a `## Purpose` section in the evaluated snapshot.
- Reliability scored 90 because the evaluator did not find an explicit error-handling/validation discussion in that snapshot.
- LLM rubric: 84.5. It rated scope and description clarity strongly, while noting opportunities to expand example coverage and make supporting report/playbook details more complete.

The rubric scores are model-generated evaluations under the recorded rubric and model. They are useful qualitative evidence, not objective ground truth.

---

## Tier 2 -- Semantic redundancy and skill overlap

Tier 2 is not another static quality score. It looks for semantically redundant content and similarity between skills.

### Intra-skill deduplication

This evaluates content within a single skill directory.

The recorded `tier2 PATH` workflow extracted content chunks and checked for semantically redundant content. In the experiment, the configured intra-skill threshold was `0.8`.

A candidate similarity is not automatically a confirmed duplicate. The LLM-assisted analysis reviews candidate clusters and classifies whether content is genuinely redundant or has a distinct purpose. The generated report records the findings, confidence, source files, and model details where applicable.

### Inter-skill similarity

This compares one skill with entries in a saved catalog.

The catalog was created from the `./skills` collection, which contained two skills. The recorded description-level comparison used a threshold of `0.75`.

The catalog workflow excludes a skill's own catalog entry when comparing that skill against the remaining entries. In this experiment, each skill was compared against the other skill.

**Description-level and full-body comparisons are different experiments:**

- The default catalog mode compares skill descriptions. This is useful for comparing declared purpose and routing intent.
- `--full-body` embeds full skill file bodies and allows comparison of detailed instructions and workflows.

A description-level pass cannot establish that detailed instructions do not overlap. The full-body comparison is therefore a separate planned check in this experiment.

### Build the description-level catalog

Run from the repository root:

```bash
mkdir -p reports/tier2/catalog

skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --save-catalog reports/tier2/skill-catalog.json \
  -r cli,json,html \
  -o reports/tier2/catalog
```

The recorded catalog report showed:

- 2 skills selected.
- 2 skill entries indexed.
- 0 manifests skipped.
- Catalog saved successfully.
- No inter-skill duplicates detected at threshold `0.75`.

### Evaluate each skill against the catalog

```bash
mkdir -p reports/tier2/dev-documentation
mkdir -p reports/tier2/github-repository-investigator

skillevaluator tier2 ./skills/dev-documentation \
  --catalog reports/tier2/skill-catalog.json \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o reports/tier2/dev-documentation

skillevaluator tier2 ./skills/github-repository-investigator \
  --catalog reports/tier2/skill-catalog.json \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o reports/tier2/github-repository-investigator
```

Thresholds used:

| Option | Value | Purpose |
|---|---:|---|
| `--threshold` | `0.8` | Intra-skill deduplication threshold. |
| `--similarity-threshold` | `0.75` | Inter-skill catalog comparison threshold. |

### Full-body inter-skill comparison

This is the next planned Tier 2 experiment. Build a separate full-body catalog:

```bash
mkdir -p reports/tier2/full-body-catalog

skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --full-body \
  --save-catalog reports/tier2/full-body-skill-catalog.json \
  -r cli,json,html \
  -o reports/tier2/full-body-catalog
```

Then compare each skill against that catalog in full-body mode:

```bash
skillevaluator tier2 ./skills/dev-documentation \
  --catalog reports/tier2/full-body-skill-catalog.json \
  --full-body \
  -o reports/tier2/dev-documentation-full-body

skillevaluator tier2 ./skills/github-repository-investigator \
  --catalog reports/tier2/full-body-skill-catalog.json \
  --full-body \
  -o reports/tier2/github-repository-investigator-full-body
```

Keep the description-level and full-body catalogs separate. Record which catalog produced each report. Do not describe the full-body experiment as completed until its reports have actually been generated and reviewed.

### Tier 2 findings: initial run and remediation

The first Tier 2 evaluation of `github-repository-investigator` found five high-severity duplicate-content findings:

| Duplicate section | Files involved | Evaluator assessment |
|---|---|---|
| Introduction/title | `README.md`, `assets/README.md` (with a related `SKILL.md` chunk also shown) | Duplicate introduction material. |
| Contents | `README.md`, `assets/README.md` | Identical contents list. |
| Install | `README.md`, `assets/README.md` | Identical installation instructions. |
| Trigger examples | `README.md`, `assets/README.md` | Identical trigger examples. |
| Safety | `README.md`, `assets/README.md` | Identical safety section. |

The initial report recorded 47 extracted chunks, 5 high-severity findings, 5 errors, and an overall failed status. The LLM-assisted cluster review used OpenAI `gpt-5.4-mini`; the five duplicate clusters completed without refusals or analysis failures.

The remediation consolidated the repeated README material so the assets README no longer duplicated the primary README.

The subsequent report recorded:

| Metric | Before remediation | After remediation |
|---|---:|---:|
| Files collected | 8 | 7 |
| Chunks extracted | 47 | 42 |
| High-severity findings | 5 | 0 |
| Errors | 5 | 0 |
| Warnings | 0 | 0 |
| Overall Tier 2 status | Failed | Passed |

After remediation:

- Context Deduplication passed with no findings.
- Similarity Check passed.
- The catalog contained two entries; the skill's own entry was excluded from its comparison.
- No inter-skill duplicates were detected at the configured `0.75` threshold.

This is a useful before/after example: Tier 2 identified duplicated documentation, the source was changed, and a subsequent run confirmed that those findings were no longer present.

### Tier 2 publication status

The post-remediation Tier 2 JSON report shows the Tier 2 workflow passing, but its overall `publication_status` remains `incomplete`. The report gives two reasons:

1. Recognized built-in Tier 1 evidence is missing from the publication evidence bundle.
2. Tier 3 does not yet have publication-complete execution evidence.

This is an evidence-bundling/publication status, not a Tier 2 validator failure. Do not report the Tier 2 run itself as failed.

---

## Experiment results

### Current evidence summary

| Evidence | `dev-documentation` | `github-repository-investigator` |
|---|---|---|
| Tier 1 static-only | Passed; 94.0 quality score | Passed; 92.5 quality score |
| Tier 1 with LLM | Passed; 89.1 rubric score | Passed; 84.5 rubric score |
| Tier 2 intra-skill | Passed; no redundant content detected | Initially failed with 5 duplicates; passed after README remediation |
| Tier 2 description-level inter-skill | No duplicates detected | No duplicates detected |
| Tier 2 full-body inter-skill | Planned; not yet evidenced | Planned; not yet evidenced |
| Tier 3 task execution | Not run | Not run |

### Report locations

The committed repository contains Tier 1 JSON and HTML reports at these paths:

```text
reports/
└── tier1/
    ├── dev-documentation/
    │   ├── skillevaluator-tier1.json
    │   ├── skillevaluator-tier1.html
    │   └── with-llm/
    │       ├── skillevaluator-tier1.json
    │       └── skillevaluator-tier1.html
    └── github-repository-investigator/
        ├── skillevaluator-tier1.json
        ├── skillevaluator-tier1.html
        └── with-llm/
            ├── skillevaluator-tier1.json
            └── skillevaluator-tier1.html
```

Tier 2 reports and the generated catalog were produced during the local experiment and supplied for analysis in this conversation. Confirm that they have been committed to the repository before treating them as part of the public report tree.

---

## Issues encountered and resolutions

This section records issues encountered during the experiment. It deliberately avoids assigning a root cause where the available evidence does not establish one.

| Issue | What happened | Resolution / lesson |
|---|---|---|
| External scanner installation / SSL | Scanner setup encountered certificate-verification errors (`unable to get local issuer certificate`) during the earlier setup attempts. | Scanner installation was revisited and Gitleaks and SkillSpector were installed. Preserve scanner versions and installation evidence in future runs. |
| NVIDIA provider attempt | An attempt to run the LLM-assisted evaluation with an NVIDIA provider/API key did not complete successfully. | The successful LLM-assisted runs were performed with OpenAI. The exact NVIDIA provider failure cause is not established in the report data and should not be guessed. |
| LLM checks unexpectedly enabled | Tier 1 defaults to enabling LLM checks when a provider is configured. | Use `--no-llm` to guarantee a static-only run; use `--llm` for an explicitly LLM-assisted run. |
| Duplicate README sections | Tier 2 found five high-severity duplicate sections between the primary README and `assets/README.md`. | Consolidated the README material and reran Tier 2; the rerun reported zero findings. |
| Publication status incomplete | Tier 2 validators passed, but publication evidence was incomplete. | Treat validator results and publication readiness as separate outcomes; Tier 1 evidence recognition and Tier 3 execution evidence still need to be satisfied. |

---

## Reproducibility protocol

For each experiment, preserve the following:

1. **Evaluator version:** capture `skillevaluator --version`.
2. **Skill snapshot:** preserve the exact skill contents or commit SHA evaluated.
3. **Run mode:** record whether `--llm` or `--no-llm` was used.
4. **Provider and model:** record provider and effective model from the report. Never record API keys.
5. **Thresholds:** record intra-skill and inter-skill thresholds.
6. **Catalog mode:** record whether the catalog used descriptions or full bodies.
7. **Artifacts:** preserve JSON and HTML reports; JSON is the machine-readable source for metrics and findings.
8. **Remediation:** never overwrite the baseline report. Write the rerun to a separate directory.
9. **Interpretation:** distinguish evaluator findings from human conclusions and planned work.

If the skill changes between runs, record the change. A score or finding difference cannot be attributed solely to the evaluator or model if the evaluated skill snapshot also changed.

### Suggested run naming

Use separate directories for baseline and remediation runs, for example:

```text
reports/
├── tier1/
│   └── ...
└── tier2/
    ├── baseline/
    ├── after-readme-fix/
    ├── catalog/
    └── full-body-catalog/
```

Do not reuse an output directory if doing so would overwrite the evidence from an earlier run.

---

## Current limitations

- The experiment currently covers only two skills. Results should not be generalized to a large skill ecosystem.
- The Tier 1 scores and LLM rubric scores apply to the exact skill snapshots and evaluator configuration used on 28 November 2026.
- The recorded Tier 2 inter-skill result is description-level. The full-body comparison remains to be run.
- Similarity thresholds are experiment settings, not universal definitions of duplication.
- LLM rubric and contextual security findings are model-assisted judgements and require human interpretation.
- The exact NVIDIA provider failure cause, exact scanner versions, Python patch version, and embedding model identifier are not captured in the current report metadata.
- Tier 3 task-performance evidence and a CI evaluation pipeline have not yet been completed.
- A successful evaluation does not prove that a skill is safe or effective in every model, agent harness, repository, or user scenario.

## Roadmap

### Tier 2 completion

- [ ] Generate a full-body skill catalog.
- [ ] Evaluate both skills against the full-body catalog.
- [ ] Review any cross-skill findings and classify them as intentional overlap, related-but-distinct guidance, or duplication.
- [ ] Preserve baseline and full-body reports separately.

### Tier 3

- [ ] Define representative tasks for each skill.
- [ ] Define task-level success criteria and scoring rubrics before execution.
- [ ] Run tasks in a controlled harness and capture tool calls, outputs, failures, and completion evidence.
- [ ] Compare results across runs and document limitations.

### Evaluation CI pipeline

- [ ] Establish a reproducible evaluation command/configuration.
- [ ] Run Tier 1 and Tier 2 when a skill changes.
- [ ] Retain JSON/HTML artifacts and compare results against the previous baseline.
- [ ] Define which findings block a merge and which are advisory.
- [ ] Add Tier 3 execution when the task harness and test set are stable.

---

## Repository structure

The current source and committed Tier 1 evidence are organized as follows:

```text
.
├── skills/
│   ├── dev-documentation/
│   │   └── SKILL.md
│   └── github-repository-investigator/
│       ├── SKILL.md
│       ├── README.md
│       ├── references/
│       │   └── investigation-playbook.md
│       └── assets/
│           ├── README.md
│           └── *-template.md
├── reports/
│   └── tier1/
│       ├── dev-documentation/
│       │   ├── skillevaluator-tier1.json
│       │   ├── skillevaluator-tier1.html
│       │   └── with-llm/
│       └── github-repository-investigator/
│           ├── skillevaluator-tier1.json
│           ├── skillevaluator-tier1.html
│           └── with-llm/
└── .gitignore
```

The `.gitignore` excludes local virtual environments, `.env` files, caches, and selected generated artifacts. Review it before adding new report directories so that intended evidence is not accidentally excluded.

## References

- [NVIDIA SkillEvaluator repository](https://github.com/NVIDIA/SkillEvaluator)
- [NVIDIA SkillEvaluator documentation](https://docs.nvidia.com/skills/skillevaluator/)
- The `skills/` directory contains the actual skill definitions evaluated in this experiment.
- The `reports/` directory contains the committed machine-readable and HTML Tier 1 reports. Local Tier 2 reports should be added there when ready to publish.
