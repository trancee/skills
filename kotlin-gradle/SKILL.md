---
name: kotlin-gradle
description: "Configures Kotlin Gradle builds. Use for KGP/AGP/JDK alignment, compilerOptions, toolchains, dependencies, source sets, generated sources, caches, daemons, reports, and variants. Not for Maven."
compatibility: "Gradle wrapper and a supported KGP/AGP/JDK tuple; Python 3.11+ for the inspector."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "gradle-tooling"
  source: "https://kotlinlang.org/docs/gradle.html"
  sourceVersion: "Kotlin 2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T14:42:58+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Kotlin Gradle

## Purpose

Change or diagnose Kotlin Gradle build configuration, including upgrades and incremental compilation. Use `kotlin-multiplatform` for target/hierarchy design and variant publication, and `kotlin-development` for Kotlin source behavior. Route detekt, Dokka, Kover, Spotless, ABI validation, and benchmarks to their dedicated skills. Maven-only builds and general Gradle plugin authoring are out of scope.

## Prerequisites

Identify affected modules, targets/compilations, wrapper, KGP/AGP, daemon JDK, compile toolchains, language/API versions, configuration owners, CI tasks, and cache/publication policies. Read the [live compatibility table](https://kotlinlang.org/docs/gradle-configure-project.html) and destination release notes before changing pins. KGP 2.5.0's snapshot is Gradle 8.14–9.8.1 and AGP 8.8.2–9.4.1.

## Limitations

Plugin resolution outside the supported ranges does not prove compatibility. A host that cannot compile an affected target cannot verify it. The static inspector does not evaluate Gradle conventions or select variants.

## Step 1: Establish the build contract

State the requested build behavior and its proof task. Preserve the repository's wrapper, DSL, version catalog, convention-plugin ownership, repositories, toolchain, compiler options, and dependencies unless they are in scope.

## Step 2: Inspect effective configuration

Use the [inspector](#scripts) to locate plugin aliases, compiler-option levels, source sets, dependencies, repositories, generated sources, cache/daemon/report properties, deprecated DSL, and warning suppressions. Run `./gradlew projects` if ownership is unclear and `./gradlew :module:tasks --all` for the owning module. Use `--info` for variant evidence and `--debug` only for effective compiler arguments.

Completion: static evidence and Gradle's effective projects/tasks/selected KGP variant agree.

## Step 3: Align versions and toolchains

READ `references/versions-toolchains.md` for any KGP, Gradle, AGP, JDK, `jvmTarget`, or Java compatibility change.

1. SELECT a tuple inside the live fully supported ranges.
2. KEEP one KGP version owner, normally the version catalog/root plugins block/convention build.
3. CONFIGURE one JVM toolchain policy for Kotlin and Java; set explicit targets only when they intentionally differ from toolchain inference.
4. KEEP JVM target validation fail-closed; align `compilerOptions.jvmTarget` and Java `targetCompatibility` instead of warning/ignore suppression.
5. VERIFY publication metadata reports the intended minimum JVM version.

Completion: wrapper, KGP, AGP, daemon JDK, compile toolchain, Kotlin JVM target, and Java target are compatible and intentional.

## Step 4: Configure compiler options

READ `references/compiler-options.md`.

1. MIGRATE deprecated `kotlinOptions {}`/`android.kotlinOptions` to typed `compilerOptions {}`.
2. SET broad defaults at Kotlin extension level, target differences at target level, and true one-task exceptions at compilation/task level.
3. USE typed properties (`JvmTarget`, `KotlinVersion`, `JvmDefaultMode`, JS enums) and dedicated options before `freeCompilerArgs`.
4. TRACE precedence: extension default < target override < compilation/task override.
5. RUN the exact compile task with debug logging only when applied arguments must be proven; inspect `Kotlin compiler args:` or Native `Arguments =`.

Example: replace a module-wide `-opt-in=kotlin.ExperimentalStdlibApi` entry in `freeCompilerArgs` with the typed option:

```kotlin
kotlin {
    compilerOptions {
        optIn.add("kotlin.ExperimentalStdlibApi")
    }
}
```

Check that the affected compile task still receives the opt-in; a successful build-script evaluation does not prove which options reached the compiler.

Completion: every non-default option has one owner and effective compiler arguments match intent.

## Step 5: Configure dependencies and source sets

READ `references/dependencies-source-sets.md`.

1. ADD dependencies to the narrowest owning module/source set with `api`, `implementation`, `compileOnly`, or `runtimeOnly` semantics matching consumer exposure.
2. LET KGP provide matching stdlib by default; align explicit stdlib/BOM versions with KGP policy.
3. KEEP common dependencies in shared KMP source sets and platform libraries in platform source sets.
4. ASSOCIATE custom compilations only when internal visibility/output reuse is intended.
5. REGISTER generated Kotlin through `generatedKotlin.srcDir(taskProvider)` so Gradle/IDE/task dependencies remain modeled.
6. CENTRALIZE repositories in settings when repository policy requires it; do not add a second repository/version-control seam.

Completion: dependency graph, source-set visibility, generated-source producer, and consumer metadata are correct.

## Step 6: Validate caching and daemon behavior

READ `references/caches-daemon-reports.md` for slow/non-incremental/OOM/daemon work.

1. REPRODUCE with normal incremental/cache settings before changing them.
2. USE Kotlin build reports to identify non-incremental reasons and slow phases; avoid guessing from total task duration.
3. TEST configuration cache twice and build cache through an actual clean/reuse scenario.
4. KEEP Kotlin daemon default for speed; select in-process only for measured isolation/memory needs.
5. FAIL on daemon communication when deterministic CI requires it instead of silently accepting fallback.
6. PROTECT build-report HTTP credentials/environment; never print secrets or publish verbose environment without policy.

Completion: measured evidence identifies cache/daemon behavior and the selected fix improves the reproduced path.

## Step 7: Migrate or upgrade

1. SEPARATE toolchain/plugin migration from source behavior changes unless the compiler defect is the proven cause.
2. UPDATE wrapper/KGP/AGP/compiler plugins/kotlinx dependencies only as required by the chosen compatibility tuple.
3. MIGRATE removed/deprecated DSL and compiler flags to typed APIs; remove old aliases/tasks/properties in the same cutover.
4. COMPARE dependency resolution, compiler arguments, task graph, publication metadata, tests, cache reuse, and build reports before/after.
5. RECORD warnings outside full-support ranges as remaining risk, not success.

Completion: no obsolete path remains and all affected targets compile/test under the intended tuple.

## Step 8: Verify and report

1. RUN configuration/help task, narrow compile/test, module `check`, and CI-equivalent task.
2. JVM: inspect class target/publication metadata and prove related Kotlin/Java tasks agree.
3. KMP: compile every affected target; mark host-incompatible targets unverified.
4. Cache/performance: run repeat scenario and compare build reports/reuse evidence.
5. Dependency/source-set: compile producer and real consumer path; resolution alone is insufficient.
6. COPY `assets/build-report.md`; fill versions, owners, targets/options, dependencies/source sets, commands/results, cache/daemon evidence, publication metadata, and limitations.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate version pins, compiler options, and Gradle properties before configuration changes. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

## Troubleshooting

Read `references/variants-troubleshooting.md`. Run the narrow owning task with `--stacktrace` (for example `./gradlew :library:compileKotlin --stacktrace` for a JVM module). Fix the first failing boundary: plugin/dependency resolution, tuple/variant, compiler options, source-set/task wiring, or daemon/cache. Re-run the same task before CI checks; do not disable validation, incremental compilation, caches, or daemon fallback as a substitute for the fix.

- KGP resolves outside compatibility table -> move to supported tuple or record explicit unsupported risk; never call resolution full support.
- JVM target validation fails -> align Kotlin/Java targets through one toolchain/typed target; never set ignore by default.
- Compiler option appears ineffective -> inspect lower-level target/task override and effective compiler arguments.
- Toolchain cannot download -> configure a compatible resolver/repository or verified local JDK; do not substitute Gradle daemon JDK silently.
- Kotlin daemon falls back -> inspect JVM args, memory, process reachability, and daemon logs; fail closed in deterministic CI if required.
- Build becomes non-incremental -> inspect build report reason and changed classpath/input model before disabling incremental compilation.
- Kotlin build report cannot be created -> ensure the configured report directory exists, is writable, and is not a file.
- KGP variant cannot resolve in custom configuration -> add the documented Gradle plugin API/version attributes instead of forcing an arbitrary artifact.
