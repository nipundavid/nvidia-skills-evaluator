# NVIDIA SkillEvaluator Experiments

An evidence-driven experiment repository for evaluating agent skills with **NVIDIA SkillEvaluator**.

This repository records the skills under test, evaluation setup, commands, reports, issues encountered, and remediation. The goal is not simply to publish scores; it is to understand what each evaluation tier measures, what it misses, and how to make evaluation repeatable.

> **Project status (28 November 2026):** Tier 1 has been run for both skills, with and without LLM-assisted analysis. Tier 2 description-level and full-body evaluations have been completed for both skills. A full-body scan exposed an additional duplicate introduction in `github-repository-investigator`; it was consolidated and the rerun passed with zero findings. For `dev-documentation`, Tier 3 dataset validation has passed and a one-case smoke test has completed. A full Tier 3 benchmark remains outstanding.

## Contents

- [Project scope](#project-scope)
- [Skills under evaluation](#skills-under-evaluation)
- [Evaluation model](#evaluation-model)
- [Environment and configuration](#environment-and-configuration)
- [User guide](USER_GUIDE.md)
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

A passing validator is evidence that a particular check passed for a particular skill snapshot and evaluator configuration. It is not proof that the skill is universally safe, correct, or effective.

## Skills under evaluation

| Skill | Purpose | Operating boundary |
|---|---|---|
| `dev-documentation` | Produces repository-grounded developer documentation: setup guides, architecture and workflow explanations, code walkthroughs, API/interface references, testing guidance, and troubleshooting. | Inspects a repository and creates or updates documentation. It should not modify application code unless separately requested. |
| `github-repository-investigator` | Investigates GitHub commits, diffs, file changes, dependencies, branches, pull requests, CI evidence, and repository history through the connected GitHub integration. | Read-only investigation. It must not execute repository code or perform GitHub write actions. |

The two skills are related but not interchangeable. `dev-documentation` turns implementation evidence into durable developer documentation; `github-repository-investigator` answers investigative questions using repository and commit evidence.

## Evaluation model

The experiment uses three tiers. Each tier answers a different question.

| Tier | Evaluation question | Evidence produced | Current status |
|---|---|---|---|
| **Tier 1** | Is the skill structurally sound, discoverable, safe enough under configured checks, and compatible with supported harnesses? | Static validators, quality dimensions, and optional LLM rubric/security review. | Run for both skills. |
| **Tier 2** | Does the skill contain redundant content, or overlap semantically with other skills? | Intra-skill deduplication and catalog-based inter-skill similarity. | Run for both skills in description-level and full-body modes; remediation verified. |
| **Tier 3** | Does the skill actually perform representative tasks to an acceptable standard? | Runtime/task execution evidence, task outcomes, and evaluation results. | `dev-documentation`: dataset validation passed and one-case smoke test completed; full benchmark outstanding. `github-repository-investigator`: dataset not yet populated. |

### What the tiers do not establish

- Tier 1 does not prove that an agent will follow the skill correctly in every conversation.
- Tier 2 does not prove that similar content is harmful; human review is needed to distinguish duplication from intentional shared guidance.
- Tier 3 results will be limited to the tasks, harness, model, tools, and evaluation criteria used.
- A tier-level `passed` status and the evaluator's overall publication/evidence status are separate fields. A Tier 2 run can pass while publication remains incomplete because other required evidence has not been supplied.

---

## Environment and configuration

### Tested environment

| Item | Recorded value |
|---|---|
| Operating system | macOS |
| Python environment | `nvidia-skill-evaluator` virtual environment |
| SkillEvaluator CLI | `1.2.1` |
| LLM provider used for successful LLM-assisted runs | OpenAI |
| LLM model recorded in reports | `gpt-5.4-mini` |
| Skills evaluated | `dev-documentation`, `github-repository-investigator` |

The exact Python patch version, scanner versions, embedding model identifier, and complete machine configuration are not recorded in the published report metadata. Capture them in future runs rather than inferring them.

### Verify the local CLI

Run these commands from the activated environment:

```bash
skillevaluator --version
skillevaluator tier1 --help
skillevaluator tier2 --help
skillevaluator tier2 similarity-check --help
```

The experiment used SkillEvaluator `1.2.1`. CLI options can change between releases, so the installed CLI help is authoritative for the environment being tested.

### LLM provider configuration

The successful LLM-assisted runs used OpenAI:

```bash
export SKILL_EVAL_LLM_PROVIDER=openai
export OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
```

Keep the API key local or use an approved secret manager. Do not commit it or include it in evaluation artifacts.

The successful reports identify `gpt-5.4-mini` as the model used. Inspect each generated JSON report for the actual provider and model; do not assume a configured model was used merely because an environment variable was set.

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

The original experiment commands omitted `--llm` for the LLM-enabled run because the provider was configured. These examples make the intended mode explicit.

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

The exact checks depend on the skill contents and installed evaluator version. A validator can pass while emitting warnings; warnings are not the same as errors or a failed overall validation.

### Static quality dimensions

The recorded Tier 1 quality summary uses four weighted dimensions:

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

The static quality score is not the same as validator pass/fail status. It is also not a measure of task success or runtime agent performance.

### LLM-assisted stages

With an LLM provider configured and LLM checks enabled, the recorded workflow included:

- Static validation.
- Rubric evaluation of clarity, scope, examples, workflow, completeness, and error handling.
- LLM-assisted security/finding review and verification.

The rubric score is separate from the static quality score. LLM review can add context to static findings, including identifying possible false positives, but it does not replace deterministic checks or establish that a skill is secure.

### Tier 1 results

The following values are taken from the committed Tier 1 JSON reports. They describe the specific skill snapshots evaluated on 28 November 2026.

| Skill | Run mode | Static quality | LLM rubric | Overall validator status | Validators | Errors | Warnings |
|---|---|---:|---:|---|---:|---:|---:|
| `dev-documentation` | Static only | 94.0 / 100 (A) | Not run | Passed | 13 | 0 | 11 |
| `dev-documentation` | With LLM | 94.0 / 100 (A) | 89.1 / 100 | Passed | 14 | 0 | 20 |
| `github-repository-investigator` | Static only | 92.5 / 100 (A) | Not run | Passed | 13 | 0 | 10 |
| `github-repository-investigator` | With LLM | 92.5 / 100 (A) | 84.5 / 100 | Passed | 14 | 0 | 25 |

The 14th validator in the LLM-enabled reports is `RUBRIC_EVAL`. Extra warnings in LLM-enabled runs include informational/low-severity rubric findings and LLM-related review output; they should not be interpreted as new critical or high-severity defects. Inspect JSON findings and severities rather than comparing warning totals alone.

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

Tier 2 evaluates redundancy at two levels:

1. **Within a skill:** Context Deduplication checks for repeated or semantically redundant content across the files collected from one skill.
2. **Across skills:** Similarity Check compares a skill against the other entries in a catalog.

These are separate questions. A skill can contain repeated instructions internally even when its purpose is distinct from every other skill. Conversely, two skills can have different internal content but still cover similar purposes or workflows.

### The two comparison modes

The catalog can represent each skill in two ways:

| Mode | What is compared | What it helps answer |
|---|---|---|
| Description-level (default) | Skill descriptions | Do the declared purposes and routing descriptions overlap? |
| Full-body (`--full-body`) | Full skill bodies/content included in the catalog | Do the actual instructions and workflows overlap, even when descriptions look different? |

Full-body is **not a separate evaluation tier or a third validator**. It is a deeper content mode for the catalog-based Similarity Check. Tier 2 still runs Context Deduplication and Similarity Check.

Use description-level comparison as a lightweight catalog screen. Use full-body comparison when you want to inspect overlap in detailed instructions and supporting skill content. Full-body examines more content and can reveal overlaps that descriptions cannot show, but it can also produce more candidates requiring human review. A similarity finding is not automatically harmful duplication: shared safety rules or common procedures may be intentional.

### Intra-skill deduplication

This evaluates content within a single skill directory. The recorded intra-skill threshold was `0.8`.

The evaluator collects files, extracts content chunks, and checks for redundant content. LLM-assisted analysis can classify candidate clusters and record its reasoning, confidence, source files, and model details. Review findings in context before removing content; similar wording can serve different purposes.

### Inter-skill similarity

This compares one skill with the other entries in a saved catalog. The experiment used two skills and an inter-skill threshold of `0.75`.

The catalog workflow excludes a skill's own entry when comparing that skill against the remaining entries. Therefore, each of the two skills was compared against the other skill, not against itself.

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

- 2 skills selected and indexed.
- 0 manifests skipped.
- Catalog saved successfully.
- No inter-skill duplicates detected at threshold `0.75`.

### Evaluate each skill against the description-level catalog

```bash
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

### Build the full-body catalog

Keep this catalog separate from the description-level catalog so that each run has a clear, reproducible input.

```bash
mkdir -p reports/tier2/full-body-catalog

skillevaluator tier2 similarity-check ./skills \
  --type skill \
  --full-body \
  --save-catalog reports/tier2/full-body-skill-catalog.json \
  -r cli,json,html \
  -o reports/tier2/full-body-catalog
```

The committed full-body catalog report recorded 2 skills selected, 2 indexed, 0 manifests skipped, and no inter-skill duplicates at threshold `0.75`.

### Evaluate each skill against the full-body catalog

```bash
skillevaluator tier2 ./skills/dev-documentation \
  --catalog reports/tier2/full-body-skill-catalog.json \
  --full-body \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o reports/tier2/dev-documentation-full-body

skillevaluator tier2 ./skills/github-repository-investigator \
  --catalog reports/tier2/full-body-skill-catalog.json \
  --full-body \
  --threshold 0.8 \
  --similarity-threshold 0.75 \
  -o reports/tier2/github-repository-investigator-full-body
```

### Tier 2 results

All four per-skill Tier 2 runs currently committed to the repository passed:

| Skill | Catalog mode | Context Deduplication | Similarity Check | Findings | Overall Tier 2 |
|---|---|---|---|---:|---|
| `dev-documentation` | Description-level | Passed | Passed | 0 | Passed |
| `github-repository-investigator` | Description-level | Passed after remediation | Passed | 0 | Passed |
| `dev-documentation` | Full-body | Passed; 35 chunks | Passed | 0 | Passed |
| `github-repository-investigator` | Full-body | Passed; 42 chunks | Passed | 0 | Passed |

The full-body catalog comparison excluded each skill's own catalog entry and compared it against the other skill. No inter-skill duplicates were detected at threshold `0.75`.

### Findings and remediation history

Tier 2 surfaced two rounds of redundant content in `github-repository-investigator`:

**1. Repeated package README sections**

The initial intra-skill run reported five high-severity duplicate sections between the primary package README and `assets/README.md`: introduction/title, contents, install instructions, trigger examples, and safety. The report recorded 47 chunks, 5 high-severity findings, and 5 errors.

The repeated material was consolidated. The subsequent run collected 7 files, extracted 42 chunks, and reported zero findings and zero errors.

**2. Repeated introductory description in the full-body run**

A subsequent full-body Tier 2 run identified another high-severity overlap between:

- `SKILL.md`, lines 15–18 (`## Instructions`).
- `assets/README.md`, lines 1–4 (the package introduction).

The evaluator's assessment was that both passages described the same read-only GitHub investigation workflow. The remediation changed the assets README opening to a package overview and retained the more specific evidence-first operational instruction in `SKILL.md`.

The full-body rerun then passed:

- Context Deduplication: passed; no redundant content detected.
- Similarity Check: passed; no duplicates detected against the other catalog entry.
- Total findings: 0.
- Errors and warnings: 0.

This sequence demonstrates why both comparison modes are useful: the description-level catalog helps compare declared skill purposes, while full-body evaluation can expose redundancy in detailed content. The remediation was followed by a clean rerun rather than treating the initial finding as resolved merely because the text was edited.

### Tier 2 validator status versus publication status

The committed Tier 2 reports show `overall_status: passed` for both skills in both modes. Their `publication_status` is still `incomplete`.

The reports identify missing recognized built-in Tier 1 publication evidence and the absence of publication-complete Tier 3 execution evidence. This does **not** mean the Tier 2 validators failed. Keep validator status and overall publication readiness separate when reporting results.

---

## Experiment results

### Current evidence summary

| Evidence | `dev-documentation` | `github-repository-investigator` |
|---|---|---|
| Tier 1 static-only | Passed; 94.0 quality score | Passed; 92.5 quality score |
| Tier 1 with LLM | Passed; 89.1 rubric score | Passed; 84.5 rubric score |
| Tier 2 description-level | Passed; no findings | Passed after README remediation; no findings |
| Tier 2 full-body | Passed; no findings | Passed after package README introduction fix; no findings |
| Tier 3 task execution | Dataset validation passed and one-case smoke test completed; full benchmark outstanding | Dataset not yet populated |

### Report locations

The committed repository contains Tier 1 and Tier 2 JSON/HTML reports and both catalogs.

```text
reports/
├── tier1/
│   ├── dev-documentation/
│   │   ├── skillevaluator-tier1.json
│   │   ├── skillevaluator-tier1.html
│   │   └── with-llm/
│   │       ├── skillevaluator-tier1.json
│   │       └── skillevaluator-tier1.html
│   └── github-repository-investigator/
│       ├── skillevaluator-tier1.json
│       ├── skillevaluator-tier1.html
│       └── with-llm/
│           ├── skillevaluator-tier1.json
│           └── skillevaluator-tier1.html
└── tier2/
    ├── catalog/
    │   ├── skillevaluator-similarity.json
    │   └── skillevaluator-similarity.html
    ├── skill-catalog.json
    ├── dev-documentation/
    │   ├── skillevaluator-tier2.json
    │   └── skillevaluator-tier2.html
    ├── github-repository-investigator/
    │   ├── skillevaluator-tier2.json
    │   └── skillevaluator-tier2.html
    ├── full-body-catalog/
    │   ├── skillevaluator-similarity.json
    │   └── skillevaluator-similarity.html
    ├── full-body-skill-catalog.json
    ├── dev-documentation-full-body/
    │   ├── skillevaluator-tier2.json
    │   └── skillevaluator-tier2.html
    └── github-repository-investigator-full-body/
        ├── skillevaluator-tier2.json
        └── skillevaluator-tier2.html
```

The JSON reports are the machine-readable source for metrics and findings. The HTML reports provide a human-readable view of the same runs. Keep the description-level and full-body catalogs separate and preserve the baseline and remediation evidence.

---

## Issues encountered and resolutions

This section records issues encountered during the experiment. It deliberately avoids assigning a root cause where the available evidence does not establish one.

| Issue | What happened | Resolution / lesson |
|---|---|---|
| External scanner installation / SSL | Scanner setup encountered certificate-verification errors (`unable to get local issuer certificate`) during earlier setup attempts. | Scanner installation was revisited and Gitleaks and SkillSpector were installed. Preserve scanner versions and installation evidence in future runs. |
| NVIDIA provider attempt | An attempt to run the LLM-assisted evaluation with an NVIDIA provider/API key did not complete successfully. | The successful LLM-assisted runs were performed with OpenAI. The exact NVIDIA provider failure cause is not established in the report data and should not be guessed. |
| LLM checks unexpectedly enabled | Tier 1 defaults to enabling LLM checks when a provider is configured. | Use `--no-llm` to guarantee a static-only run; use `--llm` for an explicitly LLM-assisted run. |
| Repeated README sections | The initial Tier 2 run found five repeated sections between the primary skill README and `assets/README.md`. | Consolidated the repeated material and reran Tier 2; the rerun reported zero findings. |
| Duplicate introduction in full-body scan | Full-body Tier 2 found an introductory description repeated between `SKILL.md` and `assets/README.md`. | Replaced the assets README introduction with a package overview while retaining the operational evidence-first instruction in `SKILL.md`. Full-body rerun passed with zero findings. |
| Publication status incomplete | Tier 2 validators passed, but publication evidence remained incomplete. | Treat validator results and publication readiness as separate outcomes. Recognized Tier 1 evidence and Tier 3 execution evidence are still required for publication completeness. |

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

Do not reuse an output directory if doing so would overwrite evidence from an earlier run.

---

## Current limitations

- The experiment currently covers only two skills. Results should not be generalized to a large skill ecosystem.
- Tier 1 scores and LLM rubric scores apply to the exact skill snapshots and evaluator configuration used on 28 November 2026.
- Tier 2 description-level and full-body runs both passed for the two current skills. This does not establish that all forms of semantic overlap will be detected.
- Similarity thresholds are experiment settings, not universal definitions of duplication.
- Full-body comparison examines more content than description-level comparison, but findings still require human interpretation. Similarity does not automatically mean harmful duplication.
- LLM rubric and contextual security findings are model-assisted judgements and require human interpretation.
- The exact NVIDIA provider failure cause, exact scanner versions, Python patch version, and embedding model identifier are not captured in the current report metadata.
- A full Tier 3 benchmark and a verified CI evaluation pipeline have not yet been completed.
- A successful evaluation does not prove that a skill is safe or effective in every model, agent harness, repository, or user scenario.

## Roadmap

### Tier 2

- [x] Generate a description-level skill catalog.
- [x] Evaluate both skills against the description-level catalog.
- [x] Generate a full-body skill catalog.
- [x] Evaluate both skills against the full-body catalog.
- [x] Review duplicate-content findings, remediate the repeated README material, and verify the fixes with clean reruns.
- [x] Preserve JSON/HTML reports and catalogs separately for both modes.

### Tier 3

- [x] Validate the `dev-documentation` native evaluation dataset.
- [x] Complete a one-case runtime smoke test for `dev-documentation`.
- [ ] Run the full `dev-documentation` dataset.
- [ ] Define/complete representative tasks for `github-repository-investigator`.
- [ ] Run tasks in a controlled runtime and capture tool calls, outputs, failures, and completion evidence.
- [ ] Compare results across runs and document limitations.

### Evaluation CI pipeline

- [x] Inspect NVIDIA SkillEvaluator managed all-tier CI onboarding and preview.
- [x] Confirm that the managed all-tier setup selects the `skills` collection, which currently contains both skills.
- [ ] Add a custom GitHub Actions workflow scoped only to `skills/dev-documentation`.
- [ ] Run Tier 1, Tier 2, and Tier 3 through the workflow with appropriate credentials and runtime configuration.
- [ ] Verify the workflow through an actual GitHub Actions run.
- [ ] Retain evaluation artifacts and define which findings block a merge and which are advisory.
- [ ] Add `github-repository-investigator` after its Tier 3 dataset is ready.

---

## Repository structure

The source skills and committed evaluation evidence are organized as follows:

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
│   ├── tier1/
│   │   ├── dev-documentation/
│   │   └── github-repository-investigator/
│   └── tier2/
│       ├── catalog/
│       ├── dev-documentation/
│       ├── github-repository-investigator/
│       ├── full-body-catalog/
│       ├── dev-documentation-full-body/
│       ├── github-repository-investigator-full-body/
│       ├── skill-catalog.json
│       └── full-body-skill-catalog.json
└── .gitignore
```

The `.gitignore` excludes local virtual environments, `.env` files, caches, and selected generated artifacts. Review it before adding new report directories so that intended evidence is not accidentally excluded.

## References

- [NVIDIA SkillEvaluator repository](https://github.com/NVIDIA/SkillEvaluator)
- [NVIDIA SkillEvaluator documentation](https://docs.nvidia.com/skills/skillevaluator/)
- The `skills/` directory contains the actual skill definitions evaluated in this experiment.
- The `reports/` directory contains the committed machine-readable and HTML Tier 1/Tier 2 reports and catalogs.


