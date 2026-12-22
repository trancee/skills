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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# detekt

## Purpose

Set up detekt, triage findings, maintain the CI gate, or migrate rules/custom plugins between majors. Route Kotlin compilation and toolchain work to `kotlin-gradle`. Standalone ktlint, Android Lint, and formatting outside detekt are out of scope.

## Prerequisites

Identify the runner, engine version, JDK/JVM target and Kotlin/Gradle/AGP tuple, plus the modules, source sets, and variants in scope. Use the live [compatibility table](https://detekt.dev/docs/introduction/compatibility); 2.x requires Java 17+ from alpha.7, whereas 1.23.8 artifacts target JVM 8.

## Limitations

Plain `detekt` and KMP source-set tasks lack type resolution. Native/JS/Wasm stay in light analysis; JVM/Android compilation or variant tasks can run full analysis. A clean light run does not cover rules requiring types.

## 1. Choose the release track

1. READ the [changelog](https://detekt.dev/changelog) and release-matched docs before version changes.
2. PRESERVE the existing major unless migration is requested. For a new project, use stable 1.x unless policy accepts prerelease 2.x.
3. Migrating 1.x to 2.x → READ the official [migration guide](https://detekt.dev/docs/next/introduction/migration) before edits.

## 2. Inspect

Use the [inspector](#scripts) to locate plugin/module ownership, `toolVersion`, config/baseline paths, rule plugins, and report settings. Run `./gradlew :module:tasks --all` for the owning module to confirm variant/source-set task names.

## 3. Establish policy

1. RUN existing detekt task and preserve exact findings/report/exit.
2. DEFINE source scope, rule sets, severity threshold, type-resolution requirement, CI report consumers, debt policy.
3. Resolve each finding in order: code fix -> rule config -> narrow justified `@Suppress` -> baseline only for accepted existing debt.
4. Never generate a baseline to hide newly introduced findings or regenerate it without reviewing removed/added IDs.
5. Auto-correct only after clean diff capture; never combine auto-correct with baseline generation/use.

## 4. Install/configure

READ `references/gradle-cli.md`.

- 2.x: plugin `dev.detekt`; artifacts/packages `dev.detekt`; current docs preview
- 1.x: plugin `io.gitlab.arturbosch.detekt`; matching legacy coordinates
- apply at owning module/convention-plugin level; preserve version catalog/build logic
- use wrapper; add `mavenCentral()` as required
- config file generated once, then keep only project overrides with `buildUponDefaultConfig=true` when desired
- validate config; correct YAML types; custom keys need validation exclusion
- avoid `allRules=true` absent explicit unstable-rule policy
- `failOnSeverity`/`ignoreFailures` must match CI gate; never disable failure merely to pass

## 5. Findings/baseline/suppression

READ `references/rules-baseline.md`.

- rule docs at exact detekt version define default activity, type-resolution need, properties
- config severity precedence: rule > ruleset > default `error`
- includes/excludes are rule/ruleset path filters; verify globs on real source paths
- suppression uses exact rule ID/alias and narrow declaration/file scope; explain false-positive or intentional exception
- baseline generation uses same task/config/plugins/classpath as enforcement
- source/variant-specific baseline overrides generic baseline for matching task

## 6. Type resolution

READ `references/type-resolution-ci.md`.

- Gradle: use `detektMain`/`detektTest` for JVM, the discovered variant task for Android, or the JVM/Android compilation task for KMP.
- CLI: supply the correct classpath, JVM target, and language/API/JDK options for full analysis.

Example: with `AvoidReferentialEquality` enabled, add this temporary probe to the JVM main sources:

```kotlin
fun same(left: String, right: String): Boolean = left === right
```

Expect the rule ID in `./gradlew :library:detektMain` findings; a clean light-mode `:library:detekt` does not verify that rule. Remove the probe after verification.

## 7. Extensions/migration

Custom rules -> READ `references/extensions.md`.

- extension versions/major coordinates match engine
- `detekt-api` is `compileOnly`; provider registered in `META-INF/services`
- test rule findings, clean cases, config, and type analysis when used
- 2.x migration includes plugin/group/package/module/rule/config/report renames and Analysis API transition; migrate config and baselines deliberately

## 8. Verify+report

1. RUN narrow owning task, then repository `check`/CI-equivalent.
2. REQUIRE expected failure on seeded violation and pass after fix/config; verify type-aware rule with type-aware task.
3. VERIFY reports at configured paths; SARIF/Checkstyle use stable relative paths (`basePath`). Multi-module merge uses supported task and `--continue` if findings must not block merge.
4. VERIFY baseline prevents old findings but fails a new seeded finding; inspect baseline diff.
5. Auto-correct path: inspect source diff; run detekt again; no baseline active.
6. OUT copy `assets/integration-report.md`; exact versions/tasks/config/findings/baseline/report/CI/limits.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Inventory detekt configuration before changing tasks, versions, or baselines. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

Use `--expected-detekt` to compare against a version already selected from the release policy.

## Troubleshooting

- plugin ID/coordinates mixed across majors => stop and choose one track
- unsupported tool tuple => align from live compatibility table
- config warning/error => fix schema/key/type; never suppress globally by default
- clean plain `detekt` but missing type-aware rules => run generated full-analysis task
- baseline path/task mismatch => regenerate only intended task with same config after review
- CLI exits `1` → diagnose unexpected error; `2` → review findings; `3` → repair invalid configuration. Gradle wrapper exits are not the CLI exit taxonomy.
- custom plugin not loaded => check matching version, `detektPlugins`, service file, package/API major
