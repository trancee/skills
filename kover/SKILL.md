---
name: kover
description: "Measures JVM/Android unit-test coverage. Use for Kover Gradle/Maven setup, aggregation, filters, thresholds, JaCoCo, binary reports, or instrumentation. Not for device tests or non-JVM targets."
compatibility: "Measures JVM bytecode. Gradle path requires Gradle 6.8.3+; Android requires AGP 7+; Maven path requires Maven 3+ and Java 8+. Helper requires Python 3.11+. Verify live requirements before version changes."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "gradle-tooling"
  source: "https://kotlin.github.io/kotlinx-kover/"
  sourceVersion: "Kover 0.9.11 (Kotlin/kotlinx-kover@39fcc803490dbeecdcbc8d5535a165b1d472aaf9)"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T13:45:53+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:06:46+01:00"
---

# Kover

## Purpose

Configure, merge or verify Kover coverage for JVM, Android and KMP projects, or diagnose empty reports and instrumentation failures.

## Prerequisites

Know which module creates the report and which modules contain the classes and the tests. Use one version for the plugin, agent and CLI. The [guide](https://kotlin.github.io/kotlinx-kover/) can lag behind the [latest release](https://github.com/Kotlin/kotlinx-kover/releases/latest).

## Limitations

Kover measures JVM bytecode that JVM tests execute. This includes Android local unit tests. It does not measure Android device tests, or JS and Native tests in KMP; report those as unmeasured.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; pass the target project as `--root`.

| Script | When to run | Command |
| --- | --- | --- |
| [inspect-project.py](scripts/inspect-project.py) | Inventory declared integrations, report settings, and verification bounds before changing coverage. | `python3 scripts/inspect-project.py --root /path/to/target-project --json` |

## Set up with Gradle

```kotlin
plugins {
    id("org.jetbrains.kotlinx.kover") version "0.9.11"
}

dependencies {
    kover(project(":core"))
    kover(project(":feature"))
}

kover {
    reports {
        filters { excludes { classes("*.generated.*") } }
        verify { rule("minimum line coverage") { minBound(80) } }
    }
}
```

- Apply the plugin in every participating module. Configure reports and add the `kover(project(...))` dependencies only in the merging module.
- Add every module that has the production classes **or** the tests. Other subprojects are not included automatically.
- All merged modules must use the same engine, Kover or JaCoCo.
- Report tasks run the tests they need.
- Use the full task path, for example `./gradlew :coverage:koverVerify`. The short name runs the task in every module that has it, each with its own partial coverage.

Read [Gradle details](references/gradle.md) for tasks, variants, filters, rules and engines. Read [Maven, agent, CLI and offline](references/other-integrations.md) for other builds.

## Check the gate

After you add or change a rule, add an uncovered branch and confirm that `koverVerify` fails. A wrong filter, variant or task path makes the gate pass without measuring the intended code. Set the first bound from the measured value, and do not lower a bound or widen a filter just to pass.

## Troubleshooting

- A module shows 0%: its tests are in another module that is not connected with `kover(project(...))`, the variant is wrong, or the class is excluded from instrumentation.
- Annotation filter has no effect: the annotation needs BINARY or RUNTIME retention, and JaCoCo does not support all filter types.
- `VerifyError` only with Kover: find the class, then exclude it from instrumentation. It stays in the report with 0%, unless you also filter it from reports.
- Coverage differs between CI machines: engine, Kover version, compiled classes or sources differ.
- Results are unstable with another Java agent: run without that agent to confirm. Several instrumenting agents can conflict.
- Timing-sensitive tests fail only with Kover: instrumentation slows the code. Exclude that test task with `disableForTestTasks` if its coverage is not needed.
