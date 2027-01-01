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
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:59:03+01:00"
---

# Spotless

## Purpose

Add, upgrade or repair Spotless in a Gradle or Maven build, and prove that CI enforces it.

## Prerequisites

Know which JVM runs the build, including in CI, because current plugins need Java 17+. The inspector needs `uv` and Python 3.11+.

## Limitations

The Gradle and Maven plugins have separate versions, options and file filters, so do not translate one DSL into the other. The inspector only reads declarations; it cannot prove effective targets or CI enforcement. Running formatters directly is out of scope.

## Route

- Gradle: [setup, traps and version boundaries](references/gradle.md).
- Maven: [setup, traps and version boundaries](references/maven.md).
- Choosing, ordering or upgrading formatters: [formatters](references/formatters.md).
- Ratchets, line endings, lints, or apply and check disagreeing: [adoption and troubleshooting](references/adoption-troubleshooting.md).

## Rules

- Read the changelog between the old and new plugin versions. A plugin upgrade moves default formatter versions, so unpinned formatters rewrite files. Pin formatter versions and keep mechanical formatting in its own commit.
- google-java-format 2.0.0, the default since Gradle 8.11.0 and Maven 3.11.0, changes more than whitespace. See [formatters](references/formatters.md) to turn that off.
- `apply` rewrites source. Save unrelated edits first, and keep `apply` out of CI and lifecycle phases. CI runs `check`.
- Set `ratchetFrom` to a remote branch or tag such as `origin/main`. With `HEAD`, a badly formatted commit becomes the accepted baseline.

## Prove it works

A passing check can mean that no file matched.

1. Break the formatting of one owned file per new target. `check` must fail and name that file.
2. Run `apply` twice. The second run must produce no diff.
3. Run `check` again with no file filter. It must pass, and generated or vendored files must be unchanged.

```bash
./gradlew :library:spotlessJavaCheck
```

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package and pass the target project's path explicitly.

| Script | When to run | CLI |
| --- | --- | --- |
| [inspect-project.py](scripts/inspect-project.py) | Inventory plugin declarations, formats, targets, steps, ratchets, skips, suppressions, and CI tasks before changing the integration. | `uv run --script scripts/inspect-project.py --root /path/to/target-project` |

Add `--json` for structured output.
