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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Kover

## Purpose

Configure, aggregate, or verify Kover coverage on JVM, Android, and KMP projects. Select the IntelliJ or JaCoCo engine, set filters and line/branch/instruction bounds, merge reports, or diagnose instrumentation. Generic test authoring without Kover is out of scope.

## Prerequisites

Identify test tasks, JVM classes, report variant, merging module, CI consumer, engine, and Kover/Kotlin/build tool/AGP/JDK versions. Read the [Kover guide](https://kotlin.github.io/kotlinx-kover/), selected integration page, and [latest release](https://github.com/Kotlin/kotlinx-kover/releases/latest). Published docs may lag; use one verified version across the plugin/artifacts/agent/CLI.

## Limitations

Kover measures JVM bytecode executed by JVM tests, including Android local unit tests; do not count KMP JS/Native or Android device instrumentation tests. Coverage shows execution, not test quality; do not add low-value calls solely to increase a percentage.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; pass the target project as `--root`.

| Script | When to run | Command |
| --- | --- | --- |
| [inspect-project.py](scripts/inspect-project.py) | Inventory declared integrations, report settings, and verification bounds before changing coverage. | `python3 scripts/inspect-project.py --root /path/to/target-project --json` |

## 1. Select the integration and scope

DEFINE Gradle | Maven | JVM agent | CLI/offline; single/multi-module; JVM/Android/KMP; report/threshold/instrumentation problem.

## 2. Inspect

Use the [inspector](#available-scripts) to locate plugin/version/modules, project types, `kover(project(...))`, engine, variants, filters, verification bounds, disabled test tasks/source sets, Maven goals, and report paths. Confirm effective settings with the build tool; discover wrapper tasks and use full paths.

## 3. Establish coverage contract

1. RUN existing tests without Kover; preserve result.
2. DEFINE measured production classes, contributing test tasks/modules/variants, excluded generated/infrastructure code, metric (`LINE|INSTRUCTION|BRANCH`), aggregation (`COVERED|MISSED` count/percentage), grouping (`APPLICATION|CLASS|PACKAGE`), bound, report format/path.
3. Start threshold from measured intentional scope; raise deliberately. Never weaken filter/bound or disable verification to pass unchanged code.

## 4. Configure integration

- Gradle -> READ `references/gradle.md`; preferred path
- filters/bounds/instrumentation -> READ `references/filters-verification.md`
- multi-module/variants/CI -> READ `references/multimodule-ci.md`
- Maven/agent/CLI/offline -> READ `references/other-integrations.md`

Gradle plugin:
```kotlin
plugins { id("org.jetbrains.kotlinx.kover") version "<KOVER_VERSION>" }
repositories { mavenCentral() }
```
Apply per project-type rules. Kover/JaCoCo dependencies resolve from Maven Central.

## 5. Reports+verification

1. Configure filters once at common/variant level; excludes win includes. Filters affect report+verification, not necessarily instrumentation.
2. Configure total or named report variant in merging module only.
3. Add named verification rule with explicit grouping/unit/aggregation/bound.
4. RUN exact task:
   - total: `koverHtmlReport`, `koverXmlReport`, `koverBinaryReport`, `koverLog`, `koverVerify`
   - named variant: suffix task with variant, e.g. `koverVerifyRelease`
5. Report tasks trigger included test tasks automatically. In multi-project builds, use full path (`:coverage:koverVerify`) to avoid unrelated project tasks.

## 6. Aggregate

1. Select merging module, usually root.
2. Apply Kover to participating modules; declare in merger:
   ```kotlin
   dependencies {
       kover(project(":moduleA"))
       kover(project(":moduleB"))
   }
   ```
3. Include every module whose classes or tests must contribute. A code-only module reports 0% alone if tests live elsewhere.
4. Use one engine across all `kover` dependencies. Mixed embedded Kover/JaCoCo is invalid.
5. Aggregated settings plugin is prototype only; do not choose for production by default.

## 7. Instrumentation failures

On-the-fly instrumentation can change test timing or fail bytecode verification. Reproduce with/without Kover. If one class is incompatible, exclude it from instrumentation and record that its report coverage becomes 0%; prefer report filter only if policy intentionally removes it.

Offline instrumentation: preserve original class files for report generation; instrument copies; include offline runtime; collect only after tests complete. Multiple agents or concurrent report collection can produce invalid results.

## 8. Verify+report

1. Clean test run with Kover passes.
2. Generate HTML+XML (or required formats); verify files parse and contain intended classes.
3. Seed uncovered executable branch/line; verification task must fail. Add meaningful test; task must pass.
4. Confirm filters include/exclude exact JVM class names; annotations use BINARY/RUNTIME retention where required.
5. Confirm all intended tests executed and excluded tasks did not.
6. KMP/Android report names only supported JVM/local-unit coverage; mark other targets unmeasured.
7. OUT copy `assets/integration-report.md`; exact version/engine/modules/variants/tasks/filters/rules/metrics/results/artifacts/limits.

## Troubleshooting

- docs version != latest release => inspect release changelog/source; keep coordinates consistent
- empty/0% report => verify tests ran, merger dependencies, variant, filters, original class files
- `VerifyError`/instrumentation registration failure => isolate class/agent conflict; no blanket exclusion
- threshold passes unexpectedly => inspect metric/aggregation/group/filter/variant and task path
- JaCoCo mixed across merged projects => standardize engine
- Maven integration tests required => Maven plugin currently supports `test` only; choose Gradle/agent/CLI path
