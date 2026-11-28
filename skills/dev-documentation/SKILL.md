---
name: dev-documentation
description: Use when creating or updating repository-grounded developer docs, setup guides, architecture diagrams, or code walkthroughs. Do NOT use for general coding help.
metadata:
  author: Nipun David
  tags:
    - documentation
    - developer-tools
    - architecture
    - onboarding
---

# Developer Documentation Skill

## Purpose

Create practical, maintainable developer documentation from the actual source code and project configuration. The output should help a developer understand the system, set it up locally, run it, trace its important workflows, and safely make changes.

Documentation must be evidence-based. Inspect the repository before writing. Do not invent commands, environment variables, endpoints, dependencies, architecture, or behavior.

## When to trigger

Trigger this skill when the user asks to:

-   Create or update `README.md`, `DEVELOPMENT.md`, `CONTRIBUTING.md`, or developer onboarding documentation.
-   Explain how a repository works for a new developer.
-   Document prerequisites, local setup, configuration, execution, testing, or deployment.
-   Produce architecture documentation, functional flows, sequence diagrams, or technical handover material.
-   Generate documentation for a specific service, module, feature, or workflow.

If the user names a particular component or workflow, scope the documentation to it. Otherwise, document the repository as a whole.

## Instructions

1.  **Inspect before documenting.** Explore the repository structure and read the relevant source, configuration, tests, scripts, and existing documentation.
2.  **Prefer evidence over assumptions.** Every technical statement must be supported by inspected repository content or explicitly identified as an assumption.
3.  **Preserve existing conventions.** Follow the project's current package manager, framework, naming, command style, and documentation conventions.
4.  **Be precise about commands.** Include commands only when verified from project files or clearly label them as suggested commands.
5.  **Explain the real implementation.** Describe actual entry points, function calls, data transformations, external dependencies, persistence, and error paths.
6.  **Do not dump the repository.** Select critical code excerpts that explain the design and functional flow. Keep excerpts short and include file paths and symbol names.
7.  **Make diagrams consistent with code.** Mermaid diagrams must represent observed behavior, not an idealized architecture.
8.  **Call out gaps.** If a required detail cannot be established, write `Not found in the inspected repository` and identify what needs confirmation.
9.  **Do not expose secrets.** Never reproduce secret values, credentials, tokens, private keys, or sensitive data found in configuration or source files. Document variable names and how to obtain values safely.
10. **Do not modify application code.** This skill creates or updates documentation only, unless the user separately requests code changes.

## Repository inspection workflow

Perform these steps in order. Adapt the depth to the requested scope.

### 1. Establish the scope

Identify: - Repository or project name. - Requested documentation scope: whole project, service, module, feature, or workflow. - Intended reader: new developer, contributor, maintainer, or technical reviewer. - Existing documentation that should be updated rather than duplicated.

If the scope is ambiguous and materially changes the result, ask one concise clarification. Otherwise, use sensible defaults and state them.

### 2. Inspect the repository

Inspect, as applicable:

-   Top-level directory tree.
-   `README`, contribution guides, architecture documents, and existing developer docs.
-   Dependency manifests and lockfiles, such as `pyproject.toml`, `requirements*.txt`, `Pipfile`, `package.json`, `pnpm-lock.yaml`, `poetry.lock`, `Cargo.toml`, `go.mod`, or equivalent.
-   Runtime and tool version files, such as `.python-version`, `.nvmrc`, `.node-version`, `runtime.txt`, or tool-version configuration.
-   Environment templates such as `.env.example` (never expose actual secret values).
-   Container and infrastructure files, such as `Dockerfile`, Compose files, Kubernetes manifests, Terraform, or deployment scripts.
-   Application entry points, routers, CLI commands, workers, scheduled jobs, and event handlers.
-   Core business logic, service classes, repositories, adapters, and integrations.
-   Database models, schemas, migrations, and seed scripts.
-   Tests, fixtures, mocks, and test configuration.
-   CI workflows, linting, formatting, type-checking, and build configuration.
-   Logging, monitoring, tracing, authentication, authorization, and error handling.

Do not assume every category exists. Only document what is present and relevant.

### 3. Trace the functional flow

For each important workflow:

1.  Find its entry point (API route, CLI, UI action, event, scheduled task, or message consumer).
2.  Follow the call chain into the application/service layer.
3.  Identify important transformations and validation.
4.  Identify data stores, caches, queues, files, and external services.
5.  Identify success responses or outputs.
6.  Identify meaningful failure paths, retries, timeouts, and exception handling.
7.  Confirm the flow against tests where possible.

Use actual file paths and symbol names. Distinguish synchronous calls from asynchronous messaging or background work.

### 4. Verify setup and operational commands

Derive setup and execution commands from manifests, scripts, CI configuration, Docker files, and existing docs.

Check: - Required language/runtime versions. - Required system tools and services. - Dependency installation command. - Configuration and environment variables. - Database or infrastructure initialization. - Local run command. - Test, lint, format, type-check, and build commands. - Optional container-based setup.

If a command cannot be verified, label it `Suggested — verify for this project` rather than presenting it as fact.

### 5. Draft and validate the documentation

Create documentation using the output structure below. Then cross-check every command, path, environment variable, endpoint, code symbol, and diagram participant against the repository.

If updating an existing document, preserve accurate content and conventions, remove contradictions, and avoid creating duplicate documentation.

------------------------------------------------------------------------

## Required documentation structure

Use the following sections when relevant. Omit a section only when it genuinely does not apply; do not invent content to fill it.

# \[Project / Component Name\] --- Developer Guide

## 1. Overview

Explain: - What the project does. - The problem it solves. - Its main capabilities. - The scope of this guide.

Keep this concise and implementation-oriented.

## 2. Architecture at a glance

Describe the major components and their responsibilities.

Include a Mermaid architecture diagram when the repository has enough evidence to support one:

``` mermaid
flowchart TD
    A[Client or Trigger] --> B[Application Entry Point]
    B --> C[Core Service]
    C --> D[(Data Store)]
    C --> E[External Dependency]
```

Replace all illustrative nodes with real components. Do not leave this sample diagram unchanged.

## 3. Prerequisites

Use a table:

| Requirement | Version / details | Why it is needed | Evidence |
|---|---|---|---|
| Runtime | Verified version or range | Runs the application | Manifest or version file |
| Package manager | Verified tool | Installs dependencies | Lockfile or manifest |
| External service | Only if required | Runtime dependency | Configuration or code |

Include required software and versions, accounts or permissions, local services (database, cache, queue, etc.), and optional development tools.

Clearly distinguish **required** from **optional** prerequisites. If a version is not pinned or discoverable, say so.

## 4. Repository layout

Show a concise directory tree containing only meaningful folders and files.

Explain the responsibility of each important directory and key entry-point file. Do not list every file.

## 5. Local setup guide

Write numbered, copy-pasteable steps:

1.  Clone or obtain the repository (include a command only if appropriate and known).
2.  Select and verify the required runtime.
3.  Create and activate a virtual environment or equivalent, if applicable.
4.  Install dependencies using the project's actual package manager.
5.  Configure environment variables.
6.  Start required supporting services.
7.  Initialize databases, migrations, or seed data if applicable.
8.  Start the application.
9.  Verify that it is running.

For every command: - Use the correct shell syntax for the project's documented environment. - Explain briefly what it does. - State the expected result or a verification step. - Never use placeholder commands that look executable without marking them clearly.

### Configuration

Include a table:

| Variable | Required? | Purpose | Example / source |
|---|---|---|---|

Document variable names, defaults, and safe non-secret examples only. For secrets, explain how to obtain and supply them without showing real values. If no environment variables are used, say so.

## 6. How to run the project

Document verified commands for: - Development mode. - Production-like local mode, if supported. - Background workers or dependent processes. - Build or packaging.

Explain ports, URLs, CLI arguments, and startup dependencies only when confirmed.

## 7. Functional flow

Choose the most important user-facing or system workflow and explain it step by step.

Include a Mermaid sequence diagram based on the actual call chain. Use participants that map to real modules or systems, and show important requests, returns, persistence, and error branches.

Example structure (replace with verified behavior):

``` mermaid
sequenceDiagram
    autonumber
    actor User
    participant API as API Layer
    participant Service as Application Service
    participant Store as Data Store
    participant External as External Service

    User->>API: Submit request
    API->>Service: Validate and delegate
    Service->>Store: Read or write data
    Store-->>Service: Result
    Service->>External: Perform external operation
    External-->>Service: Response
    Service-->>API: Outcome
    API-->>User: Response
```

If the project has multiple important workflows, provide a separate diagram for each rather than combining unrelated flows into one unreadable diagram.

After each diagram, explain: - Trigger / entry point. - Main processing steps. - Data passed between components. - Persistence or external side effects. - Success outcome. - Important failure or retry behavior.

## 8. Critical code walkthrough

Select approximately 3--8 high-value code excerpts, depending on project size. Prioritize:

-   Application entry point.
-   Main route, handler, CLI, or event consumer.
-   Core orchestration or business logic.
-   Important model/schema or interface.
-   Persistence or external integration.
-   Error handling, retry, or validation logic.

For each excerpt, include: - **File:** repository-relative path. - **Symbol:** function, class, or method name. - **Purpose:** what it is responsible for. - **Why it matters:** how it fits into the overall flow. - **Code:** a short, accurate excerpt copied from the implementation.

Use fenced code blocks with the correct language identifier. Do not fabricate, silently simplify, or combine code from different files into a snippet presented as original source. Use ellipses only to omit irrelevant lines, and make omissions clear.

## 9. API / interface reference

Include only interfaces that exist: - HTTP method and route, request/response schema, and authentication requirements. - CLI commands and arguments. - Events, messages, queue names, or scheduled jobs. - Public Python/TypeScript/etc. interfaces or important contracts.

Use concise tables where helpful. Never infer an endpoint from a function name alone.

## 10. Data model and persistence

Explain: - Important entities, tables, collections, or schemas. - Relationships and ownership. - Where data is read and written. - Migration and seed-data process. - Retention or lifecycle behavior, if visible in code.

Include a Mermaid ER diagram only when relationships are sufficiently clear from models or schema definitions.

## 11. Testing and quality checks

Document verified commands for: - Unit tests. - Integration tests. - End-to-end tests. - Linting and formatting. - Type checking. - Build or static analysis.

Explain test layout, fixtures, mocks, and any required services. Include a quick smoke-test procedure and expected outcome where possible.

## 12. Troubleshooting

Create a practical table:

| Symptom / error | Likely cause supported by evidence | Resolution / diagnostic |
|---|---|---|

Prioritize setup failures, missing configuration, dependency issues, service connectivity, migrations, common runtime errors, and test failures. Do not invent project-specific errors.

## 13. Security and operational notes

Document relevant implementation details such as: - Authentication and authorization. - Secret handling. - Input validation. - PII or sensitive-data handling. - Logging and redaction. - Rate limits, retries, and timeouts. - External service dependencies.

Do not claim a control exists unless it is visible in the implementation or configuration. Note gaps that need owner confirmation.

## 14. Extending the project

Explain where a developer should make changes to: - Add a new feature or endpoint. - Add a new integration. - Change business logic. - Add or modify persistence. - Add tests. - Update configuration.

Base the guidance on actual extension points and conventions.

## 15. Known limitations and open questions

Separate: - Confirmed limitations visible in the code. - Missing documentation or unclear behavior. - Questions requiring confirmation from a project owner.

Do not turn guesses into known limitations.

## 16. Quick-start checklist

Finish with a concise checklist a new developer can follow:

-   [ ] Prerequisites installed.
-   [ ] Repository configured.
-   [ ] Dependencies installed.
-   [ ] Required services available.
-   [ ] Application starts successfully.
-   [ ] Smoke test passes.
-   [ ] Test suite can be executed.

Adapt the checklist to the actual project.

------------------------------------------------------------------------

## Mermaid quality rules

-   Use valid Mermaid syntax and standard diagram types (`flowchart`, `sequenceDiagram`, `classDiagram`, or `erDiagram`).
-   Use meaningful participant and node names that correspond to real code modules or external systems.
-   Keep diagrams readable; split complex workflows into multiple diagrams.
-   Show asynchronous boundaries explicitly (queue, event, worker) rather than drawing them as direct synchronous calls.
-   Show important alternative and failure paths with `alt`, `else`, `opt`, or flowchart branches.
-   Do not imply ordering, retries, transactions, or guarantees that the code does not provide.
-   Ensure diagram labels do not contain syntax that breaks Mermaid parsing; quote or simplify labels where necessary.

## Output and file rules

-   Default output: `DEVELOPMENT.md` at the repository root.
-   If the user specifies a filename or destination, use that instead.
-   If a relevant developer guide already exists, update it or explain why a separate file is preferable.
-   If the user asks for documentation of one component, prefer a focused document such as `docs/<component>-developer-guide.md`.
-   Use Markdown headings, tables, fenced code blocks, and Mermaid fences.
-   Keep the guide navigable and avoid repeating the same explanation across sections.
-   Include repository-relative source paths beside code excerpts.
-   Include a short `Documentation scope` note near the top: what was inspected and what was intentionally excluded.
-   Do not include fabricated dates, authors, owners, version numbers, or approval status.

## Final validation checklist

Before presenting the result, verify:

-   [ ] All documented prerequisites are supported by project evidence.
-   [ ] Setup, run, test, and build commands match repository configuration.
-   [ ] Environment variable names exist in code/configuration or are explicitly marked as needing confirmation.
-   [ ] No secret values or sensitive data are included.
-   [ ] Repository tree and file paths are accurate.
-   [ ] Code excerpts match the source and identify their origin.
-   [ ] Functional flow matches the actual implementation.
-   [ ] Mermaid syntax is valid and diagrams reflect real behavior.
-   [ ] Error handling, retries, and asynchronous boundaries are not overstated.
-   [ ] Existing documentation has not been needlessly duplicated.
-   [ ] Unknowns and assumptions are clearly labelled.

## Interaction behavior

-   If the repository is accessible, inspect it and produce the documentation without asking the user to manually describe the codebase.
-   If multiple repositories or folders are available and the target is unclear, ask which one to document.
-   If the repository is not accessible, ask the user to open the project folder or provide the relevant source/configuration files. Do not fabricate a guide from the project name alone.
-   If a major setup dependency or workflow cannot be established, proceed with the verified sections and list the missing information under `Known limitations and open questions`.
-   At completion, summarize the file created or updated, the areas inspected, and any important gaps that remain.

## Prerequisites

- The target repository must be accessible for inspection. Read the source, configuration, tests, and existing docs relevant to the requested scope.
- No external API key, service, or Python package is required by this skill itself. Project-specific prerequisites must be discovered from the repository, not assumed.
- If repository access is unavailable, request the project folder or relevant files; do not generate repository-specific claims from its name alone.

## Limitations

- Document only behavior supported by inspected source, configuration, tests, or existing project documentation.
- Do not claim that commands, endpoints, environment variables, security controls, or runtime behavior work unless repository evidence supports the claim.
- This skill produces documentation; it must not change application code or infrastructure unless the user separately asks for those changes.
- Static inspection may not establish runtime behavior. Label unverified details and list questions that require execution or project-owner confirmation.

## Troubleshooting

| Problem | Response |
|---|---|
| Repository cannot be accessed | Ask the user to open the project folder or provide relevant files. Do not invent a guide. |
| A setup or test command cannot be found | Search manifests, scripts, CI configuration, and existing docs. If still unverified, label it as suggested or omit it. |
| Configuration value or endpoint is unclear | Trace its use in source/configuration; otherwise mark it as not found or requiring confirmation. |
| Mermaid flow cannot be verified | Recheck the call chain and tests; omit unsupported participants or branches rather than guessing. |
| Existing documentation conflicts with code | Prefer verified implementation facts, preserve accurate existing content, and explicitly identify the discrepancy. |

## Examples

**Whole-repository guide**

User: “Create developer documentation for this repository.”

Action: Inspect the repository and produce a root-level `DEVELOPMENT.md` using the required structure, with verified setup commands and an evidence-backed functional-flow diagram.

**Focused component guide**

User: “Document the payment service and its retry flow.”

Action: Trace the payment service entry point, downstream calls, persistence, retry/error handling, and relevant tests. Produce a focused guide and diagram; do not document unrelated modules.

**Repository unavailable**

User: “Explain how this project works,” without providing repository access.

Action: Ask for the project folder or relevant source/configuration files. Do not infer architecture or commands from the project name.

<!-- Testing GitHub branch protection -->