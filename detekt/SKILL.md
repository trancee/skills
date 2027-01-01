---
name: detekt
description: "Runs detekt via Gradle or CLI. Use for rules, baselines, suppressions, type resolution, CI reports, auto-correction, custom rules, and 1.x/2.x migration. Not for standalone ktlint or Android Lint."
compatibility: "detekt Gradle plugin or CLI with a release-compatible JDK/build tuple; Python 3.11+ for the inspector."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "gradle-tooling"
  source: "https://detekt.dev/docs/intro"
  sourceVersion: "detekt 2.0.0-alpha.8@38bd4887eb8c143e8d4aa149014e52e613fbff5f; stable 1.23.8@046263730eb5368cb344489ac36543294e8e87bd"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T13:27:09+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:06:46+01:00"
---

# detekt

## Purpose

Set up detekt, triage findings, maintain its CI gate, or migrate rules and custom plugins between major versions. Use `kotlin-gradle` for compiler and toolchain work.

## Prerequisites

Know the detekt major version in use; plugin IDs, packages and configuration keys differ. 1.23.8 targets JVM 8. 2.x needs Java 17, Gradle 8.14 and, for Android, AGP 8.8.2 (since [alpha.7](https://github.com/detekt/detekt/releases/tag/v2.0.0-alpha.7)). Check the [compatibility table](https://detekt.dev/docs/introduction/compatibility) for Kotlin.

## Limitations

Rules that need type resolution are skipped without an error when a task runs in light mode. A clean light run says nothing about them.

## Choose the track

| Track | Plugin ID | Artifacts | Version |
| --- | --- | --- | --- |
| 1.x | `io.gitlab.arturbosch.detekt` | `io.gitlab.arturbosch.detekt:*` | `1.23.8`, stable |
| 2.x | `dev.detekt` | `dev.detekt:*` | `2.0.0-alpha.8`, prerelease |

Keep the existing major unless a migration is requested. Use 1.x for a new project unless prereleases are acceptable. Never mix coordinates of both.

## Type resolution by task

| Task | Type resolution |
| --- | --- |
| `detekt` | no |
| JVM `detektMain`, `detektTest` | yes |
| Android `detekt<Variant>` | yes |
| KMP `detekt<SourceSet>SourceSet`, including Native, JS and Wasm | no |
| KMP `detekt<Compilation><JvmOrAndroidTarget>` | yes |
| CLI | only in full mode with the correct classpath, JVM target and language options |

`check` runs only `detekt` by default, so add the typed tasks to CI yourself. List the real names with `./gradlew :module:tasks --all`.

To prove that a type-aware rule runs, enable `AvoidReferentialEquality` and add a temporary probe:

```kotlin
fun same(left: String, right: String): Boolean = left === right
```

`./gradlew :library:detektMain` must report it; `:library:detekt` does not.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Inventory detekt configuration before changing tasks, versions, or baselines. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

Use `--expected-detekt` to compare against a version already selected from the release policy.

## Configure

Read [Gradle and CLI](references/gradle-cli.md) for the setup block, configuration rules, reports, merging and exit codes.

## Handle findings

Prefer in this order: fix the code, change the rule configuration, suppress one declaration with a reason, add to the baseline. The baseline is only for old, accepted debt.

- `@Suppress("LongMethod")` takes the rule ID, optionally with a `detekt:` or rule-set prefix. If `@SuppressWarnings` is also present, `@Suppress` wins.
- Create the baseline with the task family that CI runs: `detektBaseline`, `detektBaselineMain` or `detektBaseline<Variant>`. A specific file such as `detekt-main.xml` takes precedence over `detekt.xml` for its task.
- In the XML, `CurrentIssues` is generated debt and `ManuallySuppressedIssues` is for false positives.
- Review the added and removed IDs after each regeneration. New IDs mean new violations were hidden.
- Do not combine auto-correct with a baseline. Auto-correct changes signatures, so entries stop matching.

## Migrate or extend

Read [custom rules and 2.x migration](references/extensions.md).

## Troubleshooting

- A rule reports nothing: check that it is active, that it runs in a typed task, and that `excludes` does not match.
- A custom rule is not loaded: check `detektPlugins`, the service file name for that major, and that the plugin was built for the same version.
- The Android plugin integration breaks configuration: `detekt.android.disabled=true` isolates the problem, but it also removes the typed Android tasks.
