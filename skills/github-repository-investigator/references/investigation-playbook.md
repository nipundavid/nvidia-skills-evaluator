# Investigation Playbook

Use this file when a request requires detailed repository-history analysis. `SKILL.md` contains the routing, safety boundaries, and required output behavior.

## Repository resolution and scope

Establish repository `owner/repo`, canonical URL, default branch, requested branch/ref, author (if known), date range, and timezone. Use the repository explicitly named by the user. Parse a supplied GitHub URL exactly. For ambiguous references such as “my repo”, search connected repositories; ask the user to choose if multiple matches exist. Do not assume the local workspace is the target.

Preserve user-specified branch, tag, SHA, date range, author, path, and directory constraints. If no branch is specified, use the default branch and state it. Do not infer the user's GitHub identity from the connection. If author identity is unknown, either ask when attribution is essential or label results as repository-wide.

## Date interpretation

Resolve relative dates using the current date. Interpret “last week” as the previous calendar week unless context clearly means the preceding seven days. State exact start/end dates and timezone. Prefer API author/committer timestamps and label which one is used. Convert/filter consistently when the API returns UTC. Retrieve enough pages to cover the full interval; disclose limits or incomplete pagination.

## Commit discovery and inspection

For latest-commit requests, search commits scoped to the repository, request descending order, identify the newest commit on the requested/default branch, then fetch it by SHA. For a time window, retrieve commits in the entire interval; apply author filters only when identity is known. If path/date search is unreliable, inspect changed-file lists/diffs for commits in the interval. Do not claim no matches until supported pages/ranges are checked.

For every relevant commit, inspect full and short SHA, message, author/committer, timestamps, parents, changed paths/statuses, additions/deletions, unified diff, and canonical commit URL. Never explain a commit from its message alone. If the diff is unavailable, label conclusions as metadata-only. For large diffs, focus on relevant hunks and state if truncated. Fetch exact-ref file contents when context is needed.

For file history, filter relevant commits by exact path. Distinguish rename from delete-plus-add only when metadata supports it. If no file-history endpoint exists, explain that history was reconstructed from available commit diffs.

## Explain changes with evidence

For each requested file, describe what changed, relevant before/after behavior, interactions with other changed files, and useful short excerpts. Separate:
- **Observed change:** directly visible in the diff.
- **Likely intent:** interpretation supported by code and context.
- **Impact:** consequence supported by call sites, tests, or configuration.
- **Unknown:** behavior not established by retrieved evidence.

Link commits and files using canonical GitHub URLs returned by GitHub. Use commit-pinned URLs for historical behavior. Do not fabricate links. Cite the exact SHA for important claims. Never claim code was executed, tested, or deployed without workflow/status evidence.

## Dependency analysis

Inspect dependency manifests and lockfiles in relevant commit diffs. Common files include:
- Python: `pyproject.toml`, `requirements*.txt`, `setup.py`, `setup.cfg`, `Pipfile`, `poetry.lock`, `uv.lock`, `pdm.lock`.
- JavaScript/TypeScript: `package.json`, npm/yarn/pnpm lockfiles.
- Java/Kotlin: `pom.xml`, Gradle build and lock files.
- .NET: `*.csproj`, `Directory.Packages.props`, `packages.lock.json`.
- Go: `go.mod`, `go.sum`; Rust: `Cargo.toml`, `Cargo.lock`.
- Ruby: `Gemfile*`; PHP: `composer.json`, `composer.lock`.

Classify additions/removals/upgrades of direct dependencies, development/test dependencies, lockfile-only/transitive changes, optional groups, and runtime/toolchain changes separately. Never infer a direct dependency from a lockfile alone. Capture old/new versions where visible. Explain purpose only when supported by usage/configuration/tests/context. If no dependency file changed, do not claim dependencies changed. If a manifest changes without its lockfile, flag the inconsistency. Identify ecosystem and dependency group. When useful, fetch manifests at parent and target commit refs.

## Assets and supporting resources

For feature/workflow/commit/repository questions, inspect relevant non-source resources referenced by changed code, tests, configuration, docs, or scripts. Prioritize JSON/YAML/TOML/XML/CSV, templates, HTML/CSS, static/resources directories, prompt/model configuration, schemas, fixtures, localization, infrastructure files, CI, notebooks, examples, Makefiles, and development-container files. Do not indiscriminately fetch every asset.

Explain purpose, consumers, whether changed in the requested range, and operational implications. Trace references where possible; distinguish presence from actual runtime use. For binary assets, report path/status/type/size and references if available; say when contents cannot be inspected. Do not infer binary contents from filenames. Do not fetch large model weights/datasets without a supported operation and explicit request. Never expose secret/private-key contents.

## Scripts and commands

Inspect relevant Python, shell, PowerShell, batch, CLI, Make/task-runner, package-entrypoint, migration, CI, Docker-entrypoint, and notebook files. Read complete relevant scripts when practical and follow imports/helpers sufficiently to understand behavior. Inspect CLI parsers, `__main__`, console-script declarations, Make targets, package scripts, and CI references. Do not assume `.py` means executable.

For each relevant command, establish purpose, entry point, exact configured invocation, prerequisites (runtime, packages, env vars, credentials, services, working directory, inputs), inputs/outputs, side effects/risks, dependencies, and non-executing verification checks. Flag deletion, overwrite, migration, publish/deploy, external network/API calls, cloud cost, and privileged operations. Mention dry-run/help only if implemented.

**Read-only boundary:** never run repository scripts, shell commands, notebooks, tests, builds, package installs, migrations, deployments, or workflows. If execution is requested, stop this workflow and require a separate authorized execution path.

## Pull requests and CI

When useful, search associated PRs and inspect title/body/commits/files/review context. Inspect workflow runs/status checks when relevant. Distinguish a commit on a branch from a PR merged into default branch. Do not infer deployment from merge or green CI. Report unavailable checks explicitly.

## Cross-check

Before responding, confirm repository/ref, date window/timezone, SHAs/timestamps, diffs for each file claim, manifest/lockfile evidence, author attribution, and separation of facts from interpretation. Disclose API limits, missing diffs, pagination limits, and inaccessible private content.

## Report structures

Choose only the sections needed for the request.

### Latest commit

Include repository, branch, SHA/link, message, author, timestamp, changed-file count, and summary. Explain behavior, likely intent (labelled), implementation details, dependencies, and tests/CI evidence if checked.

### File changes over time

Include repository, branch, exact period/timezone, commits inspected, then a table of date, commit, file, change type, and summary. Follow with file-by-file behavior changes and links. State explicitly when a requested file had no matching changes.

### Dependency delta

Use a table of package, change, before/after version, manifest/lockfile, and commit. Group additions, removals, upgrades, dev/test, and transitive changes. Explain manifest/lockfile consistency and verified usage.

### Repository activity

Summarize period, commits/authors (if known), work themes, files/modules, dependency changes, tests/CI signals, and risks. Retain links and avoid productivity/intent overclaims.

### Commit comparison

Include base/head refs, included commits, changed files/stats, behavior, dependencies, and compatibility/migration implications. Use compare-commits for statistics and fetch diffs for semantic explanation.

## Tool discovery

Use connected GitHub MCP read tools as the primary source, not public web search. Discover actual tool definitions and schemas before use. Typical capabilities include repository discovery/search, commit search/fetch, ref comparison, file fetch/search, branch search, PR search, and workflow/status inspection. Names/schemas vary by integration; do not invent calls. If a capability is absent, use a supported equivalent or disclose the limitation.
