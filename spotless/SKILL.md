---
name: spotless
description: "Configures Spotless for Gradle and Maven: formatter steps, targets, line endings, headers, ratchets, and CI checks. Use when adopting or debugging Spotless. Do not use for standalone formatter runs."
compatibility: "Gradle plugin 8.12.0 requires JRE 17+ and Gradle 8.1+; Maven plugin 3.12.0 requires JRE 17+ and Maven 3.1+. Older runtimes require the documented legacy plugin line. Helper requires Python 3.11+ and defusedxml; run with uv."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "gradle-tooling"
  source: "https://github.com/diffplug/spotless"
  sourceVersion: "Gradle plugin 8.12.0@e5df788483d5a8cd81070a9c023c14792f8bc6b9; Maven plugin 3.12.0@f267ef57e58525b9b998117e684e8cc1031f3a8d"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T13:56:22+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Spotless

## Purpose

Install, upgrade, or repair Gradle or Maven Spotless integration. Define owned targets and exclusions, pinned formatter steps, license headers, and line endings; choose a rollout strategy and prove that CI enforces it. For check/apply disagreements or missing formatter dependencies, start with [Troubleshooting](#troubleshooting).

Use the formatter's own workflow for direct ESLint, Prettier, or ktlint runs and general lint rules. SBT, IDE-only formatting, and Spotless library development are outside this integration workflow.

## Prerequisites

- Identify the build tool, wrapper version, and JVM that runs the build (including CI). Match that runtime to the plugin release's requirements; consult the release changelog before selecting a documented legacy line.
- To run the bundled inspector, use `uv` with Python 3.11+; the script declares its `defusedxml` dependency.
- Before running apply, capture the pre-apply diff. Isolate probes or apply in a separate worktree when the targets include unrelated edits.

## Limitations

- Gradle and Maven have independent Spotless releases and different task, goal, and file-filter options. Use the reference for the actual build tool.
- The inspector discovers declarations without executing the build. Its output cannot prove effective targets, resolved versions, inherited settings, or CI enforcement.
- Apply mutates source, and some formatter defaults do more than whitespace cleanup. Keep apply developer-controlled; CI should check, not rewrite.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package and pass the target project's path explicitly.

| Script | When to run | CLI |
| --- | --- | --- |
| [inspect-project.py](scripts/inspect-project.py) | Inventory plugin declarations, formats, targets, steps, ratchets, skips, suppressions, and CI tasks before changing the integration. | `uv run --script scripts/inspect-project.py --root /path/to/target-project` |

Add `--json` for structured output.

## Step 1: Establish scope and version

1. Record the requested change, affected modules and languages, generated/vendor directories, existing formatter configs, CI command, and baseline.
2. Read the upstream [Gradle guide](https://github.com/diffplug/spotless/tree/main/plugin-gradle) or [Maven guide](https://github.com/diffplug/spotless/tree/main/plugin-maven) plus its changelog before changing versions. Record the compatibility reason if choosing a legacy line.
3. Preserve existing formatter engines, versions, targets, step order, line-ending policy, and shared convention plugin unless the request changes them.

Completion: the requested behavior, integration, affected modules, and runtime constraints are explicit.

## Step 2: Inspect effective configuration

Use the inspector for discovery, then confirm the plugin declaration and version, targets and exclusions, ordered steps, ratchet ref, encoding/line-ending overrides, skips, suppressions, and CI task. Use the Gradle wrapper's task listing or Maven's effective POM to confirm the active integration. Trace unresolved aliases and properties rather than treating them as resolved.

Completion: the effective configuration explains which commands and files the change affects.

## Step 3: Define the formatting contract

1. DEFINE each format as ordered `target -> FormatterStep... -> canonical text`.
2. INCLUDE only owned source/configuration files. EXCLUDE generated output, build directories, vendored code, fixtures whose bytes are contractual, and external checkouts.
3. PIN external formatter versions when reproducible output matters. Keep their config files as the source of truth.
4. KEEP the default git-aware line-ending mode unless repository `.gitattributes` requires an explicit alternative; set encoding only from verified repository policy.
5. CHOOSE rollout: clean repository-wide formatting commit or `ratchetFrom` for incremental adoption.
6. DEFINE the enforcement command and whether CI checks the whole tree or the ratcheted delta.

Completion: every target and exclusion has ownership rationale; step order and rollout are explicit.

## Step 4: Configure the build integration

- Gradle → use the [Gradle integration](references/gradle.md).
- Maven → use the [Maven integration](references/maven.md).
- For formatter choice, version, or ordering, read the [formatter guide](references/formatters.md).
- For ratchets, line endings, lint, idempotence, or dependency failures, use the [adoption and troubleshooting guide](references/adoption-troubleshooting.md).

Use the repository wrapper. Apply Spotless at the existing convention-plugin or owning-module seam; do not introduce a second configuration pattern.

Completion: the build resolves Spotless and exposes the intended check/apply tasks or goals.

## Step 5: Prepare adoption or upgrade

1. For repository-wide adoption, isolate mechanical formatting from semantic changes.
2. For ratchet adoption, use a stable remote ref or tag such as `origin/main`, not `HEAD`; ensure CI fetches that ref with sufficient history.
3. For formatter or plugin upgrades, format a representative corpus and review the diff before repository-wide apply. Inspect non-whitespace cleanups such as current google-java-format defaults; disable them per the formatter guide if they exceed the formatting contract.
4. For custom steps, version their behavior so Gradle up-to-date checking and build caching invalidate when the implementation changes.

Completion: the rollout preserves reviewable diffs and CI can resolve every ratchet and formatter dependency.

## Step 6: Prove target and step behavior

1. Seed one deliberately misformatted owned file or line inside each new target. Run check and require failure naming the file.
2. Run apply once; inspect the source diff for intended targets and semantic preservation. Run it again and require no new diff. A second change means the step composition is not idempotent.
3. Run check again and require success. Verify an excluded or generated file stays unchanged and cannot cause check failure.
4. For lint-only steps, seed a matching violation; require the expected lint code and path, then fix it without broad suppression.

Example: for the `java` format in `:library`, check one configured format without rewriting source:

```bash
./gradlew :library:spotlessJavaCheck
```

Expect failure naming a deliberately misformatted Java file. After the approved formatting change, rerun the same task and require success.

Completion: check catches the probe, apply is idempotent, check passes after the fix, and exclusions hold.

## Step 7: Wire enforcement

1. Gradle: retain the default `check -> spotlessCheck` dependency unless policy explicitly separates it; invoke the full task path in multi-project or composite builds.
2. Maven: declare `spotless:check` as an execution bound to `verify`; use `./mvnw verify` or, without a wrapper, `mvn verify`. Leave `apply` outside lifecycle bindings.
3. Limit file-specific check/apply properties to local diagnosis; verify the CI enforcement command without diagnostic filters.

Completion: the CI-equivalent command fails on a seeded violation and passes after apply or fix.

## Step 8: Report completion

Use the [integration report](assets/integration-report.md) to record exact versions, formatting contract, rollout, enforcement, observed check/apply results, and remaining gaps.

## Troubleshooting

Start with the narrow format-specific task or goal; verify the fix with the aggregate check. Correct source or configuration first. Use `targetExclude`, lint suppression, or ignore-error APIs only for a narrow, documented exception.

| Symptom | Resolution |
| --- | --- |
| Plugin cannot load | Match the build JVM and build-tool version to the plugin requirements or use a documented legacy line; do not suppress class-version errors. |
| `ratchetFrom` ref is missing | Fetch the configured ref and enough history to resolve it. Do not silently substitute `HEAD`. |
| Apply touches excluded files or skips intended files | Inspect the effective targets and exclusions, owning module, and nested Biome or Prettier includes. Correct the boundary before accepting diffs. |
| Check fails after apply | Use the troubleshooting guide to isolate the first conflicting or non-idempotent formatter step. Do not loop apply blindly. |
| Formatter cannot resolve or start | Verify pinned versions, repository or proxy, Node or native executable, config path, and build JVM as applicable. |
| Check unexpectedly passes | Confirm plugin application, aggregate task path or Maven execution, skip flags, and target matches. |
